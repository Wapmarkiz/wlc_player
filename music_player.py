#!/usr/bin/env python3
import sys, os, random, math, json, socket, time, subprocess, shutil, tempfile, threading, re
import urllib.request, urllib.parse, hashlib, base64

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QSlider, QScrollArea, QFileDialog, QFrame, QDialog,
    QComboBox, QMessageBox, QSizePolicy, QBoxLayout, QLineEdit, QCheckBox,
    QSpinBox, QDoubleSpinBox, QTimeEdit, QListWidget, QInputDialog, QAbstractItemView
)
from PyQt6.QtCore import Qt, QTimer, QRectF, pyqtSignal, QPointF, QUrl, QTime
from PyQt6.QtGui import (
    QPainter, QColor, QLinearGradient, QRadialGradient,
    QPixmap, QPainterPath, QPen, QBrush, QFont, QPolygonF, QImage,
    QShortcut, QKeySequence
)

APP_NAME = "WLC PLAYER"
APP_VERSION = "1.2.0"
GITHUB_URL = "https://github.com/Wapmarkiz/wlc_player"
EXTENDED_BREAKPOINT = 860

AUDIO_EXT_LITE = ('.mp3', '.aac', '.wav', '.ogg', '.m4a')
AUDIO_EXT_PRO = ('.mp3', '.aac', '.wav', '.ogg', '.m4a', '.flac', '.aiff', '.aif', '.opus', '.wma', '.alac', '.dsf', '.dff')
AUDIO_EXT = AUDIO_EXT_PRO  # для сумісності

EQ_FREQS = {
    '5':  [60, 230, 910, 3600, 14000],
    '10': [31, 62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000],
    '15': [25, 40, 63, 100, 160, 250, 400, 630, 1000, 1600, 2500, 4000, 6300, 10000, 16000],
    '32': [20, 25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630,
           800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000,
           12500, 16000, 20000, 22000],
}
EQ_PRESET_5 = {
    'Flat':     [0, 0, 0, 0, 0],
    'Rock':     [5, 3, -1, 2, 5],
    'Pop':      [-2, 3, 5, 3, -2],
    'Jazz':     [4, 2, 1, 3, 5],
    'Classical':[3, 2, 0, 2, 3],
    'Bass':     [8, 5, 2, 0, 0],
    'Vocal':    [-2, 0, 5, 3, 0],
}


RADIO_STATIONS = [
    {"name": 'Радіо Байрактар', "url": 'https://online.radiobayraktar.ua/RadioBayraktar', "genre": 'Поп / Хіти', "bitrate": '128 kbps', "rating": 5},
    {"name": 'Авторадіо Україна', "url": 'https://cast.mediaonline.net.ua/avtoradio', "genre": 'Автохіти', "bitrate": '128 kbps', "rating": 4},
    {"name": 'Армія FM', "url": 'https://icecast.armyfm.com.ua:8443/ArmyFM', "genre": 'Поп / Патріотична', "bitrate": '128 kbps', "rating": 4},
    {"name": 'Radio Jazz', "url": 'https://online.radiojazz.ua/RadioJazz', "genre": 'Джаз', "bitrate": '128 kbps', "rating": 4},
    {"name": 'Радіо Київ 98 FM', "url": 'https://cdn.vsnw.net:8943/kyiv_fm_128k', "genre": 'Поп', "bitrate": '128 kbps', "rating": 4},
    {"name": 'Radio M', "url": 'https://live.radiom.ua/stream_mp3', "genre": 'Поп', "bitrate": '128 kbps', "rating": 5},
    {"name": 'Радіо Культура', "url": 'http://91.218.213.49:8000/ur3-mp3', "genre": 'Культура / Класика', "bitrate": '128 kbps', "rating": 3},
    {"name": 'Radio Nostalgie', "url": 'https://streamvideol1.luxnet.ua/nostalgi/nostalgi.stream/playlist.m3u8', "genre": 'Ретро', "bitrate": 'HLS', "rating": 3},
    {"name": 'Radio Maximum', "url": 'https://streamvideo.luxnet.ua/maximum/smil:maximum.stream.smil/chunklist.m3u8', "genre": 'Рок', "bitrate": 'HLS', "rating": 4},
    {"name": 'Retro FM', "url": 'https://listen1.myradio24.com/5967', "genre": 'Ретро', "bitrate": '128 kbps', "rating": 4},
    {"name": 'Shlyager FM', "url": 'https://cast.brg.ua/shanson_main_public_mp3_hq', "genre": 'Шансон', "bitrate": '128 kbps', "rating": 3},
    {"name": 'Радіо ХІТ', "url": 'http://78.154.164.191:18088/HitFM/HitFM-320000.m3u8', "genre": 'Поп', "bitrate": 'HLS', "rating": 4},
    {"name": 'Radio C4', "url": 'https://radio.c4.com.ua:8443/320', "genre": 'Поп', "bitrate": '320 kbps', "rating": 3},
    {"name": 'Радіо Кривбас', "url": 'https://onair.kryvbas.fm/RadioKryvbas', "genre": 'Регіон', "bitrate": '128 kbps', "rating": 2},
    {"name": 'Радіо Легіон', "url": 'http://82.207.23.148:8000/radio', "genre": 'Регіон', "bitrate": '128 kbps', "rating": 2},
    {"name": 'Radio Lozova', "url": 'http://91.193.83.103:8000/radiolozova', "genre": 'Регіон', "bitrate": '128 kbps', "rating": 2},
    {"name": 'Radio Magnit', "url": 'http://176.67.8.31:8000/smila', "genre": 'Регіон', "bitrate": '128 kbps', "rating": 2},
    {"name": 'Радіо Київстар Golden Hits', "url": 'https://radio.kyivstar.ua/stream/gold/master.m3u8', "genre": 'Хіти', "bitrate": 'HLS', "rating": 4},
    {"name": 'Радіо Київстар Retro', "url": 'https://radio.kyivstar.ua/stream/retromusic/master.m3u8', "genre": 'Ретро', "bitrate": 'HLS', "rating": 4},
    {"name": 'Наше Радіо 107.9', "url": 'https://online.nasheradio.ua/NasheRadio_HD', "genre": 'Поп / Рок', "bitrate": '128 kbps', "rating": 5},
    {"name": 'Радіо Перше', "url": 'https://live.radio1.com.ua/liveradio64', "genre": 'Розмовне', "bitrate": '64 kbps', "rating": 4},
    {"name": 'Greatest Songs Radio', "url": 'https://stream.mjoy.ua:8443/radio-great', "genre": 'Хіти', "bitrate": '128 kbps', "rating": 3},
    {"name": 'Радіо Ми з України', "url": 'https://stream4.nadaje.com:9889/lux', "genre": 'Поп / Патріотична', "bitrate": '128 kbps', "rating": 3},
    {"name": 'Europa Plus (Дніпро)', "url": 'http://212.115.224.146:8000/evropa', "genre": 'Поп', "bitrate": '128 kbps', "rating": 4},
    {"name": 'Радіо Західний полюс', "url": 'https://online.z-polus.info/mobile', "genre": 'Регіон', "bitrate": '128 kbps', "rating": 2},
    {"name": 'Радіо Голос Надії', "url": 'https://s4.radio.co/s052c88338/low', "genre": 'Християнська', "bitrate": '64 kbps', "rating": 2},
    {"name": 'X Radio', "url": 'https://giss.tv:666/xradio_channel.ogg', "genre": 'Електронна', "bitrate": '128 kbps', "rating": 2},
    {"name": 'Радіо Svoboda FM', "url": 'https://listen.radioking.com/radio/623869/stream/686722', "genre": 'Поп', "bitrate": '128 kbps', "rating": 3},
]

ACCENT_PRESETS = {
    'orange': ("#ff4b1f", "#ff8c1a", "#f7c631"),
    'blue':   ("#1f6bff", "#1aa0ff", "#31d0f7"),
    'green':  ("#1fbf4b", "#1aff8c", "#c6f731"),
    'purple': ("#7a1fff", "#b01aff", "#f731c6"),
    'pink':   ("#ff1f6b", "#ff1a9f", "#f731d0"),
    'yellow': ("#ffb31f", "#ffd01a", "#f7f031"),
    'aurora': ("#00d2ff", "#8b5cf6", "#ff2a85"),
}
ACCENT = ACCENT_PRESETS['orange']

def set_accent(name):
    global ACCENT
    ACCENT = ACCENT_PRESETS.get(name, ACCENT_PRESETS['orange'])

LANG_NAMES = {'uk': 'Українська', 'en': 'English', 'ru': 'Русский'}
_current_lang = 'uk'

TRANSLATIONS = {
    'uk': {
        'playlist': 'МІЙ ПЛЕЙЛИСТ', 'settings': 'НАЛАШТУВАННЯ', 'language': 'Мова:',
        'theme_glass': 'Aurora Glass',
        'theme': 'Тема:', 'theme_liquid': 'Liquid Glass', 'theme_auto': 'Авто (система)',
        'theme_dark': 'Темна', 'theme_light': 'Світла', 'version': 'Версія:', 'github': 'GitHub:',
        'eq_section': 'ЕКВАЛАЙЗЕР', 'preset': 'Пресет:', 'reset_eq': 'Скинути EQ',
        'reset_all': 'Скинути налаштування', 'close': 'Закрити', 'save': 'Зберегти',
        'saved': '✓ Збережено', 'settings_hint': 'Зміни зберігаються автоматично',
        'extend_tooltip': 'Розширений режим', 'collapse_tooltip': 'Звичайний режим',
        'favorites_tooltip': 'Улюблені пісні',
        'settings_tooltip': 'Налаштування', 'playlist_tooltip': 'Показати/сховати плейлист (Ctrl+B)',
        'min_tooltip': 'Згорнути вікно', 'close_tooltip': 'Закрити плеєр',
        'vol_tooltip': 'Вимкнути/увімкнути звук', 'add_files_tooltip': 'Додати аудіофайли (Ctrl+O)',
        'add_folder_tooltip': 'Додати папку з музикою (Ctrl+Shift+O)', 'cover_tooltip': 'Клік — додати файли',
        'track_tooltip': 'Ліва кнопка — відтворити. Права — видалити',
        'choose_audio': 'Додати аудіофайли', 'choose_folder': 'Вибрати папку з музикою',
        'choose_audio_filter': 'Audio (*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.opus *.aiff)',
        'mpv_missing': 'mpv не встановлено.\nВстановіть: sudo apt install mpv',
        'error': 'Помилка', 'unknown_artist': 'Невідомий виконавець', 'custom': 'Власний',
        'unavailable': 'недоступно', 'edition': 'Версія:', 'edition_lite': 'Lite', 'edition_pro': 'Pro',
    },
    'en': {
        'playlist': 'MY PLAYLIST', 'settings': 'SETTINGS', 'language': 'Language:',
        'theme_glass': 'Aurora Glass',
        'theme': 'Theme:', 'theme_liquid': 'Liquid Glass', 'theme_auto': 'Auto (system)',
        'theme_dark': 'Dark', 'theme_light': 'Light', 'version': 'Version:', 'github': 'GitHub:',
        'eq_section': 'EQUALIZER', 'preset': 'Preset:', 'reset_eq': 'Reset EQ',
        'reset_all': 'Reset to defaults', 'close': 'Close', 'save': 'Save',
        'saved': '✓ Saved', 'settings_hint': 'Changes are saved automatically',
        'extend_tooltip': 'Extended mode', 'collapse_tooltip': 'Compact mode',
        'favorites_tooltip': 'Favorites',
        'settings_tooltip': 'Settings', 'playlist_tooltip': 'Toggle playlist (Ctrl+B)',
        'min_tooltip': 'Minimize', 'close_tooltip': 'Close', 'vol_tooltip': 'Mute/unmute',
        'add_files_tooltip': 'Add audio files (Ctrl+O)', 'add_folder_tooltip': 'Add folder (Ctrl+Shift+O)',
        'cover_tooltip': 'Click to add files', 'track_tooltip': 'Left click - play. Right - remove',
        'choose_audio': 'Choose audio files', 'choose_folder': 'Choose music folder',
        'choose_audio_filter': 'Audio (*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.opus *.aiff)',
        'mpv_missing': 'mpv is not installed.\nInstall: sudo apt install mpv',
        'error': 'Error', 'unknown_artist': 'Unknown Artist', 'custom': 'Custom',
        'unavailable': 'unavailable', 'edition': 'Edition:', 'edition_lite': 'Lite', 'edition_pro': 'Pro',
    },
    'ru': {
        'playlist': 'МОЙ ПЛЕЙЛИСТ', 'settings': 'НАСТРОЙКИ', 'language': 'Язык:',
        'theme_glass': 'Aurora Glass',
        'theme': 'Тема:', 'theme_liquid': 'Liquid Glass', 'theme_auto': 'Авто (система)',
        'theme_dark': 'Тёмная', 'theme_light': 'Светлая', 'version': 'Версия:', 'github': 'GitHub:',
        'eq_section': 'ЭКВАЛАЙЗЕР', 'preset': 'Пресет:', 'reset_eq': 'Сбросить EQ',
        'reset_all': 'Сбросить настройки', 'close': 'Закрыть', 'save': 'Сохранить',
        'saved': '✓ Сохранено', 'settings_hint': 'Изменения сохраняются автоматически',
        'extend_tooltip': 'Расширенный режим', 'collapse_tooltip': 'Обычный режим',
        'favorites_tooltip': 'Избранные',
        'settings_tooltip': 'Настройки', 'playlist_tooltip': 'Свернуть/показать плейлист (Ctrl+B)',
        'min_tooltip': 'Свернуть окно', 'close_tooltip': 'Закрыть плеер', 'vol_tooltip': 'Выключить/включить звук',
        'add_files_tooltip': 'Добавить аудиофайлы (Ctrl+O)', 'add_folder_tooltip': 'Добавить папку (Ctrl+Shift+O)',
        'cover_tooltip': 'Клик — добавить файлы', 'track_tooltip': 'ЛКМ — воспроизвести. ПКМ — удалить',
        'choose_audio': 'Добавить аудиофайлы', 'choose_folder': 'Выбрать папку с музыкой',
        'choose_audio_filter': 'Audio (*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.opus *.aiff)',
        'mpv_missing': 'mpv не установлен.\nУстановите: sudo apt install mpv',
        'error': 'Ошибка', 'unknown_artist': 'Неизвестный исполнитель', 'custom': 'Свой',
        'unavailable': 'недоступно', 'edition': 'Версия:', 'edition_lite': 'Lite', 'edition_pro': 'Pro',
    },
}

def T(key):
    return TRANSLATIONS.get(_current_lang, TRANSLATIONS['uk']).get(key, key)

def set_language(lang):
    global _current_lang
    if lang in TRANSLATIONS:
        _current_lang = lang

# ================== SETTINGS ==================
SETTINGS_DIR = os.path.expanduser("~/.config/low_life_player")
SETTINGS_FILE = os.path.join(SETTINGS_DIR, "settings.json")

DEFAULT_SETTINGS = {
    'edition': 'pro',
    'volume': 85, 'muted': False,
    'eq_enabled': True, 'eq_preset': 'Flat', 'eq_gains': [0, 0, 0, 0, 0], 'eq_bands': '5',
    'eq_custom_presets': {},
    'preamp_db': 0.0, 'limiter': False, 'compressor': False, 'bass_boost': 0.0,
    'stereo_width': 0.0, 'balance': 0.0, 'mono': False, 'crossfeed': False, 'reverb': False,
    'replaygain': 'off', 'volume_limit': 100, 'audio_device': 'auto',
    'samplerate': 'auto', 'bit_depth': 'auto', 'buffer_sec': 0.2, 'bit_perfect': False,
    'gapless': True, 'crossfade': 0, 'smooth_pause': False, 'autoplay_next': True,
    'after_queue': 'stop', 'seek_step': 10, 'sleep_timer': 0,
    'alarm_enabled': False, 'alarm_time': '07:00',
    'shuffle': False, 'repeat': 'off', 'speed': 1.0, 'pitch_correction': True,
    'ab_repeat': False, 'automix': False,
    'library_folders': [os.path.expanduser('~/Music')],
    'library_exclude': '', 'min_duration': 0, 'auto_scan': True, 'sort_rule': 'title',
    'theme': 'glass', 'accent': 'orange', 'font_size': 'medium',
    'layout': 'auto', 'cover_style': 'circle', 'animations': True, 'tabs': False,
    'gestures': True, 'headset_buttons': False, 'hotkeys': True, 'double_click': 'play',
    'autoplay_on_connect': False, 'pause_on_disconnect': True, 'bluetooth_profiles': False,
    'lyrics_sources': 'local', 'cover_sources': 'embedded,folder,online',
    'cache_covers': True, 'wifi_only': False,
    'notifications': True, 'widget': False,
    'stats_enabled': False, 'network_enabled': True,
    'high_contrast': False, 'large_elements': False, 'screen_reader': False, 'reduce_motion': False,
    'language': 'uk',
    'sidebar_visible': False, 'playlist': [], 'current_index': 0,
    'window_x': None, 'window_y': None, 'window_w': 430, 'window_h': 700,
    'settings_w': 920, 'settings_h': 880,
    'last_dir': os.path.expanduser('~/Music'),
    'favorites': [], 'playlists': {'Default': []}, 'current_playlist': 'Default',
    'stats': {}, 'ratings': {},
}

def load_settings():
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        s = dict(DEFAULT_SETTINGS)
        s.update(data)
        if not isinstance(s.get('eq_gains'), list) or len(s['eq_gains']) < 5:
            s['eq_gains'] = [0] * int(s.get('eq_bands', '5') or 5)
        s['eq_gains'] = [int(round(float(g))) for g in s['eq_gains']]
        s['volume'] = max(0, min(100, int(round(float(s.get('volume', 85))))))
        s['volume_limit'] = max(0, min(100, int(s.get('volume_limit', 100))))
        s['eq_bands'] = s.get('eq_bands', '5') if s.get('eq_bands') in EQ_FREQS else '5'
        s['edition'] = 'pro'
        if s.get('language') not in TRANSLATIONS:
            s['language'] = 'uk'
        if s.get('theme') == 'liquid':
            s['theme'] = 'glass'
        if s.get('theme') not in ('glass', 'auto', 'dark', 'light'):
            s['theme'] = 'glass'
        if s.get('accent') not in ACCENT_PRESETS:
            s['accent'] = 'orange'
        if not isinstance(s.get('playlist'), list):
            s['playlist'] = []
        if not isinstance(s.get('playlists'), dict):
            s['playlists'] = {'Default': []}
        if not isinstance(s.get('favorites'), list):
            s['favorites'] = []
        if not isinstance(s.get('stats'), dict):
            s['stats'] = {}
        if not isinstance(s.get('ratings'), dict):
            s['ratings'] = {}
        if not isinstance(s.get('eq_custom_presets'), dict):
            s['eq_custom_presets'] = {}
        s['window_w'] = max(380, int(s.get('window_w', 430)))
        s['window_h'] = max(580, int(s.get('window_h', 700)))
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

# ================== THEMES ==================
THEMES = {
    'dark': {
        'bg': '#24262b', 'panel': '#2b2d33', 'panel_alt': '#25272c', 'border': '#3a3c44',
        'text_primary': '#ffffff', 'text_secondary': '#9a9ea8', 'text_dim': '#7a7e88',
        'btn_bg': '#32343b', 'btn_fg': '#d8dbe2', 'slider_track': '#18191c',
        'row_active': '#1e2024', 'scroll_handle': '#454750', 'dialog_bg': '#26272c',
        'combo_bg': '#1e1f23', 'combo_text': '#e0e0e0', 'sep': '#3a3c44',
    },
    'light': {
        'bg': '#eef1f6', 'panel': '#f7f8fb', 'panel_alt': '#eef0f4', 'border': '#d0d4dc',
        'text_primary': '#1a1c20', 'text_secondary': '#6b7078', 'text_dim': '#7d828a',
        'btn_bg': '#e4e7ec', 'btn_fg': '#4a4e56', 'slider_track': '#d3d7de',
        'row_active': '#e2e6ee', 'scroll_handle': '#b8bcc4', 'dialog_bg': '#f5f6f9',
        'combo_bg': '#ffffff', 'combo_text': '#1a1c20', 'sep': '#c6cad3',
    },
    'glass': {
        'bg': 'transparent',
        'panel': '#141822',
        'panel_alt': '#181d29',
        'border': 'rgba(255,255,255,0.14)',
        'text_primary': '#ffffff',
        'text_secondary': '#b7c0cf',
        'text_dim': '#808a9c',
        'btn_bg': 'rgba(255,255,255,0.09)',
        'btn_fg': '#ffffff',
        'slider_track': 'rgba(255,255,255,0.22)',
        'row_active': 'rgba(48, 122, 165, 0.42)',
        'scroll_handle': 'rgba(255,255,255,0.28)',
        'dialog_bg': 'rgba(20, 23, 32, 0.97)',
        'combo_bg': 'rgba(28, 33, 45, 0.95)',
        'combo_text': '#ffffff',
        'sep': 'rgba(255,255,255,0.12)',
    },
}
THEME = dict(THEMES['dark'])

def set_theme(name):
    global THEME
    THEME = dict(THEMES.get(name, THEMES['dark']))

def detect_ubuntu_theme():
    try:
        out = subprocess.check_output(['gsettings', 'get', 'org.gnome.desktop.interface', 'color-scheme'], stderr=subprocess.DEVNULL).decode().strip().lower()
        if 'prefer-dark' in out:
            return 'dark'
        if 'prefer-light' in out:
            return 'light'
    except Exception:
        pass
    try:
        out = subprocess.check_output(['gsettings', 'get', 'org.gnome.desktop.interface', 'gtk-theme'], stderr=subprocess.DEVNULL).decode().strip().lower()
        return 'dark' if 'dark' in out else 'light'
    except Exception:
        return 'dark'

def resolve_theme(setting):
    if setting == 'auto':
        return detect_ubuntu_theme()
    return setting if setting in THEMES else 'glass'

# ================== COVERS ==================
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

