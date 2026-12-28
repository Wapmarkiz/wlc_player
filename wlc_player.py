#!/usr/bin/env python3
import sys, os, random, math, json, socket, time, subprocess, shutil, tempfile, threading
import urllib.request, urllib.parse, hashlib, base64
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSlider, QScrollArea, QFileDialog, QFrame,
    QDialog, QComboBox, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, QRectF, pyqtSignal, QPointF, QUrl
from PyQt6.QtGui import (
    QPainter, QColor, QLinearGradient, QRadialGradient,
    QPixmap, QPainterPath, QPen, QBrush, QFont, QPolygonF, QImage,
    QShortcut, QKeySequence, QDesktopServices
)

def redirect_logs_if_standalone():
    """Redirect stdout/stderr to log file when launched without terminal."""
    try:
        if not sys.stderr or not sys.stderr.isatty():
            log_dir = os.path.expanduser("~/.cache/low_life_player")
            os.makedirs(log_dir, exist_ok=True)
            log_path = os.path.join(log_dir, "wlc_player.log")
            try:
                if os.path.exists(log_path) and os.path.getsize(log_path) > 1_000_000:
                    os.replace(log_path, log_path + ".old")
            except Exception:
                pass
            f = open(log_path, "a", buffering=1, encoding="utf-8")
            sys.stderr = f
            sys.stdout = f
    except Exception:
        pass

APP_NAME = "WLC PLAYER"
APP_VERSION = "1.0.0"
GITHUB_URL = "https://github.com/Wapmarkiz/wlc_player"

AUDIO_EXT = ('.mp3', '.wav', '.flac', '.ogg', '.m4a', '.aac', '.opus', '.wma')
EQ_BANDS = [60, 230, 910, 3600, 14000]
EQ_LABELS = ["60 Hz", "230 Hz", "910 Hz", "3.6 kHz", "14 kHz"]
EQ_PRESETS = {
    'Flat': [0, 0, 0, 0, 0],
    'Bass': [8, 5, 2, 0, 0],
    'Treble': [0, 0, 2, 5, 8],
    'Vocal': [-2, 0, 5, 3, 0],
    'Rock': [5, 3, -1, 2, 5],
    'Pop': [-2, 3, 5, 3, -2],
    'Jazz': [4, 2, 1, 3, 5],
    'Electronic': [6, 3, 0, 2, 4],
}
LANG_NAMES = {'en': 'English', 'uk': 'Українська', 'ru': 'Русский'}

TRANSLATIONS = {
    'en': {
        'playlist': 'MY PLAYLIST',
        'settings': 'SETTINGS',
        'language': 'Language:',
        'theme': 'Theme:',
        'theme_auto': 'Auto (system)',
        'theme_dark': 'Dark',
        'theme_light': 'Light',
        'version': 'Version:',
        'github': 'GitHub:',
        'eq_section': 'EQUALIZER',
        'preset': 'Preset:',
        'reset_eq': 'Reset EQ',
        'reset_all': 'Reset to defaults',
        'close': 'Close',
        'save': 'Save',
        'saved': '✓ Saved',
        'collapse_tooltip': 'Collapse playlist',
        'settings_hint': 'Changes are saved automatically',
        'settings_tooltip': 'Settings',
        'playlist_tooltip': 'Toggle playlist (Ctrl+B)',
        'min_tooltip': 'Minimize',
        'close_tooltip': 'Close',
        'vol_tooltip': 'Mute/unmute',
        'add_files_tooltip': 'Add audio files (Ctrl+O)',
        'add_folder_tooltip': 'Add folder (Ctrl+Shift+O)',
        'cover_tooltip': 'Click to add files',
        'track_tooltip': 'Left click - play. Right - remove',
        'choose_audio': 'Choose audio files',
        'choose_folder': 'Choose music folder',
        'choose_audio_filter': 'Audio (*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.opus *.wma)',
        'mpv_missing': 'mpv is not installed.\nInstall: sudo apt install mpv',
        'error': 'Error',
        'unknown_artist': 'Unknown Artist',
        'custom': 'Custom',
    },
    'uk': {
        'playlist': 'МІЙ ПЛЕЙЛИСТ',
        'settings': 'НАЛАШТУВАННЯ',
        'language': 'Мова:',
        'theme': 'Тема:',
        'theme_auto': 'Авто (система)',
        'theme_dark': 'Темна',
        'theme_light': 'Світла',
        'version': 'Версія:',
        'github': 'GitHub:',
        'eq_section': 'ЕКВАЛАЙЗЕР',
        'preset': 'Пресет:',
        'reset_eq': 'Скинути EQ',
        'reset_all': 'Скинути налаштування',
        'close': 'Закрити',
        'save': 'Зберегти',
        'saved': '✓ Збережено',
        'collapse_tooltip': 'Згорнути плейлист',
        'settings_hint': 'Зміни зберігаються автоматично',
        'settings_tooltip': 'Налаштування',
        'playlist_tooltip': 'Згорнути/показати плейлист (Ctrl+B)',
        'min_tooltip': 'Згорнути вікно',
        'close_tooltip': 'Закрити плеєр',
        'vol_tooltip': 'Вимкнути/увімкнути звук',
        'add_files_tooltip': 'Додати аудіофайли (Ctrl+O)',
        'add_folder_tooltip': 'Додати папку з музикою (Ctrl+Shift+O)',
        'cover_tooltip': 'Клік — додати файли',
        'track_tooltip': 'Ліва кнопка — відтворити. Права — видалити',
        'choose_audio': 'Додати аудіофайли',
        'choose_folder': 'Вибрати папку з музикою',
        'choose_audio_filter': 'Audio (*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.opus *.wma)',
        'mpv_missing': 'mpv не встановлено.\nВстановіть: sudo apt install mpv',
        'error': 'Помилка',
        'unknown_artist': 'Невідомий виконавець',
        'custom': 'Власний',
    },
    'ru': {
        'playlist': 'МОЙ ПЛЕЙЛИСТ',
        'settings': 'НАСТРОЙКИ',
        'language': 'Язык:',
        'theme': 'Тема:',
        'theme_auto': 'Авто (система)',
        'theme_dark': 'Тёмная',
        'theme_light': 'Светлая',
        'version': 'Версия:',
        'github': 'GitHub:',
        'eq_section': 'ЭКВАЛАЙЗЕР',
        'preset': 'Пресет:',
        'reset_eq': 'Сбросить EQ',
        'reset_all': 'Сбросить настройки',
        'close': 'Закрыть',
        'save': 'Сохранить',
        'saved': '✓ Сохранено',
        'collapse_tooltip': 'Свернуть плейлист',
        'settings_hint': 'Изменения сохраняются автоматически',
        'settings_tooltip': 'Настройки',
        'playlist_tooltip': 'Свернуть/показать плейлист (Ctrl+B)',
        'min_tooltip': 'Свернуть окно',
        'close_tooltip': 'Закрыть плеер',
        'vol_tooltip': 'Выключить/включить звук',
        'add_files_tooltip': 'Добавить аудиофайлы (Ctrl+O)',
        'add_folder_tooltip': 'Добавить папку с музыкой (Ctrl+Shift+O)',
        'cover_tooltip': 'Клик — добавить файлы',
        'track_tooltip': 'ЛКМ — воспроизвести. ПКМ — удалить',
        'choose_audio': 'Добавить аудиофайлы',
        'choose_folder': 'Выбрать папку с музыкой',
        'choose_audio_filter': 'Audio (*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.opus *.wma)',
        'mpv_missing': 'mpv не установлен.\nУстановите: sudo apt install mpv',
        'error': 'Ошибка',
        'unknown_artist': 'Неизвестный исполнитель',
        'custom': 'Свой',
    },
}

_current_lang = 'uk'

def T(key):
    return TRANSLATIONS.get(_current_lang, TRANSLATIONS['en']).get(key, key)

def set_language(lang):
    global _current_lang
    if lang in TRANSLATIONS:
        _current_lang = lang

# ================== THEMES ==================
THEMES = {
    'dark': {
        'left_top': '#303239', 'left_bottom': '#26272c',
        'left_bt': '#3f414a', 'left_bl': '#373942', 'left_br': '#1e1f23', 'left_bb': '#191a1d',
        'right_top': '#2c2e34', 'right_bottom': '#24252a',
        'right_bt': '#3c3e47', 'right_bl': '#353740', 'right_br': '#1e1f23', 'right_bb': '#191a1d',
        'text_primary': '#ffffff',
        'text_secondary': '#8f939b',
        'text_tertiary': '#a0a4ac',
        'text_header': '#8f939b',
        'btn_bg': '#2b2d33', 'btn_fg': '#cfd2d8',
        'btn_dim_bg': '#282a30', 'btn_dim_fg': '#9fa3ab',
        'slider_track': '#18191c',
        'thumb_border': '#2a2b30',
        'track_active_bg': '#1e2024',
        'row_title': '#d8dade',
        'row_title_active': '#ffffff',
        'row_artist': '#8c9098',
        'row_play_fg': '#9a9ea6',
        'dialog_bg': '#26272c',
        'combo_bg': '#1e1f23',
        'combo_border': '#3a3c44',
        'combo_text': '#e0e0e0',
        'combo_sel': '#ff551a',
        'dlg_btn_bg': '#2b2d33',
        'dlg_btn_hover': '#34363d',
        'dlg_btn_pressed': '#222429',
        'dlg_btn_text': '#cfd2d8',
        'label': '#c8ccd2',
        'label_dim': '#a0a4ac',
        'label_hint': '#6a6d74',
        'separator': '#3a3c44',
        'scroll_handle': '#454750',
        'vol_pct': '#a0a4ac',
        'cover_ring': 'rgba(255,255,255,0.07)',
    },
    'light': {
        'left_top': '#f8f9fb', 'left_bottom': '#eef0f4',
        'left_bt': '#ffffff', 'left_bl': '#ffffff', 'left_br': '#cfd3db', 'left_bb': '#c6cad3',
        'right_top': '#f3f5f8', 'right_bottom': '#e8ebf0',
        'right_bt': '#ffffff', 'right_bl': '#ffffff', 'right_br': '#cfd3db', 'right_bb': '#c6cad3',
        'text_primary': '#1a1c20',
        'text_secondary': '#6b7078',
        'text_tertiary': '#7d828a',
        'text_header': '#6b7078',
        'btn_bg': '#e4e7ec', 'btn_fg': '#4a4e56',
        'btn_dim_bg': '#dfe2e8', 'btn_dim_fg': '#6a6f78',
        'slider_track': '#d3d7de',
        'thumb_border': '#b8bcc4',
        'track_active_bg': '#e2e6ee',
        'row_title': '#3a3e46',
        'row_title_active': '#1a1c20',
        'row_artist': '#7d828a',
        'row_play_fg': '#7d828a',
        'dialog_bg': '#f5f6f9',
        'combo_bg': '#ffffff',
        'combo_border': '#c6cad3',
        'combo_text': '#1a1c20',
        'combo_sel': '#ff551a',
        'dlg_btn_bg': '#e4e7ec',
        'dlg_btn_hover': '#d7dae1',
        'dlg_btn_pressed': '#c8ccd4',
        'dlg_btn_text': '#3a3e46',
        'label': '#3a3e46',
        'label_dim': '#6a6f78',
        'label_hint': '#8a8f97',
        'separator': '#c6cad3',
        'scroll_handle': '#b8bcc4',
        'vol_pct': '#6a6f78',
        'cover_ring': 'rgba(0,0,0,0.10)',
    },
}

