## YouTube to MP3 Converter

This repository now contains a Python script that downloads YouTube videos and converts them to MP3 format using ffmpeg.

### Files:
- `youtube_to_mp3.py` - Main converter script (updated with playlist support and Windows fixes)
- `setup.py` - Automated dependency installer
- `requirements.txt` - Python dependencies
- `SETUP.md` - Detailed setup and usage instructions
- `sample_playlist.json` - Example playlist file format
- `diagnose_windows.py` - Windows diagnostic and troubleshooting tool

### Quick Start

Install Python 3.11 or newer, then run the setup script from the project folder:

```bash
python setup.py
```

On Windows, setup installs the Python packages, Deno, FFmpeg and FFprobe
automatically. Existing compatible installations are reused. Any required
portable executables are stored in the ignored `.tools/bin/` directory and
are discovered automatically by the converter.

On macOS and Linux, install FFmpeg using your package manager before running
the setup script (`brew install ffmpeg` or `sudo apt install ffmpeg`).

### Usage
```bash
# Use the script - Single video
python youtube_to_mp3.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Use the script - YouTube playlist URL (NEW!)
python youtube_to_mp3.py "https://www.youtube.com/playlist?list=PLxxxxxx"

# Use the script - JSON playlist file  
python youtube_to_mp3.py sample_playlist.json

# With custom output directory
python youtube_to_mp3.py "https://youtube.com/playlist?list=PLxxxxxx" -o ./downloads

# Video without convert to mp3
python youtube_to_mp3.py "https://youtube.com/playlist?list=PLxxxxxx" -o ./downloads --v
```

### Features:
- Downloads YouTube videos and converts to MP3
- Direct YouTube playlist URL support (no JSON needed!)
- Smart rate limit avoidance (extracts metadata first, only downloads missing)
- Skip existing MP3 files (prevents re-downloading completed files)
- Preserve video files when conversion fails (no data loss)
- High-quality audio extraction (192 kbps)
- Automatic dependency checking (with Windows user installation support)
- User-friendly error handling
- Support for custom output directories
- Windows PATH issue auto-detection and fallback

### Windows Users:
If you get "yt-dlp not found" errors on Windows:
```bash
# Install or update the dependencies
python setup.py

# Run diagnostics
python diagnose_windows.py

# The script uses the current Python's yt-dlp module when available.
# Otherwise it uses the yt-dlp executable on PATH.
```

While a download is running, the converter displays **YT Music Converter**
and its process ID (PID). On Windows, open Task Manager, go to **Details**,
and match that PID to the Python process. The Windows console also uses
the converter name and PID as its title.

### YouTube HTTP 403 Errors

YouTube frequently changes its streaming and JavaScript requirements.
Update yt-dlp and its matching JavaScript solver together, then retry:

```bash
python -m pip install --upgrade "yt-dlp[default]"
python -m yt_dlp --version
deno --version
```

See the [yt-dlp JavaScript setup guide](https://github.com/yt-dlp/yt-dlp/wiki/EJS) for Deno installation instructions and the [PO Token Guide](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide) if the 403 persists.

### Authentication and Privacy

Public videos can be downloaded without authentication. If a video requires
your YouTube session, supply a local cookie file or select a browser:

```bash
python youtube_to_mp3.py --cookies cookies.txt "https://www.youtube.com/watch?v=VIDEO_ID"
python youtube_to_mp3.py --browser firefox "https://www.youtube.com/watch?v=VIDEO_ID"
```

Cookie files contain sensitive session credentials. Keep them outside version
control, and never paste cookie values into source files, issues, or logs.
The repository ignores cookie exports, personal JSON playlists, downloaded
media, and local environment files. Use the ignored `private/` directory
for any custom authentication files or other personal data. Only
`sample_playlist.json` is intended as a shared playlist.

No API key or environment file is required. Review diagnostic output before
sharing it because local paths may contain your username.

### Playlist Support:
**Easy way - Direct YouTube Playlist URLs (NEW!):**
```bash
python youtube_to_mp3.py "https://www.youtube.com/playlist?list=PLxxxxxx"
```

**Advanced way - Custom JSON files:**
Create a JSON file with your video list:
```json
[
  {
    "title": "Video Title",
    "videoUrl": "https://www.youtube.com/watch?v=VIDEO_ID",
    "videoId": "VIDEO_ID"
  }
]
```

See `sample_playlist.json` for a complete example. Then run:
```bash
python youtube_to_mp3.py your_playlist.json
```

See `SETUP.md` for detailed installation and usage instructions.


### Rate Limit Protection (NEW!)
This script now intelligently avoids YouTube's rate limiting that causes "Sign in to confirm you're not a bot" errors:

**How it works:**
1. **Metadata First**: Extracts playlist info with a single request (no downloads)
2. **Offline Comparison**: Compares video titles with existing MP3 files locally
3. **Selective Downloads**: Only downloads videos that don't already exist as MP3s

**Benefits:**
-  Handles large playlists without triggering bot detection
-  Resume interrupted downloads without re-processing completed files  
-  Dramatically reduces YouTube API requests
-  Works with playlists of any size (tested with 100+ videos)

**Example for 100-video playlist:**
- **Before**: 100 download attempts → rate limited after ~10-20 videos
- **After**: 1 metadata request + only missing videos → no rate limits

This makes the tool suitable for large music collections and batch processing!

---
