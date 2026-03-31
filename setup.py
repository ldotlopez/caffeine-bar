import sys
from setuptools import setup


APP = ["app_entry.py"]
OPTIONS = {
    "argv_emulation": False,
    "iconfile": "assets/CaffeineBar.icns",
    "packages": ["caffeine_bar", "rumps"],
    "plist": {
        "CFBundleName": "Caffeine Bar",
        "CFBundleDisplayName": "Caffeine Bar",
        "LSUIElement": True,
    },
}


if __name__ == "__main__":
    extra = {}
    if "py2app" in sys.argv:
        from py2app.build_app import py2app as _py2app

        class Py2AppNoInstallRequires(_py2app):
            def finalize_options(self):
                self.distribution.install_requires = None
                return super().finalize_options()

        # py2app >=0.28 rejects install_requires during app bundle builds.
        extra["install_requires"] = []
        extra["app"] = APP
        extra["options"] = {"py2app": OPTIONS}
        extra["setup_requires"] = ["py2app"]
        extra["cmdclass"] = {"py2app": Py2AppNoInstallRequires}
    setup(**extra)
