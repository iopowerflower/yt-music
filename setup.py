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
from pathlib import Path
import platform
import urllib.request
import zipfile
import shutil
import hashlib
import tempfile
import re
from runtime_tools import TOOLS_BIN, find_tool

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
    if version >= (3, 11):
        print_status(f"Python {version.major}.{version.minor}.{version.micro} - OK", "success")
        return True
    else:
        print_status(f"Python {version.major}.{version.minor} is too old. Need 3.11+", "error")
        return False


def install_python_packages():
    """Install required Python packages."""
    print_header("Installing Python Packages")

    requirements = Path(__file__).resolve().with_name('requirements.txt')
    success, output = run_command(
        [sys.executable, "-m", "pip", "install", "--upgrade", "-r", str(requirements)],
        "Installing Python dependencies"
    )
    if success:
        print_status("Python dependencies installed", "success")
    else:
        print_status(f"Failed to install Python dependencies: {output}", "error")
    return success


def tool_version(name, path=None):
    """Return the version output of a runnable executable."""
    path = path or find_tool(name)
    if not path:
        return ""
    try:
        result = subprocess.run(
            [str(path), '--version' if name == 'deno' else '-version'],
            capture_output=True, text=True, check=True, timeout=30
        )
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def deno_is_supported(path=None):
    version = re.search(r'^deno (\d+)\.(\d+)\.(\d+)', tool_version('deno', path))
    return bool(version and tuple(map(int, version.groups())) >= (2, 3, 0))


def install_windows_archive(name, url, checksum_url, executables):
    """Download, verify, and install selected binaries from a ZIP release."""
    print_status(f"Downloading {name}...", "progress")
    try:
        TOOLS_BIN.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=TOOLS_BIN.parent) as temp_dir:
            staging = Path(temp_dir)
            archive = staging / 'download.zip'
            digest = hashlib.sha256()
            with urllib.request.urlopen(url, timeout=60) as response, archive.open('wb') as output:
                for chunk in iter(lambda: response.read(1024 * 1024), b''):
                    output.write(chunk)
                    digest.update(chunk)

            with urllib.request.urlopen(checksum_url, timeout=60) as response:
                checksum_text = response.read(4096).decode('utf-8')
            expected = re.search(r'\b[0-9a-fA-F]{64}\b', checksum_text)
            if not expected or digest.hexdigest() != expected.group().lower():
                raise ValueError(f"{name} download checksum did not match")

            print_status(f"Verified {name} download; extracting...", "progress")
            with zipfile.ZipFile(archive) as zipped:
                for executable in executables:
                    matches = [entry for entry in zipped.infolist()
                               if not entry.is_dir() and Path(entry.filename).name == executable]
                    if len(matches) != 1:
                        raise ValueError(f"Archive should contain exactly one {executable}")
                    with zipped.open(matches[0]) as source, (staging / executable).open('wb') as destination:
                        shutil.copyfileobj(source, destination)

            for executable in executables:
                tool = Path(executable).stem
                if not tool_version(tool, staging / executable):
                    raise RuntimeError(f"{executable} failed its version check")
                if tool == 'deno' and not deno_is_supported(staging / executable):
                    raise RuntimeError("Deno 2.3.0 or later is required")

            for executable in executables:
                (staging / executable).replace(TOOLS_BIN / executable)

        print_status(f"{name} installed successfully", "success")
        return True
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
        print_status(f"Failed to install {name}: {error}", "error")
        return False


def install_deno_windows():
    """Install a compatible Deno runtime on Windows when needed."""
    print_header("Installing Deno (JavaScript Runtime)")
    if deno_is_supported():
        print_status("Deno is already installed", "success")
        return True

    machine = platform.machine().lower()
    if machine in ('amd64', 'x86_64'):
        target = 'x86_64'
    elif machine in ('arm64', 'aarch64'):
        target = 'aarch64'
    else:
        print_status(f"Unsupported Windows architecture: {machine}", "error")
        return False
    url = f"https://github.com/denoland/deno/releases/latest/download/deno-{target}-pc-windows-msvc.zip"
    return install_windows_archive("Deno", url, url + ".sha256sum", ['deno.exe'])