def find_local_album_art(audio_path, sources='embedded,folder,online'):
    if not audio_path:
        return None
    if 'embedded' in sources:
        emb = extract_cover_from_metadata(audio_path)
        if emb:
            return emb
    if 'folder' in sources:
        folder = os.path.dirname(audio_path)
        base = os.path.splitext(os.path.basename(audio_path))[0]
        candidates = ['cover.jpg', 'cover.png', 'folder.jpg', 'folder.png',
                      'album.jpg', 'album.png', 'front.jpg', 'front.png', f'{base}.jpg', f'{base}.png']
        for name in candidates:
            p = os.path.join(folder, name)
            if os.path.exists(p):
                return p
    return None

def scan_folder(folder, edition='pro', exclude='', min_duration=0):
    result = []
    if not os.path.isdir(folder):
        return result
    exts = AUDIO_EXT_PRO if edition == 'pro' else AUDIO_EXT_LITE
    excl = [e.strip().lower() for e in (exclude or '').split(',') if e.strip()]
    for root, _, files in os.walk(folder):
        for f in sorted(files):
            if f.lower().endswith(exts):
                full = os.path.join(root, f)
                low = full.lower()
                if any(e in low for e in excl):
                    continue
                a, t = parse_filename(full)
                result.append({'path': full, 'title': t, 'artist': a, 'album': '', 'genre': '', 'duration': 0})
    return result

def read_tags(path):
    info = {'title': '', 'artist': '', 'album': '', 'genre': '', 'year': '', 'track': '', 'duration': 0}
    try:
        from mutagen import File as MutagenFile
        audio = MutagenFile(path)
        if audio is None:
            return info
        info['duration'] = int(audio.info.length) if getattr(audio, 'info', None) else 0
        tags = audio.tags
        if tags:
            def g(k):
                v = tags.get(k)
                if isinstance(v, list):
                    return str(v[0]) if v else ''
                return str(v) if v else ''
            info['title'] = g('TIT2') or g('title') or g('\xa9nam')
            info['artist'] = g('TPE1') or g('artist') or g('\xa9ART')
            info['album'] = g('TALB') or g('album') or g('\xa9alb')
            info['genre'] = g('TCON') or g('genre') or g('\xa9gen')
            info['year'] = g('TDRC') or g('date') or g('\xa9day')
            info['track'] = g('TRCK') or g('tracknumber') or g('trkn')
    except Exception:
        pass
    return info

# ================== LRC ==================
def load_lrc(path):
    if not path:
        return []
    base = os.path.splitext(path)[0]
    for ext in ('.lrc', '.LRC'):
        p = base + ext
        if os.path.exists(p):
            try:
                lines = []
                for line in open(p, encoding='utf-8', errors='ignore'):
                    m = re.match(r'\[(\d+):(\d+)(?:\.(\d+))?\](.*)', line)
                    if m:
                        t = int(m.group(1))*60 + int(m.group(2)) + (int(m.group(3)) / 100 if m.group(3) else 0)
                        lines.append((t, m.group(4).strip()))
                return sorted(lines)
            except Exception:
                return []
    return []

# ================== MPV ==================
class MpvEngine:
    def __init__(self):
        self.socket_path = os.path.join(tempfile.gettempdir(), f'mpv-wlc-{os.getpid()}.sock')
        self.process = None
        self.sock = None
        self.volume = 85
        self.current_file = None
        self.paused = True
        self.position = 0.0
        self.duration = 0.0
        self.eof_reached = False
        self.end_counter = 0
        self.connected = False
        self.available = shutil.which('mpv') is not None
        self._reader_running = False
        self.options_supported = set()
        self.eq_gains = [0]*5
        self.eq_freqs = EQ_FREQS['5']
        self._last_af = None
        self._prev_props = {}
        self.media_title = ''
        self.icy_title = ''
        self.icy_name = ''

    def probe_options(self):
        if not self.available:
            return
        try:
            out = subprocess.check_output(['mpv', '--list-options'], stderr=subprocess.DEVNULL, timeout=5).decode(errors='ignore')
            self.options_supported = set(out.split())
        except Exception:
            self.options_supported = set()

    def has_opt(self, name):
        return name in self.options_supported

    def build_af(self, s):
        filters = []
        if s.get('eq_enabled') and s.get('edition') == 'pro' or s.get('eq_enabled'):
            gains = s.get('eq_gains') or []
            freqs = EQ_FREQS.get(s.get('eq_bands', '5'), EQ_FREQS['5'])
            q = 1.0
            for f, g in zip(freqs, gains):
                g = float(g)
                if abs(g) > 0.01:
                    filters.append(f'equalizer=f={f}:t=q:w={q}:g={g}')
        if s.get('edition') == 'pro':
            if abs(float(s.get('preamp_db', 0))) > 0.01:
                filters.append(f"volume={float(s['preamp_db'])}dB")
            if s.get('limiter'):
                filters.append('alimiter=limit=0.95')
            if s.get('compressor'):
                filters.append('acompressor=threshold=0.125:ratio=4:attack=20:release=250')
            if abs(float(s.get('bass_boost', 0))) > 0.01:
                filters.append(f"bass=g={float(s['bass_boost'])}:f=100")
            if float(s.get('stereo_width', 0)) > 0.01:
                w = float(s['stereo_width'])
                filters.append(f'stereowiden=delay=20:feedback={0.3*w:.2f}:crossfeed={0.3*w:.2f}:drymix={0.8+0.2*(1-w):.2f}')
            if s.get('mono'):
                filters.append('pan=mono|c0=0.5*c0+0.5*c1')
            elif abs(float(s.get('balance', 0))) > 0.01:
                b = float(s['balance'])
                left = 1.0 - max(0.0, b)
                right = 1.0 + min(0.0, b)
                filters.append(f'pan=stereo|c0={left:.2f}*c0|c1={right:.2f}*c1')
            if s.get('crossfeed'):
                filters.append('crossfeed=strength=0.2:range=0.5')
            if s.get('reverb'):
                filters.append('aecho=0.8:0.9:40:0.4')
        if not filters:
            return ''
        return 'lavfi=[' + ','.join(filters) + ']'

    def connect(self):
        if self.connected:
            return True
        if not self.available:
            return False
        if not self.options_supported:
            self.probe_options()
        if os.path.exists(self.socket_path):
            try:
                os.remove(self.socket_path)
            except Exception:
                pass
        cmd = ['mpv', '--no-video', '--no-terminal', '--no-input-default-bindings', '--idle=yes', '--keep-open=no',
               f'--input-ipc-server={self.socket_path}', f'--volume={int(self.volume)}']
        try:
            _log = open('/tmp/mpv_wlc.log', 'a', buffering=1, encoding='utf-8', errors='ignore')
        except Exception:
            _log = subprocess.DEVNULL
        try:
            self.process = subprocess.Popen(cmd, stdout=_log, stderr=_log)
        except Exception:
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
            self._last_af = None
            self._prev_props = {}
            self._start_reader()
            for idx, prop in [(1, 'time-pos'), (2, 'duration'), (3, 'pause'), (4, 'eof-reached'), (5, 'media-title'), (6, 'metadata')]:
                self._send(['observe_property', idx, prop])
            return True
        except Exception:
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
                            elif ev == 'end-file' and msg.get('reason') == 'eof':
                                self.eof_reached = True
                                self.end_counter += 1
                            if 'request_id' in msg:
                                rid = msg.get('request_id')
                                data = msg.get('data')
                                if rid == 900 and data is not None:
                                    self.media_title = str(data).strip('\x00 \t\r\n')
                                elif rid == 901 and data is not None:
                                    self._parse_meta_dict(data)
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

    def _send_req(self, cmd, req_id):
        if not self.connected:
            return
        try:
            self.sock.sendall((json.dumps({'command': cmd, 'request_id': req_id}) + '\n').encode())
        except Exception:
            pass

    def _parse_meta_dict(self, d):
        if not isinstance(d, dict):
            return
        for k, v in d.items():
            kl = str(k).lower()
            if kl in ('icy-title', 'streamtitle', 'stream_title') and v:
                s = str(v).strip('\x00 \t\r\n')
                if s:
                    self.icy_title = s
            elif kl in ('icy-name', 'icy_name', 'icy-description') and v:
                s = str(v).strip('\x00 \t\r\n')
                if s and not self.icy_name:
                    self.icy_name = s

    def poll_media_meta(self):
        self._send_req(['get_property', 'media-title'], 900)
        self._send_req(['get_property', 'metadata'], 901)

    def set_prop(self, name, value):
        self._send(['set_property', name, value])

    def _mpv_log(self, msg):
        try:
            with open('/tmp/mpv_wlc.log', 'a', encoding='utf-8') as f:
                f.write(f"[{time.strftime('%H:%M:%S')}] ENGINE: {msg}\n")
        except Exception:
            pass

    def play(self, path, start=0.0):
        self._mpv_log(f"play request: path={path!r} connected={self.connected} available={self.available}")
        if not self.connect():
            self._mpv_log("connect() FAILED — mpv не запущено")
            return False
        # Даємо mpv час на ініціалізацію IPC (race condition fix)
        try:
            time.sleep(0.2)
        except Exception:
            pass
        self.position = start
        self.duration = 0.0
        self.eof_reached = False
        self.media_title = ''
        self.icy_title = ''
        self.current_file = path
        if start > 0.1:
            self._send(['loadfile', path, 'replace', -1, {'start': f'{start:.3f}'}])
        else:
            self._send(['loadfile', path, 'replace'])
        self._send(['set_property', 'pause', False])
        self.paused = False
        self._mpv_log(f"loadfile sent OK (connected={self.connected})")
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
        self.volume = max(0, min(100, int(round(float(vol)))))
        self._send(['set_property', 'volume', self.volume])

    def seek(self, pos):
        self._send(['seek', pos, 'absolute'])
        self.position = pos

    def set_af(self, af):
        try:
            af = af or ''
            if getattr(self, '_last_af', None) == af:
                return
            self.set_prop('af', af)
            self._last_af = af
        except Exception:
            pass

    def _set_prop_if_changed(self, name, value, force=False):
        try:
            if not hasattr(self, '_prev_props') or self._prev_props is None:
                self._prev_props = {}
            prev = self._prev_props.get(name, object())
            if not force and prev == value:
                return
            self.set_prop(name, value)
            self._prev_props[name] = value
        except Exception:
            pass

    def apply_settings(self, s):
        if not self.connected:
            return
        if not hasattr(self, '_prev_props') or self._prev_props is None:
            self._prev_props = {}
        if not hasattr(self, '_last_af'):
            self._last_af = None
        is_first = not bool(self._prev_props)

        # Гучність / mute / швидкість / тон
        self._set_prop_if_changed('volume', int(s.get('volume', 85)), force=is_first)
        self._set_prop_if_changed('mute', bool(s.get('muted', False)), force=is_first)
        self._set_prop_if_changed('speed', float(s.get('speed', 1.0)), force=is_first)
        self._set_prop_if_changed('audio-pitch-correction', bool(s.get('pitch_correction', True)), force=is_first)

        # Ланцюжок фільтрів af — ТІЛЬКИ коли він справді змінився
        try:
            af = self.build_af(s)
        except Exception:
            af = ''
        if is_first or af != self._last_af:
            self.set_prop('af', af)
            self._last_af = af

        # ReplayGain
        rg = s.get('replaygain', 'off')
        rg_val = rg if rg in ('track', 'album') else 'no'
        self._set_prop_if_changed('replaygain', rg_val, force=is_first)

        # Пристрій / формат / буфер — тільки при зміні (щоб не перезапускати аудіо-вихід)
        ad = s.get('audio_device') or 'auto'
        if ad != 'auto':
            self._set_prop_if_changed('audio-device', ad)
        sr = s.get('samplerate') or 'auto'
        if sr != 'auto':
            try:
                self._set_prop_if_changed('audio-samplerate', int(sr))
            except Exception:
                pass
        bd = s.get('bit_depth') or 'auto'
        if bd != 'auto':
            self._set_prop_if_changed('audio-format', bd)
        try:
            self._set_prop_if_changed('audio-buffer', float(s.get('buffer_sec', 0.2)))
        except Exception:
            pass
        gap = 'yes' if s.get('gapless', True) else 'no'
        self._set_prop_if_changed('gapless-audio', gap)
        cf = float(s.get('crossfade', 0))
        if self.has_opt('crossfade') and cf > 0:
            self._set_prop_if_changed('crossfade', cf)
        bp = bool(s.get('bit_perfect', False))
        if self.has_opt('audio-exclusive'):
            self._set_prop_if_changed('audio-exclusive', bp)

    def check_alive(self):
        if not self.available:
            return True
        # 1) процес живий?
        if self.process is not None and self.process.poll() is not None:
            self.connected = False
            return False
        # 2) socket відповідає?
        try:
            if self.sock is None:
                self.connected = False
                return False
            self.sock.settimeout(0.2)
            self.sock.sendall(b'{"command":["get_property","pid"]}\n')
            # читати відповідь не будемо — reader сам споживає;
            # достатньо, що sendall не кинув виняток
            return True
        except Exception:
            self.connected = False
            return False

    def try_reconnect(self):
        try:
            self.connected = False
            if self.sock:
                try: self.sock.close()
                except Exception: pass
                self.sock = None
            self._reader_running = False
            if self.process and self.process.poll() is None:
                try: self.process.terminate(); self.process.wait(timeout=1)
                except Exception:
                    try: self.process.kill()
                    except Exception: pass
            self.process = None
            self._last_key = None
            self._last_af = None
            self._prev_props = {}
            return self.connect()
        except Exception:
            return False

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

def list_audio_devices():
    devices = ['auto']
    try:
        out = subprocess.check_output(['mpv', '--audio-device=help'], stderr=subprocess.DEVNULL, timeout=5).decode(errors='ignore')
        for line in out.splitlines():
            line = line.strip()
            if line and not line.lower().startswith('list') and ':' not in line:
                devices.append(line)
    except Exception:
        pass
    try:
        out = subprocess.check_output(['pactl', 'list', 'short', 'sinks'], stderr=subprocess.DEVNULL, timeout=3).decode(errors='ignore')
        for line in out.splitlines():
            parts = line.split('\t')
            if len(parts) > 1:
                devices.append('pulse/' + parts[1])
    except Exception:
        pass
    seen = []
    for d in devices:
        if d not in seen:
            seen.append(d)
    return seen

