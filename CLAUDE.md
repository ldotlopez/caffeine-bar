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
make app                         # icon + py2app alias build -> "dist/Caffeine Bar.app"
```

`make app-dev` is the same as `make app`.

## Layout

- `caffeine_bar/cli.py`: entry point (`caffeine-bar` script). Parses
  `--show-time` and runs `CaffeineApp`.
- `caffeine_bar/app.py`: `CaffeineApp(rumps.App)`. It builds the menu, runs
  `caffeinate -d -i -s [-t N]` as a subprocess, and runs a 1 s `@rumps.timer`
  tick that updates the title and notices when the process has exited.
- `caffeine_bar/consts.py`: `DURATIONS` (label, seconds; `0` means no limit,
  so `-t` is left out) and the status icons `ICON_ON` ☕ and `ICON_OFF` 💤.
- `app_entry.py`: py2app entry script that calls `cli.main()`.
- `setup.py`: used only for py2app. Its options include `LSUIElement`, which
  hides the Dock icon. Packaging metadata is in `pyproject.toml`.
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

There are no tests, linter or formatter. To verify a change, run
`uv run caffeine-bar`, use the menu (start, switch duration, cancel, exit)
and check that the `caffeinate` process starts and stops as expected, with
`pgrep -fl caffeinate`. If the change touches packaging, also run `make app`
and open the bundle.

## Gotchas

- **py2app alias mode only.** `make app` builds with `-A` (alias mode). Alias
  mode links back to this checkout and venv, so the bundle works only on this
  machine. Standalone mode fails with uv-managed CPython: `zlib` is built in,
  and py2app expects a module backed by a file. `setup.py` also subclasses
  the py2app command to drop `install_requires`, which py2app 0.28 or later
  rejects.
- **No `--show-time` in the .app.** The bundle has no way to pass flags. The
  only workaround is to edit `app_entry.py` to append the flag to `sys.argv`.
- `cli.py` has a stale module docstring, which refers to `caffeine_bar.py` and
  `pip install`, and unused imports. `app.py` imports `argparse` without using
  it.
- If `_remaining_label` is called while the app is idle, it raises
  `ValueError`. Call it only while `is_running` is true.

## Direction

The goal is to distribute the app to other people. That needs a standalone
.app that can be shared, which the py2app/uv issue above blocks today. The
fix could be a different Python runtime for bundling or a different bundler.
Keep this goal in mind when changing packaging.
