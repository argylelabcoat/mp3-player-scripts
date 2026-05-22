import os
import shutil
import yaml
from pathlib import Path

# --- CONFIGURATION ---
SD_CARD_DIR = "/Volumes/MUSIC"  # Must match the directory used in Step 1
MANIFEST_YAML = "./sd_card_manifest.yaml"
TEMP_DIR = f"{SD_CARD_DIR}/_REORG_TEMP_"  # Temporary staging to prevent collisions

def organize_card():
    if not os.path.exists(MANIFEST_YAML):
        print(f"Error: Manifest file {MANIFEST_YAML} not found. Run the scanner first.")
        return

    with open(MANIFEST_YAML, 'r', encoding='utf-8') as yf:
        manifest = yaml.safe_load(yf)

    if not manifest:
        print("Manifest is empty. Nothing to organize.")
        return

    # 1. Move all existing matching tracks into a temporary folder.
    # This prevents us from overwriting files while shifting directory structures.
    temp_stage = Path(TEMP_DIR)
    temp_stage.mkdir(parents=True, exist_ok=True)
    
    staged_tracks = []
    print("Staging files for reorganization...")
    
    for rel_path, meta in manifest.items():
        source_path = Path(SD_CARD_DIR) / rel_path
        if source_path.exists():
            # Keep track of where it is in temp, plus its metadata
            temp_path = temp_stage / source_path.name
            shutil.move(source_path, temp_path)
            staged_tracks.append((temp_path, meta))

    # 2. Clean out empty source directories to avoid cluttering the AGPTEK U3
    print("Cleaning up old directory structures...")
    for root, dirs, files in os.walk(SD_CARD_DIR, topdown=False):
        if root == TEMP_DIR:
            continue
        if not dirs and not files:
            try:
                os.rmdir(root)
            except Exception:
                pass

    # 3. Sort by new intended filename to enforce correct physical write order (FAT table fix)
    staged_tracks.sort(key=lambda x: f"{x[1]['genre']} - {x[1]['artist']} - {x[1]['album']} - {x[1]['title']}")

    # 4. Move files from staging into their new organized layout
    print("Writing files in chronological order to the device...")
    for temp_path, meta in staged_tracks:
        # Build clean filename: Artist - Album - Title.ext
        clean_name = f"{meta['artist']} - {meta['album']} - {meta['title']}{temp_path.suffix}"
        
        target_dir = Path(SD_CARD_DIR) / meta['genre']
        target_dir.mkdir(parents=True, exist_ok=True)
        
        final_output_path = target_dir / clean_name
        
        print(f"Organizing: [{meta['genre']}] -> {clean_name}")
        shutil.move(temp_path, final_output_path)

    # 5. Drop the temporary staging folder
    if temp_stage.exists() and not os.listdir(temp_stage):
        os.rmdir(temp_stage)

    print("\nReorganization complete! Your AGPTEK U3 is ready for flight.")

if __name__ == "__main__":
    organize_card()
