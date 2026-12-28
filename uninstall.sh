#!/bin/bash
set -e
sudo rm -f /usr/bin/wlc-player
sudo rm -f /usr/share/applications/wlc-player.desktop
sudo rm -f /usr/share/icons/hicolor/256x256/apps/wlc-player.png
sudo update-desktop-database /usr/share/applications 2>/dev/null || true
sudo gtk-update-icon-cache /usr/share/icons/hicolor 2>/dev/null || true
read -p "Видалити налаштування? [y/N] " yn
[[ "$yn" == "y" || "$yn" == "Y" ]] && rm -rf ~/.config/low_life_player ~/.cache/low_life_player
echo "✓ Готово"
