"""
Thin entry-point shim for the py2app bundle.
py2app needs a top-level script to anchor the app; all real logic lives in
src/caffeine_bar/__main__.py.
"""

from caffeine_bar.__main__ import main

main()
