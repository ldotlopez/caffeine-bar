LOGO_FILE := logo.png
ICONSET_DIR := assets/CaffeineBar.iconset
ICON_FILE := assets/CaffeineBar.icns

.PHONY: app app-dev icon install

app: icon
	uv run --group bundle python setup.py py2app -A

app-dev: app

install: app
	rm -rf "/Applications/Caffeine Bar.app"
	cp -R "dist/Caffeine Bar.app" /Applications/
	open "/Applications/Caffeine Bar.app"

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
