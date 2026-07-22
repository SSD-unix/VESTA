import sys
import threading
import subprocess
import os
import uuid
import urllib.request
import urllib.parse
import json
import webbrowser
import shutil
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

import minecraft_launcher_lib

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
from gi.repository import Gtk, Gdk, GLib

APP_VERSION = "1.0"

# ==========================================
# МЕХАНИЗМ АВТОУСТАНОВКИ
# ==========================================
# ==========================================
# МЕХАНИЗМ АВТОУСТАНОВКИ
# ==========================================
def install_and_create_desktop_entry():
    if not getattr(sys, 'frozen', False):
        return

    current_exec_path = os.path.abspath(sys.executable)
    target_dir = os.path.expanduser("~/.local/bin")
    target_exec_path = os.path.join(target_dir, "vesta-launcher")

    # 1. Установка бинарника
    if current_exec_path != target_exec_path:
        print(f"[System] Копирую бинарник из {current_exec_path} в {target_exec_path}...")
        os.makedirs(target_dir, exist_ok=True)
        try:
            shutil.copy2(current_exec_path, target_exec_path)
            os.chmod(target_exec_path, 0o755)
            print("[System] Бинарник успешно установлен!")
        except Exception as e:
            print(f"[System] Ошибка при копировании бинарника: {e}")
            return

    icon_path = os.path.expanduser("~/.minecraft/launcher_bg_v3.png")

    # Убраны любые пустые переносы в начале, добавлены категории
    desktop_content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=VESTA
Comment=Custom Minecraft Launcher
Exec={target_exec_path}
Icon={icon_path}
Terminal=false
Categories=Game;Utility;
StartupWMClass=com.vesta.launcher
""".strip()

    # 2. Создаем ярлык в меню приложений
    apps_dir = os.path.expanduser("~/.local/share/applications")
    app_desktop_file = os.path.join(apps_dir, "vesta-launcher.desktop")

    os.makedirs(apps_dir, exist_ok=True)
    try:
        with open(app_desktop_file, "w", encoding="utf-8") as f:
            f.write(desktop_content + "\n")
        os.chmod(app_desktop_file, 0o755)

        # Принудительно пинаем inotify и xdg, чтобы меню заметило новый файл
        os.utime(apps_dir, None)
        subprocess.run(["update-desktop-database", apps_dir], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["xdg-desktop-menu", "forceupdate"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("[System] Создан .desktop файл в меню")
    except Exception as e:
        print(f"[System] Ошибка создания .desktop файла в меню: {e}")

    # 3. Создаем ярлык прямо на Рабочем столе
    try:
        desktop_dir = subprocess.check_output(["xdg-user-dir", "DESKTOP"]).decode('utf-8').strip()
    except Exception:
        desktop_dir = os.path.expanduser("~/Desktop")
        if not os.path.exists(desktop_dir):
            desktop_dir = os.path.expanduser("~/Рабочий стол")

    if os.path.exists(desktop_dir):
        desktop_shortcut = os.path.join(desktop_dir, "VESTA.desktop")
        try:
            with open(desktop_shortcut, "w", encoding="utf-8") as f:
                f.write(desktop_content + "\n")
            os.chmod(desktop_shortcut, 0o755)
            print("[System] Создан ярлык на Рабочем столе")
        except Exception as e:
            print(f"[System] Ошибка создания ярлыка на рабочем столе: {e}")
Version=1.0
Type=Application
Name=VESTA
Comment=Custom Minecraft Launcher
Exec={target_exec_path}
Icon={icon_path}
Terminal=false
Categories=Game;
StartupWMClass=com.vesta.launcher
"""
        try:
            with open(desktop_file, "w", encoding="utf-8") as f:
                f.write(desktop_content)
            subprocess.run(["update-desktop-database", desktop_dir],
                           check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("[System] Создан .desktop файл")
        except Exception:
            pass

# ==========================================
# МЕХАНИЗМ АВТООБНОВЛЕНИЯ (TURBOGET)
# ==========================================
def auto_update():
    if not getattr(sys, 'frozen', False):
        return

    url = "https://raw.githubusercontent.com/SSD-unix/SSDunix.xyz/refs/heads/main/download/tu-check"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'VESTA Updater'})
        with urllib.request.urlopen(req, timeout=5) as response:
            content = response.read().decode('utf-8')

        for line in content.splitlines():
            if line.startswith("vesta :"):
                parts = line.split(" : ")
                if len(parts) >= 3:
                    download_url = parts[1].strip()
                    desc = parts[2].strip()

                    # Парсим версию из скобок, например: MC launcher [v1.1]
                    match = re.search(r'\[v([0-9\.]+)\]', desc)
                    if match:
                        remote_version = match.group(1)
                        if remote_version != APP_VERSION:
                            print(f"[Updater] Найдена новая версия: v{remote_version}. Скачивание...")
                            temp_file = "/tmp/vesta_update_bin"
                            urllib.request.urlretrieve(download_url, temp_file)

                            target_exec = sys.executable
                            # Удаляем старый файл перед заменой, чтобы обойти ошибку 'Text file busy' в Linux
                            if os.path.exists(target_exec):
                                os.remove(target_exec)

                            shutil.move(temp_file, target_exec)
                            os.chmod(target_exec, 0o755)
                            print(f"[Updater] VESTA успешно обновлена до v{remote_version}! Перезапуск...")

                            # Мгновенный перезапуск лаунчера в новый бинарник
                            os.execv(target_exec, [target_exec] + sys.argv[1:])
    except Exception as e:
        # Молча игнорируем сетевые ошибки, чтобы лаунчер запустился даже без интернета
        pass

