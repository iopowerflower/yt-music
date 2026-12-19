#!/usr/bin/env python3
"""
YouTube to MP3 Converter - Setup Script

This script installs all required dependencies for the YouTube to MP3 converter.
Run this once before using youtube_to_mp3.py

Usage:
    python setup.py
"""

import subprocess
import sys
import os
from pathlib import Path
import platform
import urllib.request
import zipfile
import shutil

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_status(text, status="info"):
    """Print a status message."""
    symbols = {"info": "ℹ️", "success": "✅", "error": "❌", "warning": "⚠️", "progress": "⏳"}
    symbol = symbols.get(status, "•")
    print(f"{symbol}  {text}")


def run_command(cmd, description, capture=True):
    """Run a command and return success status."""
    print_status(f"{description}...", "progress")
    try:
        if capture:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return True, result.stdout
        else:
            subprocess.run(cmd, check=True)
            return True, ""
    except subprocess.CalledProcessError as e:
        return False, e.stderr if e.stderr else str(e)
    except FileNotFoundError:
        return False, "Command not found"


def check_python():
    """Check Python version."""
    print_header("Checking Python")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print_status(f"Python {version.major}.{version.minor}.{version.micro} - OK", "success")
        return True
    else:
        print_status(f"Python {version.major}.{version.minor} is too old. Need 3.8+", "error")
        return False


def install_python_packages():
    """Install required Python packages."""
    print_header("Installing Python Packages")

    packages = [
        ("yt-dlp[default]", "YouTube downloader with all extras"),
        ("requests", "HTTP library"),
    ]

    for package, description in packages:
        success, output = run_command(
            [sys.executable, "-m", "pip", "install", "--upgrade", package],
            f"Installing {description} ({package})"
        )
        if success:
            print_status(f"{package} installed", "success")
        else:
            print_status(f"Failed to install {package}: {output}", "error")
            return False

    return True


def install_deno_windows():
    """Install Deno JavaScript runtime on Windows."""
    print_header("Installing Deno (JavaScript Runtime)")

    deno_path = Path.home() / ".deno" / "bin" / "deno.exe"

    if deno_path.exists():
        print_status("Deno is already installed", "success")
        return True

    print_status("Downloading Deno...", "progress")

    try:
        # Create .deno/bin directory
        deno_bin_dir = Path.home() / ".deno" / "bin"
        deno_bin_dir.mkdir(parents=True, exist_ok=True)

        # Download Deno
        deno_url = "https://github.com/denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip"
        zip_path = deno_bin_dir / "deno.zip"

        urllib.request.urlretrieve(deno_url, zip_path)
        print_status("Download complete", "success")

        # Extract
        print_status("Extracting Deno...", "progress")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(deno_bin_dir)

        # Clean up
        zip_path.unlink()

        if deno_path.exists():
            print_status("Deno installed successfully", "success")
            return True
        else:
            print_status("Deno extraction failed", "error")
            return False

    except Exception as e:
        print_status(f"Failed to install Deno: {e}", "error")
        print_status("You can install it manually: https://deno.land/#installation", "info")
        return False


def install_deno_unix():
    """Install Deno on macOS/Linux."""
    print_header("Installing Deno (JavaScript Runtime)")

    deno_path = Path.home() / ".deno" / "bin" / "deno"

    if deno_path.exists():
        print_status("Deno is already installed", "success")
        return True

    print_status("Installing Deno via shell script...", "progress")

    try:
        result = subprocess.run(
            ["sh", "-c", "curl -fsSL https://deno.land/install.sh | sh"],
            capture_output=True,
            text=True
        )

        if deno_path.exists():
            print_status("Deno installed successfully", "success")
            return True
        else:
            print_status("Deno installation may have failed", "warning")
            print_status("Try manually: curl -fsSL https://deno.land/install.sh | sh", "info")
            return False

    except Exception as e:
        print_status(f"Failed to install Deno: {e}", "error")
        return False


def check_ffmpeg():
    """Check if ffmpeg is installed."""
    print_header("Checking FFmpeg")

    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True
        )
        version_line = result.stdout.split('\n')[0] if result.stdout else "unknown version"
        print_status(f"FFmpeg found: {version_line[:50]}", "success")
        return True
    except FileNotFoundError:
        print_status("FFmpeg is NOT installed", "warning")
        print_status("FFmpeg is optional - needed only for MP3 conversion", "info")
        print_status("Without FFmpeg, use --video-only flag to download videos", "info")
        print()

        if platform.system() == "Windows":
            print("  To install FFmpeg on Windows:")
            print("  1. Download from: https://www.gyan.dev/ffmpeg/builds/")
            print("     (Get 'ffmpeg-release-essentials.zip')")
            print("  2. Extract to C:\\ffmpeg")
            print("  3. Add C:\\ffmpeg\\bin to your system PATH")
            print("  4. Restart your terminal")
        elif platform.system() == "Darwin":
            print("  To install FFmpeg on macOS:")
            print("    brew install ffmpeg")
        else:
            print("  To install FFmpeg on Linux:")
            print("    sudo apt install ffmpeg  # Debian/Ubuntu")
            print("    sudo dnf install ffmpeg  # Fedora")

        return False


