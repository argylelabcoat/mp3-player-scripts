import os
from pydub import AudioSegment
from mutagen.easyid3 import EasyID3
from mutagen.mp4 import MP4
from pathlib import Path

# --- CONFIGURATION ---
SOURCE_DIR = "./my_music"
EXPORT_DIR = "/Volumes/AGPTEK" # Change to your SD card mount point
BITRATE = "192k"

def get_genre(file_path):
    """Attempt to extract genre from metadata; default to 'Unsorted'."""
    try:
        if file_path.suffix.lower() == '.mp3':
            audio = EasyID3(file_path)
            return audio.get('genre', ['Unsorted'])[0]
        elif file_path.suffix.lower() == '.m4a':
            audio = MP4(file_path)
            return audio.get('\xa9gen', ['Unsorted'])[0]
    except:
        pass
    return "Unsorted"

def process_music():
    all_files = []
    for root, _, files in os.walk(SOURCE_DIR):
        for f in files:
            if f.lower().endswith(('.mp3', '.flac', '.m4a', '.wav')):
                all_files.append(Path(root) / f)
    
    # Sorting ensures they are written to the FAT table in alphabetical order
    all_files.sort()

    for input_path in all_files:
        genre = get_genre(input_path).strip().replace("/", "-")
        
        # Format: Genre / Artist - Album - Track.mp3
        parts = input_path.relative_to(SOURCE_DIR).parts
        clean_name = " - ".join(parts).replace(input_path.suffix, ".mp3")
        
        target_dir = Path(EXPORT_DIR) / genre
        target_dir.mkdir(parents=True, exist_ok=True)
        
        output_path = target_dir / clean_name

        if output_path.exists():
            continue

        print(f"[{genre}] Encoding: {clean_name}")
        try:
            audio = AudioSegment.from_file(input_path)
            audio.export(
                output_path, 
                format="mp3", 
                bitrate=BITRATE,
                parameters=["-id3v2_version", "3"]
            )
        except Exception as e:
            print(f"Error processing {input_path.name}: {e}")

if __name__ == "__main__":
    process_music()
    print("\nGenre sync complete!")
