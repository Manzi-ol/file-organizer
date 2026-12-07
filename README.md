# File Organizer

> Automatically sort any folder by moving files into subfolders based on their extension — with **dry-run preview** and undo log.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)

---

## Features

- Organises files into **10 smart categories** — Images, Videos, Audio, Documents, Archives, Code, Data, Executables, Fonts, 3D
- **Dry-run mode** — preview exactly what will happen before touching any files
- Automatic collision handling — never overwrites existing files
- Saves a timestamped log file listing every move made
- Unrecognised extensions go into an `Other/` folder
- Supports 50+ file extensions out of the box

---

## Install & Run

```bash
git clone https://github.com/Manzi-ol/file-organizer
cd file-organizer
# No pip install needed — standard library only

# Preview (dry run — nothing moves)
python organizer.py --folder "C:/Users/you/Downloads" --dry-run

# Actually organize
python organizer.py --folder "C:/Users/you/Downloads"
```

---

## Categories

| Folder | Extensions |
|--------|-----------|
| Images | .jpg .jpeg .png .gif .svg .webp |
| Videos | .mp4 .mov .avi .mkv .wmv |
| Audio | .mp3 .wav .flac .aac .ogg |
| Documents | .pdf .docx .xlsx .pptx .txt |
| Archives | .zip .rar .7z .tar .gz |
| Code | .py .js .ts .html .css .java .go |
| Data | .csv .sql .db .sqlite |
| Executables | .exe .msi .apk .dmg |

---

## Zero Dependencies

Uses Python standard library only — `shutil`, `os`, `pathlib`. No pip install needed.

---

*Part of [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol) · Project #14*

## Install

```bash
pip install manzi-file-organizer
file-organizer --help
```

Prebuilt wheels and sdists are attached to every GitHub Release. `publish.yml` ships the package to PyPI via Trusted Publishing (no API token).
