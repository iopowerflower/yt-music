# YouTube to MP3 Converter Setup Guide

This guide will help you set up and use the YouTube to MP3 converter script.

## Prerequisites

### 1. Python 3.11 or higher
Make sure you have Python installed:
```bash
python3 --version
# or
python --version
```

### 2. Run Automated Setup (Windows)

From the project directory:

```bash
python setup.py
```

The script installs Python dependencies, Deno, FFmpeg, and FFprobe, checks
their versions, and places missing portable tools in `.tools/bin/`.
The converter finds this directory automatically.

### 3. Manual Setup (macOS/Linux)
```bash
python -m pip install --upgrade -r requirements.txt
```

Install FFmpeg using your package manager, then run `python setup.py`
to install or verify Deno and the Python dependencies.

#### On Ubuntu/Debian:
```bash
sudo apt update
sudo apt install ffmpeg
```

#### On macOS with Homebrew:
```bash
brew install ffmpeg
```

#### Verify a system FFmpeg installation:
```bash
ffmpeg -version
```

## Usage

### Basic Usage
```bash
python youtube_to_mp3.py <youtube_url>
```

### Examples
```bash
# Download and convert a single video
python youtube_to_mp3.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Specify output directory
python youtube_to_mp3.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -o ./downloads

# Get help
python youtube_to_mp3.py --help
```

## Features

- Downloads YouTube videos and converts them to MP3 format
- High-quality audio extraction (192 kbps)
- Automatic dependency checking
- Support for custom output directories
- Preserves original video title as filename
- Error handling and user-friendly messages

## Supported URLs

The script supports various YouTube URL formats:
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- URLs with additional parameters

## Output

- MP3 files are saved with the original video title as the filename
- Audio quality is set to 192 kbps for good balance of quality and file size
- Files are saved in the current directory by default, or a specified output directory

## Troubleshooting

### Common Issues

1. **"yt-dlp not found" error (especially on Windows)**
   - Install yt-dlp: `pip install yt-dlp`
   - If still not working, try: `python -m pip install --user yt-dlp`
   - The script has been updated to handle Windows user installations automatically
   - Run `python diagnose_windows.py` for detailed diagnostics

2. **Windows-specific yt-dlp issues**
   - If yt-dlp is installed but not found, the script will automatically try `python -m yt_dlp`
   - Make sure Python Scripts directory is in your PATH, or restart your command prompt
   - Use `python test_windows_fix.py` to test the fix

3. **"ffmpeg not found" error**
   - On Windows, run `python setup.py` again to install the portable tools
   - On macOS/Linux, install FFmpeg using your package manager

4. **Permission errors**
   - Make sure you have write permissions in the output directory
   - On Unix systems, you might need to make the script executable: `chmod +x youtube_to_mp3.py`
   - On Windows, run command prompt as administrator if needed

5. **Network errors**
   - Check your internet connection
   - Some videos might be geo-restricted or have download limitations

6. **Age-restricted videos**
   - The script might not work with age-restricted content due to YouTube's policies
   - Use `--browser firefox` or `--cookies cookies.txt` if authentication is required
   - Keep cookie exports private and store custom authentication files under the ignored `private/` directory
   - Redact local paths and account information before sharing diagnostic output

### Windows-Specific Troubleshooting

If you're on Windows and getting "yt-dlp not found" errors:

1. **Run the diagnostic tool:**
   ```bash
   python diagnose_windows.py
   ```

3. **Common Windows solutions:**
   - Use `python -m pip install --user yt-dlp` instead of just `pip install yt-dlp`
   - Restart your command prompt after installation
   - The script automatically tries both `yt-dlp` and `python -m yt_dlp`

4. **PATH issues on Windows:**
   - Add Python Scripts directory to PATH: `C:\Users\YourUser\AppData\Roaming\Python\Python3X\Scripts`
   - Or use the full Python path: `C:\Users\YourUser\AppData\Local\Programs\Python\Python3X\python.exe`

### Getting More Help

- Run `python youtube_to_mp3.py --help` for usage information
- Check yt-dlp documentation: https://github.com/yt-dlp/yt-dlp
- Ensure you're using the script in compliance with YouTube's Terms of Service

## Legal Notice

Please ensure you have the right to download and convert the content. Respect copyright laws and YouTube's Terms of Service. This tool should only be used for personal use with content you own or have permission to download.