def setup_cookies_instructions():
    """Print instructions for setting up cookies."""
    print_header("Cookie Setup (for age-restricted videos)")

    print("""
  For age-restricted or members-only videos, you need a cookies.txt file:

  1. Install browser extension "Get cookies.txt LOCALLY":
     - Chrome: https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc
     - Edge: https://microsoftedge.microsoft.com/addons/detail/get-cookiestxt-locally/helcfgpgkfgfobkjmngkimilgldghpff

  2. Go to youtube.com and make sure you're logged in

  3. Click the extension icon -> Export -> Save as 'cookies.txt' in this folder

     Keep this file private. It contains session credentials and is ignored by Git.

  4. Use with: python youtube_to_mp3.py --cookies cookies.txt <url>
""")


def setup_bashrc_alias():
    """Add pip alias to bashrc for Git Bash on Windows."""
    if platform.system() != "Windows":
        return

    bashrc_path = Path.home() / ".bashrc"

    try:
        # Check if alias already exists
        if bashrc_path.exists():
            content = bashrc_path.read_text()
            if 'alias pip=' in content:
                return  # Already set up

        # Add the alias
        with open(bashrc_path, 'a') as f:
            f.write('\n# pip alias for Git Bash\n')
            f.write('alias pip="python -m pip"\n')

        print_status("Added pip alias to ~/.bashrc", "success")
    except Exception:
        pass  # Not critical, ignore errors


def verify_installation():
    """Verify the installation works."""
    print_header("Verifying Installation")

    # Check yt-dlp
    success, output = run_command(
        [sys.executable, "-m", "yt_dlp", "--version"],
        "Checking yt-dlp"
    )
    if success:
        print_status(f"yt-dlp version: {output.strip()}", "success")
    else:
        print_status("yt-dlp check failed", "error")
        return False

    # Check yt-dlp-ejs (JS challenge solver)
    try:
        import yt_dlp_ejs
        print_status("yt-dlp-ejs (JS challenge solver) installed", "success")
    except ImportError:
        print_status("yt-dlp-ejs not found - may have issues with some videos", "warning")

    # Check Deno
    if platform.system() == "Windows":
        deno_path = Path.home() / ".deno" / "bin" / "deno.exe"
    else:
        deno_path = Path.home() / ".deno" / "bin" / "deno"

    if deno_path.exists():
        print_status(f"Deno found at: {deno_path}", "success")
    else:
        print_status("Deno not found - may have issues with some videos", "warning")

    return True


def print_usage():
    """Print usage instructions."""
    print_header("Setup Complete! Here's how to use it")

    print("""
  BASIC USAGE:

    # Download video (original format)
    python youtube_to_mp3.py --video-only "<youtube_url>"

    # Download and convert to MP3 (requires ffmpeg)
    python youtube_to_mp3.py "<youtube_url>"

    # Download age-restricted video (need cookies.txt first)
    python youtube_to_mp3.py --video-only --cookies cookies.txt "<youtube_url>"

    # Download playlist
    python youtube_to_mp3.py "<playlist_url>"

    # Specify output directory
    python youtube_to_mp3.py -o ./downloads "<youtube_url>"

  OPTIONS:
    --video-only, -v    Download video without converting to MP3
    --cookies, -c       Path to cookies.txt file for authentication
    --output, -o        Output directory (default: current directory)
    --help              Show all options
""")


def main():
    """Main setup function."""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║     YouTube to MP3 Converter - Automated Setup             ║")
    print("╚════════════════════════════════════════════════════════════╝")

    system = platform.system()
    print(f"\nDetected OS: {system}")

    # Step 1: Check Python
    if not check_python():
        print_status("Please install Python 3.8 or higher", "error")
        sys.exit(1)

    # Step 2: Install Python packages
    if not install_python_packages():
        print_status("Failed to install Python packages", "error")
        sys.exit(1)

    # Step 3: Install Deno (JavaScript runtime)
    if system == "Windows":
        install_deno_windows()
        setup_bashrc_alias()
    else:
        install_deno_unix()

    # Step 4: Check FFmpeg
    check_ffmpeg()

    # Step 5: Verify installation
    verify_installation()

    # Step 6: Cookie instructions
    setup_cookies_instructions()

    # Step 7: Usage instructions
    print_usage()

    print_header("All Done!")
    print_status("You're ready to download YouTube videos!", "success")
    print()


if __name__ == "__main__":
    main()
