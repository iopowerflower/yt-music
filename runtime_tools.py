"""Locate system tools and portable binaries installed by setup.py."""

import shutil
import sys
from pathlib import Path


TOOLS_BIN = Path(__file__).resolve().parent / '.tools' / 'bin'


def find_tool(name):
    """Return the executable path, including project-local Windows tools."""
    executable = f'{name}.exe' if sys.platform == 'win32' else name
    if sys.platform == 'win32':
        local_path = TOOLS_BIN / executable
        if local_path.is_file():
            return str(local_path)

    if name == 'deno':
        deno_path = Path.home() / '.deno' / 'bin' / executable
        if deno_path.is_file():
            return str(deno_path)

    return shutil.which(executable)
