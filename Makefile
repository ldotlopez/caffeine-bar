.PHONY: app app-dev clean run run-show-time

# Build the .app bundle into ./dist/
app:
	uv run --with py2app python setup.py py2app

# Build in alias mode (faster, not portable — for local dev only)
app-dev:
	uv run --with py2app python setup.py py2app --alias

# Remove build artefacts
clean:
	rm -rf build dist __pycache__ *.egg-info

# Run from source (no bundle)
run:
	uv run caffeine-bar

run-show-time:
	uv run caffeine-bar --show-time