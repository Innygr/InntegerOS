#!/usr/bin/env python3
"""Vacuum Cleaner: read-only log discovery for InntegerOS.

This first application release only inventories large log files. It never
deletes, truncates, compresses, or changes files.
"""
from __future__ import annotations

import csv
import os
import queue
import threading
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

APP_NAME = "Vacuum Cleaner"
VERSION = "0.1.0"
BG = "#080d1c"
CARD = "#111b31"
CARD_ALT = "#172541"
CYAN = "#55eaff"
PURPLE = "#a78bfa"
FG = "#edf5ff"
MUTED = "#a7b9d5"
DEFAULT_LIMIT_MIB = 250

HOME = Path.home()
SCAN_ROOTS = (
    Path("/var/log"),
    HOME / ".local/state",
    HOME / ".local/share",
)
LOG_SUFFIXES = (
    ".log", ".journal", ".journal~", ".gz", ".xz", ".zst",
    ".old", ".1", ".2", ".3",
)


@dataclass(frozen=True)
class LogFinding:
    path: Path
    size: int
    category: str


def is_log_candidate(path: Path, under_system_logs: bool) -> bool:
    if under_system_logs:
        return True
    name = path.name.lower()
    if any(name.endswith(suffix) for suffix in LOG_SUFFIXES):
        return True
    return any(part.lower() in {"log", "logs"} for part in path.parts)


def format_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TiB"


def scan_logs(limit_bytes: int, progress) -> tuple[list[LogFinding], int, int]:
    findings: list[LogFinding] = []
    inaccessible = 0
    examined = 0

    for root in SCAN_ROOTS:
        if not root.exists():
            continue
        system_logs = root == Path("/var/log")
        progress(f"Scanning {root}")

        # scandir + an explicit stack avoids following directory symlinks.
        stack = [root]
        while stack:
            directory = stack.pop()
            try:
                with os.scandir(directory) as entries:
                    for entry in entries:
                        try:
                            if entry.is_symlink():
                                continue
                            if entry.is_dir(follow_symlinks=False):
                                stack.append(Path(entry.path))
                                continue
                            if not entry.is_file(follow_symlinks=False):
                                continue
                            path = Path(entry.path)
                            if not is_log_candidate(path, system_logs):
                                continue
                            examined += 1
                            size = entry.stat(follow_symlinks=False).st_size
                            if size >= limit_bytes:
                                category = "System log" if system_logs else "User log"
                                if path.suffix.lower() in {".journal", ".journal~"}:
                                    category = "System journal" if system_logs else "User journal"
                                findings.append(LogFinding(path, size, category))
                        except (PermissionError, OSError):
                            inaccessible += 1
            except (PermissionError, OSError):
                inaccessible += 1

    findings.sort(key=lambda item: item.size, reverse=True)
    return findings, examined, inaccessible


