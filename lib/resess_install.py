import os
import sys

RESESS_DIR = os.path.dirname(os.path.abspath(__file__))
RESESS_CLI = os.path.join(os.path.dirname(RESESS_DIR), "resess")

GREEN = "\033[0;32m"
BLUE = "\033[0;34m"
YELLOW = "\033[1;33m"
NC = "\033[0m"

def main():
    shell_rc = ""
    for rc in [os.path.expanduser("~/.zshrc"), os.path.expanduser("~/.bashrc")]:
        if os.path.isfile(rc):
            shell_rc = rc
            break

    if not shell_rc:
        print(f"{RED}[resess]{NC} Cannot find .zshrc or .bashrc", file=sys.stderr)
        sys.exit(1)

    with open(shell_rc) as f:
        content = f.read()

    if "resess save" in content or "resess_save_on_exit" in content:
        print(f"{YELLOW}[resess]{NC} Already installed in {shell_rc}")
        return

    hook = f'''

# resess auto-save on shell exit
resess_save_on_exit() {{ "{RESESS_CLI}" save -q 2>/dev/null; }}
trap resess_save_on_exit EXIT
'''

    with open(shell_rc, "a") as f:
        f.write(hook)

    print(f"{GREEN}[resess]{NC} Installed auto-save hook in {shell_rc}")
    print(f"{BLUE}[resess]{NC} A snapshot will be saved each time a shell exits.")

if __name__ == "__main__":
    main()
