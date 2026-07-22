# 🚀 VESTA Minecraft Launcher

A modern, lightweight, and stylish Minecraft launcher written in Python with GTK4, featuring Google OAuth2 authentication, mod support (Fabric/Forge), and seamless system integration.

[🇷🇺 Русская версия](#русская-версия) | [📝 English](#english-version)

---

## English Version

### ✨ Features

- **Modern GTK4 Interface** – Smooth animations, dark theme support, and custom CSS styling
- **Google OAuth2 Authentication** – Secure login via Google account without storing passwords
- **Mod Support** – Automatic download and deployment of **Fabric** and **Forge** loaders, plus vanilla versions
- **System Integration** – Auto-installation and `.desktop` file creation when compiled to executable
- **Asynchronous Operations** – Background downloads and game launching without UI blocking
- **Built-in Debugging** – Convenient debug panel with launch and download logs

### 📋 Requirements

#### System Dependencies (Ubuntu/Debian)
```bash
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0
```

#### Python Dependencies
```bash
pip install minecraft-launcher-lib PyGObject
```

### 🛠 Installation & Setup

#### 1. Configure Google OAuth2
Before running, set up Google API credentials (defaults are placeholders "xz"):

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project and configure the OAuth consent screen (request `email` and `profile` scopes)
3. Create OAuth credentials (OAuth client ID) as a **Web application**
4. Add `http://localhost:8080` to authorized redirect URIs
5. Replace the credentials in your code:
   ```python
   GOOGLE_CLIENT_ID = "YOUR_CLIENT_ID"
   GOOGLE_CLIENT_SECRET = "YOUR_CLIENT_SECRET"
   ```

#### 2. Run from Source
```bash
python3 vesta_launcher.py
```

#### 3. Build Executable (Optional)
For system integration to work, compile with PyInstaller:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed vesta_launcher.py
```

The launcher automatically integrates itself into the system on first run.

### 📁 Configuration & File Structure

All launcher files are stored in the standard Minecraft directory:

| Component | Path | Description |
|-----------|------|-------------|
| **Config File** | `~/.minecraft/vesta_config.json` | Stores selected username, version, loader (Forge/Fabric), and other preferences |
| **Launcher Background** | `~/.minecraft/launcher_bg_v3.png` | Background image (auto-downloaded on first launch) |
| **Mods Folder** | `~/.minecraft/mods/` | Directly accessible via "Open Mods Folder" button |
| **Executable** | `~/.local/bin/vesta-launcher` | Auto-installed copy when compiling to binary |
| **Desktop Shortcut** | `~/.local/share/applications/vesta-launcher.desktop` | System application menu integration |

### 🔧 Development

- **Language:** Python 3
- **GUI Framework:** GTK4 (PyGObject)
- **Game Library:** minecraft-launcher-lib
- **Architecture:** Asynchronous with background threading

### 📄 License

This project is licensed under the **GNU General Public License v3.0** (GPL-3.0).

You are free to:
- ✅ Use, modify, and distribute this software
- ✅ Use it for commercial purposes
- ✅ Private use

Under the following conditions:
- 📋 Include a copy of the license and copyright notice
- 📖 State changes made to the code
- 🔓 Disclose source code when distributing
- 📚 Use the same license (GPL-3.0) for modifications

For more details, see the [LICENSE](LICENSE) file or visit [https://www.gnu.org/licenses/gpl-3.0.html](https://www.gnu.org/licenses/gpl-3.0.html).

---

## Русская версия

### ✨ Особенности

- **Современный интерфейс (GTK4)** – Плавные анимации, встроенная поддержка темной темы и кастомная CSS-стилизация
- **Google OAuth2** – Безопасная авторизация через аккаунт Google без необходимости вводить пароль напрямую в лаунчер
- **Поддержка модов** – Автоматическое скачивание и развертывание сред **Fabric** и **Forge**, а также ванильных версий
- **Автоматическая интеграция в систему** – При сборке в исполняемый файл, лаунчер автоматически пропишет себя в систему
- **Асинхронность** – Скачивание ассетов ядра и запуск игры происходят в фоновых потоках, не блокируя пользовательский интерфейс
- **Встроенная отладка** – Удобная выезжающая панель с логами запуска и скачивания

### 📋 Требования и зависимости

#### Системные пакеты (на примере Ubuntu/Debian)
```bash
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0
```

#### Python библиотеки
```bash
pip install minecraft-launcher-lib PyGObject
```

### 🛠 Установка и запуск

#### 1. Настройка Google OAuth
Перед запуском необходимо настроить учетные данные Google API, так как по умолчанию в коде стоят заглушки ("xz").

1. Перейдите в [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте новый проект и настройте экран согласия OAuth (укажите области доступа `email` и `profile`)
3. Создайте учетные данные (OAuth client ID) типа **Web application**
4. Добавьте `http://localhost:8080` в список разрешенных URI перенаправления
5. Скопируйте ваши ключи и замените соответствующие строки в исходном коде:
   ```python
   GOOGLE_CLIENT_ID = "ВАШ_CLIENT_ID"
   GOOGLE_CLIENT_SECRET = "ВАШ_CLIENT_SECRET"
   ```

#### 2. Запуск из исходников
```bash
python3 vesta_launcher.py
```

#### 3. Компиляция в бинарный файл (Опционально)
Чтобы сработал механизм автоустановки и создания `.desktop` файла, скрипт нужно скомпилировать с помощью PyInstaller:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed vesta_launcher.py
```

При первом запуске скомпилированного файла лаунчер автоматически пропишет себя в систему.

### 📁 Структура файлов и конфигурация

Все рабочие файлы лаунчера хранятся в стандартной директории Minecraft:

| Компонент | Путь | Описание |
|-----------|------|---------|
| **Файл конфигурации** | `~/.minecraft/vesta_config.json` | Сохраняет выбранный никнейм, версию, загрузчик (Forge/Fabric) и другие настройки |
| **Фон лаунчера** | `~/.minecraft/launcher_bg_v3.png` | Фоновое изображение (скачивается автоматически при первом запуске) |
| **Папка с модами** | `~/.minecraft/mods/` | Открывается напрямую по кнопке "Открыть папку модов" из интерфейса |
| **Исполняемый файл** | `~/.local/bin/vesta-launcher` | Куда лаунчер копирует себя при автоустановке |
| **Ярлык Linux** | `~/.local/share/applications/vesta-launcher.desktop` | Файл интеграции в системное меню приложений |

### 🔧 Разработка

- **Язык:** Python 3
- **Framework GUI:** GTK4 (PyGObject)
- **Библиотека игры:** minecraft-launcher-lib
- **Архитектура:** Асинхронная с фоновыми потоками

### 📄 Лицензия

Этот проект лицензирован под **GNU General Public License v3.0** (GPL-3.0).

Вы можете:
- ✅ Использовать, изменять и распространять это ПО
- ✅ Использовать в коммерческих целях
- ✅ Личное использование

При соблюдении следующих условий:
- 📋 Включить копию лицензии и уведомление об авторских правах
- 📖 Указать внесенные изменения в код
- 🔓 Раскрыть исходный код при распространении
- 📚 Использовать ту же лицензию (GPL-3.0) для модификаций

Для подробной информации смотрите файл [LICENSE](LICENSE) или посетите [https://www.gnu.org/licenses/gpl-3.0.html](https://www.gnu.org/licenses/gpl-3.0.html).

---

## 🤝 Contributing

Feel free to fork, modify, and improve this project! Pull requests are welcome.

## 📧 Support

For issues or questions, please open an issue in the [GitHub repository](https://github.com/SSD-unix/VESTA).
