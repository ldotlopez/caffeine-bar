"""Command-line entry point for caffeine-bar."""

import argparse
import logging
from dataclasses import replace
from pathlib import Path

import rumps

from .app import CaffeineApp
from .caffeinate import Caffeinate
from .consts import APP_NAME
from .settings import load_settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Caffeinate status bar app")
    parser.add_argument(
        "--show-time",
        action="store_true",
        help=(
            "Display remaining time next to the icon in the status bar "
            "(for this run; the menu toggle saves the setting)"
        ),
    )
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s %(name)s: %(message)s"
    )

    settings_path = Path(rumps.application_support(APP_NAME)) / "settings.json"
    settings = load_settings(settings_path)
    if args.show_time:
        settings = replace(settings, show_time=True)
    CaffeineApp(Caffeinate(), settings, settings_path).run()


if __name__ == "__main__":
    main()