THEME = dict(THEMES['dark'])

def set_theme(name):
    global THEME
    THEME = dict(THEMES.get(name, THEMES['dark']))

def detect_ubuntu_theme():
    try:
        out = subprocess.check_output(
            ['gsettings', 'get', 'org.gnome.desktop.interface', 'color-scheme'],
            stderr=subprocess.DEVNULL
        ).decode().strip().lower()
        if 'prefer-dark' in out:
            return 'dark'
        if 'prefer-light' in out:
            return 'light'
    except Exception:
        pass
    try:
        out = subprocess.check_output(
            ['gsettings', 'get', 'org.gnome.desktop.interface', 'gtk-theme'],
            stderr=subprocess.DEVNULL
        ).decode().strip().lower()
        if 'dark' in out:
            return 'dark'
        return 'light'
    except Exception:
        return 'dark'

def resolve_theme(setting):
    if setting == 'auto':
        return detect_ubuntu_theme()
    return setting if setting in ('dark', 'light') else 'dark'

# ================== SETTINGS ==================
SETTINGS_DIR = os.path.expanduser("~/.config/low_life_player")
SETTINGS_FILE = os.path.join(SETTINGS_DIR, "settings.json")

DEFAULT_SETTINGS = {
    'volume': 75,
    'eq_gains': [0, 0, 0, 0, 0],
    'language': 'uk',
    'theme': 'auto',
    'sidebar_visible': False,
    'playlist': [],
    'current_index': 0,
    'window_x': None,
    'window_y': None,
    'last_dir': os.path.expanduser('~/Music'),
}

def load_settings():
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        s = dict(DEFAULT_SETTINGS)
        s.update(data)
        if not isinstance(s.get('eq_gains'), list) or len(s['eq_gains']) != 5:
            s['eq_gains'] = [0, 0, 0, 0, 0]
        s['volume'] = max(0, min(100, int(s.get('volume', 75))))
        if s.get('language') not in ('en', 'uk', 'ru'):
            s['language'] = 'uk'
        if s.get('theme') not in ('auto', 'dark', 'light'):
            s['theme'] = 'auto'
        if not isinstance(s.get('playlist'), list):
            s['playlist'] = []
        return s
    except Exception:
        return dict(DEFAULT_SETTINGS)

def save_settings(s):
    try:
        os.makedirs(SETTINGS_DIR, exist_ok=True)
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"save_settings: {e}")

# ================== COVERS / CACHE ==================
CACHE_DIR = os.path.expanduser("~/.cache/low_life_player")
os.makedirs(CACHE_DIR, exist_ok=True)
_cover_cache = {}

def _save_temp_image(data):
    if not data:
        return None
    ext = '.png' if data[:8] == b'\x89PNG\r\n\x1a\n' else '.jpg'
    h = hashlib.md5(data).hexdigest()
    path = os.path.join(CACHE_DIR, f"emb_{h}{ext}")
    if not os.path.exists(path):
        with open(path, 'wb') as f:
            f.write(data)
    return path

def parse_filename(path):
    name = os.path.splitext(os.path.basename(path))[0]
    if ' - ' in name:
        a, t = name.split(' - ', 1)
        return a.strip(), t.strip()
    return "Unknown Artist", name

def extract_cover_from_metadata(path):
    if not path or not os.path.exists(path):
        return None
    if path in _cover_cache and os.path.exists(_cover_cache[path]):
        return _cover_cache[path]
    try:
        from mutagen import File as MutagenFile
    except ImportError:
        return None
    try:
        audio = MutagenFile(path)
        if audio is None or getattr(audio, 'tags', None) is None:
            return None
        result = None
        tags = audio.tags
        if hasattr(tags, 'getall'):
            apics = tags.getall('APIC')
            if apics:
                result = _save_temp_image(apics[0].data)
        if result is None and 'covr' in tags:
            try:
                result = _save_temp_image(bytes(tags['covr'][0]))
            except Exception:
                pass
        if result is None and hasattr(audio, 'pictures') and audio.pictures:
            result = _save_temp_image(audio.pictures[0].data)
        if result is None and 'metadata_block_picture' in tags:
            for raw in tags['metadata_block_picture']:
                try:
                    data = base64.b64decode(raw)
                    for magic in (b'\xff\xd8\xff', b'\x89PNG\r\n\x1a\n'):
                        idx = data.find(magic)
                        if idx >= 0:
                            result = _save_temp_image(data[idx:])
                            break
                    if result:
                        break
                except Exception:
                    pass
        if result:
            _cover_cache[path] = result
            return result
    except Exception:
        pass
    return None

def find_local_album_art(audio_path):
    if not audio_path:
        return None
    emb = extract_cover_from_metadata(audio_path)
    if emb:
        return emb
    folder = os.path.dirname(audio_path)
    base = os.path.splitext(os.path.basename(audio_path))[0]
    candidates = ['cover.jpg', 'cover.png', 'folder.jpg', 'folder.png',
                  'album.jpg', 'album.png', 'front.jpg', 'front.png',
                  f'{base}.jpg', f'{base}.png']
    for name in candidates:
        p = os.path.join(folder, name)
        if os.path.exists(p):
            return p
    return None

def scan_folder(folder):
    result = []
    if not os.path.isdir(folder):
        return result
    for root, _, files in os.walk(folder):
        for f in sorted(files):
            if f.lower().endswith(AUDIO_EXT):
                full = os.path.join(root, f)
                a, t = parse_filename(full)
                result.append({'path': full, 'title': t, 'artist': a})
    return result

# ================== MPV ==================
class MpvEngine:
    def __init__(self):
        self.socket_path = os.path.join(tempfile.gettempdir(), f'mpv-ll-{os.getpid()}.sock')
        self.process = None
        self.sock = None
        self.volume = 75
        self.eq_gains = [0, 0, 0, 0, 0]
        self.current_file = None
        self.paused = True
        self.position = 0.0
        self.duration = 0.0
        self.eof_reached = False
        self.end_counter = 0
        self.connected = False
        self.available = shutil.which('mpv') is not None
        self._reader_running = False

    def build_af(self):
        parts = []
        for freq, gain in zip(EQ_BANDS, self.eq_gains):
            if abs(gain) > 0.01:
                parts.append(f'equalizer=f={freq}:t=q:w=1.0:g={gain}')
        return ','.join(parts)

    def connect(self):
        if self.connected:
            return True
        if not self.available:
            return False
        if os.path.exists(self.socket_path):
            try:
                os.remove(self.socket_path)
            except Exception:
                pass
        cmd = [
            'mpv', '--no-video', '--no-terminal', '--no-input-default-bindings',
            '--idle=yes', '--keep-open=no',
            f'--input-ipc-server={self.socket_path}',
            f'--volume={self.volume}'
        ]
        af = self.build_af()
        if af:
            cmd.append(f'--af={af}')
        self.process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            if os.path.exists(self.socket_path):
                break
            time.sleep(0.05)
        try:
            self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.sock.settimeout(0.5)
            self.sock.connect(self.socket_path)
            self.connected = True
            self._start_reader()
            self._send(['observe_property', 1, 'time-pos'])
            self._send(['observe_property', 2, 'duration'])
            self._send(['observe_property', 3, 'pause'])
            self._send(['observe_property', 4, 'eof-reached'])
            return True
        except Exception as e:
            print(f"mpv connect failed: {e}")
            return False

    def _start_reader(self):
        def reader():
            self._reader_running = True
            buf = b''
            while self._reader_running and self.sock:
                try:
                    data = self.sock.recv(8192)
                    if not data:
                        break
                    buf += data
                    while b'\n' in buf:
                        line, buf = buf.split(b'\n', 1)
                        try:
                            msg = json.loads(line.decode('utf-8', errors='ignore'))
                            ev = msg.get('event')
                            if ev == 'property-change':
                                name = msg.get('name')
                                val = msg.get('data')
                                if name == 'time-pos' and val is not None:
                                    self.position = float(val)
                                elif name == 'duration' and val is not None:
                                    self.duration = float(val)
                                elif name == 'pause':
                                    self.paused = bool(val)
                                elif name == 'eof-reached':
                                    self.eof_reached = bool(val)
                            elif ev == 'end-file':
                                if msg.get('reason') == 'eof':
                                    self.eof_reached = True
                                    self.end_counter += 1
                        except Exception:
                            pass
                except socket.timeout:
                    continue
                except Exception:
                    break
        threading.Thread(target=reader, daemon=True).start()

    def _send(self, cmd):
        if not self.connected:
            return
        try:
            self.sock.sendall((json.dumps({'command': cmd}) + '\n').encode())
        except Exception:
            pass

    def play(self, path, start=0.0):
        if not self.connect():
            return False
        self.position = start
        self.duration = 0.0
        self.eof_reached = False
        self.current_file = path
        if start > 0.1:
            self._send(['loadfile', path, 'replace', -1, {'start': f'{start:.3f}'}])
        else:
            self._send(['loadfile', path, 'replace'])
        self._send(['set_property', 'pause', False])
        self.paused = False
        return True

    def stop(self):
        self._send(['stop'])
        self.paused = True
        self.position = 0.0
        self.duration = 0.0
        self.eof_reached = False
        self.current_file = None

    def pause(self):
        self._send(['set_property', 'pause', True])

    def resume(self):
        self._send(['set_property', 'pause', False])

    def set_volume(self, vol):
        self.volume = max(0, min(100, int(vol)))
        self._send(['set_property', 'volume', self.volume])

    def set_eq_gains(self, gains):
        self.eq_gains = list(gains)
        self._send(['set_property', 'af', self.build_af()])

    def seek(self, pos):
        self._send(['seek', pos, 'absolute'])
        self.position = pos

    def close(self):
        self._reader_running = False
        self._send(['quit'])
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
        if self.process:
            try:
                self.process.wait(timeout=2)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass

