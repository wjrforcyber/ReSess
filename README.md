# ReSess

**Re**open **Sess**ions — a Mac Terminal tool that snapshots all your open terminal tabs and restores them after closing Terminal or rebooting.

Each restored tab opens in its saved working directory. If a tab was running an [opencode](https://opencode.ai) session, it resumes that session automatically.

## Why this project

macOS needs a reboot from time to time, and Terminal occasionally needs to be force-quit. When that happens, all your carefully arranged windows and tabs — each in a specific working directory — are gone. ReSess brings Safari's "Reopen All Windows from Last Session" to Terminal: save a snapshot before you quit, and restore everything exactly where you left off afterward.

## Requirements

- macOS
- Terminal.app
- Python 3

## Usage

```bash
# Save a snapshot of all current Terminal tabs
./resess save

# View what was saved
./resess status

# Reopen all saved tabs in a single window
./resess restore

# Clear the saved snapshot
./resess clear
```

## Auto-save

```bash
# Install auto-save — snapshots your tabs every time a shell exits
./resess install

# Remove auto-save
./resess uninstall
```

With auto-save installed, you don't need to remember to run `resess save` before quitting Terminal. When you open a new terminal, run `./resess restore` to get everything back.

## How it works

- **Save**: Uses AppleScript to enumerate all Terminal windows/tabs, `lsof` to find each tab's working directory and running process, and checks for `AGENTS.md` to detect opencode project directories. The latest opencode session ID for each project is looked up from the opencode SQLite database.
- **Restore**: Creates a single Terminal window with one tab per saved entry. Tabs with opencode sessions are restored via `opencode -s <session_id>`.
- **Snapshot storage**: `~/.resess/snapshot.json`
