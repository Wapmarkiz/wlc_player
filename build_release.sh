#!/bin/bash
set -e
APP_NAME="wlc-player"; APP_VERSION="1.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAGE="/tmp/${APP_NAME}-${APP_VERSION}"
rm -rf "$STAGE"; mkdir -p "$STAGE"
cp "$SCRIPT_DIR/wlc_player.py" "$SCRIPT_DIR/install.sh" "$SCRIPT_DIR/uninstall.sh" "$SCRIPT_DIR/wlc-player.desktop" "$STAGE/"
[ -f "$SCRIPT_DIR/icon.png" ] && cp "$SCRIPT_DIR/icon.png" "$STAGE/"
[ -f "$SCRIPT_DIR/README.md" ] && cp "$SCRIPT_DIR/README.md" "$STAGE/"
OUT="$SCRIPT_DIR/${APP_NAME}-${APP_VERSION}.tar.gz"
tar -czf "$OUT" -C /tmp "${APP_NAME}-${APP_VERSION}"
sha256sum "$OUT" | cut -d' ' -f1 > "${OUT}.sha256"
echo "✓ $OUT ($(du -h "$OUT" | cut -f1))"