def ensure_mpv():
    if shutil.which('mpv'):
        return True
    try:
        subprocess.run(['pkexec', 'apt', 'install', '-y', 'mpv'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    except Exception:
        pass
    return shutil.which('mpv') is not None

# ================== DESKTOP INTEGRATION ==================
def generate_icon(path):
    size = 256
    img = QImage(size, size, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    grad = QRadialGradient(size/2, size/2, size/2)
    grad.setColorAt(0.0, QColor("#3a3d45"))
    grad.setColorAt(1.0, QColor("#1c1e22"))
    p.setPen(QPen(QColor("#4a4d55"), 5))
    p.setBrush(QBrush(grad))
    p.drawEllipse(10, 10, size-20, size-20)

    glow = QRadialGradient(size/2, size/2, size*0.45)
    glow.setColorAt(0.0, QColor(255, 120, 40, 140))
    glow.setColorAt(1.0, QColor(255, 80, 0, 0))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(glow))
    p.drawEllipse(int(size*0.28), int(size*0.28), int(size*0.44), int(size*0.44))

    grad2 = QRadialGradient(size/2 - 20, size/2 - 20, size/2)
    grad2.setColorAt(0.0, QColor("#ff8a3a"))
    grad2.setColorAt(1.0, QColor("#e03c00"))
    p.setBrush(QBrush(grad2))
    p.drawPolygon(QPolygonF([
        QPointF(size*0.41, size*0.32),
        QPointF(size*0.72, size*0.50),
        QPointF(size*0.41, size*0.68),
    ]))
    p.end()
    img.save(path, "PNG")

def ensure_desktop_integration(script_path):
    if os.path.abspath(__file__).startswith('/usr/'):
        return
    if os.path.exists('/usr/share/applications/wlc-player.desktop'):
        return
    try:
        icon_dir = os.path.expanduser("~/.local/share/icons/hicolor/256x256/apps")
        os.makedirs(icon_dir, exist_ok=True)
        icon_path = os.path.join(icon_dir, "wlc-player.png")
        if not os.path.exists(icon_path):
            generate_icon(icon_path)

        entry = (
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=WLC Player\n"
            "Comment=Low Life style music player\n"
            f"Exec=/usr/bin/env python3 {script_path}\n"
            f"Path={os.path.dirname(script_path)}\n"
            f"Icon={icon_path}\n"
            "Terminal=false\n"
            "Categories=AudioVideo;Audio;Player;\n"
            "StartupNotify=true\n"
            "StartupWMClass=wlc-player\n"
        )
        apps_dir = os.path.expanduser("~/.local/share/applications")
        os.makedirs(apps_dir, exist_ok=True)
        app_file = os.path.join(apps_dir, "wlc-player.desktop")
        with open(app_file, "w", encoding="utf-8") as f:
            f.write(entry)
        try:
            os.chmod(app_file, 0o755)
        except Exception:
            pass

        desktop_dir = os.path.expanduser("~/Desktop")
        if not os.path.isdir(desktop_dir):
            try:
                os.makedirs(desktop_dir, exist_ok=True)
            except Exception:
                pass
        if os.path.isdir(desktop_dir):
            desk_file = os.path.join(desktop_dir, "wlc-player.desktop")
            with open(desk_file, "w", encoding="utf-8") as f:
                f.write(entry)
            try:
                os.chmod(desk_file, 0o755)
            except Exception:
                pass
            try:
                subprocess.run(['gio', 'set', desk_file, 'metadata::trusted', 'true'],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
        try:
            subprocess.run(['update-desktop-database', apps_dir],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        except Exception:
            pass
    except Exception as e:
        print(f"desktop integration error: {e}")

# ================== STYLE BUILDERS ==================
def style_left():
    t = THEME
    return (
        "DragFrame {"
        f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {t['left_top']}, stop:1 {t['left_bottom']});"
        "border-radius: 0px;"
        f"border-top: 1px solid {t['left_bt']}; border-left: 1px solid {t['left_bl']};"
        f"border-right: 1px solid {t['left_br']}; border-bottom: 1px solid {t['left_bb']};"
        "}"
    )

def style_right():
    t = THEME
    return (
        "DragFrame {"
        f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {t['right_top']}, stop:1 {t['right_bottom']});"
        "border-radius: 0px;"
        f"border-top: 1px solid {t['right_bt']}; border-left: 1px solid {t['right_bl']};"
        f"border-right: 1px solid {t['right_br']}; border-bottom: 1px solid {t['right_bb']};"
        "}"
    )

def style_dialog():
    t = THEME
    return (
        f"QDialog {{ background: {t['dialog_bg']}; border-radius: 0px; }}"
        f"QLabel {{ color: {t['label']}; font: 11px 'Ubuntu'; background: transparent; }}"
        f"QComboBox {{ background: {t['combo_bg']}; color: {t['combo_text']};"
        f" border: 1px solid {t['combo_border']}; border-radius: 0px; padding: 6px 12px; font: 11px 'Ubuntu'; }}"
        "QComboBox::drop-down { border: none; }"
        f"QComboBox QAbstractItemView {{ background: {t['combo_bg']}; color: {t['combo_text']};"
        f" selection-background-color: {t['combo_sel']}; border: 1px solid {t['combo_border']}; }}"
        f"QPushButton {{ background: {t['dlg_btn_bg']}; color: {t['dlg_btn_text']}; border: none;"
        " border-radius: 0px; padding: 8px 16px; font: 11px 'Ubuntu'; }"
        f"QPushButton:hover {{ background: {t['dlg_btn_hover']}; }}"
        f"QPushButton:pressed {{ background: {t['dlg_btn_pressed']}; }}"
    )

def style_eq_slider():
    t = THEME
    return (
        f"QSlider::groove:horizontal {{ height: 4px; background: {t['slider_track']}; border-radius: 0px; }}"
        "QSlider::sub-page:horizontal { background: qlineargradient(x1:0, y1:0, x2:1, y2:0,"
        " stop:0 #ff4b1f, stop:1 #f7c631); border-radius: 0px; }"
        "QSlider::handle:horizontal { background: #f7c631; width: 10px; height: 14px;"
        " margin: -5px 0; border-radius: 0px; }"
    )

def style_scroll():
    t = THEME
    return (
        "QScrollArea { background: transparent; border: none; }"
        "QWidget { background: transparent; }"
        "QScrollBar:vertical { width: 4px; background: transparent; }"
        f"QScrollBar::handle:vertical {{ background: {t['scroll_handle']}; border-radius: 0px; }}"
    )

# ================== WIDGETS ==================
class DragFrame(QFrame):
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            win = self.window()
            wh = win.windowHandle()
            if wh is not None:
                wh.startSystemMove()
        super().mousePressEvent(event)

class CircularCover(QWidget):
    clicked = pyqtSignal()

    def __init__(self, size=220, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.pixmap = None
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(T('cover_tooltip'))

    def set_image(self, image_path):
        if image_path and os.path.exists(image_path):
            img = QImage(image_path)
            if not img.isNull():
                self.pixmap = QPixmap.fromImage(img)
                self.update()
                return
        self.pixmap = None
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        margin = 8
        cr = QRectF(margin, margin, rect.width() - 2*margin, rect.height() - 2*margin)

        p.setPen(Qt.PenStyle.NoPen)
        for i in range(6, 0, -1):
            alpha = int(40 - i*5)
            p.setBrush(QColor(10, 10, 12, max(0, alpha)))
            p.drawEllipse(cr.adjusted(-i/2, -i/2 + 2, i/2, i/2 + 2))

        path = QPainterPath()
        path.addEllipse(cr)
        p.setClipPath(path)

        if self.pixmap:
            s = self.pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (s.width() - self.width()) // 2
            y = (s.height() - self.height()) // 2
            p.drawPixmap(-x, -y, s)
        else:
            bg = QRadialGradient(cr.center(), cr.width()/1.5)
            bg.setColorAt(0.0, QColor("#2c1717"))
            bg.setColorAt(0.5, QColor("#1a181c"))
            bg.setColorAt(1.0, QColor("#111114"))
            p.fillRect(rect, bg)
            center = cr.center()
            random.seed(42)
            for _ in range(45):
                a = random.uniform(0, 2*math.pi)
                d = random.uniform(10, 75)
                px = center.x() + math.cos(a)*d
                py = center.y() + math.sin(a)*d
                r = random.uniform(12, 32)
                c = random.choice([
                    QColor(35, 38, 45, 190), QColor(20, 22, 26, 210),
                    QColor(60, 25, 25, 160),
                    QColor(140, 30, 20, 140) if d < 45 else QColor(30, 32, 38, 190)
                ])
                p.setBrush(c)
                p.setPen(QPen(QColor(80, 30, 25, 70), 1))
                p.drawEllipse(QPointF(px, py), r, r*0.75)
            random.seed(99)
            for _ in range(35):
                a = random.uniform(0, 2*math.pi)
                d = random.uniform(5, 65)
                px = center.x() + math.cos(a)*d
                py = center.y() + math.sin(a)*d
                r = random.uniform(1.0, 2.8)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(255, 80, 30, random.randint(160, 255)))
                p.drawEllipse(QPointF(px, py), r, r)
            p.setPen(QPen(QColor(150, 150, 155), 1))
            p.drawRect(int(center.x()-11), int(center.y()+68), 22, 10)
            p.setFont(QFont("Ubuntu", 4, QFont.Weight.Bold))
            p.drawText(int(center.x()-10), int(center.y()+75), "PARENTAL")

        p.setClipping(False)
        p.setPen(QPen(QColor(255, 255, 255, 18), 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(cr)

class GradientSlider(QSlider):
    seek_requested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.setFixedHeight(22)
        self.setRange(0, 1000)
        self.setValue(0)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _value_from_x(self, x):
        w = self.width()
        margin = 6
        usable = max(1, w - margin * 2)
        ratio = max(0.0, min(1.0, (x - margin) / usable))
        return self.minimum() + int(round(ratio * (self.maximum() - self.minimum())))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            val = self._value_from_x(event.position().x())
            self.setValue(val)
            self.seek_requested.emit(val)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            val = self._value_from_x(event.position().x())
            self.setValue(val)
            self.seek_requested.emit(val)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            val = self._value_from_x(event.position().x())
            self.setValue(val)
            self.seek_requested.emit(val)
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cy = h / 2.0
        bh = 4.0

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(THEME['slider_track']))
        p.drawRoundedRect(QRectF(0, cy - bh/2, w, bh), 0, 0)

        ratio = (self.value() - self.minimum()) / max(1, (self.maximum() - self.minimum()))
        fw = w * ratio
        g = QLinearGradient(0, 0, max(1, fw), 0)
        g.setColorAt(0.0, QColor("#ff4b1f"))
        g.setColorAt(0.5, QColor("#ff8c1a"))
        g.setColorAt(1.0, QColor("#f7c631"))
        p.setBrush(QBrush(g))
        p.drawRoundedRect(QRectF(0, cy - bh/2, fw, bh), 0, 0)

        tx = max(6, min(w - 6, fw))
        glow = QRadialGradient(tx, cy, 12)
        glow.setColorAt(0.0, QColor(255, 190, 40, 180))
        glow.setColorAt(0.5, QColor(255, 100, 20, 70))
        glow.setColorAt(1.0, QColor(255, 80, 0, 0))
        p.setBrush(QBrush(glow))
        p.drawEllipse(QPointF(tx, cy), 12, 12)

        p.setBrush(QColor("#f7c631"))
        p.setPen(QPen(QColor(THEME['thumb_border']), 2))
        p.drawEllipse(QPointF(tx, cy), 5.5, 5.5)

class CircleButton(QPushButton):
    def __init__(self, icon_type="", size=46, role="normal", parent=None):
        super().__init__(parent)
        self.icon_type = icon_type
        self.role = role  # normal | accent | dim
        self.setFixedSize(size, size)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width()/2.0, self.height()/2.0
        r = self.width()/2.0 - 3

        is_accent = (self.role == 'accent')

        if is_accent:
            for i in range(10, 0, -1):
                g = QRadialGradient(cx, cy+3, r+i)
                alpha = max(0, 65 - i*6)
                g.setColorAt(0, QColor(255, 85, 20, alpha))
                g.setColorAt(1, QColor(255, 85, 20, 0))
                p.setBrush(QBrush(g))
                p.setPen(Qt.PenStyle.NoPen)
                p.drawEllipse(QPointF(cx, cy+2), r+i, r+i)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(15, 16, 18, 140))
        p.drawEllipse(QPointF(cx, cy+2.5), r, r)

        grad = QRadialGradient(cx - r*0.3, cy - r*0.3, r*1.8)
        if is_accent:
            grad.setColorAt(0.0, QColor("#ff7733"))
            grad.setColorAt(0.6, QColor("#ff551a"))
            grad.setColorAt(1.0, QColor("#e03c00"))
            fg = QColor("#ffffff")
        else:
            base = QColor(THEME['btn_bg'] if self.role == 'normal' else THEME['btn_dim_bg'])
            grad.setColorAt(0.0, base.lighter(115))
            grad.setColorAt(1.0, base.darker(112))
            fg = QColor(THEME['btn_fg'] if self.role == 'normal' else THEME['btn_dim_fg'])

        p.setBrush(QBrush(grad))
        border_alpha = 20 if THEME is THEMES['dark'] else 120
        border_col = QColor(255, 255, 255, border_alpha) if THEME is THEMES['dark'] else QColor(0, 0, 0, 30)
        p.setPen(QPen(border_col, 1))
        p.drawEllipse(QPointF(cx, cy), r, r)

        stroke = 2.0 if self.width() < 40 else 2.2
        p.setPen(QPen(fg, stroke, Qt.PenStyle.SolidLine,
                      Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(fg)

        it = self.icon_type
        if it == "pause":
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(QRectF(cx-6, cy-7, 4, 14), 1.5, 1.5)
            p.drawRoundedRect(QRectF(cx+2, cy-7, 4, 14), 1.5, 1.5)
        elif it == "play":
            p.setPen(Qt.PenStyle.NoPen)
            p.drawPolygon(QPolygonF([QPointF(cx-4, cy-6.5), QPointF(cx+7, cy), QPointF(cx-4, cy+6.5)]))
        elif it == "next":
            p.setPen(Qt.PenStyle.NoPen)
            p.drawPolygon(QPolygonF([QPointF(cx-7, cy-6), QPointF(cx+1, cy), QPointF(cx-7, cy+6)]))
            p.drawRoundedRect(QRectF(cx+3, cy-6, 2.5, 12), 1, 1)
        elif it == "prev":
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(QRectF(cx-5.5, cy-6, 2.5, 12), 1, 1)
            p.drawPolygon(QPolygonF([QPointF(cx+7, cy-6), QPointF(cx-1, cy), QPointF(cx+7, cy+6)]))
        elif it == "menu":
            for dy in (-4.5, 0, 4.5):
                p.drawLine(QPointF(cx-4.5, cy+dy), QPointF(cx+4.5, cy+dy))
        elif it == "min":
            p.drawLine(QPointF(cx-4.5, cy), QPointF(cx+4.5, cy))
        elif it == "collapse_r":
            p.drawLine(QPointF(cx-2, cy-4), QPointF(cx+3, cy))
            p.drawLine(QPointF(cx-2, cy+4), QPointF(cx+3, cy))
        elif it == "close":
            p.drawLine(QPointF(cx-4, cy-4), QPointF(cx+4, cy+4))
            p.drawLine(QPointF(cx-4, cy+4), QPointF(cx+4, cy-4))
        elif it == "heart":
            path = QPainterPath()
            path.moveTo(cx, cy+5)
            path.cubicTo(cx-8, cy-1, cx-4, cy-8, cx, cy-3)
            path.cubicTo(cx+4, cy-8, cx+8, cy-1, cx, cy+5)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
        elif it == "dots":
            p.setPen(Qt.PenStyle.NoPen)
            for dx in (-5, 0, 5):
                p.drawEllipse(QPointF(cx+dx, cy), 1.6, 1.6)
        elif it == "plus":
            p.drawLine(QPointF(cx-4.5, cy), QPointF(cx+4.5, cy))
            p.drawLine(QPointF(cx, cy-4.5), QPointF(cx, cy+4.5))
        elif it == "folder":
            path = QPainterPath()
            path.moveTo(cx-6, cy-3)
            path.lineTo(cx-2, cy-3)
            path.lineTo(cx-1, cy-5)
            path.lineTo(cx+6, cy-5)
            path.lineTo(cx+6, cy+4)
            path.lineTo(cx-6, cy+4)
            path.closeSubpath()
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
        elif it == "eq":
            bars = [(-4, 8), (0, 14), (4, 6)]
            for dx, hgt in bars:
                p.drawLine(QPointF(cx + dx, cy - hgt/2), QPointF(cx + dx, cy + hgt/2))
        elif it == "gear":
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(fg, stroke))
            p.drawEllipse(QPointF(cx, cy), 4, 4)
            for k in range(6):
                a = k * math.pi / 3
                x1 = cx + math.cos(a) * 4
                y1 = cy + math.sin(a) * 4
                x2 = cx + math.cos(a) * 6.5
                y2 = cy + math.sin(a) * 6.5
                p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        elif it == "vol":
            p.drawLine(QPointF(cx - 5, cy - 3), QPointF(cx - 2, cy - 3))
            p.drawLine(QPointF(cx - 2, cy - 3), QPointF(cx + 2, cy - 6))
            p.drawLine(QPointF(cx + 2, cy - 6), QPointF(cx + 2, cy + 6))
            p.drawLine(QPointF(cx + 2, cy + 6), QPointF(cx - 2, cy + 3))
            p.drawLine(QPointF(cx - 2, cy + 3), QPointF(cx - 5, cy + 3))
            p.drawLine(QPointF(cx - 5, cy + 3), QPointF(cx - 5, cy - 3))

class TrackRow(QWidget):
    clicked = pyqtSignal(int)
    delete_requested = pyqtSignal(int)

    def __init__(self, index, title, artist, active=False, playing=True, parent=None):
        super().__init__(parent)
        self.index = index
        self.title = title
        self.artist = artist
        self.active = active
        self.playing = playing
        self.setFixedHeight(62)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(T('track_tooltip'))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.index)
        elif event.button() == Qt.MouseButton.RightButton:
            self.delete_requested.emit(self.index)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        t = THEME

        if self.active:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(t['track_active_bg']))
            p.drawRect(QRectF(0, 2, w, h-4))

        p.setFont(QFont("Ubuntu", 11, QFont.Weight.Medium if self.active else QFont.Weight.Normal))
        p.setPen(QColor(t['row_title_active'] if self.active else t['row_title']))
        p.drawText(int(16), int(h/2 - 4), self.title)

        p.setFont(QFont("Ubuntu", 9))
        p.setPen(QColor(t['row_artist']))
        p.drawText(int(16), int(h/2 + 15), self.artist)

        cx, cy = w - 28, h / 2.0
        if self.active and self.playing:
            g = QRadialGradient(cx-3, cy-3, 20)
            g.setColorAt(0, QColor("#ff7733"))
            g.setColorAt(1, QColor("#e03c00"))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(g))
            p.drawEllipse(QPointF(cx, cy), 15, 15)
            p.setBrush(QColor("#ffffff"))
            p.drawRoundedRect(QRectF(cx-4.5, cy-5.5, 3, 11), 1, 1)
            p.drawRoundedRect(QRectF(cx+1.5, cy-5.5, 3, 11), 1, 1)
        else:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(t['row_play_fg']))
            p.drawPolygon(QPolygonF([QPointF(cx-3, cy-5), QPointF(cx+5, cy), QPointF(cx-3, cy+5)]))

