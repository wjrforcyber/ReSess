import os
import sys

GREEN = "\033[0;32m"
NC = "\033[0m"

def main():
    for rc_path in [os.path.expanduser("~/.zshrc"), os.path.expanduser("~/.bashrc")]:
        if not os.path.isfile(rc_path):
            continue
        with open(rc_path) as f:
            lines = f.readlines()

        if not any("resess save" in line or "resess_save_on_exit" in line for line in lines):
            continue

        out = []
        skip = False
        for line in lines:
            if "resess auto-save" in line or "resess_save_on_exit" in line:
                skip = True
                continue
            if skip and line.strip() == "":
                skip = False
                continue
            if not skip:
                out.append(line)

        with open(rc_path, "w") as f:
            f.writelines(out)

        print(f"{GREEN}[resess]{NC} Removed auto-save hook from {rc_path}")

if __name__ == "__main__":
    main()
