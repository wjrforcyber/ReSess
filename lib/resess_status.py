import json
import os
import sys

SNAPSHOT_FILE = os.path.expanduser("~/.resess/snapshot.json")
HOME = os.path.expanduser("~")

def main():
    if not os.path.isfile(SNAPSHOT_FILE):
        print(f"\033[1;33m[resess]\033[0m No snapshot found.")
        return

    import datetime
    mtime = os.path.getmtime(SNAPSHOT_FILE)
    saved_at = datetime.datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")

    with open(SNAPSHOT_FILE) as f:
        tabs = json.load(f)

    if not tabs:
        print("Snapshot is empty.")
        return

    wins = {}
    for t in tabs:
        wi = t["window_index"]
        if wi not in wins:
            wins[wi] = []
        wins[wi].append(t)

    tab_count = len(tabs)
    win_count = len(wins)
    oc_count = sum(1 for t in tabs if t.get("has_opencode"))

    print(f"Snapshot saved: {saved_at}")
    print(f"{win_count} windows, {tab_count} tabs, {oc_count} with opencode\n")

    for wi in sorted(wins.keys()):
        wtabs = wins[wi]
        tab_label = "tab" if len(wtabs) == 1 else "tabs"
        print(f"Window {wi} ({len(wtabs)} {tab_label}):")
        for t in wtabs:
            oc = " [opencode]" if t.get("has_opencode") else ""
            cwd = t.get("cwd", "?")
            display_cwd = cwd.replace(HOME, "~")
            if len(display_cwd) > 70:
                display_cwd = "..." + display_cwd[-67:]
            print(f"  Tab {t['tab_index']}: {display_cwd}{oc}")
        print()

if __name__ == "__main__":
    main()