# ================== SETTINGS DIALOG ==================
class SettingsDialog(QDialog):
    language_changed = pyqtSignal(str)
    theme_changed = pyqtSignal(str)
    eq_changed = pyqtSignal()
    reset_requested = pyqtSignal()
    save_requested = pyqtSignal()

    def __init__(self, engine, current_lang, current_theme, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.setFixedSize(470, 660)
        self.setWindowTitle(T('settings'))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(10)

        self.title_lbl = QLabel(T('settings'))
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_lbl.setProperty('role', 'header')

        self.lang_lbl = QLabel(T('language'))
        self.lang_combo = QComboBox()
        for code, name in LANG_NAMES.items():
            self.lang_combo.addItem(name, code)
        idx = self.lang_combo.findData(current_lang)
        if idx >= 0:
            self.lang_combo.setCurrentIndex(idx)
        self.lang_combo.currentIndexChanged.connect(self._on_lang_change)

        self.theme_lbl = QLabel(T('theme'))
        self.theme_combo = QComboBox()
        self.theme_combo.addItem(T('theme_auto'), 'auto')
        self.theme_combo.addItem(T('theme_dark'), 'dark')
        self.theme_combo.addItem(T('theme_light'), 'light')
        idx = self.theme_combo.findData(current_theme)
        if idx >= 0:
            self.theme_combo.setCurrentIndex(idx)
        self.theme_combo.currentIndexChanged.connect(self._on_theme_change)

        self.eq_lbl = QLabel(T('eq_section'))
        self.eq_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preset_lbl = QLabel(T('preset'))
        self.preset_combo = QComboBox()
        for name in EQ_PRESETS.keys():
            self.preset_combo.addItem(name, name)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_changed)

        layout.addWidget(self.title_lbl)
        layout.addSpacing(4)

        lang_row = QHBoxLayout()
        lang_row.setSpacing(10)
        lang_row.addWidget(self.lang_lbl)
        lang_row.addWidget(self.lang_combo, 1)
        layout.addLayout(lang_row)

        theme_row = QHBoxLayout()
        theme_row.setSpacing(10)
        theme_row.addWidget(self.theme_lbl)
        theme_row.addWidget(self.theme_combo, 1)
        layout.addLayout(theme_row)

        layout.addSpacing(2)
        layout.addWidget(self.eq_lbl)

        preset_row = QHBoxLayout()
        preset_row.setSpacing(10)
        preset_row.addWidget(self.preset_lbl)
        preset_row.addWidget(self.preset_combo, 1)
        layout.addLayout(preset_row)

        self.band_sliders = []
        for i, name in enumerate(EQ_LABELS):
            row = QHBoxLayout()
            row.setSpacing(10)
            lbl_name = QLabel(name)
            lbl_name.setFixedWidth(64)
            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setRange(-12, 12)
            slider.setValue(0)
            slider.valueChanged.connect(self._on_slider_changed)
            lbl_val = QLabel("0 dB")
            lbl_val.setFixedWidth(55)
            lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_val.setProperty('role', 'value')
            row.addWidget(lbl_name)
            row.addWidget(slider, 1)
            row.addWidget(lbl_val)
            layout.addLayout(row)
            self.band_sliders.append((slider, lbl_val, lbl_name))

        self.btn_reset_eq = QPushButton(T('reset_eq'))
        self.btn_reset_eq.clicked.connect(self._reset_eq)
        eq_btn_row = QHBoxLayout()
        eq_btn_row.addStretch()
        eq_btn_row.addWidget(self.btn_reset_eq)
        layout.addLayout(eq_btn_row)

        self.sep = QFrame()
        self.sep.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(self.sep)

        self.lbl_version = QLabel(f"{T('version')} {APP_VERSION}")
        self.lbl_version.setProperty('role', 'dim')
        layout.addWidget(self.lbl_version)

        self.lbl_github_title = QLabel(T('github'))
        self.lbl_github_title.setProperty('role', 'dim')
        self.lbl_github_link = QLabel(f'<a href="{GITHUB_URL}" style="color:#ff7733; text-decoration:none;">{GITHUB_URL}</a>')
        self.lbl_github_link.setOpenExternalLinks(True)
        self.lbl_github_link.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        gh_row = QHBoxLayout()
        gh_row.addWidget(self.lbl_github_title)
        gh_row.addWidget(self.lbl_github_link, 1)
        layout.addLayout(gh_row)

        self.hint_lbl = QLabel(T('settings_hint'))
        self.hint_lbl.setProperty('role', 'hint')
        layout.addWidget(self.hint_lbl)

        layout.addStretch()

        btn_row = QHBoxLayout()
        self.btn_reset = QPushButton(T('reset_all'))
        self.btn_reset.clicked.connect(lambda: self.reset_requested.emit())
        self.btn_close = QPushButton(T('close'))
        self.btn_close.clicked.connect(self.close)
        self.btn_save = QPushButton(T('save'))
        self.btn_save.clicked.connect(self._on_save)
        btn_row.addWidget(self.btn_reset)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_save)
        btn_row.addWidget(self.btn_close)
        layout.addLayout(btn_row)

        self.apply_theme()
        self._sync_from_engine()

    def apply_theme(self):
        t = THEME
        self.setStyleSheet(style_dialog())
        self.title_lbl.setStyleSheet(
            f"color: {t['text_secondary']}; font: 10px 'Ubuntu'; letter-spacing: 1.5px; background: transparent;"
        )
        self.eq_lbl.setStyleSheet(
            f"color: {t['text_secondary']}; font: 10px 'Ubuntu'; letter-spacing: 1.5px; background: transparent; margin-top: 6px;"
        )
        self.sep.setStyleSheet(f"background: {t['separator']}; max-height: 1px; border: none;")
        self.lbl_version.setStyleSheet(f"color: {t['label_dim']}; font: 10px 'Ubuntu'; background: transparent;")
        self.lbl_github_title.setStyleSheet(f"color: {t['label_dim']}; font: 10px 'Ubuntu'; background: transparent;")
        self.lbl_github_link.setStyleSheet("font: 10px 'Ubuntu'; background: transparent;")
        self.hint_lbl.setStyleSheet(f"color: {t['label_hint']}; font: 9px 'Ubuntu'; background: transparent;")
        for slider, lbl_val, lbl_name in self.band_sliders:
            slider.setStyleSheet(style_eq_slider())
            lbl_val.setStyleSheet(f"color: #f7c631; font: 10px 'Ubuntu'; background: transparent;")
            lbl_name.setStyleSheet(f"color: {t['label_dim']}; font: 10px 'Ubuntu'; background: transparent;")

    def _sync_from_engine(self):
        gains = self.engine.eq_gains
        for i, (slider, lbl, _) in enumerate(self.band_sliders):
            slider.blockSignals(True)
            slider.setValue(gains[i] if i < len(gains) else 0)
            slider.blockSignals(False)
            v = slider.value()
            lbl.setText(f"{v:+d} dB" if v != 0 else "0 dB")
        for name, preset in EQ_PRESETS.items():
            if preset == list(gains):
                idx = self.preset_combo.findData(name)
                if idx >= 0:
                    self.preset_combo.blockSignals(True)
                    self.preset_combo.setCurrentIndex(idx)
                    self.preset_combo.blockSignals(False)
                return

    def sync_language(self, code):
        idx = self.lang_combo.findData(code)
        if idx >= 0:
            self.lang_combo.blockSignals(True)
            self.lang_combo.setCurrentIndex(idx)
            self.lang_combo.blockSignals(False)

    def sync_theme(self, theme_setting):
        idx = self.theme_combo.findData(theme_setting)
        if idx >= 0:
            self.theme_combo.blockSignals(True)
            self.theme_combo.setCurrentIndex(idx)
            self.theme_combo.blockSignals(False)

    def retranslate(self):
        self.setWindowTitle(T('settings'))
        self.title_lbl.setText(T('settings'))
        self.lang_lbl.setText(T('language'))
        self.theme_lbl.setText(T('theme'))
        self.eq_lbl.setText(T('eq_section'))
        self.preset_lbl.setText(T('preset'))
        self.btn_reset_eq.setText(T('reset_eq'))
        self.lbl_version.setText(f"{T('version')} {APP_VERSION}")
        self.lbl_github_title.setText(T('github'))
        self.hint_lbl.setText(T('settings_hint'))
        self.hint_lbl.setStyleSheet(f"color: {THEME['label_hint']}; font: 9px 'Ubuntu'; background: transparent;")
        self.btn_reset.setText(T('reset_all'))
        self.btn_save.setText(T('save'))
        self.btn_close.setText(T('close'))
        idx = self.preset_combo.findData('custom')
        if idx >= 0:
            self.preset_combo.setItemText(idx, T('custom'))
        for code, name in (('auto', T('theme_auto')), ('dark', T('theme_dark')), ('light', T('theme_light'))):
            i = self.theme_combo.findData(code)
            if i >= 0:
                self.theme_combo.setItemText(i, name)

    def _on_lang_change(self, idx):
        code = self.lang_combo.itemData(idx)
        if not code:
            return
        set_language(code)
        self.retranslate()
        self.language_changed.emit(code)

    def _on_theme_change(self, idx):
        code = self.theme_combo.itemData(idx)
        if not code:
            return
        self.theme_changed.emit(code)

    def _on_preset_changed(self, idx):
        name = self.preset_combo.itemData(idx)
        if name not in EQ_PRESETS:
            return
        gains = EQ_PRESETS[name]
        for i, (slider, lbl, _) in enumerate(self.band_sliders):
            slider.blockSignals(True)
            slider.setValue(gains[i])
            slider.blockSignals(False)
            v = slider.value()
            lbl.setText(f"{v:+d} dB" if v != 0 else "0 dB")
        self.engine.set_eq_gains(gains)
        self.eq_changed.emit()

    def _on_slider_changed(self):
        gains = []
        for slider, lbl, _ in self.band_sliders:
            v = slider.value()
            lbl.setText(f"{v:+d} dB" if v != 0 else "0 dB")
            gains.append(v)
        self.engine.set_eq_gains(gains)
        self.preset_combo.blockSignals(True)
        idx = self.preset_combo.findData('custom')
        if idx < 0:
            self.preset_combo.addItem(T('custom'), 'custom')
            idx = self.preset_combo.findData('custom')
        self.preset_combo.setCurrentIndex(idx)
        self.preset_combo.blockSignals(False)
        self.eq_changed.emit()

    def _reset_eq(self):
        idx = self.preset_combo.findData('Flat')
        if idx >= 0:
            self.preset_combo.setCurrentIndex(idx)

    def _on_save(self):
        try:
            self.save_requested.emit()
        except Exception:
            pass
        self.hint_lbl.setText(T('saved'))
        self.hint_lbl.setStyleSheet('color: #4caf50; font: 9px "Ubuntu"; background: transparent;')
        QTimer.singleShot(1500, self._restore_hint)

    def _restore_hint(self):
        if self.isVisible():
            self.hint_lbl.setText(T('settings_hint'))
            self.hint_lbl.setStyleSheet(f"color: {THEME['label_hint']}; font: 9px 'Ubuntu'; background: transparent;")

