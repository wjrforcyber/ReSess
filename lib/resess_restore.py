import json
import subprocess
import sys
import os
import time

SNAPSHOT_FILE = os.path.expanduser("~/.resess/snapshot.json")

BLUE = "\033[0;34m"
GREEN = "\033[0;32m"
RED = "\033[0;31m"
YELLOW = "\033[1;33m"
NC = "\033[0m"

def info(msg):
    print(f"{BLUE}[resess]{NC} {msg}")

def ok(msg):
    print(f"{GREEN}[resess]{NC} {msg}")

def error(msg):
    print(f"{RED}[resess]{NC} {msg}", file=sys.stderr)

def run_applescript(script):
    return subprocess.run(
        ["osascript", "-e", script],
        capture_output=True, text=True, timeout=30
    )

def build_cmd(cwd, has_opencode, session_id):
    escaped = cwd.replace("'", "'\\''")
    if has_opencode:
        if session_id:
            return f"cd '{escaped}' && opencode -s {session_id}"
        return f"cd '{escaped}' && opencode"
    return f"cd '{escaped}'"

def main():
    if not os.path.isfile(SNAPSHOT_FILE):
        error("No snapshot found. Run 'resess save' first.")
        sys.exit(1)

    with open(SNAPSHOT_FILE) as f:
        tabs = json.load(f)

    if not tabs:
        error("Snapshot is empty.")
        sys.exit(1)

    info(f"Restoring {len(tabs)} tabs in a single window...")

    first_cmd = build_cmd(
        tabs[0].get("cwd", "") or os.path.expanduser("~"),
        tabs[0].get("has_opencode", False),
        tabs[0].get("session_id", ""),
    )

    run_applescript(f'''
tell application "Terminal"
    activate
    do script "{first_cmd}"
end tell
''')
    time.sleep(0.8)

    for i, tab in enumerate(tabs[1:], start=2):
        cmd = build_cmd(
            tab.get("cwd", "") or os.path.expanduser("~"),
            tab.get("has_opencode", False),
            tab.get("session_id", ""),
        )

        run_applescript('''
tell application "Terminal"
    tell application "System Events"
        keystroke "t" using command down
    end tell
end tell
''')
        time.sleep(0.5)
        run_applescript(f'''
tell application "Terminal"
    do script "{cmd}" in tab {i} of first window
end tell
''')
        time.sleep(0.5)

    ok("Restore complete.")

if __name__ == "__main__":
    main()
