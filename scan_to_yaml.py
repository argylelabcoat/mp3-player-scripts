import os
import yaml
from pathlib import Path
from mutagen.easyid3 import EasyID3
from mutagen.mp4 import MP4

# --- CONFIGURATION ---
SD_CARD_DIR = "/Volumes/MUSIC"  # Change this to your SD card's mount point
OUTPUT_YAML = "./sd_card_manifest.yaml"
EXTENSIONS = ('.mp3', '.m4a')

def extract_metadata(file_path):
    """Extracts basic metadata from MP3 or M4A files."""
    metadata = {
        "artist": "Unknown Artist",
        "album": "Unknown Album",
        "title": file_path.stem,
        "genre": "Unsorted"
    }
    
    try:
        if file_path.suffix.lower() == '.mp3':
            audio = EasyID3(file_path)
            metadata["artist"] = audio.get('artist', ['Unknown Artist'])[0]
            metadata["album"] = audio.get('album', ['Unknown Album'])[0]
            metadata["title"] = audio.get('title', [file_path.stem])[0]
            metadata["genre"] = audio.get('genre', ['Unsorted'])[0]
        elif file_path.suffix.lower() == '.m4a':
            audio = MP4(file_path)
            metadata["artist"] = audio.get('\xa9ART', ['Unknown Artist'])[0]
            metadata["album"] = audio.get('\xa9alb', ['Unknown Album'])[0]
            metadata["title"] = audio.get('\xa9nam', [file_path.stem])[0]
            metadata["genre"] = audio.get('\xa9gen', ['Unsorted'])[0]
    except Exception:
        # Fallback to defaults if file is corrupt or has completely missing tags
        pass

    # Clean up strings for safe folder naming
    for key in metadata:
        metadata[key] = metadata[key].strip().replace("/", "-")
        
    return metadata

def scan_card():
    manifest = {}
    print(f"Scanning {SD_CARD_DIR} for music files...")
    
    for root, _, files in os.walk(SD_CARD_DIR):
        for f in files:
            if f.lower().endswith(EXTENSIONS):
                full_path = Path(root) / f
                # Use relative path as the key so the YAML remains clean
                rel_path = str(full_path.relative_to(SD_CARD_DIR))
                
                print(f"Scanning: {f}")
                manifest[rel_path] = extract_metadata(full_path)
                
    with open(OUTPUT_YAML, 'w', encoding='utf-8') as yf:
        yaml.dump(manifest, yf, default_flow_style=False, allow_unicode=True)
        
    print(f"\nDone! Manifest saved to {OUTPUT_YAML}")

if __name__ == "__main__":
    scan_card()
