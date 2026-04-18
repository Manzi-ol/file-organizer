# File Organizer — #14 of 100 Projects Roadmap

A command-line tool that automatically sorts files in a directory into categorized subfolders. Supports dry-run previews, undo, verbose output, and custom extension rules.

Part of **Manzi's 100 GitHub Projects Roadmap**.

---

## Features

- Sorts files into: `Images/`, `Videos/`, `Audio/`, `Documents/`, `Code/`, `Archives/`, `Data/`, `Fonts/`, `Others/`
- `--dry-run` — preview what would be moved without touching any files
- `--undo` — reverse the last organization by reading `.organizer_log.json`
- `--verbose` — print each file as it is moved
- `--custom-rules` — load a `rules.json` file for custom extension-to-folder mappings
- Skips hidden files (starting with `.`) and the organizer script itself
- Creates subfolders only when there are files to place in them
- Handles filename collisions automatically (appends `_1`, `_2`, etc.)
- Saves a log of every move to `.organizer_log.json` for undo support
- Colored ANSI output with a summary at the end

---

## Usage

```bash
# Organize current directory
python organizer.py

# Organize a specific folder
python organizer.py /path/to/folder
python organizer.py ~/Downloads

# Preview without moving files
python organizer.py ~/Downloads --dry-run

# Show each file as it is moved
python organizer.py ~/Downloads --verbose

# Reverse the last organization
python organizer.py ~/Downloads --undo

# Use custom extension rules from rules.json
python organizer.py ~/Downloads --custom-rules
```

---

## File Categories

| Folder       | Extensions                                                    |
|--------------|---------------------------------------------------------------|
| `Images/`    | .jpg .jpeg .png .gif .bmp .svg .webp .ico .tiff .raw          |
| `Videos/`    | .mp4 .avi .mkv .mov .wmv .flv .webm .m4v                      |
| `Audio/`     | .mp3 .wav .flac .aac .ogg .wma .m4a                           |
| `Documents/` | .pdf .doc .docx .xls .xlsx .ppt .pptx .txt .odt .ods .rtf    |
| `Code/`      | .py .js .ts .jsx .tsx .html .css .java .c .cpp .go .rs .sh   |
| `Archives/`  | .zip .rar .7z .tar .gz .bz2 .xz                               |
| `Data/`      | .json .csv .xml .yaml .yml .sql .db .sqlite                   |
| `Fonts/`     | .ttf .otf .woff .woff2 .eot                                   |
| `Others/`    | Everything else                                               |

---

## Custom Rules (`rules.json`)

Create a `rules.json` in the target directory to override or extend the defaults:

```json
{
  ".log": "Logs",
  ".md": "Docs",
  ".epub": "Books",
  "psd": "DesignFiles"
}
```

Keys may include or omit the leading dot — both formats are accepted.

---

## Undo

Every time the organizer runs (without `--dry-run`), it writes a `.organizer_log.json` file in the target directory. Pass `--undo` to reverse all moves from that log. The log file is deleted after a successful undo.

---

## Requirements

Python 3.10+ — no third-party packages needed. Standard library only.

---

Part of [Manzi's 100 GitHub Projects Roadmap](https://github.com/manzi)
