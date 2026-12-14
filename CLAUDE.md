# CLAUDE.md

caffeine-bar is a small macOS menu bar app, written in Python with
[rumps](https://github.com/jaredks/rumps). It starts and stops the system
`caffeinate` command to keep the Mac awake for a chosen duration.

## Commands

All commands use [uv](https://docs.astral.sh/uv/). macOS only.

```bash
uv run caffeine-bar              # run from source (icon only)
uv run caffeine-bar --show-time  # live countdown next to the icon
make icon                        # logo.png -> assets/CaffeineBar.icns (sips + iconutil)
make app                         # icon + PyInstaller build -> "dist/Caffeine Bar.app"
make dmg                         # app + disk image -> dist/Caffeine-Bar-<version>.dmg
uv run ruff check --fix && uv run ruff format   # lint + format
```

## Layout

- `caffeine_bar/cli.py`: entry point (`caffeine-bar` script). Parses
  `--show-time`, loads settings from
  `~/Library/Application Support/Caffeine Bar/settings.json` and runs
  `CaffeineApp`. The flag only overrides the setting for that run.
- `caffeine_bar/settings.py`: `Settings` (frozen dataclass) with JSON
  `load_settings`/`save_settings`. A missing or broken file gives defaults.
- `caffeine_bar/app.py`: `CaffeineApp(rumps.App)`. It builds the menu, runs
  `caffeinate -d -i -s -w <pid> [-t N]` as a subprocess, and runs a 1 s `@rumps.timer`
  tick that updates the title and notices when the process has exited. The
  "Show time in menu bar" item flips `show_time` and saves it.
- `caffeine_bar/consts.py`: `DURATIONS` (label, seconds; `0` means no limit,
  so `-t` is left out) and the status icons `ICON_ON` ☕ and `ICON_OFF` 💤.
- `app_entry.py`: bundle entry script that calls `cli.main()`.
- `caffeine-bar.spec`: PyInstaller spec. It reads the version from
  `pyproject.toml` and sets `LSUIElement`, which hides the Dock icon.
  PyInstaller is in the `bundle` dependency group.
- `logo.png`: source for the app icon. `assets/`, `build/`, `dist/` and
  `*.egg-info/` are generated and gitignored.

## Conventions

- Keep the structure flat. The app is too small to need the core, adapters
  and entry-point layering. Add layers only if a second consumer appears,
  such as another UI or a library use.
- Dependencies: runtime dependencies go in `[project.dependencies]`. Bundling
  tools go in the `bundle` dependency group (`uv run --group bundle ...`).
- Update `README.md` when flags, menu behaviour or build steps change.

## Verifying changes

Run ruff before committing; CI (`.github/workflows/ci.yml`) runs
`ruff check` and `ruff format --check` on Linux with
`uv run --only-group dev`, because the project's pyobjc dependencies only
install on macOS. There are no tests. To verify a change, run
`uv run caffeine-bar`, use the menu (start, switch duration, cancel, exit)
and check that the `caffeinate` process starts and stops as expected, with
`pgrep -fl caffeinate`. If the change touches packaging, also run `make app`
and open the bundle. Settings changes can be tested without the GUI loop by
building `CaffeineApp` with a scratch `settings_path` and calling its
callbacks directly.

## Releasing

1. Bump `version` in `pyproject.toml` and run `uv lock`; commit.
2. Tag `v<version>` and push the tag. `.github/workflows/release.yml` checks
   the tag matches the version, runs `make dmg` on a macOS runner and attaches
   the DMG to the release (creating it with generated notes if needed).

## Gotchas

- **Bundler choice.** py2app was dropped: its standalone mode fails with
  uv-managed CPython (`zlib` is built in, py2app expects a file). py2app on
  Homebrew Python works, but Homebrew's libraries require the build machine's
  macOS version. PyInstaller on uv's Python gives a bundle for macOS 11+.
  Check `vtool -show-build` (`minos`) on the bundle's binaries after changing
  the build.
- The bundle is arm64 only, because the uv Python it is built from is.
- The .app can't take command-line flags; its options must live in the menu
  and `settings.json`.
- `_seconds`, `_remaining_label` and `_bar_title` raise `RuntimeError` while
  the app is idle. Call them only while `is_running` is true.
- `caffeinate` runs with `-w <app pid>`, so it exits when the app dies. Keep
  this flag; without it an indefinite session outlives a crashed app.

## Direction

The goal is to distribute the app to other people. `make app` now builds a
standalone .app. Still missing for a smooth download: Developer ID signing
and notarization, and possibly an Intel or universal2 build.
