import json
import subprocess
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm


def convert_single_file(aif_file: Path, source_root: Path, target_root: Path) -> bool:
    """
    Safely processes the conversion of a single audio file.
    Prevents overwriting if the MP3 already exists and is up to date.
    """
    relative_path = aif_file.relative_to(source_root)
    mp3_file = target_root / relative_path.with_suffix(".mp3")

    # Smart validation: Avoid unnecessary overwriting
    if mp3_file.exists():
        aif_mtime = aif_file.stat().st_mtime
        mp3_mtime = mp3_file.stat().st_mtime

        if mp3_mtime > aif_mtime:
            return True

    # Ensure the destination folder exists
    mp3_file.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg",
        "-y",
        "-i",
        str(aif_file),
        "-map_metadata",
        "0",
        "-q:a",
        "0",
        str(mp3_file),
    ]

    try:
        subprocess.run(
            command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        return True
    except subprocess.CalledProcessError:
        if mp3_file.exists():
            try:
                mp3_file.unlink()
            except OSError:
                pass
        return False


def convert_mirror_batch(source_folder: str, target_folder: str) -> None:
    """
    Scans the source folder, converts/updates files in parallel,
    and purges destination MP3 files that no longer exist in the source.
    """
    source_root = Path(source_folder.strip(" \"'"))
    target_root = Path(target_folder.strip(" \"'"))

    if not source_root.exists():
        print(f"   ⚠️ [SKIPPED] Source does not exist: {source_root}")
        return

    # Scan source files
    aif_files = [
        p
        for p in source_root.rglob("*.[aA][iI][fF]*")
        if p.is_file()
        and p.suffix.lower() in (".aif", ".aiff")
        and not p.name.startswith("._")
    ]

    if not aif_files:
        print(f"   ℹ️ [INFO] No valid .aif/.aiff songs found in: {source_root.name}")
        return

    print(
        f"\n   📂 Processing in parallel: {source_root.name} ({len(aif_files)} songs)"
    )

    progress_bar = tqdm(
        total=len(aif_files),
        desc=f"   📦 {source_root.name[:25].ljust(25)}",
        unit="song",
        leave=True,
    )

    # Conversion Phase / Smart Update
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {
            executor.submit(convert_single_file, f, source_root, target_root): f
            for f in aif_files
        }

        for future in as_completed(futures):
            aif_file = futures[future]
            try:
                exito = future.result()
                if not exito:
                    progress_bar.write(
                        f"      ❌ {aif_file.name} -> Conversion ERROR (FFmpeg)"
                    )
            except Exception as e:
                progress_bar.write(
                    f"      ❌ {aif_file.name} -> Unexpected critical ERROR: {e}"
                )
            finally:
                progress_bar.update(1)

    progress_bar.close()

    # Purge phase (The finishing touch to be a True Mirror)
    if target_root.exists():
        valid_relative_mp3s = {
            aif_file.relative_to(source_root).with_suffix(".mp3")
            for aif_file in aif_files
        }

        current_mp3_files = list(target_root.rglob("*.mp3"))

        for mp3_file in current_mp3_files:
            relative_mp3 = mp3_file.relative_to(target_root)

            if relative_mp3 not in valid_relative_mp3s:
                try:
                    mp3_file.unlink()
                    print(
                        f"      🗑️ [PURGED] Orphan file removed from destination: {mp3_file.name}"
                    )
                except OSError as e:
                    print(f"      ⚠️ Could not remove orphan file {mp3_file.name}: {e}")

        # Optional: Clean up empty folders left behind in the destination after the purge
        for root, dirs, files in os.walk(target_root, topdown=False):
            for name in dirs:
                dir_path = Path(root) / name
                try:
                    if not os.listdir(dir_path):
                        dir_path.rmdir()
                except OSError:
                    pass


def process_from_json(config_path: str) -> None:
    """
    Reads tasks from the JSON configuration file and executes them sequentially.
    """
    config_file = Path(config_path.strip(" \"'"))

    if not config_file.exists():
        print(f"❌ [ERROR] Configuration file not found: {config_file.resolve()}")
        return

    try:
        with open(config_file, "r", encoding="utf-8") as f:
            tasks = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ [ERROR] JSON file format error:\n{e}")
        return

    print(f"=== Processing {len(tasks)} tasks from the configuration file ===")

    for index, task in enumerate(tasks, start=1):
        source = task.get("source_folder")
        target = task.get("target_folder")

        if not source or not target:
            print(
                f"\n[Task {index}] ❌ Error: Missing 'source_folder' or 'target_folder'."
            )
            continue

        print(f"\n🚀 [Task {index}/{len(tasks)}]")
        convert_mirror_batch(source, target)

    print("\n🏁 === All tasks have been processed! ===")


if __name__ == "__main__":
    print("=== Mirror Audio Converter (AIF to MP3 Pro) ===")

    config = Path(__file__).parent / "config.json"

    if config.exists():
        print(f"ℹ️ [INFO] Configuration file detected in: {config.name}")
        config_file = str(config)
    else:
        print("ℹ️ [INFO] 'config.json' not found in the script's folder.")
        config_file = input("Please enter the path to the JSON file: ")

    process_from_json(config_file)
