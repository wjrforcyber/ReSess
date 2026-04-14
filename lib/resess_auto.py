import subprocess
import sys
import os

RESESS_DIR = os.path.dirname(os.path.abspath(__file__))
RESESS_CLI = os.path.join(os.path.dirname(RESESS_DIR), "resess")

def main():
    result = subprocess.run(
        ["osascript", "-e",
         'tell application "System Events" to get name of first process whose frontmost is true'],
        capture_output=True, text=True, timeout=5
    )
    frontmost = result.stdout.strip()

    if frontmost == "Terminal":
        subprocess.run([RESESS_CLI, "save", "-q"])
    else:
        subprocess.run([RESESS_CLI, "restore"])

if __name__ == "__main__":
    main()
