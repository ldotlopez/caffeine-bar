# caffeine-bar

A macOS status bar app to control `caffeinate` via a menu bar icon.

⚠️ Written mostly via AI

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

This produces `dist/Caffeine Bar.app` via `py2app` (alias mode, for local development). Copy it to `/Applications`:

```bash
cp -r "dist/Caffeine Bar.app" /Applications/
open "/Applications/Caffeine Bar.app"
```

Alias mode is used by default here because standalone mode currently fails with the uv-managed CPython runtime (`zlib` is built-in and py2app expects a file-backed module).

For a fast local dev build explicitly:

```bash
make app-dev
```

## Options

| Flag | Description |
|---|---|
| `--show-time` | Show live remaining time next to the icon in the status bar, for this run only |

The **Show time in menu bar** menu item turns the same display on or off and
remembers the choice between launches, in
`~/Library/Application Support/Caffeine Bar/settings.json`. Use it in the .app
bundle, which can't take command-line flags.

## Menu behaviour

**Idle (`💤`)** — click to pick a duration:
- 5 min / 15 min / 30 min / 1 hour / Indefinitely
- Show time in menu bar (checkbox)
- Exit

**Caffeinated (`☕`)** — click to see:
- Static remaining time (non-clickable)
- Duration overrides (restarts with new duration)
- Cancel
- Show time in menu bar (checkbox)
- Exit

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
