#!/bin/bash
set -e
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if ! dpkg -s python3-pyqt6 >/dev/null 2>&1; then
    sudo apt update && sudo apt install -y python3-pyqt6 python3-mutagen mpv
fi
sudo install -Dm755 "$SRC_DIR/wlc_player.py" /usr/bin/wlc-player
sudo install -Dm644 "$SRC_DIR/wlc-player.desktop" /usr/share/applications/wlc-player.desktop
[ -f "$SRC_DIR/icon.png" ] && sudo install -Dm644 "$SRC_DIR/icon.png" /usr/share/icons/hicolor/256x256/apps/wlc-player.png
sudo update-desktop-database /usr/share/applications 2>/dev/null || true
sudo gtk-update-icon-cache /usr/share/icons/hicolor 2>/dev/null || true
rm -f ~/.local/share/applications/wlc-player.desktop ~/Desktop/wlc-player.desktop 2>/dev/null || true
echo "✓ Встановлено. Запуск: wlc-player"