# ==========================================
GOOGLE_CLIENT_ID = "xz"
GOOGLE_CLIENT_SECRET = "xz"
# ==========================================

# ==========================================
# ЛОКАЛИЗАЦИЯ И ДАННЫЕ
# ==========================================
TRANSLATIONS = {
    "en": {
        "title": "VESTA", "login_google": "Login with Google", "wait_browser": "Waiting for browser...",
        "logout": "Logout", "nickname": "Nickname", "mods_btn": "📂 Open Mods Folder",
        "play": "PLAY GAME", "settings": "⚙ Settings", "servers": "FEATURED SERVERS",
        "news": "NEWS & UPDATES", "retro_on": "RetroMode: ON", "retro_off": "RetroMode: OFF",
        "copy_ip": "Copy IP", "read_more": "Read →", "close": "Close", "lang": "Language:"
    },
    "ru": {
        "title": "VESTA", "login_google": "Войти через Google", "wait_browser": "Ожидание браузера...",
        "logout": "Выйти", "nickname": "Игровой никнейм", "mods_btn": "📂 Открыть папку модов",
        "play": "ЗАПУСТИТЬ ИГРУ", "settings": "⚙ Настройки", "servers": "СПИСОК СЕРВЕРОВ",
        "news": "НОВОСТИ И ОБНОВЛЕНИЯ", "retro_on": "RetroMode: ВКЛ", "retro_off": "RetroMode: ВЫКЛ",
        "copy_ip": "Копировать", "read_more": "Читать →", "close": "Закрыть", "lang": "Язык:"
    }
}

SERVERS_RETRO = [
    {"name": "Alpha Place", "ip": "alphaplace.net", "ver": "Alpha 1.1.2_01"},
    {"name": "AlwaysAlpha", "ip": "alwaysalpha.net", "ver": "Alpha 1.1.2_01"},
    {"name": "Betacraft", "ip": "betacraft.uk", "ver": "Beta 1.7.3"}
]

SERVERS_MODERN = [
    {"name": "Hypixel", "ip": "mc.hypixel.net", "ver": "1.8 - 1.20+"},
    {"name": "2b2t", "ip": "2b2t.org", "ver": "1.12.2 / 1.20+"},
    {"name": "CubeCraft", "ip": "play.cubecraft.net", "ver": "1.8 - 1.20+"}
]

def categorize_version(name, v_type):
    lower = name.lower()
    if lower.startswith("rd-") or lower.startswith("cave-game"): return "Pre-Classic"
    if lower.startswith("c0.") or "classic" in lower or lower.startswith("c_"): return "Classic"
    if lower.startswith("a1.") or "alpha" in lower or lower.startswith("a_") or "inf-" in lower: return "Alpha"
    if lower.startswith("b1.") or "beta" in lower or lower.startswith("b_"): return "Beta"
    if v_type == "snapshot" or "-pre" in lower or "-rc" in lower or "w" in lower: return "Snapshot"
    return "Release"