def install_deno_unix():
    """Install Deno on macOS/Linux."""
    print_header("Installing Deno (JavaScript Runtime)")

    if deno_is_supported():
        print_status("Deno is already installed", "success")
        return True

    print_status("Installing Deno via shell script...", "progress")

    try:
        result = subprocess.run(
            ["sh", "-c", "curl -fsSL https://deno.land/install.sh | sh"],
            capture_output=True,
            text=True
        )

        if deno_is_supported():
            print_status("Deno installed successfully", "success")
            return True
        else:
            print_status("Deno installation may have failed", "warning")
            print_status("Try manually: curl -fsSL https://deno.land/install.sh | sh", "info")
            return False

    except Exception as e:
        print_status(f"Failed to install Deno: {e}", "error")
        return False


def ffmpeg_is_ready():
    ffmpeg_path = find_tool('ffmpeg')
    ffprobe_path = find_tool('ffprobe')
    if not ffmpeg_path or not ffprobe_path:
        return False
    local_ffmpeg = Path(ffmpeg_path).parent == TOOLS_BIN
    local_ffprobe = Path(ffprobe_path).parent == TOOLS_BIN
    if local_ffmpeg != local_ffprobe:
        return False
    return bool(tool_version('ffmpeg', ffmpeg_path) and tool_version('ffprobe', ffprobe_path))


def install_ffmpeg_windows():
    """Install FFmpeg and FFprobe when needed on Windows."""
    print_header("Installing FFmpeg")
    if ffmpeg_is_ready():
        print_status("FFmpeg and FFprobe are already installed", "success")
        return True
    url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    return install_windows_archive("FFmpeg", url, url + ".sha256", ['ffmpeg.exe', 'ffprobe.exe'])


def check_ffmpeg():
    """Check that FFmpeg and FFprobe run successfully."""
    print_header("Checking FFmpeg")
    if ffmpeg_is_ready():
        print_status("FFmpeg and FFprobe are available", "success")
        return True

    print_status("FFmpeg or FFprobe is missing or unusable", "error")
    if platform.system() == "Windows":
        print("  Run python setup.py to install FFmpeg automatically.")
    elif platform.system() == "Darwin":
        print("  Install FFmpeg: brew install ffmpeg")
    else:
        print("  Install FFmpeg: sudo apt install ffmpeg  # Debian/Ubuntu")
        print("                  sudo dnf install ffmpeg  # Fedora")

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
        print_status("yt-dlp-ejs not found", "error")
        return False

    # Check Deno
    if not deno_is_supported():
        print_status("Deno 2.3.0 or later was not found", "error")
        return False
    print_status(f"Deno: {tool_version('deno').splitlines()[0]}", "success")
    return check_ffmpeg()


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
        print_status("Please install Python 3.11 or higher", "error")
        sys.exit(1)

    # Step 2: Install Python packages
    if not install_python_packages():
        print_status("Failed to install Python packages", "error")
        sys.exit(1)

    # Step 3: Install Deno (JavaScript runtime)
    if system == "Windows":
        deno_ready = install_deno_windows()
        ffmpeg_ready = install_ffmpeg_windows()
        setup_bashrc_alias()
    else:
        deno_ready = install_deno_unix()
        ffmpeg_ready = check_ffmpeg()

    # Step 4: Verify installation
    verified = verify_installation()
    if not (deno_ready and ffmpeg_ready and verified):
        print_status("Setup incomplete. Resolve the errors above and run setup again.", "error")
        sys.exit(1)

    # Step 6: Cookie instructions
    setup_cookies_instructions()

    # Step 7: Usage instructions
    print_usage()

    print_header("All Done!")
    print_status("You're ready to download YouTube videos!", "success")
    print()


if __name__ == "__main__":
    main()
