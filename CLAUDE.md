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
uv run pytest                    # tests (tests/)
```

## Layout

- `caffeine_bar/cli.py` (entry point, `caffeine-bar` script): parses
  `--show-time`, configures logging, loads settings from
  `~/Library/Application Support/Caffeine Bar/settings.json`, builds the
  `Caffeinate` adapter and runs `CaffeineApp`. The flag only overrides the
  setting for that run.
- `caffeine_bar/session.py` (core, no I/O): `Duration` and `Session` frozen
  dataclasses, `DURATIONS` (`seconds == 0` means indefinite), and the pure
  text functions `format_seconds`, `menu_label` and `bar_title`. They take
  `now` as an argument instead of reading the clock.
- `caffeine_bar/caffeinate.py` (adapter): `Caffeinate` runs one
  `caffeinate -d -i -s -w <pid> [-t N]` process at a time (`start`, `stop`,
  `running`). The only module that uses `subprocess`.
- `caffeine_bar/settings.py` (adapter): `Settings` frozen dataclass with JSON
  `load_settings`/`save_settings`. A missing or broken file gives defaults.
- `caffeine_bar/app.py` (UI): `CaffeineApp(rumps.App)` builds the menu, holds
  the current `Session`, and runs a 1 s `@rumps.timer` tick that refreshes the
  title and ends the session when `caffeinate` has exited. The
  "Show time in menu bar" item flips `show_time` and saves it.
- `caffeine_bar/consts.py`: status icons `ICON_ON` ☕, `ICON_OFF` 💤 and
  `APP_NAME`.
- `app_entry.py`: bundle entry script that calls `cli.main()`.
- `caffeine-bar.spec`: PyInstaller spec. It reads the version from
  `pyproject.toml` and sets `LSUIElement`, which hides the Dock icon.
  PyInstaller is in the `bundle` dependency group.
- `docs/`: project website (static HTML/CSS, no build step), published with
  GitHub Pages from `main`, folder `/docs`. `docs/screenshots/` are taken and
  edited by hand by the user; don't regenerate or overwrite them.
  `docs/logo.png` is a 256 px copy of `logo.png`.
- `logo.png`: source for the app icon. `assets/`, `build/`, `dist/` and
  `*.egg-info/` are generated and gitignored.

## Conventions

- Follow the user's global Python and architecture rules: Python 3.13+
  (pinned to 3.13 in `.python-version` for builds), full type annotations,
  frozen dataclasses between modules, `LOGGER = logging.getLogger(__name__)`.
- Keep the split above: time/text logic in `session.py` stays pure and
  testable; process and file I/O stay in the adapters; `app.py` only wires
  rumps callbacks to them. Don't add a Protocol for `Caffeinate` until a
  second implementation or a test double needs one.
- Settings are app-written state, stored as JSON; not a user-edited TOML
  config.
- Dependencies: runtime dependencies go in `[project.dependencies]`. Bundling
  tools go in the `bundle` dependency group (`uv run --group bundle ...`).
- Update `README.md` when flags, menu behaviour or build steps change.

## Verifying changes

Run ruff and pytest before committing. CI (`.github/workflows/ci.yml`) runs
`ruff check`, `ruff format --check` and `pytest` on Linux with
`uv run --only-group dev`, because the project's pyobjc dependencies only
install on macOS. pytest's `pythonpath = ["."]` lets tests import the package
from source there, so tests in `tests/` must not import rumps (directly or
through `app.py`/`cli.py`).

`tests/test_session.py` covers the pure core. Add tests there for changes to
`session.py`. For UI changes, run `uv run caffeine-bar`, use the menu (start, switch duration, cancel, exit)
and check that the `caffeinate` process starts and stops as expected, with
`pgrep -fl caffeinate`. If the change touches packaging, also run `make app`
and open the bundle. Settings changes can be tested without the GUI loop by
building `CaffeineApp` with a scratch `settings_path` and calling its
callbacks (`_start`, `_tick`, `_cancel`, `_toggle_show_time`) directly.

## Releasing

1. Bump `version` in `pyproject.toml` and run `uv lock`; commit.
2. Tag `v<version>` and push the tag. `.github/workflows/release.yml` checks
   the tag matches the version, runs `make dmg` on a macOS runner and attaches
   the DMG to the release (creating it with generated notes if needed). It
   uploads it twice: `Caffeine-Bar-<version>.dmg` and `Caffeine-Bar.dmg`. The
   website's download button links to
   `releases/latest/download/Caffeine-Bar.dmg`, so keep that fixed name.
3. To rebuild an existing tag (e.g. a failed or incomplete release), run
   `gh workflow run release.yml -f tag=v<version>`. Uploads to
   `uploads.github.com` are blocked from Claude Code's sandbox, so use this
   instead of `gh release upload` from here.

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
- `caffeinate` runs with `-w <app pid>`, so it exits when the app dies. Keep
  this flag; without it an indefinite session outlives a crashed app.

## Direction

The goal is to distribute the app to other people. `make app` now builds a
standalone .app. Still missing for a smooth download: Developer ID signing
and notarization, and possibly an Intel or universal2 build.
