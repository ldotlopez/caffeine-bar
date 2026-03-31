"""
py2app build script for caffeine-bar.

Usage (via Makefile or directly):
    uv run --with py2app python setup.py py2app
"""

from setuptools import setup

APP = ["app_entry.py"]
DATA_FILES = []
OPTIONS = {
    "argv_emulation": False,  # must be False for status-bar-only apps
    "packages": ["rumps"],
    "plist": {
        "CFBundleName": "CaffeineBar",
        "CFBundleDisplayName": "Caffeine Bar",
        "CFBundleIdentifier": "com.local.caffeine-bar",
        "CFBundleVersion": "0.1.0",
        "CFBundleShortVersionString": "0.1.0",
        "NSHumanReadableCopyright": "",
        "LSMinimumSystemVersion": "12.0",
        "LSUIElement": True,
    },
}

setup(
    app=APP,
    name="Caffeine Bar",
    data_files=DATA_FILES,
    options={"py2app": OPTIONS},
)
