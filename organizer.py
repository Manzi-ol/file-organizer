#!/usr/bin/env python3
"""
File Organizer — Auto-sort files in a directory into typed subfolders.
Part of Manzi's 100 GitHub Projects Roadmap (#14)
"""

import argparse
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

# ── ANSI color codes ──────────────────────────────────────────────────────────
RESET   = "\033[0m"
BOLD    = "\033[1m"
RED     = "\033[91m"
GREEN   = "\033[92m"
YELLOW  = "\033[93m"
CYAN    = "\033[96m"
MAGENTA = "\033[95m"
DIM     = "\033[2m"
BLUE    = "\033[94m"

LOG_FILE = ".organizer_log.json"
RULES_FILE = "rules.json"

# ── Default extension → folder mapping ───────────────────────────────────────
DEFAULT_RULES: dict[str, str] = {
    # Images
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images", ".gif": "Images",
    ".bmp": "Images", ".svg": "Images", ".webp": "Images", ".ico": "Images",
    ".tiff": "Images", ".tif": "Images", ".raw": "Images",
    # Videos
    ".mp4": "Videos", ".avi": "Videos", ".mkv": "Videos", ".mov": "Videos",
    ".wmv": "Videos", ".flv": "Videos", ".webm": "Videos", ".m4v": "Videos",
    # Audio
    ".mp3": "Audio", ".wav": "Audio", ".flac": "Audio", ".aac": "Audio",
    ".ogg": "Audio", ".wma": "Audio", ".m4a": "Audio",
    # Documents
    ".pdf": "Documents", ".doc": "Documents", ".docx": "Documents",
    ".xls": "Documents", ".xlsx": "Documents", ".ppt": "Documents",
    ".pptx": "Documents", ".txt": "Documents", ".odt": "Documents",
    ".ods": "Documents", ".rtf": "Documents",
    # Code
    ".py": "Code", ".js": "Code", ".ts": "Code", ".jsx": "Code",
    ".tsx": "Code", ".html": "Code", ".css": "Code", ".java": "Code",
    ".c": "Code", ".cpp": "Code", ".h": "Code", ".go": "Code",
    ".rs": "Code", ".php": "Code", ".rb": "Code", ".sh": "Code",
    ".bash": "Code", ".zsh": "Code", ".ps1": "Code", ".cs": "Code",
    ".kt": "Code", ".swift": "Code", ".vue": "Code", ".scss": "Code",
    # Archives
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives",
    ".tar": "Archives", ".gz": "Archives", ".bz2": "Archives", ".xz": "Archives",
    # Data
    ".json": "Data", ".csv": "Data", ".xml": "Data", ".yaml": "Data",
    ".yml": "Data", ".sql": "Data", ".db": "Data", ".sqlite": "Data",
    ".sqlite3": "Data",
    # Fonts
    ".ttf": "Fonts", ".otf": "Fonts", ".woff": "Fonts",
    ".woff2": "Fonts", ".eot": "Fonts",
}

FOLDER_COLORS: dict[str, str] = {
    "Images":    MAGENTA,
    "Videos":    BLUE,
    "Audio":     CYAN,
    "Documents": GREEN,
    "Code":      YELLOW,
    "Archives":  RED,
    "Data":      CYAN,
    "Fonts":     DIM,
    "Others":    DIM,
}


def color_folder(name: str) -> str:
    c = FOLDER_COLORS.get(name, "")
    return f"{c}{name}/{RESET}"


def load_custom_rules(target_dir: Path) -> dict[str, str]:
    rules_path = target_dir / RULES_FILE
    if not rules_path.exists():
        print(f"{YELLOW}Warning: {RULES_FILE} not found in {target_dir}. Using default rules.{RESET}")
        return {}
    try:
        with rules_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        # Normalise: keys should be lowercase with leading dot
        normalised = {}
        for ext, folder in data.items():
            ext = ext.lower().strip()
            if not ext.startswith("."):
                ext = "." + ext
            normalised[ext] = folder
        print(f"{GREEN}✔ Loaded custom rules from {RULES_FILE} ({len(normalised)} extensions).{RESET}")
        return normalised
    except (json.JSONDecodeError, OSError) as e:
        print(f"{RED}Error reading {RULES_FILE}: {e}{RESET}")
        return {}


def resolve_destination(ext: str, rules: dict[str, str]) -> str:
    return rules.get(ext.lower(), "Others")


def get_unique_path(dest_path: Path) -> Path:
    """Return a path that doesn't collide by appending _1, _2, etc."""
    if not dest_path.exists():
        return dest_path
    stem = dest_path.stem
    suffix = dest_path.suffix
    parent = dest_path.parent
    counter = 1
    while True:
        new_path = parent / f"{stem}_{counter}{suffix}"
        if not new_path.exists():
            return new_path
        counter += 1


def collect_files(target_dir: Path, script_name: str) -> list[Path]:
    """Return all non-hidden, non-script files directly in target_dir."""
    files = []
    for item in target_dir.iterdir():
        if not item.is_file():
            continue
        if item.name.startswith("."):
            continue
        if item.name == script_name:
            continue
        files.append(item)
    return sorted(files)


