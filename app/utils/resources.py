"""
Resource path helper.
Works in VS Code and in PyInstaller.
"""

from pathlib import Path
import sys


def resource_path(*paths):
    """
    Returns the absolute path to bundled resources.
    """

    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parents[1]

    return base / "resources" / Path(*paths)