class VacuumCleaner:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(f"{APP_NAME} • InntegerOS")
        self.root.geometry("1000x680")
        self.root.minsize(760, 520)
        self.root.configure(bg=BG)
        self.events: queue.Queue = queue.Queue()
        self.findings: list[LogFinding] = []
        self.scanning = False
        self.status = tk.StringVar(value="Ready. No files have been changed.")
        self.threshold = tk.StringVar(value=str(DEFAULT_LIMIT_MIB))
        self._style()
        self._build()
        self.root.after(100, self._poll_events)

    def _style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=CARD, fieldbackground=CARD,
                        foreground=FG, rowheight=28, borderwidth=0)
        style.configure("Treeview.Heading", background=CARD_ALT, foreground=CYAN,
                        font=("DejaVu Sans", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#263957")],
                  foreground=[("selected", FG)])
        style.configure("TScrollbar", background=CARD_ALT, troughcolor=BG)

    def _build(self) -> None:
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=26, pady=(22, 12))
        tk.Label(header, text="INNTEGEROS  //  SYSTEM MAINTENANCE",
                 bg=BG, fg=CYAN, font=("DejaVu Sans", 9, "bold")).pack(anchor="w")
        tk.Label(header, text="Vacuum Cleaner", bg=BG, fg=FG,
                 font=("DejaVu Sans", 26, "bold")).pack(anchor="w", pady=(3, 0))
        tk.Label(header, text="Find oversized logs before deciding what, if anything, needs cleanup.",
                 bg=BG, fg=MUTED, font=("DejaVu Sans", 9)).pack(anchor="w")

        controls = tk.Frame(self.root, bg=CARD, highlightbackground="#263957",
                            highlightthickness=1)
        controls.pack(fill="x", padx=24, pady=(4, 12))
        tk.Label(controls, text="LOG SIZE THRESHOLD", bg=CARD, fg=MUTED,
                 font=("DejaVu Sans", 8, "bold")).pack(side="left", padx=(14, 7), pady=12)
        tk.Entry(controls, textvariable=self.threshold, width=7, bg=CARD_ALT,
                 fg=FG, insertbackground=FG, relief="flat",
                 font=("DejaVu Sans", 10)).pack(side="left", padx=4, ipady=5)
        tk.Label(controls, text="MiB", bg=CARD, fg=MUTED,
                 font=("DejaVu Sans", 9)).pack(side="left", padx=(3, 12))
        self.scan_button = tk.Button(controls, text="SCAN LOGS", command=self.start_scan,
                                     bg="#263957", fg=CYAN, activebackground="#31496d",
                                     activeforeground=FG, relief="flat", padx=18, pady=8,
                                     cursor="hand2", font=("DejaVu Sans", 8, "bold"))
        self.scan_button.pack(side="right", padx=12, pady=8)

        summary = tk.Frame(self.root, bg=BG)
        summary.pack(fill="x", padx=24, pady=(0, 10))
        self.summary = tk.Label(summary, text="No scan has been run yet.",
                                bg=BG, fg=PURPLE,
                                font=("DejaVu Sans", 10, "bold"))
        self.summary.pack(anchor="w")

        table_frame = tk.Frame(self.root, bg=BG)
        table_frame.pack(fill="both", expand=True, padx=24, pady=4)
        columns = ("size", "category", "path")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.table.heading("size", text="SIZE")
        self.table.heading("category", text="TYPE")
        self.table.heading("path", text="FILE PATH")
        self.table.column("size", width=115, minwidth=100, stretch=False)
        self.table.column("category", width=135, minwidth=110, stretch=False)
        self.table.column("path", width=650, minwidth=250, stretch=True)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=26, pady=(10, 18))
        tk.Label(footer, textvariable=self.status, bg=BG, fg=MUTED,
                 font=("DejaVu Sans", 8)).pack(side="left")
        self.export_button = tk.Button(footer, text="EXPORT CSV",
                                       command=self.export_csv, state="disabled",
                                       bg=CARD_ALT, fg=FG, activebackground="#263957",
                                       activeforeground=FG, relief="flat", padx=13, pady=7,
                                       cursor="hand2", font=("DejaVu Sans", 8, "bold"))
        self.export_button.pack(side="right")
        tk.Label(footer, text="READ-ONLY • NO AUTOMATIC DELETION",
                 bg=BG, fg=CYAN, font=("DejaVu Sans", 8, "bold")).pack(side="right", padx=14)

    def start_scan(self) -> None:
        if self.scanning:
            return
        try:
            limit_mib = int(self.threshold.get().strip())
            if not 1 <= limit_mib <= 1024 * 1024:
                raise ValueError
        except ValueError:
            messagebox.showerror(APP_NAME, "Enter a whole-number threshold between 1 and 1048576 MiB.")
            return

        self.scanning = True
        self.scan_button.configure(state="disabled")
        self.export_button.configure(state="disabled")
        self.table.delete(*self.table.get_children())
        self.summary.configure(text="Scan in progress…")
        self.status.set("Starting read-only scan…")
        worker = threading.Thread(
            target=self._scan_worker,
            args=(limit_mib * 1024 * 1024,),
            daemon=True,
        )
        worker.start()

    def _scan_worker(self, limit_bytes: int) -> None:
        try:
            findings, examined, inaccessible = scan_logs(
                limit_bytes, lambda message: self.events.put(("status", message))
            )
            self.events.put(("done", findings, examined, inaccessible, limit_bytes))
        except Exception as exc:  # keep unexpected scan failures visible in the UI
            self.events.put(("error", str(exc)))

    def _poll_events(self) -> None:
        try:
            while True:
                event = self.events.get_nowait()
                if event[0] == "status":
                    self.status.set(event[1])
                elif event[0] == "done":
                    _, findings, examined, inaccessible, limit_bytes = event
                    self.findings = findings
                    for item in findings:
                        self.table.insert("", "end", values=(
                            format_size(item.size), item.category, str(item.path)
                        ))
                    total = sum(item.size for item in findings)
                    self.summary.configure(
                        text=f"{len(findings)} oversized file(s) • {format_size(total)} combined"
                    )
                    self.status.set(
                        f"Checked {examined} log candidate(s); {inaccessible} item(s) inaccessible. "
                        f"Threshold: {format_size(limit_bytes)}. Nothing modified."
                    )
                    self.scanning = False
                    self.scan_button.configure(state="normal")
                    self.export_button.configure(state="normal" if findings else "disabled")
                elif event[0] == "error":
                    self.scanning = False
                    self.scan_button.configure(state="normal")
                    self.status.set("Scan failed. No files were modified.")
                    messagebox.showerror(APP_NAME, f"The scan could not finish:\n\n{event[1]}")
        except queue.Empty:
            pass
        self.root.after(100, self._poll_events)

    def export_csv(self) -> None:
        if not self.findings:
            return
        destination = filedialog.asksaveasfilename(
            title="Export Vacuum Cleaner scan",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="vacuum-cleaner-scan.csv",
        )
        if not destination:
            return
        try:
            with open(destination, "w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(("size_bytes", "size_readable", "category", "path"))
                for item in self.findings:
                    writer.writerow((item.size, format_size(item.size),
                                     item.category, str(item.path)))
            self.status.set(f"Exported {len(self.findings)} finding(s) to {destination}")
        except OSError as exc:
            messagebox.showerror(APP_NAME, f"Could not export the report:\n{exc}")


def main() -> None:
    root = tk.Tk()
    VacuumCleaner(root)
    root.mainloop()


if __name__ == "__main__":
    main()
