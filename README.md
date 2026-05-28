# audiomirror-converter

A robust, intelligent, and concurrent audio mirror and synchronization tool built in Python. **audiomirror-converter** allows you to seamlessly mirror and convert high-quality audio libraries (such as `.aif` / `.aiff`) into optimized formats like `.mp3`, ensuring your target directory is a perfect, up-to-date reflection of your source folder.

Designed with high-performance audio collection management in mind, it maximizes conversion efficiency while protecting your storage hardware from redundant writes.

![Terminal Execution Demo](assets/images/terminal-demo.png)

## ✨ Key Features

- **Parallel Processing:** Uses `ThreadPoolExecutor` to handle concurrent batch conversions safely without overwhelming your system or I/O bandwidth.
- **Smart Mirroring & Incremental Updates:** Compares file modification times (`mtime`) between source and target files. It only converts new or modified tracks, skipping already up-to-date files.
- **Automated Orphan Purging:** Scans the destination directory and safely removes target audio files whose original source files have been deleted, keeping your mirror 100% accurate.
- **Robust Failure Resilience:** Built-in atomic transaction safety—if a conversion process is interrupted or fails, the partial/corrupted file is automatically wiped out to prevent library corruption.
- **Data Preservation:** Leverages native FFmpeg stream capabilities to automatically preserve and map complex global metadata structures across formats.
- **Clean Terminal UI:** Real-time visual progress monitoring via `tqdm` with smart exclusion of temporary operating system clutter (e.g., macOS `._` files).

## 🚀 Future Roadmap

This project is designed to scale and grow. Upcoming milestones include:
- **Expanded Format Architecture:** Moving toward a decoupled plugin system (Strategy Pattern) to natively support **MP4**, **FLAC**, **WAV**, **AAC**, and **OGG** conversions.
- **Dynamic Root Mapping:** Auto-discovery of multi-tiered artist/album directory trees from a single parent root config.
- **Structured Logging:** Replacing standard output with a persistent file logging engine for background cron job execution and granular tracking.

## 🛠️ Prerequisites & Installation

### 1. System Dependencies

Before running this tool, ensure you have the following core dependencies installed and configured in your system's `PATH`:

* **Python 3.8+** (Required to run the script and manage package dependencies).
* **FFmpeg** (Required for high-performance audio decoding and encoding).

#### Installation via Package Managers:


- **Linux (Ubuntu/Debian):** `sudo apt install ffmpeg`
- **Linux (Arch Linux/CachyOS):** `sudo pacman -S ffmpeg`
- **macOS (Homebrew):** `brew install ffmpeg`
- **Windows:** Download from the official FFmpeg site and add it to system Environment Variables.

### 2. Get the Project

Clone the repository and navigate into the project directory:
```bash
git clone [https://github.com/yourusername/audiomirror-converter.git](https://github.com/yourusername/audiomirror-converter.git)
cd audiomirror-converter
```

### 3. Python Dependencies
Install the required modules using `pip`:

```bash
pip install -r requirements.txt
```

**Note**: Requires tqdm>=4.66.0.

## ⚙️ Configuration & Usage

1. Create a `config.json` file in the root directory of the script.
2. Define your source and target absolute paths as a JSON array:

```json
[
    {
        "source_folder": "/path/to/your/source/high_res_audio/",
        "target_folder": "/path/to/your/destination/mp3_mirror/"
    }
]
```

### 4. Run the script:
```sh
python ./src/app.py
```

## 📝 License

This project is open-source and available under the MIT License © 2026