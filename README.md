# AGPTEK U3 Music Organizer

Python utilities for managing music on the **AGPTEK U3** MP3 player. These scripts solve a specific quirk of the U3: its FAT32 file system causes tracks to play in **physical write order** rather than alphabetical order. By carefully staging and rewriting files in sorted order, you get predictable, alphabetically-sorted playback within each folder.

## What It Does

- **Scans** your SD card and extracts metadata (artist, album, title, genre) from MP3 and M4A files
- **Organizes** tracks into genre-based folders with clean, consistent filenames
- **Fixes playback order** by writing files to the FAT table in strict alphabetical order
- **Optionally converts** high-bitrate files to a U3-friendly 192kbps MP3

## Quick Start

```bash
# 1. Enter the Python environment (direnv recommended)
direnv allow

# 2. Scan your existing SD card
python scan_to_yaml.py
#    → Creates sd_card_manifest.yaml

# 3. Reorganize the card (fixes play order!)
python organize_from_yaml.py
#    → Files are sorted alphabetically within each genre folder
```

## Scripts

### `scan_to_yaml.py`
Scans the SD card and builds a YAML manifest of all tracks with their metadata.

| Config | Default | Description |
|--------|---------|-------------|
| `SD_CARD_DIR` | `/Volumes/MUSIC` | Path to your mounted AGPTEK SD card |
| `OUTPUT_YAML` | `./sd_card_manifest.yaml` | Where to write the manifest |

### `organize_from_yaml.py`
Reorganizes files on the SD card using the manifest. This is the **FAT table fix** — files are staged, sorted, and rewritten in alphabetical order so the U3 plays them correctly.

| Config | Default | Description |
|--------|---------|-------------|
| `SD_CARD_DIR` | `/Volumes/MUSIC` | Path to your mounted AGPTEK SD card |
| `MANIFEST_YAML` | `./sd_card_manifest.yaml` | Manifest from the scanner |

### `organize.py`
One-shot conversion + organization. Point it at a local music folder and it will transcode everything to 192kbps MP3 and sort it into genre folders on the SD card.

| Config | Default | Description |
|--------|---------|-------------|
| `SOURCE_DIR` | `./my_music` | Local music source folder |
| `EXPORT_DIR` | `/Volumes/AGPTEK` | SD card mount point |
| `BITRATE` | `192k` | Output MP3 bitrate |

## Setup

These scripts use [direnv](https://direnv.net/) for automatic Python virtual environment activation:

```bash
# Install dependencies
direnv allow
pip install pydub mutagen pyyaml
```

You'll also need **ffmpeg** installed for `pydub` to handle audio conversion:

```bash
# macOS
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```

## The FAT Table Problem

The AGPTEK U3 (and many similar players) reads files from the FAT32 directory table in the order they were physically written — not alphabetically. If you copy files in random order, they play in random order.

Our workaround:
1. **Stage** all existing files into a temporary folder
2. **Sort** them alphabetically by target filename
3. **Rewrite** them to their final locations in that sorted order

This guarantees the FAT table matches alphabetical order, so the U3 plays tracks predictably.

## Tips

- Always run `scan_to_yaml.py` before `organize_from_yaml.py` — it creates the manifest needed for safe reorganization
- The temp staging folder (`_REORG_TEMP_`) is automatically cleaned up on success
- Empty directories are removed during reorganization to keep the U3's file browser tidy
- Genre and artist/album/title strings are sanitized (slashes replaced with dashes) to avoid path issues

## License

MIT — do what you want with it.
