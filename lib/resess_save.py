import json
import subprocess
import sys
import os
import sqlite3
import time

SNAPSHOT_DIR = os.path.expanduser("~/.resess")
SNAPSHOT_FILE = os.path.join(SNAPSHOT_DIR, "snapshot.json")
OPENCODE_DB = os.path.expanduser("~/.local/share/opencode/opencode.db")

BLUE = "\033[0;34m"
GREEN = "\033[0;32m"
RED = "\033[0;31m"
NC = "\033[0m"

def info(msg):
    print(f"{BLUE}[resess]{NC} {msg}")

def ok(msg):
    print(f"{GREEN}[resess]{NC} {msg}")

def error(msg):
    print(f"{RED}[resess]{NC} {msg}", file=sys.stderr)

def get_opencode_session_for_dir(directory):
    if not os.path.isfile(OPENCODE_DB):
        return ""
    try:
        conn = sqlite3.connect(OPENCODE_DB)
        cur = conn.cursor()
        cur.execute(
            "SELECT s.id FROM session s "
            "JOIN project p ON s.project_id = p.id "
            "WHERE s.directory = ? AND s.time_archived IS NULL "
            "ORDER BY s.time_updated DESC LIMIT 1",
            (directory,),
        )
        row = cur.fetchone()
        conn.close()
        return row[0] if row else ""
    except Exception:
        return ""

def run_applescript(script):
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True, text=True, timeout=10
    )
    return result.stdout.strip()

def main():
    quiet = False
    for arg in sys.argv[1:]:
        if arg in ("-q", "--quiet"):
            quiet = True

    os.makedirs(SNAPSHOT_DIR, exist_ok=True)

    script = '''
tell application "Terminal"
    set output to ""
    repeat with i from 1 to count of windows
        try
            set w to window i
            set winId to id of w
            repeat with j from 1 to count of tabs of w
                set t to tab j of w
                set tabTty to tty of t
                set output to output & winId & "\\t" & tabTty & "\\t" & j & "\\n"
            end repeat
        on error
            -- skip inaccessible window
        end try
    end repeat
    return output
end tell
'''
    window_data = run_applescript(script)

    if not window_data:
        if not quiet:
            error("Cannot access Terminal. Make sure Terminal.app is running.")
        sys.exit(1)

    tabs = []
    window_index = 0
    prev_win_id = ""

    for line in window_data.split("\n"):
        line = line.strip()
        if not line:
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            continue

        win_id = parts[0]
        tty = parts[1]
        tab_num = parts[2]

        if win_id != prev_win_id:
            window_index += 1
            prev_win_id = win_id

        cwd = ""
        exe = ""
        pid = ""

        try:
            lsof_result = subprocess.run(
                ["lsof", tty], capture_output=True, text=True, timeout=5
            )
            for lsof_line in lsof_result.stdout.split("\n"):
                lsof_line = lsof_line.strip()
                if not lsof_line or lsof_line.startswith("COMMAND"):
                    continue
                fields = lsof_line.split()
                if len(fields) >= 2:
                    pid = fields[1]
                    break
        except Exception:
            pass

        if pid:
            try:
                ps_result = subprocess.run(
                    ["ps", "-p", pid, "-o", "comm="],
                    capture_output=True, text=True, timeout=3
                )
                exe = ps_result.stdout.strip()
            except Exception:
                pass

            try:
                lsof_cwd = subprocess.run(
                    ["lsof", "-p", pid], capture_output=True, text=True, timeout=5
                )
                for cwd_line in lsof_cwd.stdout.split("\n"):
                    if "cwd" in cwd_line:
                        fields = cwd_line.split()
                        if len(fields) >= 9:
                            cwd = fields[-1]
                            break
                        elif len(fields) >= 8:
                            cwd = " ".join(fields[8:])
                            break
            except Exception:
                pass

        has_opencode = os.path.isfile(os.path.join(cwd, "AGENTS.md")) if cwd else False
        session_id = get_opencode_session_for_dir(cwd) if has_opencode and cwd else ""

        tabs.append({
            "window_index": window_index,
            "window_id": int(win_id),
            "tab_index": int(tab_num),
            "tty": tty,
            "cwd": cwd,
            "has_opencode": has_opencode,
            "session_id": session_id,
        })

    with open(SNAPSHOT_FILE, "w") as f:
        json.dump(tabs, f, indent=2)

    if not quiet:
        win_count = len(set(t["window_index"] for t in tabs))
        ok(f"Saved snapshot: {win_count} windows, {len(tabs)} tabs")

if __name__ == "__main__":
    main()