# ==========================================
# CSS СТИЛИ
# ==========================================
CSS_STYLE = """
window { background-color: #0d0e15; }

.menu-card {
    background-color: rgba(17, 18, 29, 0.85);
    border-radius: 20px;
    padding: 24px;
    border: 1px solid rgba(255, 255, 255, 0.05);
    box-shadow: 0px 10px 30px rgba(0, 0, 0, 0.5);
}

.main-title {
    font-size: 36px;
    font-weight: 900;
    letter-spacing: 2px;
    color: #ffffff;
}

.section-header {
    font-size: 13px;
    font-weight: bold;
    color: #7f849c;
    margin-bottom: 8px;
}

entry, dropdown, button {
    transition: all 0.2s ease-in-out;
}

entry, dropdown {
    background-color: #181825;
    color: #cdd6f4;
    border-radius: 10px;
    padding: 10px 14px;
    border: 1px solid #313244;
    font-size: 14px;
}
entry:focus, dropdown:focus { border-color: #cba6f7; background-color: #1e1e2e; }

.login-btn {
    background-color: #ffffff;
    color: #0d0e15;
    font-weight: bold;
    border-radius: 10px;
    padding: 12px;
}
.login-btn:hover { background-color: #e0e0e0; }

.logout-btn {
    background-color: transparent;
    color: #f38ba8;
    font-size: 12px;
    font-weight: bold;
    border: 1px solid #f38ba8;
    border-radius: 8px;
    padding: 6px 12px;
}
.logout-btn:hover { background-color: #f38ba8; color: #0d0e15; }

.mods-btn {
    background-color: #1e1e2e;
    color: #89b4fa;
    font-weight: bold;
    border-radius: 10px;
    border: 1px solid #313244;
}
.mods-btn:hover { background-color: #313244; color: #b4befe; }

.play-btn {
    background-color: #a6e3a1;
    color: #0d0e15;
    font-weight: 900;
    font-size: 16px;
    letter-spacing: 1px;
    padding: 16px;
    border-radius: 12px;
    border: none;
    box-shadow: 0px 4px 15px rgba(166, 227, 161, 0.2);
}
.play-btn:hover { background-color: #94e2d5; box-shadow: 0px 6px 20px rgba(148, 226, 213, 0.4); }
.play-btn:disabled { background-color: #313244; color: #585b70; box-shadow: none; }

.retro-btn {
    background-color: #cba6f7;
    color: #11111b;
    font-size: 11px;
    font-weight: bold;
    border-radius: 6px;
    padding: 4px 8px;
}
.retro-btn:hover { background-color: #b4befe; }
.retro-btn.off { background-color: #313244; color: #bac2de; }
.retro-btn.off:hover { background-color: #45475a; }

.server-card, .news-card {
    background-color: #181825;
    border-radius: 12px;
    padding: 12px;
    border: 1px solid #313244;
}
.server-card:hover, .news-card:hover {
    background-color: #1e1e2e;
    border-color: #45475a;
}

.copy-btn {
    background-color: #313244;
    color: #cdd6f4;
    font-size: 11px;
    font-weight: bold;
    border-radius: 6px;
    padding: 6px 10px;
}
.copy-btn:hover { background-color: #89b4fa; color: #11111b; }

progressbar > trough { background-color: #181825; border-radius: 6px; padding: 2px; }
progressbar > trough > progress { background-color: #cba6f7; border-radius: 4px; }

textview { background-color: #11111b; color: #bac2de; font-family: monospace; font-size: 11px; border-radius: 8px; padding: 8px; }
"""

oauth_code = None

class OAuthHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args): return
    def do_GET(self):
        global oauth_code
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        query = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(query)
        if 'code' in params:
            oauth_code = params['code'][0]
            self.wfile.write("<h1>Успешно!</h1><p>Авторизация пройдена, можете закрыть вкладку и вернуться в лаунчер.</p>".encode('utf-8'))
        else:
            self.wfile.write("<h1>Ошибка авторизации</h1>".encode('utf-8'))

