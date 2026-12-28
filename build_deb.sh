#!/bin/bash
set -e
APP_NAME="wlc-player"; APP_VERSION="1.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="/tmp/${APP_NAME}_build"
PKG_DIR="${BUILD_DIR}/${APP_NAME}_${APP_VERSION}_all"
rm -rf "$BUILD_DIR"
mkdir -p "$PKG_DIR"/{DEBIAN,usr/bin,usr/share/applications,usr/share/icons/hicolor/256x256/apps,usr/share/doc/${APP_NAME}}
cp "$SCRIPT_DIR/wlc_player.py" "$PKG_DIR/usr/bin/wlc-player"; chmod 755 "$PKG_DIR/usr/bin/wlc-player"
[ -f "$SCRIPT_DIR/icon.png" ] && cp "$SCRIPT_DIR/icon.png" "$PKG_DIR/usr/share/icons/hicolor/256x256/apps/wlc-player.png"
cat > "$PKG_DIR/usr/share/applications/wlc-player.desktop" << 'D'
[Desktop Entry]
Type=Application
Name=WLC Player
Comment=Low Life style music player
Exec=/usr/bin/wlc-player
Icon=wlc-player
Terminal=false
Categories=AudioVideo;Audio;Player;
StartupNotify=true
StartupWMClass=wlc-player
D
[ -f "$SCRIPT_DIR/README.md" ] && cp "$SCRIPT_DIR/README.md" "$PKG_DIR/usr/share/doc/${APP_NAME}/README.md"
cat > "$PKG_DIR/DEBIAN/control" << C
Package: ${APP_NAME}
Version: ${APP_VERSION}
Section: sound
Priority: optional
Architecture: all
Depends: python3, python3-pyqt6, python3-mutagen, mpv
Maintainer: Wapmarkiz <https://github.com/Wapmarkiz/wlc_player>
Description: Low Life style music player
Homepage: https://github.com/Wapmarkiz/wlc_player
C
printf '#!/bin/bash\nupdate-desktop-database /usr/share/applications 2>/dev/null || true\ngtk-update-icon-cache /usr/share/icons/hicolor 2>/dev/null || true\nexit 0\n' > "$PKG_DIR/DEBIAN/postinst"
printf '#!/bin/bash\nupdate-desktop-database /usr/share/applications 2>/dev/null || true\ngtk-update-icon-cache /usr/share/icons/hicolor 2>/dev/null || true\nexit 0\n' > "$PKG_DIR/DEBIAN/postrm"
chmod 755 "$PKG_DIR/DEBIAN/postinst" "$PKG_DIR/DEBIAN/postrm"
OUT_FILE="$SCRIPT_DIR/${APP_NAME}_${APP_VERSION}_all.deb"
dpkg-deb --build --root-owner-group "$PKG_DIR" "$OUT_FILE" >/dev/null
echo "✓ $OUT_FILE ($(du -h "$OUT_FILE" | cut -f1))"
