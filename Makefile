LOGO_FILE := logo.png
ICONSET_DIR := assets/CaffeineBar.iconset
ICON_FILE := assets/CaffeineBar.icns
VERSION := $(shell sed -n 's/^version = "\(.*\)"/\1/p' pyproject.toml)
APP_BUNDLE := dist/Caffeine Bar.app
DMG_FILE := dist/Caffeine-Bar-$(VERSION).dmg
DMG_STAGING := build/dmg

.PHONY: app dmg icon

app: icon
	uv run --group bundle pyinstaller --noconfirm caffeine-bar.spec

# Disk image with the app and an /Applications link for drag-and-drop install.
dmg: app
	rm -rf $(DMG_STAGING) "$(DMG_FILE)"
	mkdir -p $(DMG_STAGING)
	cp -R "$(APP_BUNDLE)" $(DMG_STAGING)/
	ln -s /Applications $(DMG_STAGING)/Applications
	hdiutil create -volname "Caffeine Bar" -srcfolder $(DMG_STAGING) -format UDZO -ov "$(DMG_FILE)"

icon: $(LOGO_FILE)
	mkdir -p $(ICONSET_DIR)
	sips -z 16 16 $(LOGO_FILE) --out $(ICONSET_DIR)/icon_16x16.png
	sips -z 32 32 $(LOGO_FILE) --out $(ICONSET_DIR)/icon_16x16@2x.png
	sips -z 32 32 $(LOGO_FILE) --out $(ICONSET_DIR)/icon_32x32.png
	sips -z 64 64 $(LOGO_FILE) --out $(ICONSET_DIR)/icon_32x32@2x.png
	sips -z 128 128 $(LOGO_FILE) --out $(ICONSET_DIR)/icon_128x128.png
	sips -z 256 256 $(LOGO_FILE) --out $(ICONSET_DIR)/icon_128x128@2x.png
	sips -z 256 256 $(LOGO_FILE) --out $(ICONSET_DIR)/icon_256x256.png
	sips -z 512 512 $(LOGO_FILE) --out $(ICONSET_DIR)/icon_256x256@2x.png
	sips -z 512 512 $(LOGO_FILE) --out $(ICONSET_DIR)/icon_512x512.png
	cp $(LOGO_FILE) $(ICONSET_DIR)/icon_512x512@2x.png
	iconutil -c icns $(ICONSET_DIR) -o $(ICON_FILE)