# ================== MAIN WINDOW ==================
class MusicPlayerWindow(QMainWindow):
    cover_ready = pyqtSignal(str, str)

    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings if settings is not None else load_settings()
        self.lang = self.settings.get('language', 'uk')
        self.theme_setting = self.settings.get('theme', 'auto')
        set_language(self.lang)
        set_theme(resolve_theme(self.theme_setting))

        self.setWindowTitle(APP_NAME)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self.OUTER = 4
        self.LEFT_W = 335
        self.RIGHT_W = 370
        self.SPACING = 18
        self.HEIGHT = 680

        self.playlist_data = []
        self.rows = []
        self.current_index = 0
        self.is_playing = True
        self.current_time_sec = 0.0
        self.total_time_sec = 0.0
        self.current_audio_file = None
        self.last_dir = self.settings.get('last_dir', os.path.expanduser('~/Music'))
        self._settings_dialog = None
        self.sidebar_visible = bool(self.settings.get('sidebar_visible', False))
        self._seen_end_counter = 0
        self._track_end_scheduled = False
        self._last_auto_next = 0.0
        self._muted = False
        self._prev_volume = self.settings.get('volume', 75)
        self._resolved_theme_now = resolve_theme(self.theme_setting)

        self.engine = MpvEngine()
        self.engine.set_volume(self.settings.get('volume', 75))
        self.engine.set_eq_gains(self.settings.get('eq_gains', [0, 0, 0, 0, 0]))

        self.cover_ready.connect(self.on_cover_ready)

        self._load_initial_playlist()
        self.init_ui()
        self.update_ui_for_track()

        self.ui_timer = QTimer(self)
        self.ui_timer.timeout.connect(self.tick_ui)
        self.ui_timer.start(250)

        self.theme_poll = QTimer(self)
        self.theme_poll.timeout.connect(self.poll_system_theme)
        self.theme_poll.start(1500)

        QTimer.singleShot(100, self.apply_saved_position)

        QShortcut(QKeySequence("Ctrl+O"), self, self.add_files)
        QShortcut(QKeySequence("Ctrl+Shift+O"), self, self.add_folder)
        QShortcut(QKeySequence("Ctrl+R"), self, self.rescan_music)
        QShortcut(QKeySequence("Ctrl+E"), self, self.open_settings)
        QShortcut(QKeySequence("Ctrl+B"), self, self.toggle_sidebar)
        QShortcut(QKeySequence("Ctrl+,"), self, self.open_settings)
        QShortcut(QKeySequence("Escape"), self, self.close)

    def _load_initial_playlist(self):
        saved = self.settings.get('playlist', [])
        if saved:
            valid = []
            for t in saved:
                p = t.get('path')
                if p and os.path.exists(p):
                    a, ti = parse_filename(p)
                    valid.append({'path': p, 'title': ti, 'artist': a})
            if valid:
                self.playlist_data = valid
                self.current_index = min(max(0, self.settings.get('current_index', 0)), len(valid) - 1)
                self.is_playing = False
                return
        found = scan_folder(os.path.expanduser("~/Music"))
        if found:
            self.playlist_data = found
            self.current_index = 0
            self.is_playing = False
            return
        self.playlist_data = [
            {'path': None, 'title': "Ain't No Time", 'artist': "Future"},
            {'path': None, 'title': "In Her Mouth", 'artist': "Future"},
            {'path': None, 'title': "Low Life", 'artist': "Future · The Weeknd"},
            {'path': None, 'title': "Xanny Family", 'artist': "Future"},
            {'path': None, 'title': "Lil Haiti Baby", 'artist': "Future"},
            {'path': None, 'title': "Photo Copied", 'artist': "Future"},
            {'path': None, 'title': "Seven Rings", 'artist': "Future"},
            {'path': None, 'title': "Lie To Me", 'artist': "Future"},
        ]
        self.current_index = 2
        self.is_playing = True

    def init_ui(self):
        central = QWidget()
        central.setStyleSheet("background: transparent;")
        self.setCentralWidget(central)
        ml = QHBoxLayout(central)
        ml.setContentsMargins(self.OUTER, self.OUTER, self.OUTER, self.OUTER)
        ml.setSpacing(self.SPACING)

        # LEFT PANEL
        left = DragFrame()
        left.setFixedWidth(self.LEFT_W)
        self.left_panel = left
        ll = QVBoxLayout(left)
        ll.setContentsMargins(18, 16, 18, 24)
        ll.setSpacing(0)

        lt = QHBoxLayout()
        lt.setSpacing(5)
        self.lbl_header = QLabel(APP_NAME)
        self.lbl_header.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.btn_settings = CircleButton("gear", 28)
        self.btn_settings.setToolTip(T('settings_tooltip'))
        self.btn_settings.clicked.connect(self.open_settings)

        self.btn_menu = CircleButton("menu", 28)
        self.btn_menu.setToolTip(T('playlist_tooltip'))
        self.btn_menu.clicked.connect(self.toggle_sidebar)

        self.btn_min = CircleButton("min", 28)
        self.btn_min.setToolTip(T('min_tooltip'))
        self.btn_min.clicked.connect(self.showMinimized)

        self.btn_close = CircleButton("close", 28)
        self.btn_close.setToolTip(T('close_tooltip'))
        self.btn_close.clicked.connect(self.close)

        lt.addStretch()
        lt.addWidget(self.lbl_header)
        lt.addStretch()
        lt.addWidget(self.btn_settings)
        lt.addWidget(self.btn_menu)
        lt.addWidget(self.btn_min)
        lt.addWidget(self.btn_close)
        ll.addLayout(lt)
        ll.addSpacing(20)

        self.big_cover = CircularCover(225)
        self.big_cover.clicked.connect(self.add_files)
        ll.addWidget(self.big_cover, alignment=Qt.AlignmentFlag.AlignCenter)
        ll.addSpacing(18)

        self.lbl_title = QLabel("Low Life")
        self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_artist = QLabel("Future ft. The Weeknd")
        self.lbl_artist.setAlignment(Qt.AlignmentFlag.AlignCenter)

        ll.addWidget(self.lbl_title)
        ll.addSpacing(4)
        ll.addWidget(self.lbl_artist)
        ll.addSpacing(16)

        vol_row = QHBoxLayout()
        vol_row.setSpacing(8)
        self.btn_vol = CircleButton("vol", 30, role="dim")
        self.btn_vol.setToolTip(T('vol_tooltip'))
        self.btn_vol.clicked.connect(self.toggle_mute)
        self.vol_slider = GradientSlider()
        self.vol_slider.setRange(0, 100)
        self.vol_slider.setValue(self.settings.get('volume', 75))
        self.vol_slider.valueChanged.connect(self.on_volume_changed)
        self.vol_slider.seek_requested.connect(self.vol_slider.setValue)
        self.lbl_vol_pct = QLabel(f"{self.settings.get('volume', 75)}%")
        self.lbl_vol_pct.setFixedWidth(38)
        self.lbl_vol_pct.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        vol_row.addWidget(self.btn_vol)
        vol_row.addWidget(self.vol_slider, 1)
        vol_row.addWidget(self.lbl_vol_pct)
        ll.addLayout(vol_row)
        ll.addSpacing(12)

        sl = QHBoxLayout()
        sl.setSpacing(10)
        self.lbl_cur = QLabel("0:00")
        self.slider = GradientSlider()
        self.slider.seek_requested.connect(self.seek_audio)
        self.lbl_tot = QLabel("0:00")
        sl.addWidget(self.lbl_cur)
        sl.addWidget(self.slider)
        sl.addWidget(self.lbl_tot)
        ll.addLayout(sl)
        ll.addStretch()

        cl = QHBoxLayout()
        cl.setSpacing(22)
        cl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.btn_prev = CircleButton("prev", 54)
        self.btn_prev.clicked.connect(self.prev_track)
        self.btn_play = CircleButton("pause", 68, role="accent")
        self.btn_play.clicked.connect(self.toggle_play)
        self.btn_next = CircleButton("next", 54)
        self.btn_next.clicked.connect(self.next_track)
        cl.addWidget(self.btn_prev)
        cl.addWidget(self.btn_play)
        cl.addWidget(self.btn_next)
        ll.addLayout(cl)

        # RIGHT PANEL
        right = DragFrame()
        right.setFixedWidth(self.RIGHT_W)
        self.right_panel = right
        rl = QVBoxLayout(right)
        rl.setContentsMargins(20, 20, 14, 16)
        rl.setSpacing(0)

        self.lbl_playlist = QLabel(T('playlist'))
        self.lbl_playlist.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pl_header = QHBoxLayout()
        pl_header.setSpacing(0)
        pl_dummy = QWidget()
        pl_dummy.setFixedSize(22, 22)
        pl_header.addWidget(pl_dummy)
        pl_header.addWidget(self.lbl_playlist, 1, Qt.AlignmentFlag.AlignCenter)
        self.btn_collapse_playlist = CircleButton("collapse_r", 22)
        self.btn_collapse_playlist.setToolTip(T('collapse_tooltip'))
        self.btn_collapse_playlist.clicked.connect(self.toggle_sidebar)
        pl_header.addWidget(self.btn_collapse_playlist)
        rl.addLayout(pl_header)
        rl.addSpacing(16)

        mh = QHBoxLayout()
        self.btn_add = CircleButton("plus", 36)
        self.btn_add.clicked.connect(self.add_files)
        self.btn_add.setToolTip(T('add_files_tooltip'))
        self.small_cover = CircularCover(100)
        self.small_cover.clicked.connect(self.add_files)
        self.btn_folder = CircleButton("folder", 36)
        self.btn_folder.clicked.connect(self.add_folder)
        self.btn_folder.setToolTip(T('add_folder_tooltip'))
        mh.addStretch()
        mh.addWidget(self.btn_add)
        mh.addSpacing(16)
        mh.addWidget(self.small_cover)
        mh.addSpacing(16)
        mh.addWidget(self.btn_folder)
        mh.addStretch()
        rl.addLayout(mh)
        rl.addSpacing(16)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.list_w = QWidget()
        self.list_l = QVBoxLayout(self.list_w)
        self.list_l.setContentsMargins(0, 0, 6, 0)
        self.list_l.setSpacing(4)
        self.list_l.addStretch()
        self.scroll.setWidget(self.list_w)
        rl.addWidget(self.scroll)

        ml.addWidget(left)
        ml.addWidget(right)
        self.rebuild_playlist()

        if not self.sidebar_visible:
            self.right_panel.hide()
            w = self.OUTER*2 + self.LEFT_W
        else:
            w = self.OUTER*2 + self.LEFT_W + self.SPACING + self.RIGHT_W
        self.setFixedSize(w, self.HEIGHT + self.OUTER*2)

        self.apply_theme_to_ui()

    # ---------- THEME APPLY ----------
    def apply_theme_to_ui(self):
        t = THEME
        self.left_panel.setStyleSheet(style_left())
        self.right_panel.setStyleSheet(style_right())
        self.scroll.setStyleSheet(style_scroll())

        self.lbl_header.setStyleSheet(
            f"color: {t['text_header']}; font: 10px 'Ubuntu'; font-weight: 600; letter-spacing: 1.5px; background: transparent; border: none;"
        )
        self.lbl_playlist.setStyleSheet(
            f"color: {t['text_secondary']}; font: 10px 'Ubuntu'; letter-spacing: 1.5px; background: transparent; border: none;"
        )
        self.lbl_title.setStyleSheet(
            f"color: {t['text_primary']}; font: 22px 'Ubuntu'; font-weight: 500; background: transparent; border: none;"
        )
        self.lbl_artist.setStyleSheet(
            f"color: {t['text_secondary']}; font: 12px 'Ubuntu'; background: transparent; border: none;"
        )
        self.lbl_cur.setStyleSheet(
            f"color: {t['text_tertiary']}; font: 9px 'Ubuntu'; background: transparent; border: none;"
        )
        self.lbl_tot.setStyleSheet(
            f"color: {t['text_tertiary']}; font: 9px 'Ubuntu'; background: transparent; border: none;"
        )
        self.lbl_vol_pct.setStyleSheet(
            f"color: {t['vol_pct']}; font: 10px 'Ubuntu'; background: transparent; border: none;"
        )
        self.big_cover.update()
        self.small_cover.update()
        self.vol_slider.update()
        self.slider.update()
        for wdg in (self.btn_settings, self.btn_menu, self.btn_min, self.btn_close,
                    self.btn_vol, self.btn_prev, self.btn_play, self.btn_next,
                    self.btn_add, self.btn_folder):
            wdg.update()
        for row in self.rows:
            row.update()
        if self._settings_dialog and self._settings_dialog.isVisible():
            self._settings_dialog.apply_theme()

    def apply_theme_setting(self, setting):
        self.theme_setting = setting if setting in ('auto', 'dark', 'light') else 'auto'
        resolved = resolve_theme(self.theme_setting)
        self._resolved_theme_now = resolved
        set_theme(resolved)
        self.apply_theme_to_ui()
        self.save_state()

    def poll_system_theme(self):
        if self.theme_setting != 'auto':
            return
        detected = detect_ubuntu_theme()
        if detected != self._resolved_theme_now:
            self._resolved_theme_now = detected
            set_theme(detected)
            self.apply_theme_to_ui()

    # ---------- POSITION / STATE ----------
    def apply_saved_position(self):
        x = self.settings.get('window_x')
        y = self.settings.get('window_y')
        if x is None or y is None:
            return
        try:
            screen = QApplication.primaryScreen().availableGeometry()
            xi, yi = int(x), int(y)
            if screen.contains(xi + 50, yi + 50):
                self.move(xi, yi)
        except Exception:
            pass

    def save_state(self, include_position=False):
        try:
            state = {
                'volume': self.vol_slider.value(),
                'eq_gains': list(self.engine.eq_gains),
                'language': self.lang,
                'theme': self.theme_setting,
                'sidebar_visible': self.sidebar_visible,
                'current_index': self.current_index,
                'window_x': self.settings.get('window_x'),
                'window_y': self.settings.get('window_y'),
                'playlist': [
                    {'path': t.get('path'), 'title': t.get('title'), 'artist': t.get('artist')}
                    for t in self.playlist_data if t.get('path')
                ],
                'last_dir': self.last_dir,
            }
            if include_position:
                try:
                    state['window_x'] = self.x()
                    state['window_y'] = self.y()
                except Exception:
                    pass
            self.settings.update(state)
            save_settings(state)
        except Exception as e:
            print(f"save_state: {e}")

    def change_language(self, code):
        self.lang = code
        self.retranslate()
        if self._settings_dialog and self._settings_dialog.isVisible():
            self._settings_dialog.retranslate()
        self.save_state()

    def retranslate(self):
        self.lbl_playlist.setText(T('playlist'))
        self.btn_settings.setToolTip(T('settings_tooltip'))
        self.btn_menu.setToolTip(T('playlist_tooltip'))
        self.btn_min.setToolTip(T('min_tooltip'))
        self.btn_close.setToolTip(T('close_tooltip'))
        if hasattr(self, 'btn_collapse_playlist'):
            self.btn_collapse_playlist.setToolTip(T('collapse_tooltip'))
        self.btn_vol.setToolTip(T('vol_tooltip'))
        self.btn_add.setToolTip(T('add_files_tooltip'))
        self.btn_folder.setToolTip(T('add_folder_tooltip'))
        self.big_cover.setToolTip(T('cover_tooltip'))
        self.small_cover.setToolTip(T('cover_tooltip'))
        for row in self.rows:
            row.setToolTip(T('track_tooltip'))
        self.update_ui_for_track()

    def toggle_sidebar(self):
        self.sidebar_visible = not self.sidebar_visible
        if self.sidebar_visible:
            self.right_panel.show()
            w = self.OUTER*2 + self.LEFT_W + self.SPACING + self.RIGHT_W
        else:
            self.right_panel.hide()
            w = self.OUTER*2 + self.LEFT_W
        self.setFixedWidth(w)
        self.save_state()

    def toggle_mute(self):
        if not self._muted:
            self._prev_volume = self.vol_slider.value()
            self.vol_slider.setValue(0)
            self._muted = True
        else:
            self.vol_slider.setValue(self._prev_volume or 75)
            self._muted = False

    def on_volume_changed(self, value):
        self.engine.set_volume(value)
        self.lbl_vol_pct.setText(f"{value}%")
        self._muted = (value == 0)
        self.save_state()

    def open_settings(self):
        if self._settings_dialog is not None and self._settings_dialog.isVisible():
            self._settings_dialog.raise_()
            self._settings_dialog.activateWindow()
            return
        try:
            self._settings_dialog = SettingsDialog(self.engine, self.lang, self.theme_setting, self)
            self._settings_dialog.language_changed.connect(self.change_language)
            self._settings_dialog.theme_changed.connect(self.apply_theme_setting)
            self._settings_dialog.eq_changed.connect(self.save_state)
            self._settings_dialog.reset_requested.connect(self.reset_settings)
            self._settings_dialog.save_requested.connect(lambda: self.save_state(include_position=True))
            self._settings_dialog.show()
        except Exception as _e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Settings Error", f"Помилка відкриття налаштувань:\n{_e}")

    def reset_settings(self):
        self.vol_slider.setValue(DEFAULT_SETTINGS['volume'])
        self.engine.set_eq_gains(DEFAULT_SETTINGS['eq_gains'])
        if self._settings_dialog and self._settings_dialog.isVisible():
            self._settings_dialog._sync_from_engine()
        self.lang = DEFAULT_SETTINGS['language']
        set_language(self.lang)
        self.theme_setting = DEFAULT_SETTINGS['theme']
        resolved = resolve_theme(self.theme_setting)
        self._resolved_theme_now = resolved
        set_theme(resolved)
        self.apply_theme_to_ui()
        if self._settings_dialog and self._settings_dialog.isVisible():
            self._settings_dialog.sync_language(self.lang)
            self._settings_dialog.sync_theme(self.theme_setting)
            self._settings_dialog.retranslate()
            self._settings_dialog.apply_theme()
        self.retranslate()
        if self.sidebar_visible != DEFAULT_SETTINGS['sidebar_visible']:
            self.toggle_sidebar()
        self.save_state()

    # ---------- COVERS ----------
    def request_online_cover(self, track):
        path = track.get('path')
        key = path or f"{track.get('artist')}|{track.get('title')}"
        h = hashlib.md5(key.encode('utf-8', errors='ignore')).hexdigest()
        cache_path = os.path.join(CACHE_DIR, f"online_{h}.jpg")
        if os.path.exists(cache_path):
            return cache_path
        artist = track.get('artist', '')
        title = track.get('title', '')
        if not title or artist == "Unknown Artist":
            return None

        def fetch():
            try:
                q = urllib.parse.quote(f"{artist} {title}")
                url = f"https://itunes.apple.com/search?term={q}&entity=song&limit=1"
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    data = json.loads(resp.read().decode('utf-8'))
                results = data.get('results') or []
                if not results:
                    return
                art_url = results[0].get('artworkUrl100')
                if not art_url:
                    return
                art_url = art_url.replace('100x100bb', '600x600bb')
                req2 = urllib.request.Request(art_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req2, timeout=5) as r2:
                    img_data = r2.read()
                if len(img_data) > 1000:
                    with open(cache_path, 'wb') as f:
                        f.write(img_data)
                    self.cover_ready.emit(key, cache_path)
            except Exception:
                pass

        threading.Thread(target=fetch, daemon=True).start()
        return None

    def on_cover_ready(self, key, image_path):
        if not self.playlist_data or self.current_index >= len(self.playlist_data):
            return
        t = self.playlist_data[self.current_index]
        cur_key = t.get('path') or f"{t.get('artist')}|{t.get('title')}"
        if cur_key == key:
            self.big_cover.set_image(image_path)
            self.small_cover.set_image(image_path)

    # ---------- PLAYLIST ----------
    def rebuild_playlist(self):
        for row in self.rows:
            self.list_l.removeWidget(row)
            row.deleteLater()
        self.rows = []
        for i, t in enumerate(self.playlist_data):
            artist_display = T('unknown_artist') if t['artist'] == "Unknown Artist" else t['artist']
            row = TrackRow(
                i, t['title'], artist_display,
                active=(i == self.current_index),
                playing=(i == self.current_index and self.is_playing)
            )
            row.clicked.connect(self.select_track)
            row.delete_requested.connect(self.remove_track)
            self.rows.append(row)
            self.list_l.insertWidget(i, row)
        if self.current_index >= len(self.playlist_data):
            self.current_index = 0

    def add_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, T('choose_audio'), self.last_dir, T('choose_audio_filter')
        )
        if not files:
            return
        self.last_dir = os.path.dirname(files[0])
        was_demo = all(t.get('path') is None for t in self.playlist_data)
        if was_demo:
            self.playlist_data = []
            self.current_index = 0
        for f in files:
            a, t = parse_filename(f)
            self.playlist_data.append({'path': f, 'title': t, 'artist': a})
        self.rebuild_playlist()
        if was_demo:
            self.select_track(0)
        else:
            self.update_ui_for_track()
        self.save_state()

    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, T('choose_folder'), self.last_dir)
        if not folder:
            return
        self.last_dir = folder
        new_tracks = scan_folder(folder)
        if not new_tracks:
            return
        was_demo = all(t.get('path') is None for t in self.playlist_data)
        if was_demo:
            self.playlist_data = new_tracks
            self.current_index = 0
        else:
            self.playlist_data.extend(new_tracks)
        self.rebuild_playlist()
        if was_demo:
            self.select_track(0)
        else:
            self.update_ui_for_track()
        self.save_state()

    def rescan_music(self):
        music = os.path.expanduser("~/Music")
        found = scan_folder(music)
        if not found:
            return
        self.engine.stop()
        self.playlist_data = found
        self.current_index = 0
        self.current_audio_file = None
        self.is_playing = False
        self.btn_play.icon_type = "play"
        self.btn_play.update()
        self.rebuild_playlist()
        self.update_ui_for_track()
        self.save_state()

    def remove_track(self, index):
        if len(self.playlist_data) <= 1:
            return
        was_current = (index == self.current_index)
        if was_current:
            self.engine.stop()
        del self.playlist_data[index]
        if index < self.current_index:
            self.current_index -= 1
        elif index == self.current_index:
            self.current_index = min(index, len(self.playlist_data) - 1)
            self.rebuild_playlist()
            self.select_track(self.current_index)
            self.save_state()
            return
        self.rebuild_playlist()
        self.update_ui_for_track()
        self.save_state()

    # ---------- PLAYBACK ----------
    def reset_eof_guard(self):
        self._seen_end_counter = self.engine.end_counter
        self._track_end_scheduled = False

    def select_track(self, index):
        if index < 0 or index >= len(self.playlist_data):
            return
        self.current_index = index
        track = self.playlist_data[index]
        path = track.get('path')
        self.reset_eof_guard()
        if path and os.path.exists(path):
            if self.engine.available:
                ok = self.engine.play(path, start=0.0)
                self.current_audio_file = path
                self.is_playing = ok
            else:
                self.current_audio_file = path
                self.is_playing = False
        else:
            self.engine.stop()
            self.current_audio_file = None
            self.is_playing = True
        self.btn_play.icon_type = "pause" if self.is_playing else "play"
        self.btn_play.update()
        self.update_ui_for_track()
        self.save_state()

    def toggle_play(self):
        self.is_playing = not self.is_playing
        self.btn_play.icon_type = "pause" if self.is_playing else "play"
        self.btn_play.update()
        if self.current_audio_file and self.engine.available:
            if self.is_playing:
                if self.engine.current_file != self.current_audio_file:
                    self.engine.play(self.current_audio_file, start=self.current_time_sec)
                else:
                    self.engine.resume()
            else:
                self.engine.pause()
        if self.current_index < len(self.rows):
            self.rows[self.current_index].playing = self.is_playing
            self.rows[self.current_index].update()

    def next_track(self):
        if not self.playlist_data:
            return
        self.current_index = (self.current_index + 1) % len(self.playlist_data)
        self.select_track(self.current_index)

    def prev_track(self):
        if not self.playlist_data:
            return
        self.current_index = (self.current_index - 1) % len(self.playlist_data)
        self.select_track(self.current_index)

    def update_ui_for_track(self):
        if not self.playlist_data or self.current_index >= len(self.playlist_data):
            return
        track = self.playlist_data[self.current_index]
        self.lbl_title.setText(track['title'])
        artist_display = T('unknown_artist') if track['artist'] == "Unknown Artist" else track['artist']
        self.lbl_artist.setText(artist_display)
        art = find_local_album_art(track.get('path'))
        if art:
            self.big_cover.set_image(art)
            self.small_cover.set_image(art)
        else:
            self.big_cover.set_image(None)
            self.small_cover.set_image(None)
            online = self.request_online_cover(track)
            if online:
                self.big_cover.set_image(online)
                self.small_cover.set_image(online)
        for i, row in enumerate(self.rows):
            row.active = (i == self.current_index)
            row.playing = self.is_playing if row.active else False
            row.update()
        if track.get('path') is None:
            self.current_time_sec = 77.0 if self.current_index == 2 else 0.0
            self.total_time_sec = 166.0 if self.current_index == 2 else 200.0
        else:
            self.current_time_sec = 0.0
            self.total_time_sec = 0.0
        self.update_time_labels()

    def update_time_labels(self):
        cm, cs = divmod(max(0, int(self.current_time_sec)), 60)
        tm, ts = divmod(max(0, int(self.total_time_sec)), 60)
        self.lbl_cur.setText(f"{cm}:{cs:02d}")
        self.lbl_tot.setText(f"{tm}:{ts:02d}")
        ratio = self.current_time_sec / max(1.0, self.total_time_sec)
        self.slider.blockSignals(True)
        self.slider.setValue(int(max(0.0, min(1.0, ratio)) * 1000))
        self.slider.blockSignals(False)

    def tick_ui(self):
        now = time.time()
        if self.current_audio_file and self.engine.available:
            pos = self.engine.position
            dur = self.engine.duration
            if dur > 0:
                self.current_time_sec = pos
                self.total_time_sec = dur
                self.update_time_labels()
            if self.is_playing and now - self._last_auto_next > 0.8:
                ended = False
                if self.engine.end_counter != self._seen_end_counter:
                    ended = True
                elif dur > 0 and pos >= dur - 0.15 and not self._track_end_scheduled:
                    ended = True
                if ended:
                    self._last_auto_next = now
                    self._track_end_scheduled = True
                    self.next_track()
        elif (self.current_audio_file is None or not self.engine.available) and self.is_playing:
            if self.total_time_sec <= 0:
                self.total_time_sec = 200.0
            self.current_time_sec += 0.25
            if self.current_time_sec >= self.total_time_sec:
                if now - self._last_auto_next > 0.8:
                    self._last_auto_next = now
                    self.next_track()
            else:
                self.update_time_labels()

    def seek_audio(self, val):
        ratio = val / 1000.0
        if self.current_audio_file and self.engine.available and self.engine.duration > 0:
            pos = ratio * self.engine.duration
            self.engine.seek(pos)
            self.current_time_sec = pos
            self._track_end_scheduled = False
            self.reset_eof_guard()
        elif self.total_time_sec > 0:
            self.current_time_sec = ratio * self.total_time_sec
        self.update_time_labels()

    def closeEvent(self, event):
        self.save_state(include_position=True)
        self.ui_timer.stop()
        self.theme_poll.stop()
        self.engine.close()
        event.accept()

if __name__ == "__main__":
    redirect_logs_if_standalone()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName(APP_NAME)
    app.setDesktopFileName("wlc-player")
    app.setFont(QFont("Ubuntu", 10))
    settings = load_settings()
    set_language(settings.get('language', 'uk'))
    set_theme(resolve_theme(settings.get('theme', 'auto')))
    if not ensure_mpv():
        QMessageBox.critical(None, T('error'), T('mpv_missing'))
    try:
        ensure_desktop_integration(os.path.abspath(__file__))
    except Exception as e:
        print(f"desktop integration: {e}")
    w = MusicPlayerWindow(settings)
    w.show()
    sys.exit(app.exec())
