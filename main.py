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
from http.server import BaseHTTPRequestHandler, HTTPServer

import minecraft_launcher_lib

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
from gi.repository import Gtk, Gdk, GLib, Gio

# ==========================================
# МЕХАНИЗМ АВТОУСТАНОВКИ
# ==========================================
def install_and_create_desktop_entry():
    if not getattr(sys, 'frozen', False):
        return

    current_exec_path = os.path.abspath(sys.executable)
    target_dir = os.path.expanduser("~/.local/bin")
    target_exec_path = os.path.join(target_dir, "vesta-launcher")

    if current_exec_path != target_exec_path:
        print(f"[System] Копирую бинарник из {current_exec_path} в {target_exec_path}...")
        os.makedirs(target_dir, exist_ok=True)
        try:
            shutil.copy2(current_exec_path, target_exec_path)
            print("[System] Бинарник успешно установлен!")
        except Exception as e:
            print(f"[System] Ошибка при копировании бинарника: {e}")
            return

    desktop_dir = os.path.expanduser("~/.local/share/applications")
    desktop_file = os.path.join(desktop_dir, "vesta-launcher.desktop")

    if os.path.exists(desktop_file) and current_exec_path == target_exec_path:
        return

    os.makedirs(desktop_dir, exist_ok=True)
    icon_path = os.path.expanduser("~/.minecraft/launcher_bg_v3.png")

    desktop_content = f"""[Desktop Entry]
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
    except Exception as e:
        print(f"[System] Ошибка создания .desktop файла: {e}")

# ==========================================
GOOGLE_CLIENT_ID = "xz"
GOOGLE_CLIENT_SECRET = "xz"
# ==========================================

CSS_STYLE = """
window { background-color: #0d0e15; }
headerbar { background-color: #11121d; border-bottom: 1px solid #1f2030; }

.menu-card {
    background-color: rgba(17, 18, 29, 0.85);
    border-radius: 24px;
    padding: 35px;
    border: 1px solid rgba(255, 255, 255, 0.05);
    box-shadow: 0px 15px 40px rgba(0, 0, 0, 0.6);
}

.main-title {
    font-size: 48px;
    font-weight: 900;
    letter-spacing: 3px;
    margin-bottom: 10px;
    color: #ffffff;
}

entry, dropdown {
    background-color: #161724;
    color: #cdd6f4;
    border-radius: 10px;
    padding: 10px 14px;
    border: 1px solid #27293d;
    font-size: 14px;
}
entry:focus { border-color: #585b70; }

.login-btn {
    background-color: #ffffff;
    color: #0d0e15;
    font-weight: bold;
    font-size: 14px;
    border-radius: 10px;
    padding: 12px;
    margin-top: 15px;
}
.login-btn:hover { background-color: #e0e0e0; }
.login-btn:disabled { opacity: 0.5; }

.logout-btn {
    background-color: transparent;
    color: #f38ba8;
    font-size: 12px;
    font-weight: bold;
    border: 1px solid #f38ba8;
    border-radius: 8px;
    padding: 4px 10px;
}
.logout-btn:hover { background-color: #f38ba8; color: #0d0e15; }

.mods-btn {
    background-color: #212335;
    color: #cba6f7;
    font-weight: bold;
    border-radius: 10px;
    border: 1px solid #30334f;
}
.mods-btn:hover { background-color: #2b2e48; }

.play-btn {
    background-color: #a6e3a1;
    color: #0d0e15;
    font-weight: bold;
    font-size: 16px;
    letter-spacing: 1px;
    padding: 14px;
    border-radius: 12px;
    border: none;
}
.play-btn:hover { background-color: #bcffd0; }
.play-btn:disabled { background-color: #1f2030; color: #585b70; }

progressbar > trough { background-color: #161724; border-radius: 6px; padding: 2px; }
progressbar > trough > progress { background-color: #a6e3a1; border-radius: 4px; }

expander { title { color: #585b70; font-size: 12px; } }
textview { background-color: #090a0f; color: #7f849c; font-family: monospace; font-size: 11px; border-radius: 8px; padding: 8px; }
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
        self.set_default_size(850, 580)
        self.set_title("VESTA")

        self.apply_css()
        settings = Gtk.Settings.get_default()
        if settings: settings.set_property("gtk-application-prefer-dark-theme", True)

        self.config = self.load_config()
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

    def load_config(self):
        config_path = os.path.expanduser("~/.minecraft/vesta_config.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f: return json.load(f)
            except Exception: pass
        return {"google_logged_in": False, "nickname": "", "version": "", "loader_idx": 0}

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
        info.add_css_class("expander")
        vbox.append(info)

        self.login_button = Gtk.Button(label="Войти через Google")
        self.login_button.add_css_class("login-btn")
        self.login_button.connect("clicked", self.on_google_login)
        vbox.append(self.login_button)

        self.stack.add_named(vbox, "login")

    def build_main_screen(self):
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        vbox.add_css_class("menu-card")
        vbox.set_halign(Gtk.Align.CENTER); vbox.set_valign(Gtk.Align.CENTER)
        vbox.set_size_request(420, -1)

        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        title = Gtk.Label(label="VESTA")
        title.add_css_class("main-title")
        title.set_hexpand(True)
        title.set_halign(Gtk.Align.START)

        logout_btn = Gtk.Button(label="Выйти")
        logout_btn.add_css_class("logout-btn")
        logout_btn.set_valign(Gtk.Align.CENTER)
        logout_btn.connect("clicked", self.on_logout)

        header_box.append(title)
        header_box.append(logout_btn)
        vbox.append(header_box)

        self.nick_entry = Gtk.Entry()
        self.nick_entry.set_placeholder_text("Игровой никнейм")
        self.nick_entry.set_text(self.config.get("nickname", ""))
        vbox.append(self.nick_entry)

        hbox_selectors = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.version_model = Gtk.StringList.new([])
        self.version_dropdown = Gtk.DropDown(model=self.version_model)
        self.version_dropdown.set_hexpand(True)
        hbox_selectors.append(self.version_dropdown)

        self.loader_model = Gtk.StringList.new(["Vanilla", "Forge", "Fabric"])
        self.loader_dropdown = Gtk.DropDown(model=self.loader_model)
        self.loader_dropdown.set_selected(self.config.get("loader_idx", 0))
        hbox_selectors.append(self.loader_dropdown)
        vbox.append(hbox_selectors)

        self.mods_button = Gtk.Button(label="📂 Открыть папку модов")
        self.mods_button.add_css_class("mods-btn")
        self.mods_button.connect("clicked", self.open_mods_folder)
        vbox.append(self.mods_button)

        self.progress = Gtk.ProgressBar()
        vbox.append(self.progress)

        self.play_button = Gtk.Button(label="ЗАПУСТИТЬ ИГРУ")
        self.play_button.add_css_class("play-btn")
        self.play_button.connect("clicked", self.on_play_clicked)
        vbox.append(self.play_button)

        self.expander = Gtk.Expander(label="Консоль отладки")
        self.log_buffer = Gtk.TextBuffer()
        self.log_view = Gtk.TextView(buffer=self.log_buffer)
        self.log_view.set_editable(False); self.log_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        scroll = Gtk.ScrolledWindow(); scroll.set_child(self.log_view); scroll.set_size_request(-1, 110)
        self.expander.set_child(scroll)
        vbox.append(self.expander)

        self.stack.add_named(vbox, "main")

    def on_google_login(self, button):
        self.login_button.set_sensitive(False)
        self.login_button.set_label("Ожидание браузера...")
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
            GLib.idle_add(self.login_button.set_label, "Войти через Google")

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
        self.login_button.set_label("Войти через Google")
        self.stack.set_visible_child_name("login")

    def log(self, text):
        def _append():
            end_iter = self.log_buffer.get_end_iter()
            self.log_buffer.insert(end_iter, text + "\n")
            mark = self.log_buffer.create_mark(None, self.log_buffer.get_end_iter(), False)
            self.log_view.scroll_to_mark(mark, 0.0, True, 0.0, 1.0)
        GLib.idle_add(_append)

    def apply_css(self):
        display = Gdk.Display.get_default()
        provider = Gtk.CssProvider()
        provider.load_from_string(CSS_STYLE)
        Gtk.StyleContext.add_provider_for_display(display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def open_mods_folder(self, button):
        mods_dir = os.path.join(os.path.expanduser("~/.minecraft"), "mods")
        os.makedirs(mods_dir, exist_ok=True)
        subprocess.Popen(['xdg-open', mods_dir])

    def fetch_versions(self):
        try:
            versions = minecraft_launcher_lib.utils.get_version_list()
            releases = [v['id'] for v in versions if v['type'] == 'release']
            GLib.idle_add(self.on_versions_ready, releases)
        except Exception:
            GLib.idle_add(self.on_versions_ready, ["1.20.4", "1.19.4"])

    def on_versions_ready(self, versions):
        saved_version = self.config.get("version", "")
        for idx, v in enumerate(versions):
            self.version_model.append(v)
            if v == saved_version: self.version_dropdown.set_selected(idx)

        if self.config.get("google_logged_in"):
            self.stack.set_visible_child_name("main")
        else:
            self.stack.set_visible_child_name("login")
        return False

    def on_play_clicked(self, button):
        nickname = self.nick_entry.get_text().strip()
        if not nickname:
            self.nick_entry.grab_focus()
            return

        vanilla_version = self.version_model.get_string(self.version_dropdown.get_selected())
        loader_idx = self.loader_dropdown.get_selected()
        loader_choice = self.loader_model.get_string(loader_idx)

        self.config["nickname"] = nickname
        self.config["version"] = vanilla_version
        self.config["loader_idx"] = loader_idx
        self.save_config()

        self.play_button.set_sensitive(False); self.nick_entry.set_sensitive(False)
        self.version_dropdown.set_sensitive(False); self.loader_dropdown.set_sensitive(False)
        self.log_buffer.set_text("")

        threading.Thread(target=self.install_and_launch, args=(nickname, vanilla_version, loader_choice), daemon=True).start()

    def install_and_launch(self, nickname, version, loader_choice):
        mc_dir = os.path.expanduser("~/.minecraft")
        current_max = [100]

        def update_status(status_text):
            GLib.idle_add(self.play_button.set_label, status_text)
            self.log(f"[Загрузка] {status_text}")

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
                    update_status("Сборка Fabric ядра...")
                    minecraft_launcher_lib.fabric.install_fabric(version, mc_dir)
                    new_installed = [v['id'] for v in minecraft_launcher_lib.utils.get_installed_versions(mc_dir)]
                    for v in new_installed:
                        if 'fabric' in v and version in v:
                            launch_version = v; break
                    minecraft_launcher_lib.install.install_minecraft_version(launch_version, mc_dir, callback=callback)
                else: self.log("[Запуск] Fabric обнаружен локально.")

            elif loader_choice == "Forge":
                for v in installed_versions:
                    if 'forge' in v and version in v:
                        launch_version = v; break
                if not launch_version:
                    forge_version = minecraft_launcher_lib.forge.find_forge_version(version)
                    if forge_version:
                        update_status("Развертывание Forge...")
                        minecraft_launcher_lib.forge.install_forge_version(forge_version, mc_dir, callback=callback)
                        launch_version = forge_version
                    else: raise Exception("Профиль Forge не найден.")
                else: self.log("[Запуск] Forge обнаружен локально.")

            elif loader_choice == "Vanilla":
                launch_version = version
                if launch_version not in installed_versions:
                    update_status("Индексация ресурсов ядра...")
                    minecraft_launcher_lib.install.install_minecraft_version(launch_version, mc_dir, callback=callback)
                else: self.log("[Запуск] Ванилла обнаружена локально.")

            update_status("Runtime старт...")
            options = {"username": nickname, "uuid": str(uuid.uuid4()), "token": ""}
            command = minecraft_launcher_lib.command.get_minecraft_command(launch_version, mc_dir, options)

            process = subprocess.Popen(command, cwd=mc_dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in process.stdout: self.log(f"[ИГРА]: {line.strip()}")

            GLib.idle_add(self.reset_ui)

        except Exception as e:
            self.log(f"[Критический сбой]: {e}")
            GLib.idle_add(self.play_button.set_label, "ОШИБКА РАЙНТАЙМА")
            GLib.idle_add(self.reset_ui_with_delay)

    def reset_ui(self):
        self.play_button.set_sensitive(True); self.nick_entry.set_sensitive(True)
        self.version_dropdown.set_sensitive(True); self.loader_dropdown.set_sensitive(True)
        self.play_button.set_label("ЗАПУСТИТЬ ИГРУ")
        self.progress.set_fraction(0.0)
        return False

    def reset_ui_with_delay(self):
        GLib.timeout_add(3000, self.reset_ui)
        return False

class VestaApp(Gtk.Application):
    def __init__(self): super().__init__(application_id="com.vesta.launcher")
    def do_activate(self): win = VestaLauncher(application=self); win.present()

if __name__ == '__main__':
    install_and_create_desktop_entry()
    app = VestaApp()
    sys.exit(app.run(sys.argv))
