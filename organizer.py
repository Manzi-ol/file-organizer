"""
organizer.py — Auto-organize a folder by moving files into
               subfolders based on their file extension.

Usage:
    python organizer.py --folder "C:/Users/you/Downloads"
    python organizer.py --folder "C:/Users/you/Downloads" --dry-run
"""

import argparse
import os
import shutil
from datetime import datetime

CATEGORIES = {
    "Images":     [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "Videos":     [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm"],
    "Audio":      [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"],
    "Documents":  [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".odt"],
    "Archives":   [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
    "Code":       [".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".go", ".rs", ".json", ".xml", ".yaml", ".yml"],
    "Data":       [".csv", ".sql", ".db", ".sqlite"],
    "Executables":[".exe", ".msi", ".apk", ".dmg", ".deb"],
    "Fonts":      [".ttf", ".otf", ".woff", ".woff2"],
    "3D":         [".obj", ".stl", ".fbx", ".blend"],
}


def get_category(extension: str) -> str:
    ext = extension.lower()
    for category, exts in CATEGORIES.items():
        if ext in exts:
            return category
    return "Other"


def organize(folder: str, dry_run: bool = False):
    if not os.path.isdir(folder):
        print(f"Error: '{folder}' is not a valid directory.")
        return

    files = [
        f for f in os.listdir(folder)
        if os.path.isfile(os.path.join(folder, f))
    ]

    if not files:
        print("No files found in the folder.")
        return

    moved = 0
    skipped = 0
    log_lines = []

    for filename in files:
        _, ext = os.path.splitext(filename)
        category = get_category(ext)
        dest_dir = os.path.join(folder, category)
        src = os.path.join(folder, filename)
        dst = os.path.join(dest_dir, filename)

        if dry_run:
            print(f"  [DRY RUN] {filename}  →  {category}/")
            continue

        os.makedirs(dest_dir, exist_ok=True)

        # Avoid overwriting by appending a number if destination exists
        if os.path.exists(dst):
            base, extension = os.path.splitext(filename)
            counter = 1
            while os.path.exists(dst):
                dst = os.path.join(dest_dir, f"{base}_{counter}{extension}")
                counter += 1

        shutil.move(src, dst)
        log_lines.append(f"{filename}  →  {category}/")
        moved += 1

    if not dry_run:
        # Save a log file
        log_path = os.path.join(folder, f"organizer_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(f"Organized on {datetime.now().isoformat()}\n\n")
            f.write("\n".join(log_lines))

        print(f"\n  Done! Moved {moved} file(s). Log saved to:\n  {log_path}\n")
    else:
        print(f"\n  Dry run complete. {len(files)} file(s) would be organized.\n")


def main():
    parser = argparse.ArgumentParser(description="Auto File Organizer")
    parser.add_argument("--folder", required=True, help="Path to folder to organize")
    parser.add_argument("--dry-run", action="store_true", help="Preview without moving files")
    args = parser.parse_args()
    organize(args.folder, args.dry_run)


if __name__ == "__main__":
    main()
