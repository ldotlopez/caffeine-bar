# PyInstaller spec for "Caffeine Bar.app". Build with `make app`.
import tomllib
from pathlib import Path

ROOT = Path(SPECPATH)  # noqa: F821 (defined by PyInstaller)
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]

a = Analysis([str(ROOT / "app_entry.py")])  # noqa: F821
pyz = PYZ(a.pure)  # noqa: F821
exe = EXE(  # noqa: F821
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Caffeine Bar",
    console=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="Caffeine Bar")  # noqa: F821
app = BUNDLE(  # noqa: F821
    coll,
    name="Caffeine Bar.app",
    icon=str(ROOT / "assets" / "CaffeineBar.icns"),
    bundle_identifier="io.github.ldotlopez.caffeine-bar",
    version=VERSION,
    info_plist={
        "CFBundleDisplayName": "Caffeine Bar",
        "LSUIElement": True,  # menu bar only, no Dock icon
    },
)
