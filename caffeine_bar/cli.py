"""Command-line entry point for caffeine-bar."""

import argparse

from .app import CaffeineApp


def main() -> None:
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
