# caffeine-bar

A macOS status bar app to control `caffeinate` via a menu bar icon.

## Requirements

- macOS
- [uv](https://docs.astral.sh/uv/)

## Run from source

```bash
uv run caffeine-bar
uv run caffeine-bar --show-time
```

## Install globally

```bash
uv tool install .
caffeine-bar --show-time
```

## Build a macOS .app bundle

```bash
make app
```

This produces `dist/Caffeine Bar.app` via `py2app`. Copy it to `/Applications`:

```bash
cp -r "dist/Caffeine Bar.app" /Applications/
open "/Applications/Caffeine Bar.app"
```

For a faster local-only dev build (alias mode, not portable):

```bash
make app-dev
```

## Options

| Flag | Description |
|---|---|
| `--show-time` | Show live remaining time next to the icon in the status bar |

> **Note:** to pass `--show-time` to the .app bundle, edit the `app_entry.py`
> shim and hardcode `main(show_time=True)`, then rebuild.

## Menu behaviour

**Idle (`💤`)** — click to pick a duration:
- 5 min / 15 min / 30 min / 1 hour / Indefinitely
- Exit

**Caffeinated (`☕`)** — click to see:
- Static remaining time (non-clickable)
- Duration overrides (restarts with new duration)
- Cancel
- Exit
