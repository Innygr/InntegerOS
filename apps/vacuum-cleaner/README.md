# Vacuum Cleaner

Vacuum Cleaner is an InntegerOS desktop utility for finding oversized log files.

## Current status

**0.1.0 — read-only scanner prototype.** It inventories large logs under:

- `/var/log`
- `~/.local/state`
- `~/.local/share`

It recognizes common log, rotated-log, compressed-log, and systemd journal filename patterns. Filesystem symlinks are skipped. Permission errors are counted rather than treated as fatal.

The first release does not delete, truncate, compress, rotate, or otherwise modify files. It does not request administrator privileges. Findings can be exported to CSV for review.

## Requirements

- Python 3.10+
- Tkinter (`python3-tk` on Ubuntu/Kubuntu)

Install Tkinter if needed:

```bash
sudo apt install python3-tk
```

## Run from the repository root

```bash
python3 apps/vacuum-cleaner/vacuum-cleaner.py
```

## Safety model

Vacuum Cleaner is intentionally split into discovery and remediation. Future cleanup features must classify targets, explain the proposed action, request confirmation, preserve active/system-managed logs, and record actions. The scanner must remain usable without root privileges.

No automated cleanup or scheduled deletion is implemented in this version.