class VestaLauncher(Gtk.ApplicationWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_default_size(950, 620)
        self.set_title("VESTA")

        self.apply_css()
        settings = Gtk.Settings.get_default()
        if settings: settings.set_property("gtk-application-prefer-dark-theme", True)

        self.config = self.load_config()
        self.lang = self.config.get("language", "ru")
        self.all_versions_cache = []

        self.overlay = Gtk.Overlay()
        self.set_child(self.overlay)

        self.bg_picture = Gtk.Picture()
        self.bg_picture.set_content_fit(Gtk.ContentFit.COVER)
        self.overlay.set_child(self.bg_picture)

        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.overlay.add_overlay(self.stack)

        self.load_assets()
        self.build_loading_screen()
        self.build_login_screen()
        self.build_main_screen()

        threading.Thread(target=self.fetch_versions, daemon=True).start()

    def t(self, key):
        return TRANSLATIONS.get(self.lang, TRANSLATIONS["en"]).get(key, key)

    def load_config(self):
        config_path = os.path.expanduser("~/.minecraft/vesta_config.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f: return json.load(f)
            except Exception: pass
        return {"google_logged_in": False, "nickname": "", "version": "", "loader_idx": 0, "language": "ru", "retromode": False}

    def save_config(self):
        config_path = os.path.expanduser("~/.minecraft/vesta_config.json")
        try:
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Ошибка сохранения конфига: {e}")

    def load_assets(self):
        mc_dir = os.path.expanduser("~/.minecraft")
        bg_path = os.path.join(mc_dir, "launcher_bg_v3.png")
        bg_url = "https://images.alphacoders.com/134/thumb-1920-1347935.png"

        def download_and_set():
            if not os.path.exists(bg_path):
                try: urllib.request.urlretrieve(bg_url, bg_path)
                except Exception: pass
            GLib.idle_add(self.bg_picture.set_filename, bg_path)

        threading.Thread(target=download_and_set, daemon=True).start()

    def apply_css(self):
        display = Gdk.Display.get_default()
        provider = Gtk.CssProvider()
        provider.load_from_string(CSS_STYLE)
        Gtk.StyleContext.add_provider_for_display(display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    # --- СБОРКА ИНТЕРФЕЙСА ---

    def build_loading_screen(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        box.set_valign(Gtk.Align.CENTER); box.set_halign(Gtk.Align.CENTER)
        box.add_css_class("menu-card")
        spinner = Gtk.Spinner(); spinner.set_size_request(40, 40); spinner.start()
        label = Gtk.Label(label="<span color='#cdd6f4' weight='bold'>Синхронизация среды...</span>", use_markup=True)
        box.append(spinner); box.append(label)
        self.stack.add_named(box, "loading")

    def build_login_screen(self):
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        vbox.add_css_class("menu-card")
        vbox.set_halign(Gtk.Align.CENTER); vbox.set_valign(Gtk.Align.CENTER)
        vbox.set_size_request(380, -1)

        title = Gtk.Label(label="VESTA")
        title.add_css_class("main-title")
        vbox.append(title)

        info = Gtk.Label(label="Требуется привязка Google аккаунта")
        info.add_css_class("section-header")
        vbox.append(info)

        self.login_button = Gtk.Button(label=self.t("login_google"))
        self.login_button.add_css_class("login-btn")
        self.login_button.connect("clicked", self.on_google_login)
        vbox.append(self.login_button)

        self.stack.add_named(vbox, "login")

    def build_main_screen(self):
        main_hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        main_hbox.set_halign(Gtk.Align.CENTER); main_hbox.set_valign(Gtk.Align.CENTER)

        # ЛЕВАЯ КОЛОНКА
        left_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        left_card.add_css_class("menu-card")
        left_card.set_size_request(380, -1)

        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        title = Gtk.Label(label="VESTA")
        title.add_css_class("main-title")
        title.set_hexpand(True); title.set_halign(Gtk.Align.START)

        self.logout_btn = Gtk.Button(label=self.t("logout"))
        self.logout_btn.add_css_class("logout-btn")
        self.logout_btn.set_valign(Gtk.Align.CENTER)
        self.logout_btn.connect("clicked", self.on_logout)

        header_box.append(title); header_box.append(self.logout_btn)
        left_card.append(header_box)

        self.nick_entry = Gtk.Entry()
        self.nick_entry.set_placeholder_text(self.t("nickname"))
        self.nick_entry.set_text(self.config.get("nickname", ""))
        left_card.append(self.nick_entry)

        hbox_selectors = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.version_model = Gtk.StringList.new([])
        self.version_dropdown = Gtk.DropDown(model=self.version_model)
        self.version_dropdown.set_hexpand(True)
        hbox_selectors.append(self.version_dropdown)

        self.loader_model = Gtk.StringList.new(["Vanilla", "Forge", "Fabric"])
        self.loader_dropdown = Gtk.DropDown(model=self.loader_model)
        self.loader_dropdown.set_selected(self.config.get("loader_idx", 0))
        hbox_selectors.append(self.loader_dropdown)
        left_card.append(hbox_selectors)

        self.mods_button = Gtk.Button(label=self.t("mods_btn"))
        self.mods_button.add_css_class("mods-btn")
        self.mods_button.connect("clicked", self.open_mods_folder)
        left_card.append(self.mods_button)

        self.progress = Gtk.ProgressBar()
        left_card.append(self.progress)

        self.play_button = Gtk.Button(label=self.t("play"))
        self.play_button.add_css_class("play-btn")
        self.play_button.connect("clicked", self.on_play_clicked)
        left_card.append(self.play_button)

        # ПРАВАЯ КОЛОНКА
        right_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        right_card.add_css_class("menu-card")
        right_card.set_size_request(380, -1)

        srv_header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.lbl_servers = Gtk.Label(label=self.t("servers"))
        self.lbl_servers.add_css_class("section-header")
        self.lbl_servers.set_hexpand(True); self.lbl_servers.set_halign(Gtk.Align.START)

        self.retro_btn = Gtk.Button()
        self.retro_btn.connect("clicked", self.toggle_retromode)
        self.update_retro_btn_style()

        srv_header.append(self.lbl_servers); srv_header.append(self.retro_btn)
        right_card.append(srv_header)

        self.servers_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        right_card.append(self.servers_box)

        self.lbl_news = Gtk.Label(label=self.t("news"))
        self.lbl_news.add_css_class("section-header")
        self.lbl_news.set_halign(Gtk.Align.START)
        right_card.append(self.lbl_news)

        self.news_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        right_card.append(self.news_box)

        bottom_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        lang_btn = Gtk.Button(label="🌐 Lang: " + self.lang.upper())
        lang_btn.add_css_class("logout-btn")
        lang_btn.connect("clicked", self.toggle_language)
        bottom_box.append(lang_btn)
        right_card.append(bottom_box)

        self.refresh_servers_list()

        main_hbox.append(left_card)
        main_hbox.append(right_card)
        self.stack.add_named(main_hbox, "main")

        threading.Thread(target=self.fetch_news, daemon=True).start()

    # --- ДИНАМИЧЕСКИЕ НОВОСТИ С GITHUB ---
    def fetch_news(self):
        url = "https://raw.githubusercontent.com/SSD-unix/SSDunix.xyz/refs/heads/main/download/news_vest.txt"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (VESTA Launcher)'})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode('utf-8'))
                GLib.idle_add(self.update_news_ui, data)
        except Exception as e:
            fallback_news = [{
                "title": "Нет связи с сервером",
                "date": "Ошибка сети",
                "text": "Не удалось загрузить новости с SSDunix.xyz. Проверьте подключение."
            }]
            GLib.idle_add(self.update_news_ui, fallback_news)

    def update_news_ui(self, news_data):
        while self.news_box.get_first_child() is not None:
            self.news_box.remove(self.news_box.get_first_child())

        for item in news_data:
            self.news_box.append(self.create_news_card(item))
        return False

    def create_news_card(self, item):
        card = Gtk.Button()
        card.add_css_class("news-card")

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)

        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        title = Gtk.Label(label=f"<span color='#cdd6f4' weight='bold'>{item.get('title', 'Новость')}</span>", use_markup=True)
        title.set_hexpand(True); title.set_halign(Gtk.Align.START)

        read_lbl = Gtk.Label(label=f"<span color='#89b4fa' size='small' weight='bold'>{self.t('read_more')}</span>", use_markup=True)

        top.append(title); top.append(read_lbl)

        date = Gtk.Label(label=f"<span color='#7f849c' size='small'>{item.get('date', '')}</span>", use_markup=True)
        date.set_halign(Gtk.Align.START)

        box.append(top); box.append(date)
        card.set_child(box)

        def open_news(btn):
            win = Gtk.Window(title=item.get('title', 'Info'))
            win.set_transient_for(self)
            win.set_modal(True)
            win.set_default_size(400, 300)

            vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
            vbox.set_margin_top(20); vbox.set_margin_bottom(20); vbox.set_margin_start(20); vbox.set_margin_end(20)

            lbl = Gtk.Label(label=item.get('text', 'Нет описания'))
            lbl.set_wrap(True); lbl.set_selectable(True)
            vbox.append(lbl)

            win.set_child(vbox)
            win.present()

        card.connect("clicked", open_news)
        return card

    # --- ИНТЕГРАЦИЯ ФУНКЦИЙ ---
    def toggle_language(self, btn):
        self.lang = "ru" if self.lang == "en" else "en"
        self.config["language"] = self.lang
        self.save_config()
        btn.set_label("🌐 Lang: " + self.lang.upper())

        self.login_button.set_label(self.t("login_google"))
        self.logout_btn.set_label(self.t("logout"))
        self.nick_entry.set_placeholder_text(self.t("nickname"))
        self.mods_button.set_label(self.t("mods_btn"))
        self.play_button.set_label(self.t("play"))
        self.lbl_servers.set_label(self.t("servers"))
        self.lbl_news.set_label(self.t("news"))
        self.update_retro_btn_style()
        self.refresh_servers_list()

    def toggle_retromode(self, btn):
        self.config["retromode"] = not self.config.get("retromode", False)
        self.save_config()
        self.update_retro_btn_style()
        self.refresh_servers_list()
        self.apply_version_filter()

    def update_retro_btn_style(self):
        is_retro = self.config.get("retromode", False)
        self.retro_btn.set_label(self.t("retro_on") if is_retro else self.t("retro_off"))
        if is_retro:
            self.retro_btn.remove_css_class("off")
            self.retro_btn.add_css_class("retro-btn")
        else:
            self.retro_btn.add_css_class("retro-btn")
            self.retro_btn.add_css_class("off")

    def refresh_servers_list(self):
        while self.servers_box.get_first_child() is not None:
            self.servers_box.remove(self.servers_box.get_first_child())

        is_retro = self.config.get("retromode", False)
        servers = SERVERS_RETRO if is_retro else SERVERS_MODERN

        for srv in servers:
            card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            card.add_css_class("server-card")

            info_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            info_box.set_hexpand(True)

            name_lbl = Gtk.Label(label=f"<span color='#cdd6f4' weight='bold'>{srv['name']}</span>", use_markup=True)
            name_lbl.set_halign(Gtk.Align.START)

            ip_lbl = Gtk.Label(label=f"<span color='#7f849c' size='small'>{srv['ip']} • {srv['ver']}</span>", use_markup=True)
            ip_lbl.set_halign(Gtk.Align.START)

            info_box.append(name_lbl); info_box.append(ip_lbl)

            copy_btn = Gtk.Button(label=self.t("copy_ip"))
            copy_btn.add_css_class("copy-btn")
            copy_btn.set_valign(Gtk.Align.CENTER)

            def make_copy_func(ip_address):
                def do_copy(btn):
                    Gdk.Display.get_default().get_clipboard().set_text(ip_address)
                    btn.set_label("✓")
                    GLib.timeout_add(1500, lambda: btn.set_label(self.t("copy_ip")) or False)
                return do_copy

            copy_btn.connect("clicked", make_copy_func(srv['ip']))

            card.append(info_box); card.append(copy_btn)
            self.servers_box.append(card)

    # --- ЗАГРУЗКА ВЕРСИЙ (ФИКС ДЛЯ КОМПИЛЯЦИИ ЧЕРЕЗ URLLIB) ---
    def fetch_versions(self):
        url = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (VESTA Launcher)'})
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                self.all_versions_cache = data.get('versions', [])
                GLib.idle_add(self.apply_version_filter)

        except Exception as e:
            print(f"[Core] Ошибка синхронизации с API Mojang: {e}")
            self.all_versions_cache = [
                {'id': '1.20.4', 'type': 'release'},
                {'id': '1.19.4', 'type': 'release'},
                {'id': '1.12.2', 'type': 'release'},
                {'id': 'a1.1.2_01', 'type': 'old_alpha'}
            ]
            GLib.idle_add(self.apply_version_filter)

    def apply_version_filter(self):
        if not self.all_versions_cache: return False

        saved_version = self.config.get("version", "")
        self.version_model.splice(0, self.version_model.get_n_items(), [])

        is_retro = self.config.get("retromode", False)

        idx_to_select = 0
        added_count = 0

        for v in self.all_versions_cache:
            cat = categorize_version(v['id'], v['type'])
            is_retro_cat = cat in ["Alpha", "Beta", "Classic", "Pre-Classic"] or v['id'].startswith("1.0") or v['id'].startswith("1.1")

            if is_retro and not is_retro_cat: continue
            if not is_retro and (is_retro_cat and cat != "Release"): continue

            display_str = f"{v['id']} [{cat}]"
            self.version_model.append(display_str)

            if v['id'] == saved_version:
                idx_to_select = added_count
            added_count += 1

        if added_count > 0:
            self.version_dropdown.set_selected(idx_to_select)

        if self.config.get("google_logged_in"):
            self.stack.set_visible_child_name("main")
        else:
            self.stack.set_visible_child_name("login")

        return False

    # --- ЗАПУСК ---
    def on_play_clicked(self, button):
        nickname = self.nick_entry.get_text().strip()
        if not nickname:
            self.nick_entry.grab_focus()
            return

        selected_str = self.version_model.get_string(self.version_dropdown.get_selected())
        vanilla_version = selected_str.split(" [")[0] if selected_str else "1.20.4"

        loader_idx = self.loader_dropdown.get_selected()
        loader_choice = self.loader_model.get_string(loader_idx)

        self.config["nickname"] = nickname
        self.config["version"] = vanilla_version
        self.config["loader_idx"] = loader_idx
        self.save_config()

        self.play_button.set_sensitive(False); self.nick_entry.set_sensitive(False)
        self.version_dropdown.set_sensitive(False); self.loader_dropdown.set_sensitive(False)

        threading.Thread(target=self.install_and_launch, args=(nickname, vanilla_version, loader_choice), daemon=True).start()

    def install_and_launch(self, nickname, version, loader_choice):
        mc_dir = os.path.expanduser("~/.minecraft")
        current_max = [100]

        def update_status(status_text):
            GLib.idle_add(self.play_button.set_label, status_text)

        def update_progress(progress):
            if current_max[0] > 0: GLib.idle_add(self.progress.set_fraction, progress / current_max[0])

        def update_max(new_max): current_max[0] = new_max

        callback = {"setStatus": update_status, "setProgress": update_progress, "setMax": update_max}

        try:
            installed_versions = [v['id'] for v in minecraft_launcher_lib.utils.get_installed_versions(mc_dir)]
            launch_version = None

            if loader_choice == "Fabric":
                for v in installed_versions:
                    if 'fabric' in v and version in v:
                        launch_version = v; break
                if not launch_version:
                    update_status("Fabric...")
                    minecraft_launcher_lib.fabric.install_fabric(version, mc_dir)
                    new_installed = [v['id'] for v in minecraft_launcher_lib.utils.get_installed_versions(mc_dir)]
                    for v in new_installed:
                        if 'fabric' in v and version in v:
                            launch_version = v; break
                    minecraft_launcher_lib.install.install_minecraft_version(launch_version, mc_dir, callback=callback)

            elif loader_choice == "Forge":
                for v in installed_versions:
                    if 'forge' in v and version in v:
                        launch_version = v; break
                if not launch_version:
                    forge_version = minecraft_launcher_lib.forge.find_forge_version(version)
                    if forge_version:
                        update_status("Forge...")
                        minecraft_launcher_lib.forge.install_forge_version(forge_version, mc_dir, callback=callback)
                        launch_version = forge_version
                    else: raise Exception("Профиль Forge не найден.")

            elif loader_choice == "Vanilla":
                launch_version = version
                if launch_version not in installed_versions:
                    update_status("Downloading...")
                    minecraft_launcher_lib.install.install_minecraft_version(launch_version, mc_dir, callback=callback)

            update_status("Starting...")
            options = {"username": nickname, "uuid": str(uuid.uuid4()), "token": ""}
            command = minecraft_launcher_lib.command.get_minecraft_command(launch_version, mc_dir, options)

            subprocess.Popen(command, cwd=mc_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            GLib.idle_add(self.reset_ui)

        except Exception as e:
            print(f"Критический сбой: {e}")
            GLib.idle_add(self.play_button.set_label, "ERROR")
            GLib.idle_add(self.reset_ui_with_delay)

    def reset_ui(self):
        self.play_button.set_sensitive(True); self.nick_entry.set_sensitive(True)
        self.version_dropdown.set_sensitive(True); self.loader_dropdown.set_sensitive(True)
        self.play_button.set_label(self.t("play"))
        self.progress.set_fraction(0.0)
        return False

    def reset_ui_with_delay(self):
        GLib.timeout_add(3000, self.reset_ui)
        return False

    # --- GOOGLE AUTH ---
    def on_google_login(self, button):
        self.login_button.set_sensitive(False)
        self.login_button.set_label(self.t("wait_browser"))
        threading.Thread(target=self.auth_with_google, daemon=True).start()

    def auth_with_google(self):
        global oauth_code
        oauth_code = None
        server = HTTPServer(('localhost', 8080), OAuthHandler)
        auth_url = (
            f"https://accounts.google.com/o/oauth2/v2/auth?"
            f"client_id={GOOGLE_CLIENT_ID}&"
            f"redirect_uri=http://localhost:8080&"
            f"response_type=code&"
            f"scope=email%20profile"
        )
        webbrowser.open(auth_url)
        server.handle_request()

        if oauth_code:
            self.exchange_google_token()
        else:
            GLib.idle_add(self.login_button.set_sensitive, True)
            GLib.idle_add(self.login_button.set_label, self.t("login_google"))

    def exchange_google_token(self):
        data = urllib.parse.urlencode({
            'client_id': GOOGLE_CLIENT_ID,
            'client_secret': GOOGLE_CLIENT_SECRET,
            'code': oauth_code,
            'grant_type': 'authorization_code',
            'redirect_uri': 'http://localhost:8080'
        }).encode('utf-8')

        req = urllib.request.Request('https://oauth2.googleapis.com/token', data=data)
        try:
            with urllib.request.urlopen(req) as response:
                token_info = json.loads(response.read())
                access_token = token_info['access_token']

                req_profile = urllib.request.Request('https://www.googleapis.com/oauth2/v2/userinfo')
                req_profile.add_header('Authorization', f'Bearer {access_token}')
                with urllib.request.urlopen(req_profile) as prof_res:
                    profile = json.loads(prof_res.read())
                    google_name = profile.get('given_name', profile.get('name', 'Player')).replace(" ", "_")

                self.config["google_logged_in"] = True
                if not self.config.get("nickname"):
                    self.config["nickname"] = google_name
                self.save_config()

                GLib.idle_add(self.nick_entry.set_text, self.config["nickname"])
                GLib.idle_add(self.stack.set_visible_child_name, "main")

        except Exception as e:
            print(f"[Google] Ошибка обмена токенов: {e}")
            GLib.idle_add(self.login_button.set_sensitive, True)
            GLib.idle_add(self.login_button.set_label, "Ошибка. Попробовать снова")

    def on_logout(self, button):
        self.config["google_logged_in"] = False
        self.save_config()
        self.login_button.set_sensitive(True)
        self.login_button.set_label(self.t("login_google"))
        self.stack.set_visible_child_name("login")

    def open_mods_folder(self, button):
        mods_dir = os.path.join(os.path.expanduser("~/.minecraft"), "mods")
        os.makedirs(mods_dir, exist_ok=True)
        subprocess.Popen(['xdg-open', mods_dir])


class VestaApp(Gtk.Application):
    def __init__(self): super().__init__(application_id="com.vesta.launcher")
    def do_activate(self): win = VestaLauncher(application=self); win.present()

if __name__ == '__main__':
    install_and_create_desktop_entry()
    auto_update()
    app = VestaApp()
    sys.exit(app.run(sys.argv))