# ================== WIDGETS ==================
class DragFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self._edge_margin = 8
        self.glass_mode = True
        self.is_main_panel = False
        self.bg_pixmap = None

    def paintEvent(self, event):
        if not self.glass_mode:
            super().paintEvent(event)
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = self.rect()
        path = QPainterPath()
        path.addRoundedRect(QRectF(r).adjusted(0.5, 0.5, -0.5, -0.5), 16, 16)
        p.setClipPath(path)
        if self.bg_pixmap is not None and not self.bg_pixmap.isNull():
            p.drawPixmap(r, self.bg_pixmap)
        else:
            p.fillRect(r, QColor("#151923"))
        p.setClipping(False)
        p.setPen(QPen(QColor(255, 255, 255, 46), 1.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(QRectF(r).adjusted(0.7, 0.7, -0.7, -0.7), 16, 16)

    def _edges_at(self, pos):
        edges = Qt.Edge(0)
        w, h = self.width(), self.height()
        m = self._edge_margin
        if pos.x() <= m: edges |= Qt.Edge.LeftEdge
        elif pos.x() >= w - m: edges |= Qt.Edge.RightEdge
        if pos.y() <= m: edges |= Qt.Edge.TopEdge
        elif pos.y() >= h - m: edges |= Qt.Edge.BottomEdge
        return edges

    def _update_cursor(self, pos):
        edges = self._edges_at(pos)
        if (edges & Qt.Edge.LeftEdge and edges & Qt.Edge.TopEdge) or (edges & Qt.Edge.RightEdge and edges & Qt.Edge.BottomEdge):
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        elif (edges & Qt.Edge.RightEdge and edges & Qt.Edge.TopEdge) or (edges & Qt.Edge.LeftEdge and edges & Qt.Edge.BottomEdge):
            self.setCursor(Qt.CursorShape.SizeBDiagCursor)
        elif edges & (Qt.Edge.LeftEdge | Qt.Edge.RightEdge):
            self.setCursor(Qt.CursorShape.SizeHorCursor)
        elif edges & (Qt.Edge.TopEdge | Qt.Edge.BottomEdge):
            self.setCursor(Qt.CursorShape.SizeVerCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def mouseMoveEvent(self, event):
        self._update_cursor(event.position().toPoint())
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position().toPoint()
            edges = self._edges_at(pos)
            wh = self.window().windowHandle()
            if wh is not None and edges != Qt.Edge(0):
                wh.startSystemResize(edges)
                return
            if wh is not None and pos.y() <= 48:
                wh.startSystemMove()
                return
        super().mousePressEvent(event)


class VisualizerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.mode = 'compact'
        self.is_playing = False
        self._phase = 0.0
        self._bars = [0.35] * 50
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(42)
        self.setMaximumHeight(48)
        self.animations = True
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)

    def set_mode(self, mode):
        if self.mode != mode:
            self.mode = mode
            if mode == 'extended':
                self.setMinimumHeight(110); self.setMaximumHeight(150)
                self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            else:
                self.setMinimumHeight(42); self.setMaximumHeight(48)
                self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            self._bars = [0.35] * self._bar_count()
            self.update()

    def set_playing(self, playing):
        self.is_playing = playing

    def set_animations(self, enabled):
        self.animations = enabled

    def _bar_count(self):
        return max(36, min(58, int(max(1, self.width()) / 13)))

    def _tick(self):
        if not self.animations:
            return
        self._phase += 0.14 if self.is_playing else 0.025
        n = self._bar_count()
        if len(self._bars) != n:
            self._bars = [0.35] * n
        for i in range(n):
            if self.is_playing:
                t = self._phase + i * 0.42
                wave = 0.52 + 0.30 * math.sin(t * 1.6 + i * 0.25) + 0.16 * math.sin(t * 3.1 - i * 0.14 + 0.9)
                val = max(0.22, min(0.96, wave))
            else:
                val = 0.36 + 0.05 * math.sin(i * 0.45 + self._phase)
            self._bars[i] += (val - self._bars[i]) * 0.30
        if self.isVisible():
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        if w <= 8 or h <= 8:
            return
        n = self._bar_count()
        if len(self._bars) != n:
            self._bars = [0.35] * n
        gap_ratio = 0.42
        bar_w = max(2.8, (w - (n - 1) * (w / n) * gap_ratio) / n)
        gap = (w - n * bar_w) / max(1, n - 1)
        base_y = h - 2.0
        max_h = h - 6.0
        min_h = max(8.0, h * 0.26)
        grad = QLinearGradient(0, base_y, 0, base_y - max_h)
        grad.setColorAt(0.0, QColor("#00d2ff"))
        grad.setColorAt(0.45, QColor("#7c5cff"))
        grad.setColorAt(0.78, QColor("#e040fb"))
        grad.setColorAt(1.0, QColor("#ff2a85"))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(grad))
        r = bar_w / 2.0
        for i in range(n):
            bh = min_h + (max_h - min_h) * self._bars[i]
            x = i * (bar_w + gap)
            y = base_y - bh
            p.drawRoundedRect(QRectF(x, y, bar_w, bh), r, r)



class CircularCover(QWidget):
    clicked = pyqtSignal()

    def __init__(self, size=180, parent=None):
        super().__init__(parent)
        self._diameter = size
        self.setFixedSize(size, size)
        self.pixmap = None
        self.current_image_path = None
        self.is_playing = False
        self.is_radio_mode = False
        self._pulse = 0.0
        self.animations = True
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(T('cover_tooltip'))
        self._pulse_timer = QTimer(self)
        self._pulse_timer.timeout.connect(self._pulse_tick)
        self._pulse_timer.start(50)

    def set_diameter(self, d):
        self._diameter = d
        self.setFixedSize(d, d)

    def _pulse_tick(self):
        if (self.is_playing or self.is_radio_mode) and self.animations:
            self._pulse += 0.14
            self.update()

    def set_playing(self, p):
        self.is_playing = p

    def set_animations(self, e):
        self.animations = e

    def set_radio_mode(self, flag):
        self.is_radio_mode = bool(flag)
        self.update()

    def set_image(self, image_path):
        self.current_image_path = image_path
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
        margin = 4
        cr = QRectF(margin, margin, rect.width() - 2 * margin, rect.height() - 2 * margin)

        path = QPainterPath()
        path.addEllipse(cr)
        p.setClipPath(path)

        if self.is_radio_mode:
            bg = QRadialGradient(cr.center(), cr.width() / 1.35)
            bg.setColorAt(0.0, QColor("#23293d"))
            bg.setColorAt(1.0, QColor("#10131d"))
            p.fillRect(rect, bg)
            n = 9
            m = cr.width() * 0.17
            usable = cr.width() - 2 * m
            bw = usable / (n * 1.55)
            gap = (usable - n * bw) / max(1, n - 1)
            base_y = cr.bottom() - cr.height() * 0.20
            max_h = cr.height() * 0.50
            grad = QLinearGradient(0, base_y, 0, base_y - max_h)
            grad.setColorAt(0.0, QColor("#00d2ff"))
            grad.setColorAt(0.55, QColor("#8b5cf6"))
            grad.setColorAt(1.0, QColor("#ff2a85"))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(grad))
            for i in range(n):
                if self.is_playing:
                    v = 0.25 + 0.48 * abs(math.sin(self._pulse * 1.7 + i * 0.75)) + 0.22 * abs(math.sin(self._pulse * 2.8 - i * 0.45 + 1.1))
                    v = max(0.18, min(0.96, v))
                else:
                    v = 0.20 + 0.08 * math.sin(i * 0.6 + self._pulse * 0.6)
                bh = max(6.0, max_h * v)
                bx = cr.left() + m + i * (bw + gap)
                p.drawRoundedRect(QRectF(bx, base_y - bh, bw, bh), bw / 2.0, bw / 2.0)
        elif self.pixmap and not self.pixmap.isNull():
            s = self.pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            p.drawPixmap(-(s.width() - self.width()) // 2, -(s.height() - self.height()) // 2, s)
        else:
            bg = QRadialGradient(cr.center(), cr.width() / 1.5)
            bg.setColorAt(0.0, QColor("#242a3a"))
            bg.setColorAt(0.6, QColor("#181c28"))
            bg.setColorAt(1.0, QColor("#10131c"))
            p.fillRect(rect, bg)
            # чиста музична іконка замість хаосу точок
            p.setPen(QPen(QColor(255, 255, 255, 90), 3.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            cx, cy = cr.center().x(), cr.center().y()
            p.setBrush(QColor(255, 255, 255, 70))
            p.drawEllipse(QPointF(cx - cr.width() * 0.12, cy + cr.height() * 0.14), 8, 6)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawLine(QPointF(cx - cr.width() * 0.07, cy + cr.height() * 0.14), QPointF(cx - cr.width() * 0.07, cy - cr.height() * 0.15))
            p.drawLine(QPointF(cx - cr.width() * 0.07, cy - cr.height() * 0.15), QPointF(cx + cr.width() * 0.15, cy - cr.height() * 0.08))

        p.setClipping(False)
        p.setPen(QPen(QColor(255, 255, 255, 65), 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(cr)



class GradientSlider(QSlider):
    seek_requested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.setFixedHeight(20)
        self.setRange(0, 1000)
        self.setValue(0)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _value_from_x(self, x):
        w = self.width()
        margin = 8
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
        bh = 3.2
        margin = 8
        usable = max(1, w - margin * 2)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 58))
        p.drawRoundedRect(QRectF(margin, cy - bh / 2, usable, bh), 1.6, 1.6)
        ratio = (self.value() - self.minimum()) / max(1, (self.maximum() - self.minimum()))
        fw = usable * ratio
        if fw > 1:
            g = QLinearGradient(margin, 0, margin + fw, 0)
            g.setColorAt(0.0, QColor("#00d2ff"))
            g.setColorAt(0.55, QColor("#7c5cff"))
            g.setColorAt(1.0, QColor("#ff2a85"))
            p.setBrush(QBrush(g))
            p.drawRoundedRect(QRectF(margin, cy - bh / 2, fw, bh), 1.6, 1.6)
        tx = max(margin, min(w - margin, margin + fw))
        # легке світіння
        glow = QRadialGradient(tx, cy, 9)
        glow.setColorAt(0.0, QColor(255, 42, 133, 140))
        glow.setColorAt(1.0, QColor(255, 42, 133, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(glow))
        p.drawEllipse(QPointF(tx, cy), 9, 9)
        # сам повзунок
        p.setBrush(QColor("#ffffff"))
        p.setPen(QPen(QColor(255, 42, 133, 180), 1.2))
        p.drawEllipse(QPointF(tx, cy), 4.2, 4.2)



class CircleButton(QPushButton):
    def __init__(self, icon_type="", size=46, role="normal", parent=None):
        super().__init__(parent)
        self.icon_type = icon_type
        self.role = role
        self.setFixedSize(size, size)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFlat(True)
        self.setStyleSheet("background: transparent; border: none; padding: 0;")

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w / 2.0, h / 2.0
        r = min(w, h) / 2.0 - 1.5
        is_accent = (self.role == 'accent')
        is_pressed = self.isDown()
        is_hover = self.underMouse()
        is_filled = str(self.icon_type).endswith('_filled')

        if is_accent:
            glow_r = r + (8 if is_hover else 6)
            glow = QRadialGradient(cx, cy + 1.5, glow_r * 1.45)
            glow.setColorAt(0.0, QColor(255, 42, 133, 105 if is_hover else 75))
            glow.setColorAt(0.65, QColor(255, 42, 133, 24))
            glow.setColorAt(1.0, QColor(255, 42, 133, 0))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(glow))
            p.drawEllipse(QPointF(cx, cy + 1), glow_r, glow_r)

        grad = QLinearGradient(cx - r, cy - r, cx + r, cy + r)
        if is_accent:
            if is_pressed:
                grad.setColorAt(0.0, QColor("#d4196d"))
                grad.setColorAt(1.0, QColor("#ff2a85"))
            elif is_hover:
                grad.setColorAt(0.0, QColor("#ff4da6"))
                grad.setColorAt(1.0, QColor("#ff1f7d"))
            else:
                grad.setColorAt(0.0, QColor("#ff3d98"))
                grad.setColorAt(0.55, QColor("#ff267e"))
                grad.setColorAt(1.0, QColor("#e0146f"))
            fg = QColor("#ffffff")
            border = QColor(255, 255, 255, 48)
        else:
            bg_top = QColor(255, 255, 255, 34 if is_hover else 22)
            bg_bot = QColor(255, 255, 255, 14 if is_hover else 8)
            if is_pressed:
                bg_top = QColor(255, 255, 255, 48)
                bg_bot = QColor(255, 255, 255, 24)
            grad.setColorAt(0.0, bg_top)
            grad.setColorAt(1.0, bg_bot)
            border = QColor(255, 255, 255, 42 if is_hover else 26)
            fg = QColor("#ff2a85") if is_filled else QColor("#eef2f8")

        p.setPen(QPen(border, 1.1))
        p.setBrush(QBrush(grad))
        p.drawEllipse(QPointF(cx, cy), r, r)

        p.setPen(QPen(fg, 2.1 if w < 38 else 2.4,
                      Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(fg)
        it = self.icon_type

        if it == "pause":
            p.setPen(Qt.PenStyle.NoPen)
            bw = max(3.0, r * 0.22)
            bh = r * 0.78
            p.drawRoundedRect(QRectF(cx - bw * 1.4, cy - bh / 2, bw, bh), 1.4, 1.4)
            p.drawRoundedRect(QRectF(cx + bw * 0.4, cy - bh / 2, bw, bh), 1.4, 1.4)
        elif it == "play":
            p.setPen(Qt.PenStyle.NoPen)
            s = r * 0.34
            p.drawPolygon(QPolygonF([
                QPointF(cx - s * 0.7, cy - s * 1.15),
                QPointF(cx + s * 1.3, cy),
                QPointF(cx - s * 0.7, cy + s * 1.15),
            ]))
        elif it == "next":
            p.setPen(Qt.PenStyle.NoPen)
            s = r * 0.28
            p.drawPolygon(QPolygonF([
                QPointF(cx - s * 1.4, cy - s),
                QPointF(cx + s * 0.1, cy),
                QPointF(cx - s * 1.4, cy + s),
            ]))
            p.drawRoundedRect(QRectF(cx + s * 0.55, cy - s, max(2.0, s * 0.4), s * 2), 0.8, 0.8)
        elif it == "prev":
            p.setPen(Qt.PenStyle.NoPen)
            s = r * 0.28
            p.drawRoundedRect(QRectF(cx - s * 0.95, cy - s, max(2.0, s * 0.4), s * 2), 0.8, 0.8)
            p.drawPolygon(QPolygonF([
                QPointF(cx + s * 1.4, cy - s),
                QPointF(cx - s * 0.1, cy),
                QPointF(cx + s * 1.4, cy + s),
            ]))
        elif it == "menu":
            for dy in (-r * 0.28, 0, r * 0.28):
                p.drawLine(QPointF(cx - r * 0.34, cy + dy), QPointF(cx + r * 0.34, cy + dy))
        elif it == "min":
            p.drawLine(QPointF(cx - r * 0.32, cy), QPointF(cx + r * 0.32, cy))
        elif it == "close":
            d = r * 0.28
            p.drawLine(QPointF(cx - d, cy - d), QPointF(cx + d, cy + d))
            p.drawLine(QPointF(cx - d, cy + d), QPointF(cx + d, cy - d))
        elif it == "plus":
            d = r * 0.32
            p.drawLine(QPointF(cx - d, cy), QPointF(cx + d, cy))
            p.drawLine(QPointF(cx, cy - d), QPointF(cx, cy + d))
        elif it == "folder":
            d = r * 0.40
            path = QPainterPath()
            path.moveTo(cx - d, cy - d * 0.55)
            path.lineTo(cx - d * 0.15, cy - d * 0.55)
            path.lineTo(cx + d * 0.1, cy - d * 0.85)
            path.lineTo(cx + d, cy - d * 0.85)
            path.lineTo(cx + d, cy + d * 0.75)
            path.lineTo(cx - d, cy + d * 0.75)
            path.closeSubpath()
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
        elif it == "gear":
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(cx, cy), r * 0.20, r * 0.20)
            for k in range(8):
                a = k * math.pi / 4
                p.drawLine(
                    QPointF(cx + math.cos(a) * r * 0.25, cy + math.sin(a) * r * 0.25),
                    QPointF(cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42)
                )
        elif it == "sliders":
            for dx, dy_off in [(-r * 0.28, -r * 0.12), (0, r * 0.10), (r * 0.28, -r * 0.04)]:
                p.drawLine(QPointF(cx + dx, cy - r * 0.36), QPointF(cx + dx, cy + r * 0.36))
                p.setBrush(fg)
                p.setPen(Qt.PenStyle.NoPen)
                p.drawEllipse(QPointF(cx + dx, cy + dy_off), 2.0, 2.0)
                p.setPen(QPen(fg, 2.1 if w < 38 else 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.setBrush(Qt.BrushStyle.NoBrush)
        elif it == "vol":
            p.setBrush(Qt.BrushStyle.NoBrush)
            s = r * 0.30
            p.drawLine(QPointF(cx - s * 1.2, cy - s * 0.45), QPointF(cx - s * 0.55, cy - s * 0.45))
            p.drawLine(QPointF(cx - s * 0.55, cy - s * 0.45), QPointF(cx + s * 0.15, cy - s))
            p.drawLine(QPointF(cx + s * 0.15, cy - s), QPointF(cx + s * 0.15, cy + s))
            p.drawLine(QPointF(cx + s * 0.15, cy + s), QPointF(cx - s * 0.55, cy + s * 0.45))
            p.drawLine(QPointF(cx - s * 0.55, cy + s * 0.45), QPointF(cx - s * 1.2, cy + s * 0.45))
            p.drawLine(QPointF(cx - s * 1.2, cy + s * 0.45), QPointF(cx - s * 1.2, cy - s * 0.45))
            for rr in (r * 0.26, r * 0.44):
                path = QPainterPath()
                path.arcMoveTo(QRectF(cx + r * 0.06 - rr, cy - rr, rr * 2, rr * 2), -55)
                path.arcTo(QRectF(cx + r * 0.06 - rr, cy - rr, rr * 2, rr * 2), -55, 110)
                p.drawPath(path)
        elif it == "collapse_r":
            p.drawLine(QPointF(cx - r * 0.10, cy - r * 0.28), QPointF(cx + r * 0.22, cy))
            p.drawLine(QPointF(cx - r * 0.10, cy + r * 0.28), QPointF(cx + r * 0.22, cy))
        elif it == "lyrics":
            s = r * 0.30
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(fg)
            p.drawEllipse(QPointF(cx - s * 1.15, cy + s * 0.85), s * 0.58, s * 0.45)
            p.setPen(QPen(fg, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawLine(QPointF(cx - s * 0.68, cy + s * 0.85), QPointF(cx - s * 0.68, cy - s * 0.90))
            p.drawLine(QPointF(cx - s * 0.68, cy - s * 0.90), QPointF(cx + s * 0.12, cy - s * 0.42))
            p.drawLine(QPointF(cx + s * 0.35, cy - s * 0.30), QPointF(cx + s * 1.30, cy - s * 0.30))
            p.drawLine(QPointF(cx + s * 0.35, cy + s * 0.08), QPointF(cx + s * 1.30, cy + s * 0.08))
            p.drawLine(QPointF(cx + s * 0.35, cy + s * 0.46), QPointF(cx + s * 1.00, cy + s * 0.46))
        elif it in ("star", "star_filled"):
            path = QPainterPath()
            outer = r * 0.48
            inner = outer * 0.44
            for i in range(5):
                a = -math.pi / 2 + i * 2 * math.pi / 5
                x = cx + math.cos(a) * outer
                y = cy + math.sin(a) * outer
                if i == 0: path.moveTo(x, y)
                else: path.lineTo(x, y)
                a2 = a + math.pi / 5
                path.lineTo(cx + math.cos(a2) * inner, cy + math.sin(a2) * inner)
            path.closeSubpath()
            if it == "star_filled":
                p.setBrush(fg)
                p.setPen(QPen(fg, 1.0))
            else:
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(fg, 2.1))
            p.drawPath(path)
        elif it in ("heart", "heart_filled"):
            s = r * 0.44
            path = QPainterPath()
            path.moveTo(cx, cy + s * 0.85)
            path.cubicTo(cx - s * 1.7, cy - s * 0.15, cx - s * 1.45, cy - s * 1.35, cx, cy - s * 0.45)
            path.cubicTo(cx + s * 1.45, cy - s * 1.35, cx + s * 1.7, cy - s * 0.15, cx, cy + s * 0.85)
            path.closeSubpath()
            if it == "heart_filled":
                p.setBrush(fg)
                p.setPen(QPen(fg, 1.0))
            else:
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(fg, 2.1))
            p.drawPath(path)
        elif it == "copy":
            p.setBrush(Qt.BrushStyle.NoBrush)
            s = r * 0.34
            p.drawRoundedRect(QRectF(cx - s * 1.2, cy - s * 1.1, s * 1.4, s * 1.8), 1.4, 1.4)
            p.drawRoundedRect(QRectF(cx - s * 0.2, cy - s * 0.4, s * 1.4, s * 1.8), 1.4, 1.4)
        elif it == "checkmark":
            p.setBrush(Qt.BrushStyle.NoBrush)
            s = r * 0.36
            p.drawLine(QPointF(cx - s, cy + s * 0.1), QPointF(cx - s * 0.25, cy + s * 0.8))
            p.drawLine(QPointF(cx - s * 0.25, cy + s * 0.8), QPointF(cx + s * 1.1, cy - s * 0.8))
        elif it in ("expand", "collapse"):
            s = r * 0.38
            if it == "expand":
                p.drawLine(QPointF(cx - s * 0.3, cy), QPointF(cx - s, cy))
                p.drawLine(QPointF(cx - s, cy), QPointF(cx - s * 0.7, cy - s * 0.3))
                p.drawLine(QPointF(cx - s, cy), QPointF(cx - s * 0.7, cy + s * 0.3))
                p.drawLine(QPointF(cx + s * 0.3, cy), QPointF(cx + s, cy))
                p.drawLine(QPointF(cx + s, cy), QPointF(cx + s * 0.7, cy - s * 0.3))
                p.drawLine(QPointF(cx + s, cy), QPointF(cx + s * 0.7, cy + s * 0.3))
            else:
                p.drawLine(QPointF(cx - s, cy), QPointF(cx - s * 0.3, cy))
                p.drawLine(QPointF(cx - s * 0.3, cy), QPointF(cx - s * 0.6, cy - s * 0.3))
                p.drawLine(QPointF(cx - s * 0.3, cy), QPointF(cx - s * 0.6, cy + s * 0.3))
                p.drawLine(QPointF(cx + s, cy), QPointF(cx + s * 0.3, cy))
                p.drawLine(QPointF(cx + s * 0.3, cy), QPointF(cx + s * 0.6, cy - s * 0.3))
                p.drawLine(QPointF(cx + s * 0.3, cy), QPointF(cx + s * 0.6, cy + s * 0.3))
        elif it == "square":
            s = r * 0.30
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(cx - s, cy - s, s * 2, s * 2), 2.0, 2.0)
        elif it in ("radio", "radio_filled"):
            dot_r = r * 0.15 if it == "radio_filled" else r * 0.12
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(fg)
            p.drawEllipse(QPointF(cx, cy), dot_r, dot_r)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(fg, 2.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for rr in (r * 0.34, r * 0.58):
                pa = QPainterPath()
                pa.arcMoveTo(QRectF(cx - rr, cy - rr, rr * 2, rr * 2), 135)
                pa.arcTo(QRectF(cx - rr, cy - rr, rr * 2, rr * 2), 135, 90)
                p.drawPath(pa)
                pb = QPainterPath()
                pb.arcMoveTo(QRectF(cx - rr, cy - rr, rr * 2, rr * 2), -45)
                pb.arcTo(QRectF(cx - rr, cy - rr, rr * 2, rr * 2), -45, 90)
                p.drawPath(pb)



class TrackRow(QWidget):
    clicked = pyqtSignal(int)
    delete_requested = pyqtSignal(int)
    favorite_toggled = pyqtSignal(int)

    def __init__(self, index, title, artist, active=False, playing=True, parent=None, show_star=False, star=False):
        super().__init__(parent)
        self.index = index
        self.title = title
        self.artist = artist
        self.active = active
        self.playing = playing
        self.show_star = show_star
        self.star = star
        self.setFixedHeight(62)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(T('track_tooltip'))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position().toPoint()
            if self.show_star and self.width() - 72 <= pos.x() <= self.width() - 42:
                self.favorite_toggled.emit(self.index)
                return
            self.clicked.emit(self.index)
        elif event.button() == Qt.MouseButton.RightButton:
            self.delete_requested.emit(self.index)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        card = QRectF(0, 2, w, h - 4)
        if self.active:
            p.setPen(QPen(QColor(100, 205, 240, 130), 1.2))
            p.setBrush(QColor(58, 140, 185, 108))
            p.drawRoundedRect(card, 10, 10)
        else:
            p.setPen(QPen(QColor(255, 255, 255, 20), 1.0))
            p.setBrush(QColor(255, 255, 255, 12))
            p.drawRoundedRect(card, 10, 10)
        # назва
        p.setFont(QFont("Ubuntu", 11, QFont.Weight.Medium if self.active else QFont.Weight.Normal))
        p.setPen(QColor("#ffffff"))
        p.drawText(int(14), int(h / 2 - 5), self.title)
        # виконавець
        p.setFont(QFont("Ubuntu", 9))
        p.setPen(QColor(THEME['text_secondary']))
        p.drawText(int(14), int(h / 2 + 14), self.artist)
        # зірочка
        if self.show_star:
            p.setPen(QPen(QColor("#ff2a85"), 1.5))
            p.setBrush(QColor("#ff2a85") if self.star else Qt.BrushStyle.NoBrush)
            sx, sy = w - 54, h / 2.0
            path = QPainterPath()
            for i in range(5):
                a = -math.pi / 2 + i * 2 * math.pi / 5
                x = sx + math.cos(a) * 6.2
                y = sy + math.sin(a) * 6.2
                if i == 0: path.moveTo(x, y)
                else: path.lineTo(x, y)
                a2 = a + math.pi / 5
                path.lineTo(sx + math.cos(a2) * 2.7, sy + math.sin(a2) * 2.7)
            path.closeSubpath()
            p.drawPath(path)
        # кнопка play/пауза праворуч
        cx, cy = w - 20, h / 2.0
        if self.active and self.playing:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#ffffff"))
            p.drawRoundedRect(QRectF(cx - 4.0, cy - 5.0, 2.6, 10.0), 1.0, 1.0)
            p.drawRoundedRect(QRectF(cx + 1.4, cy - 5.0, 2.6, 10.0), 1.0, 1.0)
        else:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#d7deea"))
            p.drawPolygon(QPolygonF([
                QPointF(cx - 2.5, cy - 4.8),
                QPointF(cx + 4.5, cy),
                QPointF(cx - 2.5, cy + 4.8),
            ]))



def style_dialog():
    t = THEME
    return f"""
        QDialog {{ background: {t['dialog_bg']}; border-radius: 0px; }}
        QLabel {{ color: {t['text_primary']}; font: 11px 'Ubuntu'; background: transparent; }}
        QLineEdit, QSpinBox, QDoubleSpinBox, QTimeEdit {{
            background: {t['combo_bg']}; color: {t['combo_text']}; border: 1px solid {t['sep']};
            border-radius: 0px; padding: 4px 6px; font: 11px 'Ubuntu';
        }}
        QComboBox {{
            background: {t['combo_bg']}; color: {t['combo_text']}; border: 1px solid {t['sep']};
            border-radius: 0px; padding: 4px 8px; font: 11px 'Ubuntu';
        }}
        QComboBox::drop-down {{ border: none; }}
        QComboBox QAbstractItemView {{ background: {t['combo_bg']}; color: {t['combo_text']}; selection-background-color: {ACCENT[0]}; border: 1px solid {t['sep']}; }}
        QPushButton {{ background: {t['btn_bg']}; color: {t['btn_fg']}; border: none; border-radius: 0px; padding: 6px 12px; font: 11px 'Ubuntu'; }}
        QPushButton:hover {{ background: {ACCENT[0]}; color: #ffffff; }}
        QPushButton:disabled {{ color: {t['text_dim']}; background: {t['panel_alt']}; }}
        QCheckBox {{ color: {t['text_primary']}; font: 11px 'Ubuntu'; }}
        QScrollArea {{ background: transparent; border: none; }}
        QWidget#settingsContent {{ background: transparent; }}
        QScrollBar:vertical {{ width: 6px; background: transparent; }}
        QScrollBar::handle:vertical {{ background: {t['scroll_handle']}; border-radius: 3px; }}
    """

def style_eq_slider():
    t = THEME
    return f"""
        QSlider::groove:horizontal {{ height: 4px; background: {t['slider_track']}; border-radius: 0px; }}
        QSlider::sub-page:horizontal {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT[0]}, stop:1 {ACCENT[2]}); border-radius: 0px; }}
        QSlider::handle:horizontal {{ background: {ACCENT[2]}; width: 10px; height: 14px; margin: -5px 0; border-radius: 0px; }}
    """

# ================== SETTINGS DIALOG ==================
class SettingsDialog(QDialog):
    language_changed = pyqtSignal(str)
    theme_changed = pyqtSignal(str)
    settings_changed = pyqtSignal()
    reset_requested = pyqtSignal()
    save_requested = pyqtSignal()
    edition_changed = pyqtSignal(str)
    action_requested = pyqtSignal(str)

    def __init__(self, engine, settings, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.s = settings
        self.setMinimumSize(720, 620)
        try:
            self.resize(int(settings.get('settings_w', 920)), int(settings.get('settings_h', 880)))
        except Exception:
            self.resize(920, 880)
        self.setSizeGripEnabled(True)
        self.setWindowTitle(T('settings'))
        self.setStyleSheet(style_dialog())
        self._build()

        self._eq_debounce_timer = QTimer(self)
        self._eq_debounce_timer.setSingleShot(True)
        self._eq_debounce_timer.setInterval(220)
        self._eq_debounce_timer.timeout.connect(lambda: self.settings_changed.emit())

    def _build(self):
        # clear existing layout
        old = self.layout()
        if old is not None:
            while old.count():
                item = old.takeAt(0)
                w = item.widget()
                if w is not None:
                    w.deleteLater()
        self.setStyleSheet(style_dialog())
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 14, 14, 12)
        root.setSpacing(8)
        title = QLabel(T('settings'))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color: {THEME['text_secondary']}; font: 10px 'Ubuntu'; letter-spacing: 1.5px;")
        root.addWidget(title)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content.setObjectName("settingsContent")
        self.content_layout = QVBoxLayout(content)
        self.content_layout.setContentsMargins(4, 4, 8, 4)
        self.content_layout.setSpacing(6)
        scroll.setWidget(content)
        root.addWidget(scroll, 1)
        self._section_layout = None
        self._build_sections()
        self.content_layout.addStretch()
        # bottom buttons
        btn_row = QHBoxLayout()
        self.btn_reset = QPushButton(T('reset_all'))
        self.btn_reset.clicked.connect(lambda: self.reset_requested.emit())
        self.btn_save = QPushButton(T('save'))
        self.btn_save.clicked.connect(self._on_save)
        self.btn_close = QPushButton(T('close'))
        self.btn_close.clicked.connect(self.close)
        btn_row.addWidget(self.btn_reset)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_save)
        btn_row.addWidget(self.btn_close)
        root.addLayout(btn_row)

    def _section(self, title):
        header = QPushButton("▼  " + title)
        header.setCheckable(True)
        header.setChecked(True)
        header.setCursor(Qt.CursorShape.PointingHandCursor)
        header.setStyleSheet(f"""
            QPushButton {{
                text-align: left;
                background: {THEME['panel_alt']};
                color: {THEME['text_primary']};
                border: none;
                border-radius: 6px;
                padding: 8px 10px;
                font: 600 11px 'Ubuntu';
                letter-spacing: 1.2px;
                margin-top: 6px;
            }}
            QPushButton:hover {{ background: {THEME['btn_bg']}; }}
        """)
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(10, 4, 0, 4)
        container_layout.setSpacing(5)
        def _toggle(checked, h=header, c=container, t=title):
            h.setText(("▼  " if checked else "▶  ") + t)
            c.setVisible(checked)
        header.toggled.connect(_toggle)
        self.content_layout.addWidget(header)
        self.content_layout.addWidget(container)
        self._section_layout = container_layout

    def _row(self, label, widget, tag=None, reason=None):
        row = QHBoxLayout()
        row.setSpacing(8)
        lbl = QLabel(label)
        if reason:
            lbl.setText(f"{label} — {T('unavailable')}: {reason}")
            lbl.setStyleSheet(f"color: {THEME['text_dim']}; font: 10px 'Ubuntu';")
            lbl.setWordWrap(True)
        lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        row.addWidget(lbl, 1)
        if reason:
            row.addWidget(QLabel("—"), 0)
        else:
            row.addWidget(widget, 0)
        target = getattr(self, '_section_layout', None) or self.content_layout
        target.addLayout(row)

    def _combo(self, key, options, default=None, tag=None, reason=None, callback=None):
        cb = QComboBox()
        for val, text in options:
            cb.addItem(text, val)
        cur = self.s.get(key, default)
        idx = cb.findData(cur)
        if idx >= 0: cb.setCurrentIndex(idx)
        def on_change(i):
            val = cb.itemData(i)
            self.s[key] = val
            if callback: callback(val)
            self.settings_changed.emit()
        cb.currentIndexChanged.connect(on_change)
        self._row(key_label(key), cb, tag, reason)
        return cb

    def _check(self, key, tag=None, reason=None, callback=None):
        cb = QCheckBox()
        cb.setChecked(bool(self.s.get(key, False)))
        def on_change(state):
            self.s[key] = bool(state)
            if callback: callback(bool(state))
            self.settings_changed.emit()
        cb.stateChanged.connect(on_change)
        self._row(key_label(key), cb, tag, reason)
        return cb

    def _spin(self, key, mn, mx, step=1, suffix='', tag=None, reason=None):
        sp = QSpinBox(); sp.setRange(mn, mx); sp.setSingleStep(step); sp.setSuffix(suffix)
        try: sp.setValue(int(self.s.get(key, mn)))
        except Exception: sp.setValue(mn)
        sp.valueChanged.connect(lambda v: (self.s.__setitem__(key, int(v)), self.settings_changed.emit()))
        self._row(key_label(key), sp, tag, reason)
        return sp

    def _dspin(self, key, mn, mx, step=0.1, decimals=1, suffix='', tag=None, reason=None):
        sp = QDoubleSpinBox(); sp.setRange(mn, mx); sp.setSingleStep(step); sp.setDecimals(decimals); sp.setSuffix(suffix)
        try: sp.setValue(float(self.s.get(key, 0.0)))
        except Exception: sp.setValue(0.0)
        sp.valueChanged.connect(lambda v: (self.s.__setitem__(key, float(v)), self.settings_changed.emit()))
        self._row(key_label(key), sp, tag, reason)
        return sp

    def _build_sections(self):
        pro = True
        # 1 Playback
        self._section("1. Відтворення")
        self._check('gapless', 'Lite', callback=lambda v: None)
        self._spin('crossfade', 0, 12, 1, ' с', 'Lite')
        self._check('smooth_pause', 'Lite', reason='потребує DSP-рушія для плавного затухання')
        self._check('autoplay_next', 'Lite')
        self._combo('after_queue', [('stop','Зупинити'),('repeat','Повторювати'),('loop','Зациклити')], 'stop', 'Lite')
        self._combo('seek_step', [(5,'5 с'),(10,'10 с'),(15,'15 с'),(30,'30 с')], 10, 'Lite')
        self._spin('sleep_timer', 0, 240, 5, ' хв', 'Lite')
        self._check('alarm_enabled', 'Pro')
        # alarm time row
        te = QTimeEdit(); te.setDisplayFormat("HH:mm")
        try: te.setTime(QTime.fromString(self.s.get('alarm_time','07:00'), "HH:mm"))
        except Exception: te.setTime(QTime(7,0))
        te.timeChanged.connect(lambda t: (self.s.__setitem__('alarm_time', t.toString("HH:mm")), self.settings_changed.emit()))
        self._row('alarm_time', te, 'Pro')
        self._check('shuffle', 'Lite')
        self._combo('repeat', [('off','Вимкнено'),('one','Один'),('all','Усі')], 'off', 'Lite')
        self._dspin('speed', 0.25, 4.0, 0.05, 2, 'x', 'Pro')
        self._check('pitch_correction', 'Pro')
        self._check('ab_repeat', 'Pro')
        self._check('automix', 'Pro', reason='AutoMix потребує аналізу аудіопотоку в реальному часі')
        # 2 Sound
        self._section("2. Звук")
        self._check('eq_enabled', 'Lite')
        def _on_bands(val):
            n = len(EQ_FREQS.get(val, EQ_FREQS['5']))
            old = list(self.s.get('eq_gains') or [])
            if len(old) < n:
                old = old + [0] * (n - len(old))
            else:
                old = old[:n]
            self.s['eq_gains'] = old
            QTimer.singleShot(0, self._build)
        self._combo('eq_bands', [('5','5 смуг'),('10','10 смуг'),('15','15 смуг'),('32','32 смуги')], '5', 'Pro (5 у Lite)', callback=_on_bands)
        def _on_preset(val):
            preset = EQ_PRESET_5.get(val)
            if not preset:
                return
            n = len(EQ_FREQS.get(self.s.get('eq_bands', '5'), EQ_FREQS['5']))
            base = list(preset)
            if n <= len(base):
                new_g = base[:n]
            else:
                new_g = []
                for i in range(n):
                    pos = i * (len(base) - 1) / max(1, n - 1)
                    i0 = int(pos); i1 = min(len(base) - 1, i0 + 1); frac = pos - i0
                    new_g.append(int(round(base[i0] * (1 - frac) + base[i1] * frac)))
            self.s['eq_gains'] = new_g
            QTimer.singleShot(0, self._build)
        self._combo('eq_preset', [(k,k) for k in EQ_PRESET_5.keys()], 'Flat', 'Lite', callback=_on_preset)
        self._row('EQ слайдери', QLabel('редагуйте у секції EQ нижче'), 'Lite')
        self._row('Параметричний EQ', QLabel('—'), 'Pro', reason='потрібен параметричний DSP-рушій (не реалізовано в mpv IPC)')
        self._dspin('preamp_db', -12, 12, 0.5, 1, ' dB', 'Pro')
        self._check('limiter', 'Pro')
        self._check('compressor', 'Pro')
        self._dspin('bass_boost', 0, 12, 0.5, 1, ' dB', 'Pro')
        self._dspin('stereo_width', 0, 1, 0.05, 2, '', 'Pro')
        self._dspin('balance', -1, 1, 0.05, 2, '', 'Pro')
        self._check('mono', 'Pro')
        self._check('crossfeed', 'Pro')
        self._check('reverb', 'Pro')
        self._combo('replaygain', [('off','Вимкнено'),('track','Трек'),('album','Альбом')], 'off', 'Pro')
        self._combo('volume_limit', [(100,'100%'),(90,'90%'),(80,'80%'),(70,'70%')], 100, 'Lite')
        self._combo('audio_device', [('auto','auto')] + [(d,d) for d in list_audio_devices() if d!='auto'], 'auto', 'Pro')
        self._combo('samplerate', [('auto','auto'),('44100','44100'),('48000','48000'),('96000','96000'),('192000','192000')], 'auto', 'Pro')
        self._combo('bit_depth', [('auto','auto'),('s16','s16'),('s32','s32'),('float','float')], 'auto', 'Pro')
        self._dspin('buffer_sec', 0.05, 2.0, 0.05, 2, ' с', 'Pro')
        self._check('bit_perfect', 'Pro', reason='залежить від ЦАП та драйвера; вмикається audio-exclusive')
        # EQ editor
        self._build_eq_editor(pro)
        # 3 Library
        self._section("3. Бібліотека")
        self._row('Папки', QLabel('; '.join(self.s.get('library_folders', []))[:60]), 'Lite')
        btn_folders = QPushButton('Змінити папки...')
        btn_folders.clicked.connect(lambda: self.action_requested.emit('folders'))
        self._row('Керування папками', btn_folders, 'Lite')
        le = QLineEdit(self.s.get('library_exclude',''))
        le.textChanged.connect(lambda t: (self.s.__setitem__('library_exclude', t), self.settings_changed.emit()))
        self._row('Виключення (через кому)', le, 'Pro')
        self._spin('min_duration', 0, 600, 5, ' с', 'Pro')
        self._check('auto_scan', 'Lite')
        self._combo('sort_rule', [('title','Назва'),('artist','Виконавець'),('album','Альбом'),('duration','Тривалість')], 'title', 'Lite')
        btn_rescan = QPushButton('Пересканувати')
        btn_rescan.clicked.connect(lambda: self.action_requested.emit('rescan'))
        self._row('Сканування', btn_rescan, 'Lite')
        # 4 Interface
        self._section("4. Інтерфейс")
        self._combo('theme', [('glass',T('theme_glass')),('auto',T('theme_auto')),('dark',T('theme_dark')),('light',T('theme_light'))], 'glass', 'Lite', callback=lambda v: self.theme_changed.emit(v))
        self._combo('accent', [(k,k) for k in ACCENT_PRESETS], 'orange', 'Lite')
        self._combo('font_size', [('small','Малий'),('medium','Середній'),('large','Великий')], 'medium', 'Lite')
        self._combo('layout', [('auto','Авто'),('compact','Компактний'),('extended','Розширений')], 'auto', 'Lite')
        self._combo('cover_style', [('circle','Кругла'),('square','Квадратна')], 'circle', 'Lite')
        self._check('animations', 'Lite')
        self._check('tabs', 'Pro', reason='вкладки не передбачені макетом цього плеєра')
        # 5 Controls
        self._section("5. Керування")
        self._check('gestures', 'Lite', reason='жести доступні на сенсорних платформах')
        self._check('headset_buttons', 'Pro', reason='десктоп Linux не має інтеграції кнопок гарнітури')
        self._check('hotkeys', 'Lite')
        self._combo('double_click', [('play','Play/Pause'),('next','Наступний'),('none','Нічого')], 'play', 'Lite')
        # 6 Devices
        self._section("6. Пристрої")
        self._check('autoplay_on_connect', 'Pro', reason='потрібен моніторинг підключення пристроїв (udev/BlueZ)')
        self._check('pause_on_disconnect', 'Pro', reason='потрібен моніторинг підключення пристроїв')
        self._check('bluetooth_profiles', 'Pro', reason='потрібен демон BlueZ та профілі')
        # 7 Lyrics/covers
        self._section("7. Тексти й обкладинки")
        self._combo('lyrics_sources', [('local','Локальні .lrc'),('embedded','Вбудовані'),('online','Онлайн')], 'local', 'Lite')
        le_cov = QLineEdit(self.s.get('cover_sources','embedded,folder,online'))
        le_cov.textChanged.connect(lambda t: (self.s.__setitem__('cover_sources', t), self.settings_changed.emit()))
        self._row('Джерела обкладинок', le_cov, 'Lite')
        self._check('cache_covers', 'Lite')
        self._check('wifi_only', 'Pro', reason='десктоп не визначає тип мережі Wi-Fi')
        # 8 Notifications
        self._section("8. Сповіщення та віджети")
        self._check('notifications', 'Lite')
        self._check('widget', 'Pro', reason='віджети доступні лише на мобільних платформах')
        # 9 Data
        self._section("9. Дані")
        for label, action in [('Резервна копія','backup'),('Відновлення','restore'),('Очистити кеш','clear_cache'),('Плейлисти...','playlists'),('Редактор тегів','tags'),('Пошук дублікатів','duplicates')]:
            btn = QPushButton(label)
            btn.clicked.connect(lambda checked=False, a=action: self.action_requested.emit(a))
            tag = 'Lite' if action in ('backup','restore','clear_cache','playlists') else 'Pro'
            self._row(label, btn, tag)
        # 10 Privacy
        self._section("10. Приватність")
        self._check('stats_enabled', 'Pro')
        self._check('network_enabled', 'Lite')
        # 11 Accessibility
        self._section("11. Доступність")
        self._check('high_contrast', 'Lite')
        self._check('large_elements', 'Lite')
        self._check('screen_reader', 'Lite', reason='Qt Accessibility частково; залежить від AT-SPI')
        self._check('reduce_motion', 'Lite')
        # 12 Language
        self._section("12. Мова")
        self._combo('language', [(k,v) for k,v in LANG_NAMES.items()], 'uk', 'Lite', callback=lambda v: (set_language(v), self.language_changed.emit(v)))
        # Info
        self._section("Про програму")
        self._row('Версія', QLabel(APP_VERSION), 'Lite')
        self._row('GitHub', QLabel(GITHUB_URL), 'Lite')

    def _emit_eq_now(self):
        try:
            if hasattr(self, '_eq_debounce_timer'):
                self._eq_debounce_timer.stop()
            self.settings_changed.emit()
        except Exception:
            pass

    def _build_eq_editor(self, pro):
        bands = self.s.get('eq_bands', '5') if pro else '5'
        freqs = EQ_FREQS.get(bands, EQ_FREQS['5'])
        gains = list(self.s.get('eq_gains') or [])
        if len(gains) != len(freqs):
            gains = (gains + [0] * len(freqs))[:len(freqs)]
            self.s['eq_gains'] = gains
        grid_w = QWidget()
        grid = QGridLayout(grid_w)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(4)
        cols = 1 if len(freqs) <= 10 else 2
        rows = len(freqs) // cols if cols > 1 else len(freqs)
        for i, f in enumerate(freqs):
            r = i % max(1, rows)
            c = i // max(1, rows) if cols > 1 else 0
            cell = QHBoxLayout()
            lbl = QLabel(f"{f if f < 1000 else f/1000:.1f}{'Hz' if f < 1000 else 'kHz'}")
            lbl.setFixedWidth(52)
            sl = QSlider(Qt.Orientation.Horizontal)
            sl.setRange(-12, 12)
            sl.setValue(int(round(float(gains[i]))))
            sl.setStyleSheet(style_eq_slider())
            val_lbl = QLabel(f"{sl.value():+d} dB")
            val_lbl.setFixedWidth(48)
            def on_val(v, idx=i, vl=val_lbl):
                self.s['eq_gains'][idx] = int(v)
                vl.setText(f"{v:+d} dB")
                if hasattr(self, '_eq_debounce_timer'):
                    self._eq_debounce_timer.start()
                else:
                    self.settings_changed.emit()
            sl.valueChanged.connect(on_val)
            sl.sliderReleased.connect(self._emit_eq_now)
            cell.addWidget(lbl); cell.addWidget(sl, 1); cell.addWidget(val_lbl)
            cont = QWidget(); cont.setLayout(cell)
            grid.addWidget(cont, r, c)
        target = getattr(self, '_section_layout', None) or self.content_layout
        target.addWidget(grid_w)
        row = QHBoxLayout()
        btn_save_preset = QPushButton('Зберегти пресет...')
        btn_save_preset.clicked.connect(self._save_custom_preset)
        btn_del_preset = QPushButton('Видалити пресет')
        btn_del_preset.clicked.connect(self._delete_custom_preset)
        row.addWidget(btn_save_preset); row.addWidget(btn_del_preset); row.addStretch()
        target.addLayout(row)
        if self.s.get('eq_custom_presets'):
            cb = QComboBox()
            cb.addItem('— власні —', '')
            for name in self.s['eq_custom_presets'].keys():
                cb.addItem(name, name)
            def load_custom(idx):
                name = cb.itemData(idx)
                if name and name in self.s['eq_custom_presets']:
                    g = self.s['eq_custom_presets'][name]
                    self.s['eq_gains'] = (g + [0] * len(freqs))[:len(freqs)]
                    self._emit_eq_now()
                    QTimer.singleShot(0, self._build)
            cb.currentIndexChanged.connect(load_custom)
            self._row('Власні пресети', cb, 'Pro')


    def _save_custom_preset(self):
        name, ok = QInputDialog.getText(self, 'Пресет', 'Назва пресету:')
        if ok and name.strip():
            self.s.setdefault('eq_custom_presets', {})[name.strip()] = list(self.s.get('eq_gains', []))
            self.settings_changed.emit()
            self._build()

    def _delete_custom_preset(self):
        names = list(self.s.get('eq_custom_presets', {}).keys())
        if not names:
            return
        name, ok = QInputDialog.getItem(self, 'Видалити', 'Пресет:', names, 0, False)
        if ok and name in self.s.get('eq_custom_presets', {}):
            del self.s['eq_custom_presets'][name]
            self.settings_changed.emit()
            self._build()

    def _on_save(self):
        self.save_requested.emit()
        self._emit_eq_now() if hasattr(self, '_emit_eq_now') else self.settings_changed.emit()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        try:
            self.s['settings_w'] = int(self.width())
            self.s['settings_h'] = int(self.height())
        except Exception:
            pass

def key_label(key):
    labels = {
        'edition':'Версія', 'gapless':'Gapless', 'crossfade':'Crossfade', 'smooth_pause':'Плавна пауза',
        'autoplay_next':'Автопродовження', 'after_queue':'Після черги', 'seek_step':'Крок перемотки',
        'sleep_timer':'Таймер сну', 'alarm_enabled':'Будильник', 'alarm_time':'Час будильника',
        'shuffle':'Shuffle', 'repeat':'Repeat', 'speed':'Швидкість', 'pitch_correction':'Корекція тону',
        'ab_repeat':'Повтор A–B', 'automix':'AutoMix', 'eq_enabled':'EQ увімкнено', 'eq_bands':'Смуги EQ',
        'eq_preset':'Пресет EQ', 'preamp_db':'Преамп', 'limiter':'Лімітер', 'compressor':'Компресор',
        'bass_boost':'Підсилення басу', 'stereo_width':'Стереоширина', 'balance':'Баланс', 'mono':'Моно',
        'crossfeed':'Crossfeed', 'reverb':'Реверберація', 'replaygain':'ReplayGain', 'volume_limit':'Ліміт гучності',
        'audio_device':'Вихідний пристрій', 'samplerate':'Ресемплінг', 'bit_depth':'Розрядність',
        'buffer_sec':'Буфер', 'bit_perfect':'Bit-perfect', 'library_exclude':'Виключення', 'min_duration':'Мін. тривалість',
        'auto_scan':'Автосканування', 'sort_rule':'Сортування', 'theme':'Тема', 'accent':'Акцент',
        'font_size':'Розмір шрифту', 'layout':'Макет', 'cover_style':'Стиль обкладинки', 'animations':'Анімації',
        'tabs':'Вкладки', 'gestures':'Жести', 'headset_buttons':'Кнопки гарнітури', 'hotkeys':'Гарячі клавіші',
        'double_click':'Подвійний клік', 'autoplay_on_connect':'Автозапуск при підключенні',
        'pause_on_disconnect':'Пауза при відключенні', 'bluetooth_profiles':'Профілі Bluetooth',
        'lyrics_sources':'Джерела текстів', 'cover_sources':'Джерела обкладинок', 'cache_covers':'Кеш обкладинок',
        'wifi_only':'Тільки Wi-Fi', 'notifications':'Сповіщення', 'widget':'Віджет', 'stats_enabled':'Статистика',
        'network_enabled':'Мережеві функції', 'high_contrast':'Високий контраст', 'large_elements':'Великі елементи',
        'screen_reader':'Screen reader', 'reduce_motion':'Зменшення руху', 'language':'Мова',
    }
    return labels.get(key, key)

# ================== MAIN WINDOW ==================
class MusicPlayerWindow(QMainWindow):
    cover_ready = pyqtSignal(str, str)

    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings if settings is not None else load_settings()
        self.lang = self.settings.get('language', 'uk')
        self.theme_setting = self.settings.get('theme', 'glass')
        if self.theme_setting == 'liquid':
            self.theme_setting = 'glass'
        set_language(self.lang)
        set_theme(resolve_theme(self.theme_setting))
        set_accent(self.settings.get('accent', 'orange'))

        self.setWindowTitle(APP_NAME)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self.playlist_data = []
        self.library = []
        self.display_tracks = []
        self.rows = []
        self.current_index = 0
        self.is_playing = False
        self.current_time_sec = 0.0
        self.total_time_sec = 0.0
        self.current_audio_file = None
        self.last_dir = self.settings.get('last_dir', os.path.expanduser('~/Music'))
        self._settings_dialog = None
        self.sidebar_visible = bool(self.settings.get('sidebar_visible', False))
        self._seen_end_counter = 0
        self._track_end_scheduled = False
        self._last_auto_next = 0.0
        self._prev_volume = int(self.settings.get('prev_volume', self.settings.get('volume', 85))) or 85
        self._resolved_theme_now = resolve_theme(self.theme_setting)
        self._is_extended = False
        self._responsive_busy = False
        self._a_point = None
        self._b_point = None
        self._lyrics_window = None
        self._lyrics_lines = []
        self._last_notified_track = None
        self._sleep_deadline = 0
        self._alarm_checked_min = -1

        # cleanup: вбити сиріт mpv від попередніх запусків
        try:
            import subprocess as _sp, glob as _gl
            _out = _sp.check_output(
                ['pgrep', '-af', 'mpv.*--input-ipc-server=/tmp/mpv-wlc-'],
                stderr=_sp.DEVNULL).decode(errors='ignore')
            for _line in _out.splitlines():
                _p = _line.split(None, 1)
                if _p:
                    try: os.kill(int(_p[0]), 15)
                    except Exception: pass
            for _s in _gl.glob('/tmp/mpv-wlc-*.sock'):
                try: os.remove(_s)
                except Exception: pass
        except Exception:
            pass

        self.engine = MpvEngine()
        self.engine.set_volume(self.settings.get('volume', 85))
        self.engine.apply_settings(self.settings)

        self.cover_ready.connect(self.on_cover_ready)

        self._load_initial_playlist()
        self.radio_stations = RADIO_STATIONS
        self.init_ui()
        # після init_ui — примусово показувати «Черга»
# btn_copy force-connect removed
        try:
            _idx = self.view_combo.findData('queue')
            if _idx >= 0:
                self.view_combo.blockSignals(True)
                self.view_combo.setCurrentIndex(_idx)
                self.view_combo.blockSignals(False)
            self.refresh_display()
        except Exception:
            pass
        self.update_ui_for_track()

        # FIX: initialize current_audio_file and play icon; do not autoplay first track
        self.select_track(self.current_index, autoplay=False)

        self.resize(430, 700)
        self.setMinimumSize(380, 580)

        self.ui_timer = QTimer(self)
        self.ui_timer.timeout.connect(self.tick_ui)
        self.ui_timer.start(250)

        self.theme_poll = QTimer(self)
        self.theme_poll.timeout.connect(self.poll_system_theme)
        self.theme_poll.start(1500)

        self._settings_apply_timer = QTimer(self)
        self._settings_apply_timer.setSingleShot(True)
        self._settings_apply_timer.setInterval(180)
        self._settings_apply_timer.timeout.connect(self._apply_all_settings_now)

        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.setInterval(600)
        self._save_timer.timeout.connect(lambda: self.save_state(include_position=True))

        # оновлення "Зараз грає" для радіо (ICY)
        self.radio_info_timer = QTimer(self)
        self.radio_info_timer.timeout.connect(self._update_radio_info)
        self.radio_info_timer.start(1000)

        # sync стану сердечка з поточним треком
        self._btn_sync_timer = QTimer(self)
        self._btn_sync_timer.timeout.connect(self._sync_track_buttons)
        self._btn_sync_timer.start(350)
        QTimer.singleShot(200, self._update_track_buttons)

        # Watchdog: якщо mpv розірвався — перепідключитись і продовжити
        self._wd_last_pos = 0.0
        self._wd_last_time = time.time()
        self._wd_reconnect_at = 0.0
        self.mpv_watchdog = QTimer(self)
        self.mpv_watchdog.timeout.connect(self._mpv_watchdog)
        self.mpv_watchdog.start(1500)

        # При старті — перевірити дублі у library_folders і поправити
        try:
            _lf = self.settings.get('library_folders', [])
            _ded = self._dedupe_folders(_lf)
            if _ded != _lf:
                self.settings['library_folders'] = _ded
                save_settings(self.settings)
        except Exception:
            pass

        QTimer.singleShot(80, self.apply_saved_position)
        QTimer.singleShot(120, self.apply_responsive_mode)

        QShortcut(QKeySequence("Ctrl+O"), self, self.add_files)
        QShortcut(QKeySequence("Ctrl+Shift+O"), self, self.add_folder)
        QShortcut(QKeySequence("Ctrl+R"), self, self.rescan_library)
        QShortcut(QKeySequence("Ctrl+E"), self, self.open_settings)
        QShortcut(QKeySequence("Ctrl+B"), self, self.toggle_sidebar)
        QShortcut(QKeySequence("Ctrl+F"), self, lambda: self.search_edit.setFocus())
        QShortcut(QKeySequence("Ctrl+C"), self, self.copy_current_path)
        QShortcut(QKeySequence("Ctrl+Shift+F"), self, self.show_queue_view)
        QShortcut(QKeySequence("Escape"), self, self.close)

    def _dedupe_tracks(self, tracks):
        seen = set(); out = []
        for t in tracks:
            p = t.get('path')
            if not p: continue
            try: rp = os.path.realpath(p)
            except Exception: rp = p
            if rp in seen: continue
            seen.add(rp); out.append(t)
        return out

    def _dedupe_folders(self, folders):
        seen = set(); out = []
        for f in folders or []:
            try: rp = os.path.realpath(os.path.expanduser(f))
            except Exception: rp = f
            if rp in seen: continue
            seen.add(rp); out.append(f)
        return out

    def _load_initial_playlist(self):
        folders = self._dedupe_folders(self.settings.get('library_folders') or [os.path.expanduser('~/Music')])
        self.library = []
        for _f in folders:
            _f = os.path.expanduser(_f)
            self.library.extend(scan_folder(_f, 'pro',
                                            self.settings.get('library_exclude',''),
                                            self.settings.get('min_duration',0)))
        self.library = self._dedupe_tracks(self.library)
        saved = self.settings.get('playlist', [])
        if saved:
            valid = []
            for t in saved:
                p = t.get('path')
                if p and os.path.exists(p):
                    a, ti = parse_filename(p)
                    valid.append({'path': p, 'title': ti, 'artist': a, 'album': t.get('album',''), 'genre': t.get('genre',''), 'duration': 0})
            if valid:
                valid = self._dedupe_tracks(valid)
                self.playlist_data = valid
                self.current_index = min(max(0, self.settings.get('current_index', 0)), len(valid)-1)
                return
        if self.library:
            self.playlist_data = [dict(t) for t in self.library]
            self.current_index = 0
        elif not saved or not any(t.get('path') and os.path.exists(t['path']) for t in (saved or [])):
            # повторна спроба — можливо, шлях з Ukrainian локалі
            _alt = [os.path.expanduser('~/Музика'), os.path.expanduser('~/Music')]
            for _af in _alt:
                if os.path.isdir(_af):
                    _found = scan_folder(_af, 'pro',
                                         self.settings.get('library_exclude', ''),
                                         self.settings.get('min_duration', 0))
                    if _found:
                        self.library = self._dedupe_tracks(_found)
                        self.playlist_data = [dict(t) for t in self.library]
                        self.current_index = 0
                        break
        if not self.playlist_data:
            self.playlist_data = [{'path': None, 'title': "Low Life", 'artist': "Future · The Weeknd", 'album': '', 'genre': '', 'duration': 0}]
            self.current_index = 0

    def _save_current_view(self):
        try:
            self.settings['current_view'] = self.view_combo.currentData() or 'queue'
        except Exception:
            pass

    def init_ui(self):
        central = QWidget(); central.setStyleSheet("background: transparent;")
        self.setCentralWidget(central)
        self.root_layout = QHBoxLayout(central)
        self.root_layout.setContentsMargins(4, 4, 4, 4); self.root_layout.setSpacing(14)

        self.left_panel = DragFrame()
        self.left_panel.setMinimumWidth(360)
        self.left_panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.left_layout = QVBoxLayout(self.left_panel)
        self.left_layout.setContentsMargins(22, 16, 22, 20); self.left_layout.setSpacing(10)

        top_bar = QHBoxLayout(); top_bar.setSpacing(4)
        self.lbl_header = QLabel()
        self.lbl_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_header.setTextFormat(Qt.TextFormat.RichText)
        self.lbl_header.setText(
            f'<span style="color:#ffffff; font-weight:700;">WLC Player</span> '
            f'<span style="color:#ff2a85; font-weight:700;">1.0.1</span>'
        )
        self.lbl_header.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

        # Ліва група: медіа та додатки
        self.btn_lyrics = CircleButton("lyrics", 30)
        self.btn_lyrics.setToolTip("Текст пісні")
        self.btn_lyrics.clicked.connect(self.toggle_lyrics_window)

        self.btn_favs = CircleButton("star", 30)
        self.btn_favs.setToolTip(T('favorites_tooltip'))
        self.btn_favs.clicked.connect(self.toggle_favorites_view)

        self.btn_radio = CircleButton("radio", 30)
        self.btn_radio.setToolTip("Радіо")
        self.btn_radio.clicked.connect(self.toggle_radio_view)

        self.btn_settings = CircleButton("gear", 30)
        self.btn_settings.setToolTip(T('settings_tooltip'))
        self.btn_settings.clicked.connect(self.open_settings)

        self.btn_menu = CircleButton("menu", 30)
        self.btn_menu.setToolTip(T('playlist_tooltip'))
        self.btn_menu.clicked.connect(self.toggle_sidebar)

        # Права група: керування вікном
        self.btn_min = CircleButton("min", 30)
        self.btn_min.setToolTip(T('min_tooltip'))
        self.btn_min.clicked.connect(self.showMinimized)

        self.btn_extend = CircleButton("expand", 30)
        self.btn_extend.setToolTip(T('extend_tooltip'))
        self.btn_extend.clicked.connect(self.toggle_extended_mode)

        self.btn_close = CircleButton("close", 30)
        self.btn_close.setToolTip(T('close_tooltip'))
        self.btn_close.clicked.connect(self.close)

        # Розкладка: [5 кнопок] --stretch-- [WLC Player 1.0.1] --stretch-- [3 кнопки вікна]
        top_bar.addWidget(self.btn_lyrics)
        top_bar.addWidget(self.btn_favs)
        top_bar.addWidget(self.btn_radio)
        top_bar.addWidget(self.btn_settings)
        top_bar.addWidget(self.btn_menu)
        top_bar.addStretch(1)
        top_bar.addWidget(self.lbl_header)
        top_bar.addStretch(1)
        top_bar.addWidget(self.btn_min)
        top_bar.addWidget(self.btn_extend)
        top_bar.addWidget(self.btn_close)
        self.left_layout.addLayout(top_bar)

        self.hero_widget = QWidget(); self.hero_widget.setStyleSheet("background: transparent;")
        self.hero_layout = QBoxLayout(QBoxLayout.Direction.TopToBottom, self.hero_widget)
        self.hero_layout.setContentsMargins(0, 8, 0, 4); self.hero_layout.setSpacing(14)
        self.big_cover = CircularCover(180); self.big_cover.clicked.connect(self.add_files)

        self.title_block = QWidget(); self.title_block.setStyleSheet("background: transparent;")
        self.title_block_layout = QVBoxLayout(self.title_block); self.title_block_layout.setContentsMargins(0,0,0,0); self.title_block_layout.setSpacing(2)
        self.lbl_title = QLabel("Low Life")
        self.lbl_album = QLabel("")
        self.lbl_artist = QLabel("Future · The Weeknd")
        self.btn_fav = QPushButton("☆")
        self.btn_fav.setFixedSize(30, 30)
        self.btn_fav.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_fav.setStyleSheet("background: transparent; border: none; font: 20px 'Ubuntu';")
        self.btn_fav.clicked.connect(self.toggle_favorite)
        title_row = QHBoxLayout(); title_row.setContentsMargins(0,0,0,0); title_row.setSpacing(6)
        title_row.addWidget(self.lbl_title); title_row.addWidget(self.btn_fav); title_row.addStretch()
        self.title_block_layout.addStretch()
        self.title_block_layout.addLayout(title_row)
        self.title_block_layout.addWidget(self.lbl_album)
        self.title_block_layout.addWidget(self.lbl_artist)
        self.title_block_layout.addStretch()

        self.hero_layout.addWidget(self.big_cover, 0, Qt.AlignmentFlag.AlignCenter)
        self.hero_layout.addWidget(self.title_block, 1)
        self.left_layout.addWidget(self.hero_widget)

        self.visualizer = VisualizerWidget()
        self.left_layout.addWidget(self.visualizer)

        prog_row = QHBoxLayout(); prog_row.setSpacing(10)
        self.lbl_cur = QLabel("0:00"); self.lbl_tot = QLabel("0:00")
        self.lbl_cur.setFixedWidth(36); self.lbl_tot.setFixedWidth(36)
        self.lbl_tot.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.slider = GradientSlider(); self.slider.seek_requested.connect(self.seek_audio)
        prog_row.addWidget(self.lbl_cur); prog_row.addWidget(self.slider, 1); prog_row.addWidget(self.lbl_tot)
        self.left_layout.addLayout(prog_row)

        self.bottom_bar = QBoxLayout(QBoxLayout.Direction.LeftToRight); self.bottom_bar.setSpacing(14)
        self.vol_widget = QWidget(); self.vol_widget.setStyleSheet("background: transparent;")
        vol_l = QHBoxLayout(self.vol_widget); vol_l.setContentsMargins(0,0,0,0); vol_l.setSpacing(8)
        self.btn_vol = CircleButton("vol", 30, role="dim"); self.btn_vol.setToolTip(T('vol_tooltip')); self.btn_vol.clicked.connect(self.toggle_mute)
        self.vol_slider = GradientSlider(); self.vol_slider.setRange(0, 100); self.vol_slider.setValue(int(self.settings.get('volume', 85)))
        self.vol_slider.valueChanged.connect(self.on_volume_changed); self.vol_slider.seek_requested.connect(self.vol_slider.setValue)
        self.lbl_vol_pct = QLabel(f"{int(self.settings.get('volume',85))}%"); self.lbl_vol_pct.setFixedWidth(38)
        self.lbl_vol_pct.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        vol_l.addWidget(self.btn_vol); vol_l.addWidget(self.vol_slider, 1); vol_l.addWidget(self.lbl_vol_pct)

        self.controls_widget = QWidget(); self.controls_widget.setStyleSheet("background: transparent;")
        ctrl_l = QHBoxLayout(self.controls_widget); ctrl_l.setContentsMargins(0,0,0,0); ctrl_l.setSpacing(18)
        self.btn_prev = CircleButton("prev", 46); self.btn_prev.clicked.connect(self.prev_track)
        self.btn_play = CircleButton("play", 60, role="accent"); self.btn_play.clicked.connect(self.toggle_play)
        self.btn_next = CircleButton("next", 46); self.btn_next.clicked.connect(self.next_track)
        self.btn_fav_track = CircleButton("heart", 38)
        self.btn_fav_track.setToolTip("Додати в улюблене")
        self.btn_fav_track.clicked.connect(self.toggle_current_favorite)
# btn_copy removed
        ctrl_l.addWidget(self.btn_prev); ctrl_l.addWidget(self.btn_play); ctrl_l.addWidget(self.btn_next)
        ctrl_l.addSpacing(6)
        ctrl_l.addWidget(self.btn_fav_track)
        self.bottom_bar.addWidget(self.vol_widget, 1); self.bottom_bar.addWidget(self.controls_widget, 0, Qt.AlignmentFlag.AlignCenter)
        self.bottom_card = QFrame()
        self.bottom_card.setObjectName("bottomCard")
        self.bottom_card.setStyleSheet("""
            QFrame#bottomCard {
                background: rgba(22, 26, 38, 0.58);
                border: 1px solid rgba(255, 255, 255, 0.14);
                border-radius: 14px;
            }
        """)
        bottom_card_layout = QVBoxLayout(self.bottom_card)
        bottom_card_layout.setContentsMargins(14, 8, 14, 8)
        bottom_card_layout.setSpacing(0)
        bottom_card_layout.addLayout(self.bottom_bar)
        self.left_layout.addWidget(self.bottom_card)
        self.root_layout.addWidget(self.left_panel, 1)

        # RIGHT PANEL
        self.right_panel = DragFrame(); self.right_panel.setFixedWidth(360)
        rl = QVBoxLayout(self.right_panel); rl.setContentsMargins(18, 16, 12, 16); rl.setSpacing(8)
        pl_header = QHBoxLayout()
        self.lbl_playlist = QLabel(T('playlist'))
        self.playlist_combo = QComboBox()
        self.playlist_combo.setFixedWidth(110)
        self._refresh_playlist_combo()
        self.playlist_combo.currentIndexChanged.connect(self._switch_playlist)
        self.btn_add = CircleButton("plus", 34); self.btn_add.clicked.connect(self.add_files); self.btn_add.setToolTip(T('add_files_tooltip'))
        self.btn_folder = CircleButton("folder", 34); self.btn_folder.clicked.connect(self.add_folder); self.btn_folder.setToolTip(T('add_folder_tooltip'))
        self.btn_collapse = CircleButton("collapse_r", 28); self.btn_collapse.clicked.connect(self.toggle_sidebar)
        pl_header.addWidget(self.lbl_playlist); pl_header.addWidget(self.playlist_combo, 1); pl_header.addWidget(self.btn_add); pl_header.addWidget(self.btn_folder); pl_header.addWidget(self.btn_collapse)
        rl.addLayout(pl_header)

        filter_row = QHBoxLayout(); filter_row.setSpacing(6)
        self.search_edit = QLineEdit(); self.search_edit.setPlaceholderText("Пошук...")
        self.search_edit.textChanged.connect(self.refresh_display)
        self.view_combo = QComboBox()
        self.view_combo.addItem("Черга", "queue")
        self.view_combo.addItem("Бібліотека", "library")
        self.view_combo.addItem("Улюблене", "favorites")
        self.view_combo.addItem("Альбоми", "albums")
        self.view_combo.addItem("Виконавці", "artists")
        self.view_combo.addItem("Жанри", "genres")
        self.view_combo.addItem("Радіо", "radio")
        self.view_combo.addItem("Папки", "folders")
        def _on_view_change():
            self._save_current_view()
            self.refresh_display()
        self.view_combo.currentIndexChanged.connect(_on_view_change)
        self.sort_combo = QComboBox()
        self.sort_combo.addItem("Назва", "title"); self.sort_combo.addItem("Виконавець", "artist"); self.sort_combo.addItem("Альбом", "album")
        self.sort_combo.currentIndexChanged.connect(self.refresh_display)
        filter_row.addWidget(self.search_edit, 1); filter_row.addWidget(self.view_combo); filter_row.addWidget(self.sort_combo)
        rl.addLayout(filter_row)

        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True); self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.list_w = QWidget(); self.list_l = QVBoxLayout(self.list_w)
        self.list_l.setContentsMargins(0,0,4,0); self.list_l.setSpacing(4); self.list_l.addStretch()
        self.scroll.setWidget(self.list_w); rl.addWidget(self.scroll)
        self.root_layout.addWidget(self.right_panel, 0)
        self.right_panel.setVisible(False)

        self.rebuild_playlist()
        try:
            self.refresh_display()
        except Exception:
            pass
        self.apply_theme_to_ui()

    # ============ RESPONSIVE ============
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if not self._responsive_busy:
            QTimer.singleShot(30, self.apply_responsive_mode)
    def apply_responsive_mode(self):
        if self._responsive_busy: return
        self._responsive_busy = True
        try:
            extended = self.width() >= EXTENDED_BREAKPOINT
            self._is_extended = extended
            if extended:
                self.hero_layout.setDirection(QBoxLayout.Direction.LeftToRight)
                self.big_cover.set_diameter(176)
                self.visualizer.set_mode('extended')
                self.bottom_bar.setDirection(QBoxLayout.Direction.LeftToRight)
                self.vol_widget.setMaximumWidth(260)
                self.right_panel.setVisible(bool(self.sidebar_visible))
                self.btn_play.setFixedSize(66,66); self.btn_prev.setFixedSize(50,50); self.btn_next.setFixedSize(50,50)
            else:
                self.hero_layout.setDirection(QBoxLayout.Direction.TopToBottom)
                self.big_cover.set_diameter(190 if self.height() >= 660 else 160)
                self.visualizer.set_mode('compact')
                self.bottom_bar.setDirection(QBoxLayout.Direction.TopToBottom)
                self.vol_widget.setMaximumWidth(16777215)
                self.right_panel.setVisible(False)
                self.btn_play.setFixedSize(60,60); self.btn_prev.setFixedSize(46,46); self.btn_next.setFixedSize(46,46)
            self.left_layout.setSpacing(14 if extended else 8)
            if hasattr(self, 'btn_extend'):
                self.btn_extend.icon_type = "collapse" if extended else "expand"
                self.btn_extend.setToolTip(T('collapse_tooltip') if extended else T('extend_tooltip'))
                self.btn_extend.update()
            self.apply_theme_to_ui()
        finally:
            self._responsive_busy = False

    # ============ THEME ============
    def panel_style(self, alt=False):
        if THEME is THEMES.get('glass'):
            return "DragFrame { background: transparent; border: none; }"
        t = THEME
        bg = t['panel_alt'] if alt else t['panel']
        return f"DragFrame {{ background: {bg}; border-radius: 0px; border: 1px solid {t['border']}; }}"

    def _refresh_glass_bg(self):
        try:
            is_glass = (THEME is THEMES.get('glass'))
            self.left_panel.glass_mode = is_glass
            self.left_panel.is_main_panel = True
            self.right_panel.glass_mode = is_glass
            self.right_panel.is_main_panel = False
            if not is_glass:
                self.left_panel.bg_pixmap = None
                self.right_panel.bg_pixmap = None
                return

            w = max(self.left_panel.width(), 500)
            h = max(self.left_panel.height(), 500)
            base = QPixmap(w, h)
            base.fill(QColor("#151923"))
            bp = QPainter(base)
            bp.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            img_path = getattr(self.big_cover, 'current_image_path', None)
            if not img_path and self.playlist_data and self.current_index < len(self.playlist_data):
                pth = self.playlist_data[self.current_index].get('path')
                if pth and os.path.exists(pth):
                    try:
                        img_path = find_local_album_art(pth, self.settings.get('cover_sources', 'embedded,folder,online'))
                    except Exception:
                        img_path = None
            if img_path and os.path.exists(img_path):
                img = QImage(img_path)
                if not img.isNull():
                    small = img.scaled(42, 42, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                       Qt.TransformationMode.SmoothTransformation)
                    blurred = small.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                           Qt.TransformationMode.SmoothTransformation)
                    bp.setOpacity(0.85)
                    bp.drawPixmap(0, 0, blurred)
                    bp.setOpacity(1.0)
                    # м'яке затемнення + теплий/темний градієнт внизу (як на фото 2)
                    ov = QLinearGradient(0, 0, 0, h)
                    ov.setColorAt(0.0, QColor(18, 20, 30, 90))
                    ov.setColorAt(0.55, QColor(16, 19, 28, 110))
                    ov.setColorAt(1.0, QColor(10, 12, 18, 165))
                    bp.fillRect(0, 0, w, h, ov)
            else:
                rg = QRadialGradient(w * 0.22, h * 0.16, max(w, h) * 0.85)
                rg.setColorAt(0.0, QColor(48, 42, 72, 220))
                rg.setColorAt(0.55, QColor(24, 27, 40, 235))
                rg.setColorAt(1.0, QColor(15, 18, 26, 255))
                bp.fillRect(0, 0, w, h, rg)
            bp.end()
            self._bg_pixmap = base
            self.left_panel.bg_pixmap = base

            rw = max(self.right_panel.width(), 300)
            rh = max(self.right_panel.height(), 500)
            rp = QPixmap(rw, rh)
            rp.fill(QColor("#151923"))
            rpp = QPainter(rp)
            rg2 = QLinearGradient(0, 0, 0, rh)
            rg2.setColorAt(0.0, QColor("#1a1f2c"))
            rg2.setColorAt(1.0, QColor("#131720"))
            rpp.fillRect(0, 0, rw, rh, rg2)
            rpp.end()
            self.right_panel.bg_pixmap = rp

            self.left_panel.update()
            self.right_panel.update()
        except Exception:
            pass


    def apply_theme_to_ui(self):
        t = THEME
        self.setStyleSheet("QMainWindow { background: transparent; }")
        try:
            cw = self.centralWidget()
            if cw is not None:
                if THEME is THEMES.get('glass'):
                    cw.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
                    cw.setStyleSheet("background-color: #0c0f16; border-radius: 20px;")
                else:
                    cw.setStyleSheet("background: transparent;")
        except Exception:
            pass
        self.left_panel.setStyleSheet(self.panel_style(False))
        self.right_panel.setStyleSheet(self.panel_style(True))
        self.scroll.setStyleSheet(f"QScrollArea {{ background: transparent; border: none; }} QWidget {{ background: transparent; }} QScrollBar:vertical {{ width: 4px; background: transparent; }} QScrollBar::handle:vertical {{ background: {t['scroll_handle']}; border-radius: 2px; }}")
        self.lbl_header.setStyleSheet(
            f"color: {t['text_primary']}; font: 700 10px 'Ubuntu'; "
            f"letter-spacing: 1.1px; background: transparent;"
        )
        self.lbl_header.setText(
            f'<span style="color:{t["text_primary"]};">WLC Player</span> '
            f'<span style="color:{ACCENT[1]};">1.0.1</span>'
        )
        self.lbl_playlist.setStyleSheet(f"color: {t['text_secondary']}; font: 10px 'Ubuntu'; letter-spacing: 1.5px; background: transparent;")
        fs = {'small': 0.85, 'medium': 1.0, 'large': 1.2}.get(self.settings.get('font_size','medium'), 1.0)
        title_px = int((32 if self._is_extended else 22) * fs)
        artist_px = int((14 if self._is_extended else 12) * fs)
        self.lbl_title.setStyleSheet(f"color: {t['text_primary']}; font: {title_px}px 'Ubuntu'; font-weight: 500; background: transparent;")
        self.lbl_album.setStyleSheet(f"color: {t['text_dim']}; font: {max(9, int(11*fs))}px 'Ubuntu'; background: transparent;")
        self.lbl_artist.setStyleSheet(f"color: {t['text_secondary']}; font: {artist_px}px 'Ubuntu'; background: transparent;")
        self.lbl_cur.setStyleSheet(f"color: {t['text_secondary']}; font: 10px 'Ubuntu'; background: transparent;")
        self.lbl_tot.setStyleSheet(f"color: {t['text_secondary']}; font: 10px 'Ubuntu'; background: transparent;")
        self.lbl_vol_pct.setStyleSheet(f"color: {t['text_secondary']}; font: 10px 'Ubuntu'; background: transparent;")
        self.btn_fav.setStyleSheet(f"color: {ACCENT[2]}; background: transparent; border: none; font: 20px 'Ubuntu';")
        for wdg in (self.big_cover, self.visualizer, self.vol_slider, self.slider, self.btn_lyrics, self.btn_settings, self.btn_menu, self.btn_min, self.btn_close,
                    self.btn_vol, self.btn_prev, self.btn_play, self.btn_next, self.btn_add, self.btn_folder, self.btn_collapse):
            wdg.update()
        for row in self.rows: row.update()
        self._refresh_glass_bg()
        if self._settings_dialog and self._settings_dialog.isVisible():
            self._settings_dialog.setStyleSheet(style_dialog())

    def apply_theme_setting(self, setting):
        self.theme_setting = setting if setting in THEMES or setting == 'auto' else 'glass'
        if self.theme_setting == 'glass':
            self.settings['accent'] = 'aurora'
            set_accent('aurora')
        resolved = resolve_theme(self.theme_setting)
        self._resolved_theme_now = resolved
        set_theme(resolved)
        self.apply_theme_to_ui()
        self.save_state()

    def poll_system_theme(self):
        if self.theme_setting != 'auto': return
        detected = detect_ubuntu_theme()
        if detected != self._resolved_theme_now:
            self._resolved_theme_now = detected
            set_theme(detected); self.apply_theme_to_ui()

    # ============ STATE ============
    def apply_saved_position(self):
        x = self.settings.get('window_x'); y = self.settings.get('window_y')
        if x is None or y is None: return
        try:
            screen = QApplication.primaryScreen().availableGeometry()
            xi, yi = int(x), int(y)
            if screen.contains(xi+50, yi+50): self.move(xi, yi)
        except Exception: pass

    def save_state(self, include_position=False):
        try:
            state = {
                'volume': int(self.vol_slider.value()), 'eq_gains': [int(round(float(g))) for g in self.settings.get('eq_gains', [])],
                'language': self.lang, 'theme': self.theme_setting, 'accent': self.settings.get('accent','orange'),
                'sidebar_visible': self.sidebar_visible, 'current_index': self.current_index,
                'window_x': self.settings.get('window_x'), 'window_y': self.settings.get('window_y'),
                'window_w': self.width(), 'window_h': self.height(),
                'playlist': [{'path': t.get('path'), 'title': t.get('title'), 'artist': t.get('artist'), 'album': t.get('album',''), 'genre': t.get('genre','')} for t in self.playlist_data if t.get('path')],
                'last_dir': self.last_dir, 'favorites': list(self.settings.get('favorites', [])),
                'playlists': self.settings.get('playlists', {}), 'current_playlist': self.settings.get('current_playlist','Default'),
                'stats': self.settings.get('stats', {}), 'ratings': self.settings.get('ratings', {}),
                'eq_custom_presets': self.settings.get('eq_custom_presets', {}),
            }
            if include_position:
                try: state['window_x'] = self.x(); state['window_y'] = self.y()
                except Exception: pass
            self.settings.update(state); save_settings(self.settings)
        except Exception as e:
            print(f"save_state: {e}")

    def change_language(self, code):
        self.lang = code; self.retranslate()
        if self._settings_dialog and self._settings_dialog.isVisible():
            self._settings_dialog._build()
        self.save_state()

    def retranslate(self):
        self.lbl_playlist.setText(T('playlist'))
        self.btn_settings.setToolTip(T('settings_tooltip')); self.btn_menu.setToolTip(T('playlist_tooltip'))
        self.btn_min.setToolTip(T('min_tooltip')); self.btn_close.setToolTip(T('close_tooltip'))
        self.btn_vol.setToolTip(T('vol_tooltip')); self.btn_add.setToolTip(T('add_files_tooltip')); self.btn_folder.setToolTip(T('add_folder_tooltip'))
        self.big_cover.setToolTip(T('cover_tooltip'))
        if hasattr(self, 'btn_favs'):
            self.btn_favs.setToolTip(T('favorites_tooltip'))
        if hasattr(self, 'btn_radio'):
            in_radio = (self.view_combo.currentData() == 'radio') if hasattr(self, 'view_combo') else False
            self.btn_radio.setToolTip("Повернутись до музики" if in_radio else "Радіо")
        if hasattr(self, 'btn_extend'):
            ext = self.width() >= EXTENDED_BREAKPOINT
            self.btn_extend.setToolTip(T('collapse_tooltip') if ext else T('extend_tooltip'))
        for row in self.rows: row.setToolTip(T('track_tooltip'))
        self.update_ui_for_track()

    def _mpv_watchdog(self):
        try:
            # не втручаємось, якщо на паузі або не грає
            if not self.engine.available:
                return
            if not self.is_playing or self.engine.paused:
                self._wd_last_pos = self.engine.position
                self._wd_last_time = time.time()
                return
            # 1) socket / процес мертвий?
            alive = self.engine.check_alive()
            now = time.time()
            if not alive:
                if now - self._wd_reconnect_at < 2.0:
                    return
                self._wd_reconnect_at = now
                if self.engine.try_reconnect():
                    if self.current_audio_file and os.path.exists(self.current_audio_file):
                        pos = max(0.0, self.engine.position or 0.0)
                        self.engine.play(self.current_audio_file, pos)
                        self.engine.apply_settings(self.settings)
                return
            # 2) позиція «застрягла» на одному місці 4+ сек, хоч не пауза?
            if getattr(self, 'is_radio', False):
                self._wd_last_pos = self.engine.position
                self._wd_last_time = now
                return
            if abs(self.engine.position - self._wd_last_pos) < 0.05 and (now - self._wd_last_time) > 4.0:
                if now - self._wd_reconnect_at > 3.0:
                    self._wd_reconnect_at = now
                    pos = max(0.0, self.engine.position or 0.0)
                    try:
                        if self.engine.try_reconnect():
                            if self.current_audio_file and os.path.exists(self.current_audio_file):
                                self.engine.play(self.current_audio_file, pos)
                                self.engine.apply_settings(self.settings)
                    except Exception:
                        pass
                self._wd_last_pos = self.engine.position
                self._wd_last_time = now
                return
            self._wd_last_pos = self.engine.position
            self._wd_last_time = now
        except Exception:
            pass

    def closeEvent(self, event):
        try:
            self.engine.close()
        except Exception:
            pass
        try:
            self.save_state(include_position=True)
        except Exception:
            pass
        try:
            super().closeEvent(event)
        except Exception:
            pass

    def toggle_sidebar(self):
        self.sidebar_visible = not self.sidebar_visible
        if self.sidebar_visible and self.width() < EXTENDED_BREAKPOINT:
            self.resize(EXTENDED_BREAKPOINT + 360, max(620, self.height()))
        QTimer.singleShot(50, self.apply_responsive_mode); self.save_state()

    def show_queue_view(self):
        idx = self.view_combo.findData('queue')
        if idx >= 0:
            self.view_combo.setCurrentIndex(idx)
        if not self.sidebar_visible:
            self.sidebar_visible = True
            if self.width() < EXTENDED_BREAKPOINT:
                self.resize(EXTENDED_BREAKPOINT + 380, max(760, self.height()))
            QTimer.singleShot(50, self.apply_responsive_mode)
        self.refresh_display()
        self._save_current_view()

    def toggle_radio_view(self):
        try:
            if self.view_combo.currentData() == 'radio':
                self.show_queue_view()
            else:
                self.open_radio_view()
            self._update_radio_button()
        except Exception:
            pass

    def open_radio_view(self):
        idx = self.view_combo.findData('radio')
        if idx >= 0:
            self.view_combo.setCurrentIndex(idx)
        if not self.sidebar_visible:
            self.sidebar_visible = True
            if self.width() < EXTENDED_BREAKPOINT:
                self.resize(EXTENDED_BREAKPOINT + 380, max(760, self.height()))
            QTimer.singleShot(50, self.apply_responsive_mode)
        self.refresh_display()
        self._update_radio_button()

    def _update_radio_button(self, *args):
        try:
            if not hasattr(self, 'btn_radio'):
                return
            in_radio = (self.view_combo.currentData() == 'radio') if hasattr(self, 'view_combo') else False
            self.btn_radio.icon_type = "radio_filled" if in_radio else "radio"
            self.btn_radio.setToolTip("Повернутись до музики" if in_radio else "Радіо")
            self.btn_radio.update()
        except Exception:
            pass

    def toggle_favorites_view(self):
        try:
            if self.view_combo.currentData() == 'favorites':
                self.show_queue_view()
            else:
                self.open_favorites_view()
            self._update_favorites_view_button()
        except Exception:
            pass

    def _update_favorites_view_button(self, *args):
        try:
            if not hasattr(self, 'btn_favs'):
                return
            in_fav = (self.view_combo.currentData() == 'favorites') if hasattr(self, 'view_combo') else False
            self.btn_favs.icon_type = "star_filled" if in_fav else "star"
            self.btn_favs.setToolTip("Повернутись до всіх пісень" if in_fav else T('favorites_tooltip'))
            self.btn_favs.update()
        except Exception:
            pass

    def _update_track_buttons(self):
        try:
            p = None
            if self.playlist_data and self.current_index < len(self.playlist_data):
                p = self.playlist_data[self.current_index].get('path')
            fav = (p in set(self.settings.get('favorites', []))) if p else False
            if hasattr(self, 'btn_fav_track'):
                self.btn_fav_track.icon_type = "heart_filled" if fav else "heart"
                self.btn_fav_track.setToolTip("Прибрати з улюбленого" if fav else "Додати в улюблене")
                self.btn_fav_track.update()
# btn_copy tooltip update removed
        except Exception:
            pass

    def _sync_track_buttons(self):
        try:
            if getattr(self, '_last_synced_idx', -1) != self.current_index:
                self._last_synced_idx = self.current_index
                self._update_track_buttons()
        except Exception:
            pass

    def toggle_current_favorite(self):
        try:
            if not self.playlist_data:
                return
            if self.current_index >= len(self.playlist_data):
                return
            p = self.playlist_data[self.current_index].get('path')
            if not p:
                return
            favs = set(self.settings.get('favorites', []))
            if p in favs:
                favs.remove(p)
            else:
                favs.add(p)
            self.settings['favorites'] = list(favs)
            self.update_favorite_icon()
            self._update_track_buttons()
            self.refresh_display()
            self.save_state()
        except Exception:
            pass

    def _clip_log(self, msg):
        try:
            with open('/tmp/wlc_clip.log', 'a', encoding='utf-8') as f:
                f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
        except Exception:
            pass

    def _set_clipboard(self, text):
        """Wayland-first clipboard: wl-copy, потім xclip/xsel, потім QClipboard."""
        is_wayland = bool(os.environ.get('WAYLAND_DISPLAY')) or os.environ.get('XDG_SESSION_TYPE', '').lower() == 'wayland'
        self._clip_log(f"env: WAYLAND_DISPLAY={os.environ.get('WAYLAND_DISPLAY')!r} "
                       f"XDG_SESSION_TYPE={os.environ.get('XDG_SESSION_TYPE')!r} is_wayland={is_wayland}")
        # 0) На Wayland — тільки зовнішні утиліти (QClipboard часто не працює)
        if is_wayland:
            for cmd in (['wl-copy'], ['xclip', '-selection', 'clipboard'],
                        ['xsel', '--clipboard', '--input']):
                try:
                    r = subprocess.run(cmd, input=text.encode('utf-8'),
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       timeout=2)
                    if r.returncode == 0:
                        self._clip_log(f"clipboard via {cmd[0]} (wayland-first)")
                        return True
                    else:
                        self._clip_log(f"{cmd[0]} rc={r.returncode}")
                except FileNotFoundError:
                    self._clip_log(f"{cmd[0]} not installed")
                except Exception as e:
                    self._clip_log(f"{cmd[0]} failed: {e}")
        # 1) QGuiApplication.clipboard()
        try:
            from PyQt6.QtGui import QGuiApplication
            cb = QGuiApplication.clipboard()
            if cb is not None:
                cb.setText(text)
                try:
                    if cb.text() == text:
                        return True
                except Exception:
                    return True
        except Exception as e:
            self._clip_log(f"QGuiApplication.clipboard failed: {e}")
        # 2) QApplication.clipboard()
        try:
            cb = QApplication.clipboard()
            if cb is not None:
                cb.setText(text)
                try:
                    if cb.text() == text:
                        return True
                except Exception:
                    return True
        except Exception as e:
            self._clip_log(f"QApplication.clipboard failed: {e}")
        # 3) На X11 — xclip/xsel
        for cmd in (['xclip', '-selection', 'clipboard'], ['xsel', '--clipboard', '--input']):
            try:
                r = subprocess.run(cmd, input=text.encode('utf-8'),
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   timeout=2)
                if r.returncode == 0:
                    self._clip_log(f"clipboard via {cmd[0]}")
                    return True
            except Exception:
                continue
        self._clip_log("ALL clipboard methods failed")
        return False

    def _copy_file_to_clipboard(self, path):
        """Копіює файл (URI+MIME) для вставки у файловий менеджер."""
        import subprocess, tempfile, textwrap
        helper = textwrap.dedent("""# WLC_GTK_HELPER
            import sys, os
            from pathlib import Path
            try:
                import gi
                gi.require_version('Gtk', '3.0')
                from gi.repository import Gtk, Gdk
            except Exception as e:
                sys.stderr.write("GI_ERROR: " + str(e) + "\n")
                sys.exit(2)

            path = os.path.abspath(sys.argv[1])
            try:
                uri = Path(path).as_uri()
            except Exception:
                uri = "file://" + path

            targets = [
                Gtk.TargetEntry.new("text/uri-list", 0, 0),
                Gtk.TargetEntry.new("x-special/gnome-copied-files", 0, 1),
                Gtk.TargetEntry.new("text/plain;charset=utf-8", 0, 2),
                Gtk.TargetEntry.new("text/plain", 0, 3),
                Gtk.TargetEntry.new("application/x-kde-cutselection", 0, 4),
            ]

            def get_func(clipboard, selection_data, info, user_data):
                try:
                    t = selection_data.get_target()
                    if info == 0:
                        selection_data.set(t, 8, uri.encode('utf-8'))
                    elif info == 1:
                        selection_data.set(t, 8, ("copy\n" + uri).encode('utf-8'))
                    elif info in (2, 3):
                        selection_data.set(t, 8, path.encode('utf-8'))
                    elif info == 4:
                        selection_data.set(t, 8, b"0")
                    else:
                        return False
                except Exception as e:
                    sys.stderr.write("GET_ERR: " + str(e) + "\n")
                    return False
                return True

            def clear_func(clipboard, user_data):
                try:
                    Gtk.main_quit()
                except Exception:
                    pass

            clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
            ok = clipboard.set_with_data(targets, get_func, clear_func)
            if not ok:
                sys.stderr.write("SET_WITH_DATA_FAILED\n")
                sys.exit(3)
            sys.stderr.write("GTK_READY\n")
            sys.stderr.flush()
            Gtk.main()
        """)
        # прибрати старі GTK-хелпери (вони лишалися живими в пам'яті)
        try:
            subprocess.run(['pkill', '-f', 'WLC_GTK_HELPER'],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
        except Exception:
            pass
        fd, logpath = tempfile.mkstemp(prefix='wlc_gtk_', suffix='.log')
        os.close(fd)
        proc = None
        try:
            logf = open(logpath, 'w')
            proc = subprocess.Popen(
                ['python3', '-c', helper, path],
                stdout=subprocess.DEVNULL, stderr=logf,
                start_new_session=True
            )
            # 80 × 0.05 = 4 с макс (але у фоновому потоці — не блокує UI)
            for _ in range(80):
                time.sleep(0.05)
                try:
                    content = open(logpath).read()
                    if 'GTK_READY' in content:
                        self._clip_log(f'file copy: GTK ready (pid={proc.pid})')
                        return True
                    if 'GI_ERROR' in content or 'SET_WITH_DATA_FAILED' in content or 'Traceback' in content:
                        self._clip_log(f'GTK helper failed: {content.strip()[:200]}')
                        break
                    if proc.poll() is not None:
                        self._clip_log(f'GTK helper exited rc={proc.returncode}: {content.strip()[:200]}')
                        break
                except Exception:
                    pass
        except Exception as e:
            self._clip_log(f'GTK helper launch error: {e}')
        # fallback: wl-copy / xclip (без дублікатів)
        try:
            from pathlib import Path
            uri = Path(path).as_uri()
        except Exception:
            uri = 'file://' + path.replace(' ', '%20')
        cmds = []
        if os.environ.get('WAYLAND_DISPLAY'):
            cmds.append(['wl-copy', '--type', 'text/uri-list'])
        cmds.append(['xclip', '-selection', 'clipboard', '-t', 'text/uri-list'])
        if not os.environ.get('WAYLAND_DISPLAY'):
            cmds.append(['wl-copy', '--type', 'text/uri-list'])
        for cmd in cmds:
            try:
                r = subprocess.run(cmd, input=uri.encode('utf-8'),
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  timeout=2)
                if r.returncode == 0:
                    self._clip_log(f'file copy via {cmd[0]} uri-list OK')
                    return True
            except Exception as e:
                self._clip_log(f'{cmd[0]} uri-list failed: {e}')
        return False

    def copy_current_path(self):
        """Неблокуюче копіювання файлу — працює у фоні."""
        try:
            if not self.playlist_data:
                self._clip_log("copy: no playlist_data"); return
            if self.current_index >= len(self.playlist_data):
                self._clip_log("copy: index out of range"); return
            p = self.playlist_data[self.current_index].get('path')
            if not p or not os.path.exists(p):
                self._clip_log(f"copy: path missing: {p!r}"); return
            self._clip_log(f"file copy request: {p!r}")
            # миттєвий відгук для UI
            if hasattr(self, 'btn_copy'):
                self.btn_copy.icon_type = "checkmark"
                self.btn_copy.setToolTip("Копіюю файл...")
                self.btn_copy.update()
            threading.Thread(target=self._copy_worker, args=(p,), daemon=True).start()
        except Exception as e:
            self._clip_log(f"copy exception: {e}")

    def _copy_worker(self, path):
        """Виконується у фоновому потоці — не блокує GUI."""
        try:
            ok_clip = self._copy_file_to_clipboard(path)
        except Exception as e:
            self._clip_log(f"worker error: {e}")
            ok_clip = False
        self._clip_log(f"file copy result: {ok_clip}")
        try:
            QTimer.singleShot(0, lambda: self._after_copy_ui(path, ok_clip))
        except Exception:
            pass

    def _after_copy_ui(self, path, ok_clip):
        """Оновлює UI після завершення (у головному потоці)."""
        try:
            if hasattr(self, 'btn_copy'):
                self.btn_copy.icon_type = "checkmark" if ok_clip else "copy"
                self.btn_copy.setToolTip(
                    ("✓ Файл скопійовано: " if ok_clip else "✗ Не вдалося: ") + os.path.basename(path))
                self.btn_copy.update()
                def _restore():
                    try:
                        if self.btn_copy and self.btn_copy.icon_type == "checkmark":
                            self.btn_copy.icon_type = "copy"
                            self.btn_copy.setToolTip("Копіювати файл")
                            self.btn_copy.update()
                    except Exception:
                        pass
                QTimer.singleShot(1500, _restore)
        except Exception:
            pass

    def open_favorites_view(self):
        idx = self.view_combo.findData('favorites')
        if idx >= 0:
            self.view_combo.setCurrentIndex(idx)
        if not self.sidebar_visible:
            self.sidebar_visible = True
            if self.width() < EXTENDED_BREAKPOINT:
                self.resize(EXTENDED_BREAKPOINT + 380, max(760, self.height()))
            QTimer.singleShot(50, self.apply_responsive_mode)
        self.refresh_display()

    def toggle_extended_mode(self):
        if self.width() >= EXTENDED_BREAKPOINT:
            self.sidebar_visible = False
            self.resize(max(430, int(self.settings.get('window_w', 430))),
                        max(620, int(self.settings.get('window_h', 700))))
        else:
            self.sidebar_visible = True
            self.resize(EXTENDED_BREAKPOINT + 380, max(760, self.height()))
        QTimer.singleShot(50, self.apply_responsive_mode)
        self.save_state()

    def toggle_mute(self):
        muted = not self.settings.get('muted', False)
        self.settings['muted'] = muted
        if muted:
            cur = int(self.vol_slider.value())
            if cur > 0:
                self.settings['prev_volume'] = cur
            self._prev_volume = cur or int(self.settings.get('prev_volume', 85)) or 85
            self.vol_slider.blockSignals(True)
            self.vol_slider.setValue(0)
            self.vol_slider.blockSignals(False)
            self.lbl_vol_pct.setText("0%")
        else:
            v = int(self.settings.get('prev_volume', self._prev_volume or 85)) or 85
            self.vol_slider.blockSignals(True)
            self.vol_slider.setValue(v)
            self.vol_slider.blockSignals(False)
            self.lbl_vol_pct.setText(f"{v}%")
            self.settings['volume'] = v
        self.engine.apply_settings(self.settings)
        self.save_state()

    def on_volume_changed(self, value):
        v = int(value)
        limit = int(self.settings.get('volume_limit', 100))
        if v > limit:
            v = limit
            self.vol_slider.blockSignals(True)
            self.vol_slider.setValue(v)
            self.vol_slider.blockSignals(False)
        # якщо повзунок рухають при mute — це фактично unmute
        if self.settings.get('muted', False) and v > 0:
            self.settings['muted'] = False
        if not self.settings.get('muted', False):
            self.settings['volume'] = v
        self.engine.set_volume(v)
        self.lbl_vol_pct.setText(f"{v}%")
        self.save_state()

    def open_settings(self):
        if self._settings_dialog is not None and self._settings_dialog.isVisible():
            self._settings_dialog.raise_(); self._settings_dialog.activateWindow(); return
        try:
            self._settings_dialog = SettingsDialog(self.engine, self.settings, self)
            self._settings_dialog.language_changed.connect(self.change_language)
            self._settings_dialog.theme_changed.connect(self.apply_theme_setting)
            self._settings_dialog.settings_changed.connect(self.apply_all_settings)
            self._settings_dialog.reset_requested.connect(self.reset_settings)
            self._settings_dialog.save_requested.connect(lambda: self.save_state(include_position=True))
            self._settings_dialog.edition_changed.connect(self.change_edition)
            self._settings_dialog.action_requested.connect(self.handle_action)
            self._settings_dialog.show()
        except Exception as _e:
            import traceback; traceback.print_exc()
            QMessageBox.critical(self, "Settings Error", f"Помилка відкриття налаштувань:\n{_e}")

    def change_edition(self, edition):
        self.settings['edition'] = edition if edition in ('lite','pro') else 'pro'
        if self.settings['edition'] == 'lite':
            self.settings['eq_bands'] = '5'
            self.settings['eq_gains'] = (self.settings.get('eq_gains') or [0]*5)[:5]
        self.apply_all_settings()
        if self._settings_dialog and self._settings_dialog.isVisible():
            self._settings_dialog._build()
        self.rescan_library()
        self.save_state()

    def apply_all_settings(self):
        try:
            if hasattr(self, '_settings_apply_timer'):
                self._settings_apply_timer.start()
            else:
                self._apply_all_settings_now()
        except Exception:
            pass

    def _apply_all_settings_now(self):
        s = self.settings
        lang = s.get('language', 'uk')
        if getattr(self, '_applied_lang', None) != lang:
            set_language(lang); self.lang = lang; self._applied_lang = lang
        accent = s.get('accent', 'orange')
        if getattr(self, '_applied_accent', None) != accent:
            set_accent(accent); self._applied_accent = accent
        theme = s.get('theme', 'glass')
        if theme == 'liquid':
            theme = 'glass'; s['theme'] = theme
        resolved = resolve_theme(theme)
        if getattr(self, '_applied_theme_setting', None) != theme or getattr(self, '_resolved_theme_now', None) != resolved:
            self.theme_setting = theme
            self._resolved_theme_now = resolved
            self._applied_theme_setting = theme
            set_theme(resolved)
            self.apply_theme_to_ui()
        anim = bool(s.get('animations', True)) and not bool(s.get('reduce_motion', False))
        if getattr(self, '_applied_anim', None) != anim:
            try:
                self.visualizer.set_animations(anim)
                self.big_cover.set_animations(anim)
            except Exception:
                pass
            self._applied_anim = anim
        if getattr(self, 'is_radio', False):
            try:
                if hasattr(self.engine, 'set_af'):
                    self.engine.set_af('')
                else:
                    self.engine.set_prop('af', '')
                self.engine.set_volume(int(s.get('volume', 85)))
                self.engine.set_prop('mute', bool(s.get('muted', False)))
            except Exception:
                pass
        else:
            try:
                self.engine.apply_settings(s)
            except Exception:
                pass
        vol = int(s.get('volume', 85))
        if hasattr(self, 'vol_slider') and self.vol_slider.value() != vol:
            self.vol_slider.blockSignals(True)
            self.vol_slider.setValue(vol)
            self.vol_slider.blockSignals(False)
        if hasattr(self, 'lbl_vol_pct'):
            self.lbl_vol_pct.setText(f"{vol}%")
        if hasattr(self, '_save_timer') and self._save_timer is not None:
            self._save_timer.start()
        else:
            try:
                self.save_state()
            except Exception:
                pass

    def reset_settings(self):
        self.settings = dict(DEFAULT_SETTINGS)
        set_language(self.settings['language']); set_theme(resolve_theme(self.settings['theme'])); set_accent(self.settings['accent'])
        self.lang = self.settings['language']; self.theme_setting = self.settings['theme']
        self.vol_slider.setValue(int(self.settings['volume']))
        self.engine.set_volume(int(self.settings['volume']))
        self.engine.apply_settings(self.settings)
        if self._settings_dialog and self._settings_dialog.isVisible():
            self._settings_dialog.s = self.settings; self._settings_dialog._build()
        self.apply_theme_to_ui(); self.save_state()

    # ============ ACTIONS ============
    def handle_action(self, action):
        if action == 'folders':
            folder = QFileDialog.getExistingDirectory(self, T('choose_folder'), self.last_dir)
            if folder:
                self.settings.setdefault('library_folders', [])
                self.settings['library_folders'] = self._dedupe_folders(self.settings['library_folders'])
                rp_new = os.path.realpath(folder)
                rp_existing = [os.path.realpath(os.path.expanduser(f)) for f in self.settings['library_folders']]
                if rp_new not in rp_existing:
                    self.settings['library_folders'].append(folder)
                self.last_dir = folder; self.rescan_library()
        elif action == 'rescan':
            self.rescan_library()
        elif action == 'backup':
            path, _ = QFileDialog.getSaveFileName(self, 'Зберегти резервну копію', os.path.expanduser('~/wlc_backup.json'), 'JSON (*.json)')
            if path:
                try: json.dump(self.settings, open(path,'w',encoding='utf-8'), ensure_ascii=False, indent=2); QMessageBox.information(self, 'OK', 'Збережено')
                except Exception as e: QMessageBox.warning(self, 'Помилка', str(e))
        elif action == 'restore':
            path, _ = QFileDialog.getOpenFileName(self, 'Відновити', os.path.expanduser('~'), 'JSON (*.json)')
            if path:
                try:
                    data = json.load(open(path, encoding='utf-8'))
                    self.settings.update(data); save_settings(self.settings); self.apply_all_settings()
                    QMessageBox.information(self, 'OK', 'Відновлено')
                except Exception as e: QMessageBox.warning(self, 'Помилка', str(e))
        elif action == 'clear_cache':
            try:
                for f in os.listdir(CACHE_DIR): os.remove(os.path.join(CACHE_DIR, f))
                QMessageBox.information(self, 'OK', 'Кеш очищено')
            except Exception as e: QMessageBox.warning(self, 'Помилка', str(e))
        elif action == 'playlists':
            self.manage_playlists()
        elif action == 'tags':
            self.open_tag_editor()
        elif action == 'duplicates':
            self.find_duplicates()
        elif action == 'show_favorites':
            if self._settings_dialog and self._settings_dialog.isVisible():
                self._settings_dialog.close()
            self.open_favorites_view()

    # ============ PLAYLISTS ============
    def _refresh_playlist_combo(self):
        self.playlist_combo.blockSignals(True)
        self.playlist_combo.clear()
        for name in self.settings.get('playlists', {'Default': []}).keys():
            self.playlist_combo.addItem(name)
        cur = self.settings.get('current_playlist', 'Default')
        idx = self.playlist_combo.findText(cur)
        if idx >= 0: self.playlist_combo.setCurrentIndex(idx)
        self.playlist_combo.blockSignals(False)

    def _switch_playlist(self, idx):
        name = self.playlist_combo.itemText(idx)
        if not name: return
        self.settings['current_playlist'] = name
        paths = self.settings.get('playlists', {}).get(name, [])
        data = []
        for p in paths:
            if os.path.exists(p):
                a, t = parse_filename(p)
                data.append({'path': p, 'title': t, 'artist': a, 'album': '', 'genre': '', 'duration': 0})
        self.playlist_data = data
        self.current_index = 0
        self.rebuild_playlist(); self.select_track(0, autoplay=False); self.save_state()

    def manage_playlists(self):
        dlg = QDialog(self); dlg.setWindowTitle('Плейлисти'); dlg.setFixedSize(480, 420); dlg.setStyleSheet(style_dialog())
        lay = QVBoxLayout(dlg)
        lst = QListWidget(); lay.addWidget(lst)
        def refresh():
            lst.clear()
            for name, paths in self.settings.get('playlists', {}).items():
                lst.addItem(f"{name}  ({len(paths)})")
        refresh()
        row = QHBoxLayout()
        def new_pl():
            name, ok = QInputDialog.getText(dlg, 'Новий плейлист', 'Назва:')
            if ok and name.strip():
                self.settings.setdefault('playlists', {})[name.strip()] = []
                self._refresh_playlist_combo(); refresh(); self.save_state()
        def rename_pl():
            it = lst.currentItem()
            if not it: return
            old = it.text().split('  (')[0]
            name, ok = QInputDialog.getText(dlg, 'Перейменувати', 'Нова назва:', text=old)
            if ok and name.strip() and name.strip() != old:
                pls = self.settings.get('playlists', {})
                pls[name.strip()] = pls.pop(old, [])
                if self.settings.get('current_playlist') == old: self.settings['current_playlist'] = name.strip()
                self._refresh_playlist_combo(); refresh(); self.save_state()
        def del_pl():
            it = lst.currentItem()
            if not it: return
            name = it.text().split('  (')[0]
            if name == 'Default': return
            self.settings.get('playlists', {}).pop(name, None)
            if self.settings.get('current_playlist') == name: self.settings['current_playlist'] = 'Default'
            self._refresh_playlist_combo(); refresh(); self.save_state()
        def up_pl():
            it = lst.currentItem()
            if not it: return
            names = list(self.settings.get('playlists', {}).keys())
            i = names.index(it.text().split('  (')[0])
            if i > 0:
                names[i-1], names[i] = names[i], names[i-1]
                self.settings['playlists'] = {n: self.settings['playlists'][n] for n in names}
                self._refresh_playlist_combo(); refresh(); self.save_state()
        def down_pl():
            it = lst.currentItem()
            if not it: return
            names = list(self.settings.get('playlists', {}).keys())
            i = names.index(it.text().split('  (')[0])
            if i < len(names)-1:
                names[i+1], names[i] = names[i], names[i+1]
                self.settings['playlists'] = {n: self.settings['playlists'][n] for n in names}
                self._refresh_playlist_combo(); refresh(); self.save_state()
        def import_m3u():
            path, _ = QFileDialog.getOpenFileName(dlg, 'Імпорт M3U/PLS', self.last_dir, 'Playlists (*.m3u *.m3u8 *.pls)')
            if not path: return
            files = []
            try:
                text = open(path, encoding='utf-8', errors='ignore').read()
                if path.lower().endswith('.m3u') or path.lower().endswith('.m3u8'):
                    files = [l.strip() for l in text.splitlines() if l.strip() and not l.startswith('#')]
                else:
                    for m in re.finditer(r'File\d+=(.+)', text):
                        files.append(m.group(1).strip())
            except Exception as e:
                QMessageBox.warning(dlg, 'Помилка', str(e)); return
            name, ok = QInputDialog.getText(dlg, 'Імпорт', 'Назва плейлиста:', text=os.path.splitext(os.path.basename(path))[0])
            if ok and name.strip():
                self.settings.setdefault('playlists', {})[name.strip()] = [f for f in files if os.path.exists(f)]
                self._refresh_playlist_combo(); refresh(); self.save_state()
        def export_m3u():
            it = lst.currentItem()
            if not it: return
            name = it.text().split('  (')[0]
            path, _ = QFileDialog.getSaveFileName(dlg, 'Експорт M3U', os.path.join(self.last_dir, name + '.m3u'), 'M3U (*.m3u)')
            if path:
                try:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write('#EXTM3U\n')
                        for p in self.settings.get('playlists', {}).get(name, []):
                            f.write(p + '\n')
                    QMessageBox.information(dlg, 'OK', 'Експортовано')
                except Exception as e: QMessageBox.warning(dlg, 'Помилка', str(e))
        for text, fn in [('Створити', new_pl), ('Перейменувати', rename_pl), ('Видалити', del_pl), ('Вгору', up_pl), ('Вниз', down_pl), ('Імпорт M3U/PLS', import_m3u), ('Експорт M3U', export_m3u)]:
            b = QPushButton(text); b.clicked.connect(fn); row.addWidget(b)
        lay.addLayout(row)
        if dlg.exec() == QDialog.DialogCode.Accepted: pass

    # ============ LIBRARY ============
    def rescan_library(self):
        folders = self.settings.get('library_folders', [os.path.expanduser('~/Music')])
        all_tracks = []
        folders = self._dedupe_folders(folders)
        for f in folders:
            all_tracks.extend(scan_folder(f, self.settings.get('edition','pro'), self.settings.get('library_exclude',''), self.settings.get('min_duration',0)))
        all_tracks = self._dedupe_tracks(all_tracks)
        self.library = all_tracks
        if not self.playlist_data:
            self.playlist_data = [dict(t) for t in all_tracks]
        self.refresh_display(); self.save_state()

    def refresh_display(self):
        view = self.view_combo.currentData() if hasattr(self, 'view_combo') else 'queue'
        search = self.search_edit.text().strip().lower() if hasattr(self, 'search_edit') else ''
        sort_key = self.sort_combo.currentData() if hasattr(self, 'sort_combo') else 'title'
        if view == 'queue':
            base = self._dedupe_tracks(list(self.playlist_data))
        elif view == 'library':
            base = list(self.library)
        elif view == 'favorites':
            favs = set(self.settings.get('favorites', []))
            _all = {}
            for t in self.library:
                if t.get('path'):
                    _all[t['path']] = t
            for t in self.playlist_data:
                p = t.get('path')
                if p and p not in _all:
                    _all[p] = t
            base = [_all[p] for p in favs if p in _all]
        elif view == 'radio':
            base = []
            _cur_radio = getattr(self, 'current_radio_url', None)
            for st in self.radio_stations:
                _rating = int(st.get('rating', 3))
                _stars = '★' * _rating + '☆' * (5 - _rating)
                _subtitle = f"{_stars}  ·  {st.get('genre','')}  ·  {st.get('bitrate','')}"
                base.append({
                    'path': None,
                    'title': st['name'],
                    'artist': _subtitle,
                    'album': '', 'genre': '', 'duration': 0,
                    'radio_url': st['url'],
                    'is_radio': True,
                })
        elif view in ('albums','artists','genres','folders'):
            base = self.library
        else:
            base = list(self.playlist_data)
        if search:
            base = [t for t in base if search in (t.get('title','')+' '+t.get('artist','')+' '+t.get('album','')+' '+t.get('genre','')).lower()]
        if view in ('albums','artists','genres','folders'):
            groups = {}
            for t in base:
                key = t.get('album') if view=='albums' else t.get('artist') if view=='artists' else t.get('genre') if view=='genres' else os.path.dirname(t.get('path',''))
                key = key or '—'
                groups[key] = groups.get(key, 0) + 1
            self.display_tracks = [{'path': None, 'title': k, 'artist': f"{v} треків", 'album': '', 'genre': '', 'duration': 0, 'group': True} for k,v in sorted(groups.items())]
        else:
            if sort_key == 'title': base.sort(key=lambda t: (t.get('title','').lower(), t.get('artist','').lower()))
            elif sort_key == 'artist': base.sort(key=lambda t: (t.get('artist','').lower(), t.get('title','').lower()))
            elif sort_key == 'album': base.sort(key=lambda t: (t.get('album','').lower(), t.get('title','').lower()))
            self.display_tracks = base[:1500]
        self.rebuild_playlist()
        self._update_favorites_view_button()

    def rebuild_playlist(self):
        for row in self.rows:
            self.list_l.removeWidget(row); row.deleteLater()
        self.rows = []
        favs = set(self.settings.get('favorites', []))
        for i, t in enumerate(self.display_tracks):
            if t.get('group'):
                row = TrackRow(i, t.get('title',''), t.get('artist',''), active=False, playing=False, show_star=False)
                row.clicked.connect(self._on_group_clicked)
            else:
                active = (t.get('path') is not None and t.get('path') == (self.playlist_data[self.current_index].get('path') if self.playlist_data else None))
                star = t.get('path') in favs
                if t.get('is_radio'):
                    _is_active_radio = (t.get('radio_url') == getattr(self, 'current_radio_url', None))
                    row = TrackRow(i, t.get('title',''), t.get('artist',''), active=_is_active_radio, playing=(_is_active_radio and self.is_playing), show_star=False)
                    row.clicked.connect(self._on_radio_clicked)
                else:
                    row = TrackRow(i, t.get('title',''), t.get('artist',''), active=active, playing=(active and self.is_playing), show_star=True, star=star)
                row.clicked.connect(self._on_display_clicked)
            row.delete_requested.connect(self.remove_track)
            row.favorite_toggled.connect(self._on_favorite_toggled)
            self.rows.append(row); self.list_l.insertWidget(i, row)

    def _update_radio_info(self):
        try:
            if not getattr(self, 'is_radio', False):
                return
            try:
                self.engine.poll_media_meta()
            except Exception:
                pass
            icy = getattr(self.engine, 'icy_title', '') or ''
            mt = getattr(self.engine, 'media_title', '') or ''
            icy_name = getattr(self.engine, 'icy_name', '') or ''
            station_name = getattr(self, '_current_radio_name', '') or icy_name or 'Радіо'
            info = icy or mt
            # Іноді media-title = назва станції — не показуємо як пісню
            if info and info.strip().lower() == station_name.strip().lower():
                info = ''
            sig = f"{station_name}|{info}"
            if sig == getattr(self, '_last_icy_sig', ''):
                return
            self._last_icy_sig = sig
            if info:
                parts = info.split(' - ', 1)
                if len(parts) == 2:
                    self.lbl_artist.setText(parts[0].strip())
                    self.lbl_title.setText(parts[1].strip())
                else:
                    self.lbl_artist.setText('Радіо')
                    self.lbl_title.setText(info.strip())
                self.lbl_album.setText(station_name)
            else:
                self.lbl_artist.setText('Радіо')
                self.lbl_title.setText(station_name)
                self.lbl_album.setText('')
            try:
                self.visualizer.set_playing(bool(self.is_playing and not self.engine.paused))
                self.big_cover.set_playing(bool(self.is_playing and not self.engine.paused))
            except Exception:
                pass
        except Exception:
            pass

    def _radio_navigate(self, direction):
        try:
            stations = getattr(self, 'radio_stations', None) or []
            if not stations:
                return
            cur_url = getattr(self, 'current_radio_url', None)
            idx = 0
            if cur_url:
                try:
                    idx = next(i for i, s in enumerate(stations) if s.get('url') == cur_url)
                except StopIteration:
                    idx = 0
            new_idx = (idx + direction) % len(stations)
            st = stations[new_idx]
            self.play_radio_station(st.get('url'), st.get('name', 'Радіо'))
        except Exception as e:
            print(f"radio_navigate: {e}")

    def _on_radio_clicked(self, idx):
        if idx < 0 or idx >= len(self.display_tracks):
            return
        t = self.display_tracks[idx]
        if not t.get('is_radio'):
            return
        try:
            with open('/tmp/mpv_wlc.log', 'a') as _f:
                _f.write(f"[{time.strftime('%H:%M:%S')}] RADIO: click idx={idx} url={t.get('radio_url')!r}\n")
        except Exception:
            pass
        self.play_radio_station(t.get('radio_url'), t.get('title', 'Радіо'))

    def play_radio_station(self, url, name='Радіо'):
        try:
            self.is_radio = True
            self.current_radio_url = url
            self.current_audio_file = url
            self._current_radio_name = name
            self._last_icy = ''
            try:
                self.engine.icy_title = ''
                self.engine.media_title = ''
                self.engine.icy_name = ''
            except Exception:
                pass
            if not self.engine.connect():
                return
            try:
                self.engine.set_af('') if hasattr(self.engine, 'set_af') else self.engine.set_prop('af', '')
            except Exception:
                pass
            if not self.engine.play(url):
                return
            self.is_playing = True
            self.lbl_title.setText(name)
            self.lbl_artist.setText('Радіо')
            self.lbl_album.setText('')
            self.btn_play.icon_type = 'pause'
            self.btn_play.update()
            try:
                self.big_cover.set_image(None)
                self.big_cover.set_radio_mode(True)
                self.big_cover.set_playing(True)
            except Exception:
                pass
            try:
                self.visualizer.set_playing(True)
                if not self.visualizer._timer.isActive():
                    self.visualizer._timer.start(33)
            except Exception:
                pass
            try:
                self.engine.set_volume(int(self.settings.get('volume', 85)))
            except Exception:
                pass
            try:
                self.engine.poll_media_meta()
            except Exception:
                pass
            try:
                self.refresh_display()
            except Exception:
                pass
            self.save_state()
        except Exception as e:
            print(f"play_radio_station: {e}")

    def _on_display_clicked(self, idx):
        if idx < 0 or idx >= len(self.display_tracks): return
        t = self.display_tracks[idx]
        if t.get('group'):
            self.search_edit.setText(t.get('title','')); self.view_combo.setCurrentIndex(self.view_combo.findData('library')); return
        # if from library, ensure in playlist
        if t.get('path'):
            paths = [x.get('path') for x in self.playlist_data]
            if t['path'] not in paths:
                self.playlist_data.append(dict(t))
            self.current_index = [x.get('path') for x in self.playlist_data].index(t['path'])
            self.select_track(self.current_index, autoplay=True)

    def _on_group_clicked(self, idx):
        if idx < 0 or idx >= len(self.display_tracks): return
        t = self.display_tracks[idx]
        self.search_edit.setText(t.get('title',''))
        self.view_combo.setCurrentIndex(self.view_combo.findData('library'))

    def _on_favorite_toggled(self, idx):
        if idx < 0 or idx >= len(self.display_tracks): return
        t = self.display_tracks[idx]
        p = t.get('path')
        if not p: return
        favs = set(self.settings.get('favorites', []))
        if p in favs:
            favs.remove(p)
        else:
            favs.add(p)
        self.settings['favorites'] = list(favs)
        self.refresh_display()
        self.update_favorite_icon()
        self.save_state()

    # ============ FAVORITES ============
    def toggle_favorite(self):
        if not self.playlist_data: return
        p = self.playlist_data[self.current_index].get('path')
        if not p: return
        favs = set(self.settings.get('favorites', []))
        if p in favs: favs.remove(p)
        else: favs.add(p)
        self.settings['favorites'] = list(favs)
        self.update_favorite_icon(); self.save_state()

    def update_favorite_icon(self):
        p = self.playlist_data[self.current_index].get('path') if self.playlist_data else None
        fav = p in set(self.settings.get('favorites', []))
        self.btn_fav.setText("★" if fav else "☆")
        self._update_track_buttons()

    # ============ COVERS ============
    def request_online_cover(self, track):
        if not self.settings.get('network_enabled', True): return None
        path = track.get('path')
        key = path or f"{track.get('artist')}|{track.get('title')}"
        h = hashlib.md5(key.encode('utf-8', errors='ignore')).hexdigest()
        cache_path = os.path.join(CACHE_DIR, f"online_{h}.jpg")
        if os.path.exists(cache_path): return cache_path
        artist = track.get('artist',''); title = track.get('title','')
        if not title or artist == "Unknown Artist": return None
        def fetch():
            try:
                q = urllib.parse.quote(f"{artist} {title}")
                url = f"https://itunes.apple.com/search?term={q}&entity=song&limit=1"
                req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    data = json.loads(resp.read().decode('utf-8'))
                results = data.get('results') or []
                if not results: return
                art_url = results[0].get('artworkUrl100')
                if not art_url: return
                art_url = art_url.replace('100x100bb','600x600bb')
                req2 = urllib.request.Request(art_url, headers={'User-Agent':'Mozilla/5.0'})
                with urllib.request.urlopen(req2, timeout=5) as r2:
                    img_data = r2.read()
                if len(img_data) > 1000:
                    with open(cache_path,'wb') as f: f.write(img_data)
                    self.cover_ready.emit(key, cache_path)
            except Exception: pass
        threading.Thread(target=fetch, daemon=True).start(); return None

    def on_cover_ready(self, key, image_path):
        QTimer.singleShot(80, self._refresh_glass_bg)
        if not self.playlist_data or self.current_index >= len(self.playlist_data): return
        t = self.playlist_data[self.current_index]
        cur_key = t.get('path') or f"{t.get('artist')}|{t.get('title')}"
        if cur_key == key: self.big_cover.set_image(image_path)

    # ============ ADD/REMOVE ============
    def add_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, T('choose_audio'), self.last_dir, T('choose_audio_filter'))
        if not files: return
        self.last_dir = os.path.dirname(files[0])
        was_demo = all(t.get('path') is None for t in self.playlist_data)
        if was_demo: self.playlist_data = []; self.current_index = 0
        for f in files:
            a, t = parse_filename(f)
            self.playlist_data.append({'path': f, 'title': t, 'artist': a, 'album': '', 'genre': '', 'duration': 0})
        self.rebuild_playlist()
        if was_demo: self.select_track(0, autoplay=True)
        else: self.update_ui_for_track()
        self.save_state()

    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, T('choose_folder'), self.last_dir)
        if not folder: return
        self.last_dir = folder
        new_tracks = scan_folder(folder, self.settings.get('edition','pro'), self.settings.get('library_exclude',''), self.settings.get('min_duration',0))
        if not new_tracks: return
        was_demo = all(t.get('path') is None for t in self.playlist_data)
        if was_demo:
            self.playlist_data = new_tracks; self.current_index = 0
        else:
            self.playlist_data.extend(new_tracks)
        self.rebuild_playlist()
        if was_demo: self.select_track(0, autoplay=True)
        else: self.update_ui_for_track()
        self.save_state()

    def remove_track(self, index):
        if index >= len(self.display_tracks): return
        t = self.display_tracks[index]
        if t.get('group'): return
        p = t.get('path')
        if p is None: return
        # remove from playlist
        for i, x in enumerate(self.playlist_data):
            if x.get('path') == p:
                if i == self.current_index: self.engine.stop()
                del self.playlist_data[i]
                if i < self.current_index: self.current_index -= 1
                elif i == self.current_index: self.current_index = min(i, len(self.playlist_data)-1) if self.playlist_data else 0
                break
        if not self.playlist_data:
            self.playlist_data = []
        self.refresh_display(); self.update_ui_for_track(); self.save_state()

    # ============ PLAYBACK ============
    def reset_eof_guard(self):
        self._seen_end_counter = self.engine.end_counter; self._track_end_scheduled = False

    def select_track(self, index, autoplay=True):
        QTimer.singleShot(250, self._refresh_glass_bg)
        self.is_radio = False
        if index < 0 or index >= len(self.playlist_data): return
        self.current_index = index
        track = self.playlist_data[index]
        path = track.get('path')
        self.reset_eof_guard()
        if path and os.path.exists(path):
            if autoplay and self.engine.available:
                ok = self.engine.play(path, start=0.0)
                self.current_audio_file = path; self.is_playing = ok
            else:
                self.current_audio_file = path; self.is_playing = False
        else:
            self.engine.stop(); self.current_audio_file = None; self.is_playing = autoplay
        self.btn_play.icon_type = "pause" if self.is_playing else "play"; self.btn_play.update()
        self.visualizer.set_playing(self.is_playing); self.big_cover.set_playing(self.is_playing)
        self.update_ui_for_track()
        self._maybe_notify_track()
        if autoplay: self._record_stat()
        self.save_state()

    def toggle_play(self):
        if getattr(self, 'is_radio', False):
            self.is_radio = False
        if not self.playlist_data: return
        if not self.current_audio_file:
            t = self.playlist_data[self.current_index]
            if t.get('path'): self.current_audio_file = t['path']
        self.is_playing = not self.is_playing
        self.btn_play.icon_type = "pause" if self.is_playing else "play"; self.btn_play.update()
        self.visualizer.set_playing(self.is_playing); self.big_cover.set_playing(self.is_playing)
        if self.current_audio_file and self.engine.available:
            if self.is_playing:
                if self.engine.current_file != self.current_audio_file:
                    self.engine.apply_settings(self.settings)
                    self.engine.play(self.current_audio_file, start=self.current_time_sec)
                else:
                    self.engine.resume()
            else:
                self.engine.pause()
        if self.current_index < len(self.rows):
            self.rows[self.current_index].playing = self.is_playing; self.rows[self.current_index].update()

    def next_track(self, auto=False):
        if getattr(self, 'is_radio', False) and getattr(self, 'current_radio_url', None):
            self._radio_navigate(1)
            return
        if not self.playlist_data: return
        if auto and self.settings.get('repeat') == 'one':
            self.select_track(self.current_index, autoplay=True); return
        if self.settings.get('shuffle') and len(self.playlist_data) > 1:
            nxt = random.choice([i for i in range(len(self.playlist_data)) if i != self.current_index])
            self.current_index = nxt
        else:
            if auto and self.settings.get('repeat') == 'off' and self.current_index == len(self.playlist_data)-1:
                self.is_playing = False; self.btn_play.icon_type = "play"; self.btn_play.update(); self.engine.stop(); return
            self.current_index = (self.current_index + 1) % len(self.playlist_data)
        self.select_track(self.current_index, autoplay=True)

    def prev_track(self):
        if getattr(self, 'is_radio', False) and getattr(self, 'current_radio_url', None):
            self._radio_navigate(-1)
            return
        if not self.playlist_data: return
        if self.settings.get('shuffle') and len(self.playlist_data) > 1:
            self.current_index = random.choice([i for i in range(len(self.playlist_data)) if i != self.current_index])
        else:
            self.current_index = (self.current_index - 1) % len(self.playlist_data)
        self.select_track(self.current_index, autoplay=True)

    def update_ui_for_track(self):
        QTimer.singleShot(150, self._refresh_glass_bg)
        if getattr(self, 'is_radio', False):
            return
        if not self.playlist_data or self.current_index >= len(self.playlist_data): return
        track = self.playlist_data[self.current_index]
        self.lbl_title.setText(track.get('title',''))
        self.lbl_album.setText(track.get('album','') or '')
        artist_display = T('unknown_artist') if track.get('artist','') == "Unknown Artist" else track.get('artist','')
        self.lbl_artist.setText(artist_display)
        sources = self.settings.get('cover_sources','embedded,folder,online')
        art = find_local_album_art(track.get('path'), sources)
        if art: self.big_cover.set_image(art)
        else:
            self.big_cover.set_image(None)
            if 'online' in sources:
                online = self.request_online_cover(track)
                if online: self.big_cover.set_image(online)
        self.update_favorite_icon()
        # lyrics
        self._lyrics_lines = load_lrc(track.get('path'))
        if self._lyrics_window and self._lyrics_window.isVisible():
            self._lyrics_window.set_lines(self._lyrics_lines)
        for i, row in enumerate(self.rows):
            if i < len(self.display_tracks) and not self.display_tracks[i].get('group'):
                p = self.display_tracks[i].get('path')
                active = (p is not None and p == track.get('path'))
                row.active = active; row.playing = self.is_playing if active else False
                row.star = p in set(self.settings.get('favorites', [])); row.update()
        if track.get('path') is None:
            self.current_time_sec = 77.0; self.total_time_sec = 166.0
        else:
            self.current_time_sec = 0.0; self.total_time_sec = 0.0
        self.update_time_labels()

    def update_time_labels(self):
        cm, cs = divmod(max(0, int(self.current_time_sec)), 60)
        tm, ts = divmod(max(0, int(self.total_time_sec)), 60)
        self.lbl_cur.setText(f"{cm}:{cs:02d}"); self.lbl_tot.setText(f"{tm}:{ts:02d}")
        ratio = self.current_time_sec / max(1.0, self.total_time_sec)
        self.slider.blockSignals(True); self.slider.setValue(int(max(0.0, min(1.0, ratio))*1000)); self.slider.blockSignals(False)

    def tick_ui(self):
        if getattr(self, 'is_radio', False):
            try:
                self.visualizer.set_playing(bool(self.is_playing and not self.engine.paused))
                self.big_cover.set_playing(bool(self.is_playing and not self.engine.paused))
            except Exception:
                pass
        now = time.time()
        # alarm
        if self.settings.get('alarm_enabled'):
            ct = QTime.currentTime(); cur_min = ct.hour()*60 + ct.minute()
            try:
                target = QTime.fromString(self.settings.get('alarm_time','07:00'), "HH:mm")
                target_min = target.hour()*60 + target.minute()
            except Exception:
                target_min = -1
            if cur_min == target_min and self._alarm_checked_min != cur_min:
                self._alarm_checked_min = cur_min
                if not self.is_playing: self.toggle_play()
        # sleep timer
        if self._sleep_deadline and now >= self._sleep_deadline:
            self._sleep_deadline = 0
            if self.is_playing: self.toggle_play()
        if self.current_audio_file and self.engine.available:
            pos = self.engine.position; dur = self.engine.duration
            if dur > 0:
                self.current_time_sec = pos; self.total_time_sec = dur; self.update_time_labels()
            if self._lyrics_window and self._lyrics_window.isVisible():
                self._lyrics_window.update_time(pos)
            # A-B repeat
            if self.settings.get('ab_repeat') and self._a_point is not None and self._b_point is not None:
                if self._a_point <= pos >= self._b_point:
                    self.engine.seek(self._a_point)
            if self.is_playing and now - self._last_auto_next > 0.8:
                ended = False
                if self.engine.end_counter != self._seen_end_counter: ended = True
                elif dur > 0 and pos >= dur - 0.15 and not self._track_end_scheduled: ended = True
                if ended:
                    self._last_auto_next = now; self._track_end_scheduled = True
                    self.next_track(auto=True)
        elif (self.current_audio_file is None or not self.engine.available) and self.is_playing:
            if self.total_time_sec <= 0: self.total_time_sec = 200.0
            self.current_time_sec += 0.25
            if self.current_time_sec >= self.total_time_sec:
                if now - self._last_auto_next > 0.8:
                    self._last_auto_next = now; self.next_track(auto=True)
            else: self.update_time_labels()

    def seek_audio(self, val):
        ratio = val / 1000.0
        step = int(self.settings.get('seek_step', 10))
        if self.current_audio_file and self.engine.available and self.engine.duration > 0:
            pos = ratio * self.engine.duration
            self.engine.seek(pos); self.current_time_sec = pos
            self._track_end_scheduled = False; self.reset_eof_guard()
        elif self.total_time_sec > 0:
            self.current_time_sec = ratio * self.total_time_sec
        self.update_time_labels()

    # ============ STATS/NOTIFY ============
    def _record_stat(self):
        if not self.settings.get('stats_enabled', False): return
        if not self.playlist_data: return
        p = self.playlist_data[self.current_index].get('path')
        if not p: return
        st = self.settings.setdefault('stats', {})
        st[p] = st.get(p, 0) + 1

    def _maybe_notify_track(self):
        if not self.settings.get('notifications', True): return
        if not self.playlist_data: return
        t = self.playlist_data[self.current_index]
        title = t.get('title',''); artist = t.get('artist','')
        key = (title, artist)
        if key == self._last_notified_track: return
        self._last_notified_track = key
        try:
            subprocess.Popen(['notify-send', 'WLC Player', f"{title} — {artist}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception: pass

    # ============ LYRICS ============
    def toggle_lyrics_window(self):
        if self._lyrics_window is None:
            self._lyrics_window = LyricsWindow(self)
            self._lyrics_window.set_lines(self._lyrics_lines)
        self._lyrics_window.setVisible(not self._lyrics_window.isVisible())
        if self._lyrics_window.isVisible() and self.playlist_data:
            self._lyrics_window.update_time(self.current_time_sec)

    # ============ TAGS/DUPLICATES ============
    def open_tag_editor(self):
        if not self.playlist_data: return
        t = self.playlist_data[self.current_index]
        p = t.get('path')
        if not p or not os.path.exists(p):
            QMessageBox.information(self, 'Теги', 'Немає файлу для редагування'); return
        info = read_tags(p)
        dlg = QDialog(self); dlg.setWindowTitle('Редактор тегів'); dlg.setFixedSize(420, 360); dlg.setStyleSheet(style_dialog())
        lay = QVBoxLayout(dlg)
        edits = {}
        for label, key in [('Назва','title'),('Виконавець','artist'),('Альбом','album'),('Жанр','genre'),('Рік','year'),('Трек','track')]:
            row = QHBoxLayout(); row.addWidget(QLabel(label)); le = QLineEdit(str(info.get(key,''))); edits[key] = le; row.addWidget(le, 1); lay.addLayout(row)
        btn = QPushButton('Зберегти'); lay.addWidget(btn)
        def save():
            try:
                from mutagen import File as MutagenFile
                audio = MutagenFile(p)
                if audio is None: raise Exception('Формат не підтримується mutagen')
                tags = audio.tags
                if tags is None:
                    if audio.__class__.__name__.startswith('MP3'):
                        audio.add_tags(); tags = audio.tags
                    else:
                        raise Exception('Немає тегів')
                mapping = {'title':['TIT2','title','\xa9nam'], 'artist':['TPE1','artist','\xa9ART'], 'album':['TALB','album','\xa9alb'], 'genre':['TCON','genre','\xa9gen'], 'year':['TDRC','date','\xa9day'], 'track':['TRCK','tracknumber','trkn']}
                for key, le in edits.items():
                    val = le.text().strip()
                    if not val: continue
                    for k in mapping.get(key, []):
                        try:
                            tags[k] = [val] if key not in ('track','trkn') else val
                        except Exception:
                            pass
                audio.save()
                QMessageBox.information(dlg, 'OK', 'Збережено')
                self.playlist_data[self.current_index]['title'] = edits['title'].text().strip() or t.get('title','')
                self.playlist_data[self.current_index]['artist'] = edits['artist'].text().strip() or t.get('artist','')
                self.playlist_data[self.current_index]['album'] = edits['album'].text().strip()
                self.playlist_data[self.current_index]['genre'] = edits['genre'].text().strip()
                self.update_ui_for_track(); self.save_state()
            except Exception as e:
                QMessageBox.warning(dlg, 'Помилка', str(e))
        btn.clicked.connect(save); dlg.exec()

    def find_duplicates(self):
        seen = {}; dups = []
        for t in self.library:
            key = (t.get('title','').strip().lower(), t.get('artist','').strip().lower())
            if key[0]:
                if key in seen: dups.append((seen[key], t))
                else: seen[key] = t
        if not dups:
            QMessageBox.information(self, 'Дублікати', 'Дублікатів не знайдено'); return
        dlg = QDialog(self); dlg.setWindowTitle('Дублікати'); dlg.setFixedSize(560, 420); dlg.setStyleSheet(style_dialog())
        lay = QVBoxLayout(dlg); lst = QListWidget()
        for a,b in dups:
            lst.addItem(f"{a.get('title')} — {a.get('artist')} | {os.path.basename(a.get('path',''))} ↔ {os.path.basename(b.get('path',''))}")
        lay.addWidget(lst); btn = QPushButton('Закрити'); btn.clicked.connect(dlg.close); lay.addWidget(btn); dlg.exec()

    def closeEvent(self, event):
        self.save_state(include_position=True)
        self.ui_timer.stop(); self.theme_poll.stop(); self.engine.close()
        event.accept()

# ================== LYRICS WINDOW ==================
class LyricsWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Текст'); self.setFixedSize(420, 520); self.setStyleSheet(style_dialog())
        self.lines = []
        self.lbl = QLabel(''); self.lbl.setAlignment(Qt.AlignmentFlag.AlignCenter); self.lbl.setWordWrap(True)
        lay = QVBoxLayout(self); lay.addWidget(self.lbl)
    def set_lines(self, lines):
        self.lines = lines
        if not lines: self.lbl.setText('Текст не знайдено (.lrc)')
    def update_time(self, t):
        if not self.lines: return
        cur = ''
        for ts, txt in self.lines:
            if ts <= t: cur = txt
            else: break
        self.lbl.setText(cur)

# ================== MAIN ==================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME); app.setDesktopFileName("wlc-player"); app.setFont(QFont("Ubuntu", 10))
    settings = load_settings()
    set_language(settings.get('language','uk'))
    set_theme(resolve_theme(settings.get('theme','liquid')))
    set_accent(settings.get('accent','orange'))

    w = MusicPlayerWindow(settings)
    cli_files = []
    for _arg in sys.argv[1:]:
        _p = _arg
        if _p.startswith("file://"):
            _p = urllib.parse.unquote(urllib.parse.urlparse(_p).path)
        if os.path.exists(_p) and _p.lower().endswith(AUDIO_EXT):
            cli_files.append(_p)
    if cli_files:
        _was_demo = all(t.get('path') is None for t in w.playlist_data)
        if _was_demo: w.playlist_data = []; w.current_index = 0
        for _f in cli_files:
            _a, _t = parse_filename(_f)
            w.playlist_data.append({'path': _f, 'title': _t, 'artist': _a, 'album': '', 'genre': '', 'duration': 0})
        w.rebuild_playlist()
        w.select_track(0 if _was_demo else len(w.playlist_data) - len(cli_files), autoplay=True)
    w.show()
    sys.exit(app.exec())