def organize(target_dir: Path, args) -> None:
    script_name = Path(__file__).name

    rules = dict(DEFAULT_RULES)
    if args.custom_rules:
        custom = load_custom_rules(target_dir)
        rules.update(custom)

    files = collect_files(target_dir, script_name)

    if not files:
        print(f"{DIM}No files to organize in {target_dir}{RESET}")
        return

    # Build move plan: list of (src_path, dest_path, folder_name)
    plan: list[tuple[Path, Path, str]] = []
    for src in files:
        folder_name = resolve_destination(src.suffix, rules)
        dest_dir = target_dir / folder_name
        dest_path = get_unique_path(dest_dir / src.name)
        plan.append((src, dest_path, folder_name))

    # ── Dry run ───────────────────────────────────────────────────────────────
    if args.dry_run:
        print(f"\n  {BOLD}{YELLOW}Dry Run — no files will be moved{RESET}\n")
        folder_counts: dict[str, int] = {}
        for src, dest, folder in plan:
            print(f"  {CYAN}{src.name:<45}{RESET} → {color_folder(folder)}")
            folder_counts[folder] = folder_counts.get(folder, 0) + 1
        print(f"\n  {DIM}Would organize {len(plan)} files into "
              f"{len(folder_counts)} folder(s).{RESET}\n")
        return

    # ── Execute ───────────────────────────────────────────────────────────────
    log_entries = []
    moved = 0
    folders_used: set[str] = set()

    for src, dest, folder in plan:
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            shutil.move(str(src), str(dest))
            log_entries.append({
                "original": str(src),
                "moved_to": str(dest),
                "folder":   folder,
            })
            folders_used.add(folder)
            moved += 1
            if args.verbose:
                print(f"  {GREEN}→{RESET} {src.name:<45} → {color_folder(folder)}")
        except (OSError, shutil.Error) as e:
            print(f"  {RED}✘ Failed to move {src.name}: {e}{RESET}")

    # Save log
    log_path = target_dir / LOG_FILE
    log_data = {
        "timestamp": datetime.now().isoformat(),
        "target_dir": str(target_dir),
        "moves": log_entries,
    }
    try:
        with log_path.open("w", encoding="utf-8") as f:
            json.dump(log_data, f, indent=2)
    except OSError as e:
        print(f"{YELLOW}Warning: could not write log file: {e}{RESET}")

    # Summary
    print(f"\n  {GREEN}{BOLD}✔ Organized {moved} file{'s' if moved != 1 else ''} "
          f"into {len(folders_used)} folder{'s' if len(folders_used) != 1 else ''}.{RESET}")
    for folder in sorted(folders_used):
        count = sum(1 for _, _, f in plan if f == folder)
        print(f"    {color_folder(folder):<30} {DIM}{count} file{'s' if count != 1 else ''}{RESET}")
    print()


def undo(target_dir: Path) -> None:
    log_path = target_dir / LOG_FILE

    if not log_path.exists():
        print(f"{RED}No log file found at {log_path}.{RESET}")
        print(f"{DIM}Run the organizer first to create a log.{RESET}")
        sys.exit(1)

    try:
        with log_path.open("r", encoding="utf-8") as f:
            log_data = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print(f"{RED}Could not read log file: {e}{RESET}")
        sys.exit(1)

    moves = log_data.get("moves", [])
    if not moves:
        print(f"{DIM}Log file is empty — nothing to undo.{RESET}")
        return

    timestamp = log_data.get("timestamp", "unknown time")
    print(f"\n  {BOLD}Undoing organization from {timestamp}{RESET}\n")

    restored = 0
    failed = 0

    for entry in reversed(moves):
        src = Path(entry["moved_to"])
        dest = Path(entry["original"])

        if not src.exists():
            print(f"  {YELLOW}⚠ File no longer exists: {src.name}{RESET}")
            failed += 1
            continue

        if dest.exists():
            dest = get_unique_path(dest)

        try:
            shutil.move(str(src), str(dest))
            print(f"  {CYAN}← {src.name}{RESET}  restored to  {DIM}{dest.parent}{RESET}")
            restored += 1
        except (OSError, shutil.Error) as e:
            print(f"  {RED}✘ Could not restore {src.name}: {e}{RESET}")
            failed += 1

    # Clean up empty folders that were created
    for entry in moves:
        folder_dir = Path(entry["moved_to"]).parent
        try:
            if folder_dir.exists() and not any(folder_dir.iterdir()):
                folder_dir.rmdir()
        except OSError:
            pass

    # Remove log after successful undo
    try:
        log_path.unlink()
    except OSError:
        pass

    print(f"\n  {GREEN}✔ Restored {restored} file{'s' if restored != 1 else ''}.{RESET}", end="")
    if failed:
        print(f"  {YELLOW}{failed} skipped.{RESET}", end="")
    print("\n")


# ── CLI setup ─────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="organizer",
        description="Auto-sort files in a directory into typed subfolders. "
                    "Part of Manzi's 100 GitHub Projects Roadmap.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python organizer.py                          # Organize current directory
  python organizer.py /path/to/folder          # Organize a specific folder
  python organizer.py ~/Downloads --dry-run    # Preview without moving
  python organizer.py ~/Downloads --verbose    # Show each file moved
  python organizer.py ~/Downloads --undo       # Reverse last organization
  python organizer.py ~/Downloads --custom-rules  # Use rules.json overrides
        """,
    )

    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory to organize (default: current directory)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be moved without actually moving anything",
    )
    parser.add_argument(
        "--undo",
        action="store_true",
        help="Reverse the last organization using the log file",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Print each file as it is moved",
    )
    parser.add_argument(
        "--custom-rules",
        action="store_true",
        help=f"Load additional extension mappings from {RULES_FILE}",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    target_dir = Path(args.directory).expanduser().resolve()

    if not target_dir.exists():
        print(f"{RED}Error: Directory not found: {target_dir}{RESET}")
        sys.exit(1)

    if not target_dir.is_dir():
        print(f"{RED}Error: Not a directory: {target_dir}{RESET}")
        sys.exit(1)

    print(f"\n  {BOLD}File Organizer{RESET}  {DIM}→  {target_dir}{RESET}\n")

    if args.undo:
        undo(target_dir)
    else:
        organize(target_dir, args)


if __name__ == "__main__":
    main()
