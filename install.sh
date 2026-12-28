#!/usr/bin/env bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
VER="1.0.1"

echo "▶ Встановлення WLC Player $VER..."

# Перевірка / встановлення залежностей
MISSING=""
python3 -c "import PyQt6" >/dev/null 2>&1 || MISSING="$MISSING python3-pyqt6"
command -v mpv >/dev/null 2>&1 || MISSING="$MISSING mpv"
python3 -c "import mutagen" >/dev/null 2>&1 || MISSING="$MISSING python3-mutagen"
python3 -c "import gi; gi.require_version('Gtk','3.0'); from gi.repository import Gtk" >/dev/null 2>&1 || MISSING="$MISSING python3-gi python3-gi-cairo gir1.2-gtk-3.0"

if [ -n "$MISSING" ]; then
  echo "Потрібні пакети:$MISSING"
  if command -v apt >/dev/null 2>&1; then
    read -r -p "Встановити зараз через sudo apt? [Y/n] " ans
    ans="${ans:-Y}"
    if [[ "$ans" =~ ^[Yy]$ ]]; then
      sudo apt update
      sudo apt install -y $MISSING
    else
      echo "⚠ Пропущено. Плеєр може не запуститись без цих пакетів."
    fi
  else
    echo "⚠ Автовстановлення лише для apt (Ubuntu/Debian). Встанови пакети вручну."
  fi
fi

# Копіювання файлів
APP_DIR="$HOME/.local/share/wlc-player"
mkdir -p "$APP_DIR"
cp "$DIR/music_player.py" "$APP_DIR/music_player.py"
chmod +x "$APP_DIR/music_player.py"
cp "$DIR/wlc-player.svg" "$APP_DIR/wlc-player.svg"

ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
mkdir -p "$ICON_DIR"
cp "$DIR/wlc-player.svg" "$ICON_DIR/wlc-player.svg"

# Знайти python3
PY="$(command -v python3 || echo /usr/bin/python3)"

# Створити ярлик у меню
APPS="$HOME/.local/share/applications"
mkdir -p "$APPS"
DESKTOP="$APPS/wlc-player.desktop"
cat > "$DESKTOP" << DESKTOP_EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=WLC Player
Comment=Музичний плеєр з українськими радіостанціями
Exec=$PY $APP_DIR/music_player.py
Path=$HOME
Icon=wlc-player
Terminal=false
StartupNotify=true
Categories=AudioVideo;Audio;Player;Music;
DESKTOP_EOF
chmod +x "$DESKTOP"

# Ярлик на робочий стіл
DESK_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
if [ -z "$DESK_DIR" ] || [ ! -d "$DESK_DIR" ]; then
  for d in "$HOME/Desktop" "$HOME/Робочий стіл" "$HOME/Рабочий стол"; do
    [ -d "$d" ] && DESK_DIR="$d" && break
  done
fi
if [ -n "$DESK_DIR" ] && [ -d "$DESK_DIR" ]; then
  cp "$DESKTOP" "$DESK_DIR/wlc-player.desktop"
  chmod +x "$DESK_DIR/wlc-player.desktop"
  gio set "$DESK_DIR/wlc-player.desktop" metadata::trusted true 2>/dev/null || true
fi

update-desktop-database "$APPS" 2>/dev/null || true
gtk-update-icon-cache "$HOME/.local/share/icons/hicolor" 2>/dev/null || true

echo "✅ Готово! Запускай з меню програм «WLC Player» або ярлика на робочому столі."
