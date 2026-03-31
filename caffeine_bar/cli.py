#!/usr/bin/env python3
"""
caffeine_bar.py — macOS status bar app to control `caffeinate`.

Requirements:
    pip install rumps

Usage:
    python3 caffeine_bar.py              # icon only in status bar
    python3 caffeine_bar.py --show-time  # icon + live countdown in status bar
"""

import argparse
import time
import subprocess
import rumps
from .consts import DURATIONS, ICON_ON, ICON_OFF
from .app import CaffeineApp


def main():
    parser = argparse.ArgumentParser(description="Caffeinate status bar app")
    parser.add_argument(
        "--show-time",
        action="store_true",
        help="Display remaining time next to the icon in the status bar",
    )
    args = parser.parse_args()
    CaffeineApp(show_time=args.show_time).run()


if __name__ == "__main__":
    main()

