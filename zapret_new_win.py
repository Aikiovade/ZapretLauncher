import flowseal
import ctypes
import hashlib
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import threading
import time

import traceback
import urllib.parse
import urllib.request
import zipfile


import psutil
import pystray as pystray
from PIL import Image as Image, ImageDraw as ImageDraw

import ed25519

# ======================================================================
# 1. КОНФИГУРАЦИЯ И ПУТИ
# ======================================================================
CURRENT_VERSION = "17.6"
UPDATE_VERSION_URL = (
    "https://raw.githubusercontent.com/Aikiovade/ZapretLauncher/main/update_info.json"
)

DATA_ARCHIVE_NAME = "zapret_data.zip"
FOLDER_NAME = flowseal.FOLDER_NAME
DEFAULT_BAT = "general (ALT).bat"
CONFIG_FILE_NAME = "launcher_config.json"
LOG_FILE_NAME = "launcher_debug.txt"

TGWS_PROXY_EXE = "TgWsProxy_windows.exe"  # TgWsProxy — запускается из папки zapret
GAME_FILTER_FILE = "game_filter.enabled"
USER_LIST_FILES = (
    "list-general-user.txt",
    "list-exclude-user.txt",
    "ipset-exclude-user.txt",
    "ipset-all-user.txt",
)
UPDATE_ALLOWED_HOSTS = (
    "github.com",
    "objects.githubusercontent.com",
    "raw.githubusercontent.com",
)
UPDATE_REPO_PATH = "/Aikiovade/ZapretLauncher/"
DISCORD_CLIENT_ID = "1553946245704192142"  # G12: Client ID приложения Discord (пусто = presence выключен; см. HANDOFF)
DISCORD_REPO_URL = "https://github.com/Aikiovade/ZapretLauncher"
INSTALL_DIR_NAME = "ZapretLauncher"  # Program Files\ZapretLauncher (совпадает с .iss)
INSTALLED_EXE_NAME = (
    "Zapret.exe"  # имя exe в установленной версии (для апдейтера-установщика)
)
RENDER_FRAME_MS = 33
RENDER_HIDDEN_MS = 250
RENDER_COMPACT_MS = 100
MAX_UPDATE_BYTES = 200 * 1024 * 1024
CONFIG_SCHEMA_VERSION = 2
SOUND_START_FILE = os.path.join("sounds", "start.wav")
SOUND_STOP_FILE = os.path.join("sounds", "stop.wav")

# CHANGELOG:BEGIN (генерируется tools/sync_changelog.py из CHANGELOG.md — не править вручную)
CHANGELOG = [
    (
        "v17.6",
        ["WebView2, анимация и новые звуки", "Flowseal 2.0.0 и восстановление профиля"],
    ),
    (
        "v17.5",
        [
            "+ Windows-интеграция: оверлей статуса на иконке панели задач, кнопки на эскизе (Вкл/Выкл, Тесты, Стратегии), прогресс тестов и загрузки на иконке, вспышка при сбое",
            "+ Самовосстановление («Иммунитет»): лестница restart → пересоздание службы → перепаковка пакета → уведомление, журнал инцидентов, авто-ротация при деградации",
            "+ Конструктор стратегий: визуальная правка winws-параметров, проверка на пробах сервисов, сохранение/экспорт/импорт своих стратегий",
            "+ OSD-уведомление при включении/выключении обхода",
            "+ Новый звук действий (alert-03)",
            "+ Установщик: статичный баннер без анимации и звука, переработанная вёрстка, авто-закрытие финала через 5 секунд",
            "* Исправлено: перепаковка пакета выполняется после остановки службы (не падает на занятом winws.exe)",
            "* Исправлено: лимит размера проверяется для всех файлов при импорте стратегии (zip-бомба)",
            "* Исправлено: гонка самовосстановления (параллельный запуск лечения из watchdog и монитора)",
            "* Исправлено: статус после проверки конструктора восстанавливается по факту работы службы",
            "* Исправлено: кастомные стратегии со словом «service» в имени больше не скрываются из списка",
            "* Исправлено: флаги проверки/лечения не залипают при ошибках; тест блокируется при активных операциях",
            "* Валидация: запрещены кавычки в значениях параметров стратегий",
            "+ Инструмент визуальной проверки установщика (tools/installer_visual_test.py); тесты: 52 pytest, 103 smoke",
        ],
    ),
    (
        "v17.4",
        [
            "+ Запрет обновлён до 1.10.3 (стратегия ALT13, обновлённые списки и утилиты)",
            "+ TgWsProxy обновлён до v1.10.4",
            "+ Новый web-интерфейс (WebView2): локализация RU/EN, мини-оверлей, сортировка стратегий по тестам",
            "+ Менеджер TgProxy: порт, секрет и ссылка для Telegram",
            "+ Поддержка кастомных портов GameFilter из utils/game_filter.enabled",
            "+ User-списки и TCP timestamps настраиваются как в оригинальном service.bat",
            "+ Авто-обновление пакета стратегий Flowseal из настроек",
            "+ Динамический выбор установленной версии пакета",
            "+ Редактор пользовательских списков (web UI)",
            "+ Пробы сервисов (YouTube/Discord/Telegram/Google) и индикатор SRV",
            "+ Авто-подбор лучшей стратегии по доступности сервисов",
            "+ Проверка хэша winws.exe (предупреждение о подмене)",
            "+ Профили сети: стратегия автоматически подбирается по SSID",
            "+ Диагностика сетевых интерфейсов",
            "+ Рабочий каталог перенесён в C:\\ZapretLauncher (старые данные мигрируют автоматически)",
            "+ Новые звуки включения/выключения",
            "+ Watchdog: SCM-проверка, повторные попытки, понятные уведомления",
            "+ CLI (zapret-cli) для управления из консоли",
            "+ Единый CHANGELOG.md как источник «Что нового»",
            "+ Portable-режим: флаг portable.txt рядом с exe — данные пишутся рядом, а не в C:\\ZapretLauncher",
            "+ Каналы обновлений stable/beta и кнопка «Откатиться» (резервная копия предыдущего exe)",
            "+ Авто-качество по железу (low/medium/high) и режим экономии батареи",
            "+ Светлая тема и настраиваемый хоткей включения/выключения",
            "+ Гейминг-режим: приоритет winws и пауза проб при полноэкранной игре",
            "+ Speedtest: замер доступности «до/после» с историей",
            "+ Авто-скрытие окна при простое",
            "+ Динамическая иконка трея, меню быстрых стратегий и Windows-уведомления",
            "+ Подпись манифеста обновлений (Ed25519) и зеркала загрузки",
            "+ Установщик (Inno Setup) и portable-zip сборка",
            "+ График пинга в спарклайне (CPU/RAM/PING)",
            "+ Режимы интерфейса Simple/Advanced/Expert (web)",
            "+ Dev-режим (--dev) с MockBackend — интерфейс без службы и прав администратора",
            "+ Теги и метаданные стратегий (<bat>.json), поиск по тегам",
            "+ Авто-ротация стратегии при деградации доступности",
            "+ Lite-сборка ZapretLite.exe без встроенного пакета (докачивается при первом старте)",
            "+ Локальные крашрепорты и их хвост в «Сообщить о проблеме»",
            "+ Мастер первого запуска и подсказки-тултипы",
            "+ pre-commit (ruff + smoke + синхронизация CHANGELOG)",
            "+ Discord Rich Presence: стратегия, состояние, аптайм и кнопка установки (по умолчанию выключено)",
            "+ Обновление установленной версии через Setup.exe (SSL + sha256 + Ed25519-подпись); portable — self-update",
            "+ Данные перенесены в %ProgramData%\\ZapretLauncher (DACL Administrators/Users, автомиграция)",
            "+ Анимация запуска приложения (кольца + логотип; пропуск кликом; отключается в настройках)",
            "+ Живой фон web-UI: частицы по настройке «Эффекты» (плотность зависит от качества)",
            "+ Пульсация главного круга при включённом обходе",
            "+ Установщик: тёмный стиль, брендинг мастера, страница «Что внутри», выбор WebView2/Tk",
            "+ Discord: Client ID вшивается в сборку (tools/set_discord_id.py) — пользователю вводить ничего не нужно; статус подключения под тумблером",
            "+ Анимация запуска прокачана: вращающиеся дуги, частицы, glow (2.4 с, пропуск кликом)",
            "+ Установщик «вау»: фоновая графика мастера, звуковое сопровождение, брендинг приветствия и финала",
            "* Апдейтер: обязательные SSL и проверка хэша, без bat и TEMP-подмены",
            "* Безопасность: убраны shell-запуски и SeDebugPrivilege, файлы больше не скрываются",
            "* Производительность: пауза рендера в трее, 30 FPS, кэш цветов",
            "* Автозапуск сохраняется в настройках и отключается по-настоящему",
            "* Единое ядро тестов стратегий; конфиг не теряет настройки между Tk и web",
            "* Запоминается последнее состояние обхода (ON/OFF)",
            "* Исправлено: восстановление повреждённого рабочего пакета (стратегии и TgProxy больше не пропадают)",
            "* Исправлены: кнопка «Экспорт», счётчик аптайма, гонка распаковки архива",
        ],
    ),
    (
        "v17.3",
        [
            "+ Кнопка отключения уведомлений (только на главном экране)",
            "+ Исправлен автозапуск — теперь через ярлык (работает при переносе .exe)",
            "+ Версия 17.3",
        ],
    ),
    (
        "v17.2",
        [
            "* Фикс: Устранена проблема с падением программы каждые 3-5 секунд",
            "* Фикс: Watchdog теперь запускает службу в отдельном потоке",
            "* Фикс: Оптимизирован счётчик аптайма",
        ],
    ),
    (
        "v17.1",
        [
            "* Фикс: все профили теперь корректно отображаются в списке",
            "* Фикс: TgWsProxy теперь корректно запускается (поиск в bin/)",
            "* Фикс taskkill — убирает прокси без лишних кавычек",
        ],
    ),
    (
        "v17.0",
        [
            "+ TgWsProxy — кнопка запуска/остановки прокси для Telegram",
            "+ Watchdog с авто-рестартом — служба упала и сама поднялась",
            "+ Пинг в HUD (CPU / RAM / PING обновляются в реальном времени)",
            "+ Детектор обхода — проверяет discord.com и показывает ✓/✗",
            "+ Быстрая смена стратегии без стоп/старт — hot-switch на лету",
            "+ Статистика: суммарный аптайм и кол-во запусков",
            "+ Экспорт и импорт конфига одной кнопкой",
            "+ Мини-оверлей (compact mode) — окно 220×50 поверх всех",
            "+ Стратегия и аптайм в tooltip системного трея",
            "+ Имя активной стратегии под кнопкой START / таймером",
            "+ Обновление запрета до версии 1.10.0",
            "- Убраны музыкальные кнопки (Русский / Американец)",
            "* Фикс кодировки .bat файлов (utf-8 + cp1251 fallback)",
            "* Фикс SSL: нормальная проверка → fallback без проверки",
        ],
    ),
    (
        "v16.7",
        [
            "+ Новые стратегии: FAKE TLS AUTO, SIMPLE FAKE и др.",
            "+ Поддержка тем оформления",
            "+ Мультиязычность (RU / EN)",
            "+ Автозапуск через реестр",
            "+ Системное тестирование стратегий",
            "+ Иконка в трее",
        ],
    ),
    (
        "v16.0",
        [
            "+ Первая публичная версия ZapretLauncher",
            "+ Запуск обхода через Windows Service",
            "+ Пользовательский интерфейс на tkinter Canvas",
            "+ Анимация и HUD",
        ],
    ),
]
# CHANGELOG:END

TARGET_PROCESSES = ["winws.exe"]
WINDOW_WIDTH = 500
WINDOW_HEIGHT = 800

# --- ОПРЕДЕЛЕНИЕ ПУТЕЙ ---
if getattr(sys, "frozen", False):
    EXE_DIR = os.path.dirname(sys.executable)
else:
    EXE_DIR = os.path.dirname(os.path.abspath(__file__))

PORTABLE_FLAG_FILE = "portable.txt"
PORTABLE_DATA_DIR = "ZapretLauncher_data"


def _portable_requested():
    """Portable-режим: файл portable.txt рядом с exe или аргумент --portable."""
    try:
        if "--portable" in sys.argv:
            return True
        return os.path.exists(os.path.join(EXE_DIR, PORTABLE_FLAG_FILE))
    except Exception:
        return False


def _portable_dir():
    return os.path.join(EXE_DIR, PORTABLE_DATA_DIR)


def _programdata_dir():
    """E2: общий каталог данных для установленной версии (%ProgramData%\\ZapretLauncher)."""
    base = os.environ.get("ProgramData") or os.path.join(
        os.environ.get("SystemDrive", "C:") + os.sep, "ProgramData"
    )
    return os.path.join(base, INSTALL_DIR_NAME)


def _dir_writable(path):
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, ".write_probe")
        with open(probe, "w") as f:
            f.write("ok")
        os.remove(probe)
        return True
    except Exception:
        return False


def _pick_data_dir():
    r"""Рабочий каталог: ZAPRET_DATA_DIR (тесты) → portable → %ProgramData% → C:\ZapretLauncher → %LOCALAPPDATA%."""
    legacy = os.path.join(
        os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "ZapretLauncher"
    )
    env_dir = (os.environ.get("ZAPRET_DATA_DIR") or "").strip()
    if env_dir and _dir_writable(env_dir):
        return env_dir, legacy
    if _portable_requested():
        portable = _portable_dir()
        if _dir_writable(portable):
            return portable, legacy
    if os.path.isfile(os.path.join(legacy, CONFIG_FILE_NAME)) and not os.path.isfile(
        os.path.join(_programdata_dir(), CONFIG_FILE_NAME)
    ):
        return legacy, _programdata_dir()
    programdata = _programdata_dir()
    if _dir_writable(programdata):
        return programdata, legacy
    system_drive = os.environ.get("SystemDrive", "C:")
    preferred = os.path.join(system_drive + os.sep, "ZapretLauncher")
    if _dir_writable(preferred):
        return preferred, legacy
    return legacy, preferred


def _legacy_data_roots():
    """E2: старые каталоги данных (кроме активного) — для миграции и очистки."""
    system_drive = os.environ.get("SystemDrive", "C:")
    roots = [
        os.path.join(
            os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "ZapretLauncher"
        ),
        os.path.join(system_drive + os.sep, "ZapretLauncher"),
    ]
    result = []
    for root in roots:
        try:
            if os.path.realpath(root) != os.path.realpath(APP_DATA_DIR):
                result.append(root)
        except Exception:
            continue
    return result


def is_portable_mode():
    """Активен ли portable-режим (данные лежат рядом с exe)."""
    try:
        return os.path.realpath(APP_DATA_DIR).startswith(
            os.path.realpath(EXE_DIR) + os.sep
        )
    except Exception:
        return False


def data_dir_mode():
    """Где лежат данные: 'portable' | 'programdata' | 'legacy'."""
    try:
        if is_portable_mode():
            return "portable"
        if os.path.realpath(APP_DATA_DIR) == os.path.realpath(_programdata_dir()):
            return "programdata"
    except Exception:
        pass
    return "legacy"


APP_DATA_DIR, LEGACY_DATA_DIR = _pick_data_dir()


def payload_complete(zapret_dir):
    """Полный ли пакет: движок winws + стратегии .bat + TgWsProxy + папка lists."""
    try:
        if not zapret_dir or not os.path.isdir(zapret_dir):
            return False
        if not os.path.exists(os.path.join(zapret_dir, "bin", "winws2.exe")):
            return False
        if not os.path.isfile(
            os.path.join(zapret_dir, "lua", "zapret-lib.lua")
        ) or not os.path.exists(os.path.join(zapret_dir, TGWS_PROXY_EXE)):
            return False
        if not os.path.isdir(os.path.join(zapret_dir, "lists")):
            return False
        return any(
            f.endswith(".bat") and "service" not in f.lower()
            for f in os.listdir(zapret_dir)
        )
    except Exception:
        return False


def _find_installed_package_roots():
    """Все папки zapret-discord-youtube* с winws.exe (новый и старый каталоги)."""
    roots = []
    bases = [APP_DATA_DIR, LEGACY_DATA_DIR]
    for legacy in _legacy_data_roots():
        if legacy not in bases:
            bases.append(legacy)
    for base in bases:
        for sub in ("", "zapret_data"):
            folder = os.path.join(base, sub)
            try:
                for item in os.listdir(folder):
                    if item.startswith("zapret-discord-youtube"):
                        full = os.path.join(folder, item)
                        if os.path.exists(os.path.join(full, "bin", "winws2.exe")):
                            roots.append(full)
            except Exception:
                continue
    return roots


def _package_version_key(path):
    match = re.search(r"(\d+(?:\.\d+)*)", os.path.basename(path))
    return tuple(int(x) for x in match.group(1).split(".")) if match else (0,)


def locate_zapret_dir():
    candidates = [
        os.path.join(APP_DATA_DIR, "zapret_data", FOLDER_NAME),
        os.path.join(APP_DATA_DIR, FOLDER_NAME),
        os.path.join(EXE_DIR, "zapret_data", FOLDER_NAME),
        os.path.join(EXE_DIR, FOLDER_NAME),
    ]
    for c in candidates:
        if payload_complete(c):
            return c

    installed = _find_installed_package_roots()
    if installed:
        complete = [p for p in installed if payload_complete(p)]
        if complete:
            return max(complete, key=_package_version_key)

    for c in (os.path.join(APP_DATA_DIR, "zapret_data"), APP_DATA_DIR):
        if payload_complete(c):
            return c
    return candidates[0]


_payload_lock = threading.Lock()


def ensure_payload():
    """Гарантирует полный пакет в рабочем каталоге: при неполном/старом — распаковка bundled zip."""
    with _payload_lock:
        current = locate_zapret_dir()
        if payload_complete(current) and _package_version_key(
            current
        ) >= _package_version_key(FOLDER_NAME):
            return current
        try:
            zip_path = resource_path(DATA_ARCHIVE_NAME)
            if not os.path.exists(zip_path):
                log_error(
                    f"Архив не найден: {zip_path}; пробую скачать пакет Flowseal (lite-сборка)"
                )
                ok, message = update_zapret_data()
                if ok:
                    log_error(f"Пакет загружен: {message}")
                    return locate_zapret_dir()
                log_error(f"update_zapret_data: {message}")
                return current
            ensure_app_data()
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                _safe_extractall(zip_ref, APP_DATA_DIR)
            target = os.path.join(APP_DATA_DIR, FOLDER_NAME)
            if not os.path.isdir(current):
                legacy = [
                    os.path.join(base, name)
                    for base in (APP_DATA_DIR, LEGACY_DATA_DIR)
                    if os.path.isdir(base)
                    for name in os.listdir(base)
                    if name.startswith("zapret-discord-youtube-1.")
                ]
                if legacy:
                    current = max(legacy, key=_package_version_key)
            if os.path.isdir(current) and os.path.realpath(current) != os.path.realpath(
                target
            ):
                moved = _migrate_user_data(current, target)
                if moved:
                    log_error(f"Перенесено пользовательских файлов: {moved}")
            return locate_zapret_dir()
        except Exception as e:
            log_error(f"ensure_payload error: {e}")
            return current


ZAPRET_DIR = locate_zapret_dir()

CONFIG_PATH = os.path.join(APP_DATA_DIR, CONFIG_FILE_NAME)
LOG_PATH = os.path.join(APP_DATA_DIR, LOG_FILE_NAME)


def current_exe_path():
    """Путь к запущенному .exe (или скрипту в dev-режиме)."""
    if getattr(sys, "frozen", False):
        return sys.executable
    return os.path.abspath(sys.argv[0])


# ----------------------------------

# Цветовые темы
THEMES_DATA = {
    "Cyber Green": "#00ff88",
    "Neon Blue": "#00f2ff",
    "Plasma Red": "#ff2a2a",
    "Solar Orange": "#ff9900",
    "Void Purple": "#aa00ff",
    "White": "#ffffff",
}
DEFAULT_THEME = "Cyber Green"

STRATEGY_LIST = [
    "general (ALT).bat",
    "general.bat",
]  # Используется только как fallback до загрузки папки

# Словари переводов (БЕЗ ЧАТА И ИИ)
TRANSLATIONS_DATA = {
    "RU": {
        "main_title": "ОБХОД",
        "lang_name": "Я РУССКИЙ",
        "settings_title": "НАСТРОЙКИ",
        "active_strategy": "АКТИВНАЯ СТРАТЕГИЯ",
        "snow_fx": "Частицы",
        "sound": "Звуки действий",
        "auto_run": "Автозапуск",
        "logs": "Логи",
        "start_min": "Тихий старт",
        "theme": "Тема",
        "status_ready": "ГОТОВ",
        "status_on": "ВКЛ",
        "status_busy": "ЖДИТЕ...",
        "status_error": "ОШИБКА",
        "status_no_file": "НЕТ ФАЙЛА",
        "status_installing": "УСТАНОВКА...",
        "btn_start": "НАЧАТЬ",
        "btn_active": "АКТИВЕН",
        "update_check": "ПРОВЕРКА...",
        "update_found": "ЕСТЬ ОБНОВЛЕНИЕ",
        "update_downloading": "ЗАГРУЗКА...",
        "update_failed": "ОШИБКА ОБНОВЛЕНИЯ",
        "update_hash_fail": "ОШИБКА ХЕША",
        "update_latest": "ПОСЛЕДНЯЯ ВЕРСИЯ",
        "btn_tests": "ЗАПУСК ТЕСТОВ",
        "lang_label": "Язык",
        "notifications": "Уведомления",
        "auto_restart_lbl": "Авто-рестарт",
        "custom_color": "Свой цвет:",
        "app_sub": "DPI bypass launcher",
        "gear_title": "Настройки",
        "spark_title": "CPU (зелёный) и RAM (синий) за последнюю минуту",
        "btn_strategy": "Стратегия",
        "btn_stop_action": "СТОП",
        "btn_update_install": "Установить обновление",
        "btn_lists": "Списки",
        "btn_autotest": "Авто-подбор",
        "btn_probe": "Проверить",
        "net_profile": "Профиль сети",
        "btn_changelog": "Что нового",
        "btn_quit": "Выход",
        "btn_export": "Экспорт",
        "btn_import": "Импорт",
        "btn_update_check": "Обновление",
        "btn_pkg": "Пакет Flowseal",
        "btn_save": "Сохранить",
        "btn_close": "Закрыть",
        "lists_title": "Пользовательские списки",
        "search_ph": "Поиск по {n} стратегиям...",
        "changelog_hint": "что нового?",
        "status_fail": "СБОЙ",
        "first_run_toast": "Первый запуск: выбери стратегию или нажми «Авто-подбор» в настройках",
        "confirm_autotest": "Перебрать все стратегии и выбрать лучшую по доступности сервисов? Обход будет временно перезапускаться.",
        "autotest_fail": "Не удалось запустить авто-подбор",
        "autotest_line": "Авто-подбор {i}/{t} — {s}",
        "testing_line": "Тестирование {p}/{t} — {line}",
        "ms_suffix": " мс",
        "pkg_latest": "Установлена последняя версия пакета стратегий",
        "pkg_check_fail": "Не удалось проверить релизы Flowseal",
        "pkg_install_q": "Установить пакет стратегий {tag}?",
        "pkg_installed": "Установлено: {msg}",
        "pkg_error": "Ошибка: {msg}",
        "net_remember_q": "Запомнить стратегию «{s}» для сети «{n}»?",
        "net_saved": "Сохранено для сети: {n}",
        "net_fail": "Не удалось сохранить",
        "saved_ok": "Сохранено",
        "save_fail": "Ошибка сохранения",
        "update_apply_fail": "Не удалось выполнить обновление",
        "btn_compact": "Мини-оверлей",
        "sort_az": "A-Z",
        "sort_score": "По тестам",
        "proxy_status": "Статус",
        "proxy_port": "Порт",
        "proxy_secret": "Секрет",
        "proxy_link_lbl": "Ссылка для Telegram",
        "btn_copy": "Копировать",
        "btn_start_stop": "Старт/Стоп",
        "proxy_bad_port": "Неверный порт",
        "proxy_bad_secret": "Неверный секрет (hex 16-64)",
        "proxy_restarted": "перезапущен",
        "copied": "Скопировано",
        "btn_report": "Сообщить о проблеме",
        "btn_import_bat": "Импорт .bat",
        "imported_ok": "Импортировано: {name}",
        "import_fail": "Не удалось импортировать",
        "update_channel_lbl": "Канал обновлений",
        "btn_rollback": "Откатиться",
        "confirm_rollback": "Вернуться к предыдущей версии? Приложение перезапустится.",
        "rollback_fail": "Не удалось откатиться",
        "notify_on": "Обход включён",
        "notify_off": "Обход выключен",
        "quality_lbl": "Качество",
        "quality_auto": "Авто",
        "quality_low": "Низкое",
        "quality_medium": "Среднее",
        "quality_high": "Высокое",
        "battery_lbl": "Режим батареи",
        "idle_lbl": "Скрывать при простое (мин)",
        "light_lbl": "Светлая тема",
        "hotkey_lbl": "Хоткей вкл/выкл",
        "gaming_lbl": "Гейминг-режим",
        "btn_speedtest": "Speedtest",
        "speedtest_title": "Доступность и задержки",
        "speedtest_none": "Нет данных",
        "mode_lbl": "Режим интерфейса",
        "mode_simple": "Простой",
        "mode_advanced": "Обычный",
        "mode_expert": "Эксперт",
        "auto_rotate_lbl": "Авто-ротация при деградации",
        "rotate_notify": "Стратегия переключена: {name}",
        "tip_toggle": "Включить/выключить обход (хоткей)",
        "tip_update": "Проверить обновления",
        "tip_strategy": "Выбрать стратегию",
        "wiz_title": "Первый запуск",
        "wiz_s1": "Добро пожаловать! Этот лаунчер включает обход блокировок (YouTube, Discord) и ускоряет Telegram.",
        "wiz_s2": "Выберите стратегию: можно запустить авто-подбор (перебор всех стратегий) или выбрать вручную.",
        "wiz_s3": "Готово! Нажмите большую кнопку на главном экране, чтобы включить обход.",
        "wiz_next": "Далее",
        "wiz_open_strategies": "Выбрать вручную",
        "discord_rpc_lbl": "Discord статус",
        "intro_lbl": "Анимация запуска",
        "discord_id_needed": "Укажите Client ID (нажмите)",
        "discord_wait": "Ожидание Discord…",
        "discord_ok": "Подключено к Discord",
        "discord_lib_missing": "pypresence не установлен",
        "discord_client_id_title": "Discord Client ID",
        "discord_client_id_hint": "Создайте приложение на discord.com/developers/applications и вставьте Application ID (17-20 цифр)",
        "more_settings": "Ещё…",
        "more_title": "Дополнительно",
        "taskbar_lbl": "Панель задач",
        "osd_lbl": "OSD при переключении",
        "self_heal_lbl": "Самовосстановление",
        "inc_title": "Журнал инцидентов",
        "inc_open": "Журнал инцидентов",
        "inc_copy": "Копировать",
        "inc_refresh": "Обновить",
        "inc_empty": "Инцидентов пока не было",
        "builder_open": "Конструктор стратегий",
        "sb_base": "База:",
        "sb_load": "Загрузить",
        "sb_global": "Общие фильтры",
        "sb_profile": "Профиль",
        "sb_add": "Добавить",
        "sb_save": "Сохранить стратегию",
        "sb_name": "Имя:",
        "sb_test": "Проверить",
        "sb_testing": "Проверка… (обход временно выключен)",
        "sb_score": "Результат: {score}",
        "sb_export": "Экспорт",
        "sb_import": "Импорт",
        "sb_test_warn": "Обход будет временно выключен на время проверки. Продолжить?",
        "sb_saved": "Сохранено: {name}",
        "sb_error": "Ошибка: {error}",
        "sb_restored": "обход восстановлен",
        "sb_overwrite": "Стратегия «{name}» уже есть. Перезаписать?",
        "sb_no_custom": "нет своих стратегий",
        "sb_exported": "Экспортировано: {name}",
        "sb_busy": "Сейчас занято — дождитесь завершения операции",
        "osd_on": "Обход включён",
        "osd_off": "Обход выключен",
        "heal_fixed": "Проблема устранена автоматически",
        "heal_help": "Не удалось восстановить обход — нужна помощь",
        "tb_toggle": "Вкл/Выкл",
        "tb_tests": "Тесты",
        "tb_strategies": "Стратегии",
    },
    "EN": {
        "main_title": "ZAPRET",
        "lang_name": "inasranets",
        "settings_title": "SETTINGS",
        "active_strategy": "ACTIVE STRATEGY",
        "snow_fx": "Snow FX",
        "sound": "Action sounds",
        "auto_run": "Auto-Run",
        "logs": "Logs",
        "start_min": "Start Min",
        "theme": "Theme",
        "status_ready": "READY",
        "status_on": "ON",
        "status_busy": "WAIT...",
        "status_error": "ERROR",
        "status_no_file": "NO FILE",
        "status_installing": "INSTALLING...",
        "btn_start": "START",
        "btn_active": "ACTIVE",
        "update_check": "CHECKING...",
        "update_found": "UPDATE AVAILABLE",
        "update_downloading": "DOWNLOADING...",
        "update_failed": "UPDATE FAILED",
        "update_hash_fail": "HASH MISMATCH",
        "update_latest": "LATEST VERSION",
        "btn_tests": "RUN TESTS",
        "lang_label": "Language",
        "notifications": "Notifications",
        "auto_restart_lbl": "Auto-Restart",
        "custom_color": "Custom color:",
        "app_sub": "DPI bypass launcher",
        "gear_title": "Settings",
        "spark_title": "CPU (green) and RAM (blue) over the last minute",
        "btn_strategy": "Strategy",
        "btn_stop_action": "STOP",
        "btn_update_install": "Install update",
        "btn_lists": "Lists",
        "btn_autotest": "Auto-pick",
        "btn_probe": "Check",
        "net_profile": "Network profile",
        "btn_changelog": "What's new",
        "btn_quit": "Exit",
        "btn_export": "Export",
        "btn_import": "Import",
        "btn_update_check": "Update",
        "btn_pkg": "Flowseal package",
        "btn_save": "Save",
        "btn_close": "Close",
        "lists_title": "User lists",
        "search_ph": "Search {n} strategies...",
        "changelog_hint": "what's new?",
        "status_fail": "FAILED",
        "first_run_toast": "First run: pick a strategy or use Auto-pick in settings",
        "confirm_autotest": "Test all strategies and pick the best by service availability? Bypass will restart temporarily.",
        "autotest_fail": "Failed to start auto-pick",
        "autotest_line": "Auto-pick {i}/{t} — {s}",
        "testing_line": "Testing {p}/{t} — {line}",
        "ms_suffix": " ms",
        "pkg_latest": "The strategy package is up to date",
        "pkg_check_fail": "Failed to check Flowseal releases",
        "pkg_install_q": "Install strategy package {tag}?",
        "pkg_installed": "Installed: {msg}",
        "pkg_error": "Error: {msg}",
        "net_remember_q": 'Remember strategy "{s}" for network "{n}"?',
        "net_saved": "Saved for network: {n}",
        "net_fail": "Failed to save",
        "saved_ok": "Saved",
        "save_fail": "Save failed",
        "update_apply_fail": "Update failed",
        "btn_compact": "Mini overlay",
        "sort_az": "A-Z",
        "sort_score": "By score",
        "proxy_status": "Status",
        "proxy_port": "Port",
        "proxy_secret": "Secret",
        "proxy_link_lbl": "Telegram link",
        "btn_copy": "Copy",
        "btn_start_stop": "Start/Stop",
        "proxy_bad_port": "Invalid port",
        "proxy_bad_secret": "Invalid secret (hex 16-64)",
        "proxy_restarted": "restarted",
        "copied": "Copied",
        "btn_report": "Report a problem",
        "btn_import_bat": "Import .bat",
        "imported_ok": "Imported: {name}",
        "import_fail": "Import failed",
        "update_channel_lbl": "Update channel",
        "btn_rollback": "Roll back",
        "confirm_rollback": "Roll back to the previous version? The app will restart.",
        "rollback_fail": "Rollback failed",
        "notify_on": "Bypass is ON",
        "notify_off": "Bypass is OFF",
        "quality_lbl": "Quality",
        "quality_auto": "Auto",
        "quality_low": "Low",
        "quality_medium": "Medium",
        "quality_high": "High",
        "battery_lbl": "Battery saver",
        "idle_lbl": "Hide when idle (min)",
        "light_lbl": "Light theme",
        "hotkey_lbl": "Toggle hotkey",
        "gaming_lbl": "Gaming mode",
        "btn_speedtest": "Speedtest",
        "speedtest_title": "Availability and latency",
        "speedtest_none": "No data",
        "mode_lbl": "UI mode",
        "mode_simple": "Simple",
        "mode_advanced": "Advanced",
        "mode_expert": "Expert",
        "auto_rotate_lbl": "Auto-rotate on degradation",
        "rotate_notify": "Strategy switched: {name}",
        "tip_toggle": "Toggle bypass (hotkey)",
        "tip_update": "Check for updates",
        "tip_strategy": "Choose a strategy",
        "wiz_title": "First launch",
        "wiz_s1": "Welcome! This launcher enables DPI bypass (YouTube, Discord) and speeds up Telegram.",
        "wiz_s2": "Pick a strategy: run Auto-pick (tests every strategy) or choose manually.",
        "wiz_s3": "Done! Press the big button on the main screen to enable bypass.",
        "wiz_next": "Next",
        "wiz_open_strategies": "Choose manually",
        "discord_rpc_lbl": "Discord status",
        "intro_lbl": "Startup animation",
        "discord_id_needed": "Set Client ID (click)",
        "discord_wait": "Waiting for Discord…",
        "discord_ok": "Connected to Discord",
        "discord_lib_missing": "pypresence is not installed",
        "discord_client_id_title": "Discord Client ID",
        "discord_client_id_hint": "Create an app at discord.com/developers/applications and paste its Application ID (17-20 digits)",
        "more_settings": "More…",
        "more_title": "Advanced",
        "taskbar_lbl": "Taskbar",
        "osd_lbl": "Toggle OSD",
        "self_heal_lbl": "Self-healing",
        "inc_title": "Incident log",
        "inc_open": "Incident log",
        "inc_copy": "Copy",
        "inc_refresh": "Refresh",
        "inc_empty": "No incidents yet",
        "builder_open": "Strategy builder",
        "sb_base": "Base:",
        "sb_load": "Load",
        "sb_global": "Global filters",
        "sb_profile": "Profile",
        "sb_add": "Add",
        "sb_save": "Save strategy",
        "sb_name": "Name:",
        "sb_test": "Test",
        "sb_testing": "Testing… (bypass temporarily off)",
        "sb_score": "Score: {score}",
        "sb_export": "Export",
        "sb_import": "Import",
        "sb_test_warn": "Bypass will be temporarily disabled during the test. Continue?",
        "sb_saved": "Saved: {name}",
        "sb_error": "Error: {error}",
        "sb_restored": "bypass restored",
        "sb_overwrite": "Strategy “{name}” already exists. Overwrite?",
        "sb_no_custom": "no custom strategies",
        "sb_exported": "Exported: {name}",
        "sb_busy": "Busy — wait for the current operation to finish",
        "osd_on": "Bypass ON",
        "osd_off": "Bypass OFF",
        "heal_fixed": "Issue fixed automatically",
        "heal_help": "Could not restore bypass — help needed",
        "tb_toggle": "Toggle",
        "tb_tests": "Tests",
        "tb_strategies": "Strategies",
    },
}

# ======================================================================
# 2. СИСТЕМНЫЕ ФУНКЦИИ
# ======================================================================


def _legacy_zapret_dirs():
    """Папки старых версий пакета zapret во всех каталогах данных (активный + legacy)."""
    roots = [APP_DATA_DIR, os.path.join(APP_DATA_DIR, "zapret_data")]
    for legacy in _legacy_data_roots():
        roots.extend([legacy, os.path.join(legacy, "zapret_data")])
    for root in roots:
        try:
            for item in os.listdir(root):
                path = os.path.join(root, item)
                if (
                    os.path.isdir(path)
                    and item.startswith("zapret-discord-youtube")
                    and item != FOLDER_NAME
                ):
                    yield path
        except Exception:
            continue


def _migrate_user_data(old_dir, new_dir):
    """Переносит пользовательские файлы из старой папки версии в текущую."""
    ok = 0
    try:
        candidates = [os.path.join("lists", name) for name in USER_LIST_FILES]
        candidates.append(os.path.join("utils", GAME_FILTER_FILE))
        for rel in candidates:
            src_path = os.path.join(old_dir, rel)
            dst_path = os.path.join(new_dir, rel)
            if not os.path.exists(src_path) or os.path.exists(dst_path):
                continue
            os.makedirs(os.path.dirname(dst_path), exist_ok=True)
            shutil.copy2(src_path, dst_path)
            ok += 1
        try:
            src_ipset = os.path.join(old_dir, "lists", "ipset-all.txt")
            dst_ipset = os.path.join(new_dir, "lists", "ipset-all.txt")
            if (
                os.path.exists(src_ipset)
                and os.path.getsize(src_ipset) > os.path.getsize(dst_ipset) + 200
            ):
                shutil.copy2(src_ipset, dst_ipset)
                ok += 1
        except Exception:
            pass
    except Exception as e:
        log_error(f"User data migration error: {e}")
    return ok


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


def ensure_app_data():
    try:
        if not os.path.exists(APP_DATA_DIR):
            os.makedirs(APP_DATA_DIR)
    except Exception:
        pass


LOG_MAX_BYTES = 2 * 1024 * 1024
EVENTS_PATH = os.path.join(APP_DATA_DIR, "events.jsonl")


def _rotate_log_file(path, max_bytes=LOG_MAX_BYTES, keep=1):
    """Ротация по размеру: path -> path.1 (при переполнении). Возвращает True, если ротировали."""
    try:
        if not os.path.exists(path) or os.path.getsize(path) < max_bytes:
            return False
        for idx in range(keep, 0, -1):
            src = path if idx == 1 else f"{path}.{idx - 1}"
            dst = f"{path}.{idx}"
            if os.path.exists(dst):
                os.remove(dst)
            if os.path.exists(src):
                os.replace(src, dst)
        return True
    except Exception:
        return False


def log_error(msg):
    try:
        ensure_app_data()
        _rotate_log_file(LOG_PATH)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass


def log_event(name, **fields):
    """Структурированное событие (JSON Lines) для диагностики: events.jsonl с ротацией."""
    try:
        ensure_app_data()
        _rotate_log_file(EVENTS_PATH)
        record = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "event": name}
        record.update(fields)
        with open(EVENTS_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        pass


# ---------------------------------------------------------------
# 17.5 «Иммунитет»: лестница самовосстановления и журнал инцидентов
# ---------------------------------------------------------------

INCIDENTS_PATH = os.path.join(APP_DATA_DIR, "incidents.jsonl")

REPAIR_LADDER = {
    "service_down": ("restart", "recreate", "repack", "notify"),
    "degraded": ("rotate", "restart", "recreate", "repack", "notify"),
}

REPAIR_COOLDOWN_SEC = {
    "rotate": 300.0,
    "restart": 120.0,
    "recreate": 600.0,
    "repack": 1800.0,
    "notify": 0.0,
}


def pick_rotation_target(current, favorite, strategies, scores=None):
    """B4/17.5: стратегия для ротации — лучшая по тестам, затем избранная, затем следующая."""
    strategies = [s for s in (strategies or []) if s]
    if not strategies:
        return current
    scores = scores or {}
    try:
        ordered = sorted(
            range(len(strategies)),
            key=lambda i: (-float(scores.get(strategies[i], 0.0) or 0.0), i),
        )
    except Exception:
        ordered = list(range(len(strategies)))
    for index in ordered:
        candidate = strategies[index]
        if candidate != current and float(scores.get(candidate, 0.0) or 0.0) > 0.0:
            return candidate
    if favorite and favorite in strategies and favorite != current:
        return favorite
    if current in strategies and len(strategies) > 1:
        return strategies[(strategies.index(current) + 1) % len(strategies)]
    return current if current in strategies else strategies[0]


def next_recovery_step(reason, attempts, history, now, max_repairs=6, window=1800.0):
    """Следующий шаг самовосстановления по лестнице reason.

    reason: "service_down" (служба упала) | "degraded" (пробы деградировали).
    attempts: действия текущего инцидента (до сброса при здоровье).
    history: журнал [{action, ts}] для кулдаунов и лимита попыток.
    Возвращает имя действия или None (лестница исчерпана/лимит).
    """
    ladder = REPAIR_LADDER.get(reason)
    if not ladder:
        return None
    attempted = set(attempts or [])
    recent = [
        h
        for h in (history or [])
        if h.get("action") != "notify" and now - float(h.get("ts", 0) or 0.0) <= window
    ]
    if len(recent) >= max_repairs:
        return "notify" if "notify" not in attempted else None
    for action in ladder:
        if action in attempted:
            continue
        cooldown = REPAIR_COOLDOWN_SEC.get(action, 0.0)
        if cooldown and any(
            h.get("action") == action and now - float(h.get("ts", 0) or 0.0) < cooldown
            for h in (history or [])
        ):
            continue
        return action
    return None


def log_incident(action, result, level="warn", details=None):
    """Запись инцидента самовосстановления: incidents.jsonl + events.jsonl."""
    try:
        ensure_app_data()
        _rotate_log_file(INCIDENTS_PATH)
        record = {
            "ts": time.time(),
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "level": level,
            "action": action,
            "result": result,
        }
        if details:
            record["details"] = str(details)[:500]
        with open(INCIDENTS_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        pass
    log_event("incident", action=action, result=result, level=level)


def read_incidents(limit=50):
    """Последние записи журнала инцидентов (для окна «Журнал»)."""
    items = []
    try:
        if os.path.exists(INCIDENTS_PATH):
            with open(INCIDENTS_PATH, encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
            for line in lines[-max(1, int(limit)) :]:
                try:
                    record = json.loads(line)
                    if isinstance(record, dict):
                        items.append(record)
                except Exception:
                    continue
    except Exception:
        pass
    return items


def build_issue_url(version, strategy=None, os_info=None, log_tail=None):
    """G10: ссылка на новый issue с предзаполненным телом (без имени пользователя)."""
    try:
        user = os.environ.get("USERNAME") or os.environ.get("USER") or ""
        tail = (log_tail or "").strip()
        if user:
            tail = tail.replace(user, "<user>")

        def _clean(text):
            return (text or "").replace("```", "'''")[:6000]

        body = [
            "### Описание проблемы",
            "",
            "<!-- что произошло -->",
            "",
            "### Окружение",
            f"- ZapretLauncher: v{version}",
            f"- ОС: {os_info or ''}",
            f"- Стратегия: {strategy or '—'}",
            "",
            "### Последние строки лога",
            "```",
            _clean(tail),
            "```",
        ]
        params = urllib.parse.urlencode(
            {
                "title": f"[bug] v{version}: ",
                "body": "\n".join(body),
                "labels": "bug",
            }
        )
        return f"https://github.com/{UPDATE_REPO_PATH.strip('/')}/issues/new?{params}"
    except Exception as e:
        log_error(f"build_issue_url error: {e}")
        return ""


def create_shortcut(target_path, shortcut_path, work_dir=None):
    """Создаёт .lnk ярлык Windows через WScript.Shell (без pywin32)."""
    try:
        if work_dir is None:
            work_dir = os.path.dirname(target_path)

        def _ps_quote(value):
            return "'" + str(value).replace("'", "''") + "'"

        script = (
            "$ws = New-Object -ComObject WScript.Shell; "
            f"$lnk = $ws.CreateShortcut({_ps_quote(shortcut_path)}); "
            f"$lnk.TargetPath = {_ps_quote(target_path)}; "
            f"$lnk.WorkingDirectory = {_ps_quote(work_dir)}; "
            "$lnk.Description = 'Zapret Launcher'; "
            "$lnk.Save()"
        )
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = subprocess.SW_HIDE
        result = subprocess.call(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                script,
            ],
            startupinfo=si,
            creationflags=0x08000000,
        )
        ok = result == 0 and os.path.exists(shortcut_path)
        if not ok:
            log_error(f"Shortcut creation failed (exit={result})")
        return ok
    except Exception as e:
        log_error(f"Shortcut creation error: {e}")
        return False


def set_autorun(enable):
    try:
        autostart_folder = os.path.join(
            os.environ["APPDATA"],
            "Microsoft",
            "Windows",
            "Start Menu",
            "Programs",
            "Startup",
        )
        shortcut_path = os.path.join(autostart_folder, "Zapret.lnk")

        if enable:
            exe_path = current_exe_path()
            if not create_shortcut(exe_path, shortcut_path):
                return False
        else:
            if os.path.exists(shortcut_path):
                os.remove(shortcut_path)

        return True
    except Exception as e:
        log_error(f"Autorun error: {e}")
        return False


def check_autorun():
    try:
        autostart_folder = os.path.join(
            os.environ["APPDATA"],
            "Microsoft",
            "Windows",
            "Start Menu",
            "Programs",
            "Startup",
        )
        shortcut_path = os.path.join(autostart_folder, "Zapret.lnk")
        return os.path.exists(shortcut_path)
    except Exception:
        return False


def tcp_connect_ms(host, port=443, timeout=1.5):
    """TCP-connect до host:port — проверка по тому же пути, что и DPI-фильтрация."""
    try:
        start = time.perf_counter()
        with socket.create_connection((host, port), timeout=timeout):
            pass
        return int((time.perf_counter() - start) * 1000)
    except Exception:
        return -1


def detect_quality_preset():
    """D3: пресет качества по железу: low / medium / high."""
    try:
        cores = psutil.cpu_count(logical=False) or psutil.cpu_count() or 2
        ram_gb = psutil.virtual_memory().total / (1024**3)
        if cores <= 2 or ram_gb < 4:
            return "low"
        if cores >= 8 and ram_gb >= 16:
            return "high"
        return "medium"
    except Exception:
        return "medium"


def battery_state():
    """D6: состояние батареи: present/on_battery/percent."""
    try:
        bat = psutil.sensors_battery()
        if bat is None:
            return {"present": False, "on_battery": False, "percent": None}
        return {
            "present": True,
            "on_battery": not bat.power_plugged,
            "percent": int(bat.percent),
        }
    except Exception:
        return {"present": False, "on_battery": False, "percent": None}


def foreground_process_name():
    """Имя exe активного окна (для G4)."""
    try:
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return ""
        pid = ctypes.c_ulong()
        ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        return psutil.Process(pid.value).name()
    except Exception:
        return ""


def fullscreen_game_active():
    """G4: активное окно занимает весь экран и это не системный/наш процесс."""
    try:
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return False

        class _Rect(ctypes.Structure):
            _fields_ = [
                ("left", ctypes.c_long),
                ("top", ctypes.c_long),
                ("right", ctypes.c_long),
                ("bottom", ctypes.c_long),
            ]

        rect = _Rect()
        if not ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return False
        width = rect.right - rect.left
        height = rect.bottom - rect.top
        screen_w = ctypes.windll.user32.GetSystemMetrics(0)
        screen_h = ctypes.windll.user32.GetSystemMetrics(1)
        if width < screen_w or height < screen_h:
            return False
        name = foreground_process_name().lower()
        return name not in (
            "",
            "explorer.exe",
            "zapret.exe",
            "zapretweb.exe",
            "python.exe",
            "powershell.exe",
        )
    except Exception:
        return False


def seconds_since_last_input():
    """G14: секунды с последнего ввода пользователя (GetLastInputInfo); 0 при ошибке."""
    try:

        class _LastInputInfo(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

        info = _LastInputInfo()
        info.cbSize = ctypes.sizeof(info)
        if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
            return 0
        millis = ctypes.windll.kernel32.GetTickCount() - info.dwTime
        return max(0, int(millis // 1000))
    except Exception:
        return 0


TGWS_APP_NAME = "TgWsProxy"
TGWS_PORTABLE_DIR = "TgWsProxy_data"
TGWS_DEFAULT_PORT = 1443
TGWS_DEFAULT_HOST = "127.0.0.1"


def tgws_config_path(zapret_dir=None):
    """config.json TgWsProxy: portable рядом с пакетом, иначе %APPDATA%\\TgWsProxy."""
    try:
        base = zapret_dir or locate_zapret_dir()
        portable = os.path.join(base, TGWS_PORTABLE_DIR, "config.json")
        if os.path.exists(portable):
            return portable
    except Exception:
        pass
    return os.path.join(os.environ.get("APPDATA", ""), TGWS_APP_NAME, "config.json")


def read_proxy_config(zapret_dir=None):
    """Текущий конфиг TgWsProxy (host/port/secret) с безопасными умолчаниями."""
    cfg = {"host": TGWS_DEFAULT_HOST, "port": TGWS_DEFAULT_PORT, "secret": ""}
    try:
        path = tgws_config_path(zapret_dir)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            for key in ("host", "port", "secret"):
                if key in data:
                    cfg[key] = data[key]
    except Exception as e:
        log_error(f"read_proxy_config error: {e}")
    return cfg


def write_proxy_config(patch, zapret_dir=None):
    """Атомарно дописывает поля в config.json TgWsProxy."""
    try:
        path = tgws_config_path(zapret_dir)
        data = {}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        data.update(patch)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
        return True
    except Exception as e:
        log_error(f"write_proxy_config error: {e}")
        return False


def proxy_link(cfg):
    """tg://-ссылка для подключения Telegram к прокси (формат Flowseal: secret=dd<hex>)."""
    host = (cfg or {}).get("host") or TGWS_DEFAULT_HOST
    port = (cfg or {}).get("port") or TGWS_DEFAULT_PORT
    secret = (cfg or {}).get("secret") or ""
    link_host = host
    if host == "0.0.0.0":
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                link_host = s.getsockname()[0]
        except OSError:
            link_host = "127.0.0.1"
    return f"tg://proxy?server={link_host}&port={port}&secret=dd{secret}"


def proxy_health_ok(cfg, timeout=1.0):
    """TCP-проверка, что прокси слушает свой порт."""
    host = (cfg or {}).get("host") or TGWS_DEFAULT_HOST
    if host in ("0.0.0.0", ""):
        host = "127.0.0.1"
    try:
        port = int((cfg or {}).get("port") or TGWS_DEFAULT_PORT)
    except Exception:
        return False
    return tcp_connect_ms(host, port, timeout=timeout) >= 0


def split_windows_args(cmdline):
    """Разбор строки аргументов по правилам Windows (CommandLineToArgvW)."""
    try:
        argv_func = ctypes.windll.shell32.CommandLineToArgvW
        argv_func.restype = ctypes.POINTER(ctypes.c_wchar_p)
        argv_func.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_int)]
        argc = ctypes.c_int(0)
        argv = argv_func("x " + cmdline, ctypes.byref(argc))
        if not argv:
            return []
        try:
            return [argv[i] for i in range(1, argc.value)]
        finally:
            ctypes.windll.kernel32.LocalFree(argv)
    except Exception as e:
        log_error(f"split_windows_args error: {e}")
        return []


class BypassBackend:
    """A5: интерфейс движка обхода (абстракция от winws/Windows)."""

    name = "base"

    def start(self, zapret_dir, bat_path):
        raise NotImplementedError

    def stop(self):
        raise NotImplementedError

    def health_ok(self):
        raise NotImplementedError

    def process_running(self):
        raise NotImplementedError


class WinwsBackend(BypassBackend):
    name = "winws2"

    def __init__(self):
        self.process = None

    def start(self, zapret_dir, bat_path):
        if self.health_ok() or external_engine():
            return False
        self.process = flowseal.launch(zapret_dir, os.path.basename(bat_path))
        return True

    def stop(self):
        if self.health_ok():
            self.process.terminate()
            self.process.wait(timeout=4)
        self.process = None
        return True

    def health_ok(self):
        return self.process is not None and self.process.poll() is None

    process_running = health_ok


def external_engine():
    return any(
        (p.info["name"] or "").lower() in {"winws.exe", "winws2.exe"}
        for p in psutil.process_iter(["name"])
    )


class MockBackend(BypassBackend):
    """H5: dev-режим — интерфейс без служб, процессов и сети."""

    name = "mock"

    def __init__(self):
        self._on = False

    def start(self, zapret_dir, bat_path):
        self._on = True
        return True

    def stop(self):
        self._on = False
        return True

    def health_ok(self):
        return self._on

    def process_running(self):
        return self._on


def is_dev_mode():
    """H5: dev-режим (--dev или ZAPRET_DEV=1) — без админа и без реальной службы."""
    return "--dev" in sys.argv or os.environ.get("ZAPRET_DEV") == "1"


def get_backend():
    return MockBackend() if is_dev_mode() else WinwsBackend()


def load_strategy_meta(zapret_dir):
    """A4/C5: метаданные стратегий: <bat>.json (title/tags/description) + эвристики по имени."""
    meta = {}
    try:
        for name in list_strategies(zapret_dir):
            info = {"title": name.replace(".bat", ""), "tags": [], "description": ""}
            path = os.path.join(zapret_dir, name + ".json")
            if os.path.exists(path):
                try:
                    with open(path, encoding="utf-8") as f:
                        data = json.load(f)
                    for key in ("title", "tags", "description"):
                        if key in data:
                            info[key] = data[key]
                except Exception as e:
                    log_error(f"strategy meta {name}: {e}")
            low = name.lower()
            derived = []
            match = re.search(r"alt(\d*)", low)
            if match:
                derived.append("ALT" + match.group(1))
            if "fake" in low:
                derived.append("FAKE")
            if "simple" in low:
                derived.append("SIMPLE")
            if "exp" in low:
                derived.append("EXP")
            if "general" in low:
                derived.append("GENERAL")
            if isinstance(info.get("tags"), list):
                info["tags"] = sorted(set(str(t) for t in info["tags"] + derived))
            else:
                info["tags"] = sorted(set(derived))
            meta[name] = info
    except Exception as e:
        log_error(f"load_strategy_meta error: {e}")
    return meta


CRASH_DIR = os.path.join(APP_DATA_DIR, "crashes")


def install_crash_handler(app_name="launcher"):
    """E6: локальные крашрепорты без сети: APP_DATA_DIR/crashes/<ts>_<app>.txt."""

    def _hook(exc_type, exc_value, exc_tb):
        try:
            ensure_app_data()
            os.makedirs(CRASH_DIR, exist_ok=True)
            path = os.path.join(
                CRASH_DIR, time.strftime("%Y%m%d_%H%M%S") + f"_{app_name}.txt"
            )
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"ZapretLauncher {CURRENT_VERSION} ({app_name})\n")
                f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n\n")
                traceback.print_exception(exc_type, exc_value, exc_tb, file=f)
            log_error(f"Crash report saved: {path}")
        except Exception:
            pass
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = _hook


def latest_crash_file():
    """Последний локальный крашрепорт (или "")."""
    try:
        if not os.path.isdir(CRASH_DIR):
            return ""
        files = sorted(os.path.join(CRASH_DIR, f) for f in os.listdir(CRASH_DIR))
        return files[-1] if files else ""
    except Exception:
        return ""


def sha256_of_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def is_trusted_update_url(url):
    try:
        parsed = urllib.parse.urlparse(url or "")
        if parsed.scheme != "https":
            return False
        if parsed.hostname not in UPDATE_ALLOWED_HOSTS:
            return False
        return parsed.path.startswith(UPDATE_REPO_PATH)
    except Exception:
        return False


def is_trusted_github_url(url):
    try:
        parsed = urllib.parse.urlparse(url or "")
        if parsed.scheme != "https" or parsed.hostname not in UPDATE_ALLOWED_HOSTS:
            return False
        return parsed.path.startswith("/Flowseal/") or parsed.path.startswith(
            "/Aikiovade/"
        )
    except Exception:
        return False


# --- F2/F5/E1: каналы обновлений, зеркала, подпись манифеста ---
UPDATE_CHANNELS = {
    "stable": UPDATE_VERSION_URL,
    "beta": "https://raw.githubusercontent.com/Aikiovade/ZapretLauncher/main/update_info_beta.json",
}
UPDATE_PUBKEY_HEX = (
    ""  # E1: публичный Ed25519-ключ (hex) для проверки подписи манифеста
)
DEFAULT_UPDATE_CHANNEL = "stable"


def update_manifest_url(channel):
    """URL манифеста для канала (stable/beta)."""
    return UPDATE_CHANNELS.get(
        (channel or DEFAULT_UPDATE_CHANNEL).lower(), UPDATE_VERSION_URL
    )


def update_download_candidates(info, key="download_url"):
    """F5: доверенные URL для скачивания (основной + зеркала из манифеста), по порядку."""
    urls = []
    primary = (info or {}).get(key)
    if primary:
        urls.append(primary)
    for url in (info or {}).get("mirrors") or []:
        if isinstance(url, str):
            urls.append(url)
    result = []
    for url in urls:
        if is_trusted_update_url(url) and url not in result:
            result.append(url)
        elif url:
            log_error(f"Недоверенное зеркало обновления пропущено: {url}")
    return result


# --- A9/I3/F2: обновление через установщик vs portable self-update ---


def update_mode():
    """Способ обновления: 'portable' (exe рядом с данными) | 'installed' (Program Files)."""
    try:
        if is_portable_mode():
            return "portable"
    except Exception:
        pass
    return "installed"


INSTALL_MODE_FILE = "install_mode.json"


def install_mode_path():
    return os.path.join(APP_DATA_DIR, INSTALL_MODE_FILE)


def record_install_mode():
    """A9/I3: зафиксировать способ установки (exe/компонент) для апдейтера (только frozen)."""
    try:
        if not getattr(sys, "frozen", False):
            return {}
        if is_portable_mode():
            return {}
        exe_name = os.path.basename(current_exe_path())
        data = {
            "mode": update_mode(),
            "exe": exe_name,
            "dir": EXE_DIR,
            "components": "web" if exe_name.lower() == "zapretweb.exe" else "tk",
        }
        ensure_app_data()
        tmp = install_mode_path() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, install_mode_path())
        return data
    except Exception as e:
        log_error(f"record_install_mode error: {e}")
        return {}


def recorded_install_mode():
    """Записанный режим установки (install_mode.json) или {}."""
    try:
        with open(install_mode_path(), encoding="utf-8") as f:
            return json.load(f) or {}
    except Exception:
        return {}


def installed_components():
    """Компонент для silent-апдейта: 'web' | 'tk' (install_mode.json или имя exe)."""
    recorded = recorded_install_mode().get("components")
    if recorded in ("web", "tk"):
        return recorded
    return (
        "web"
        if os.path.basename(current_exe_path()).lower() == "zapretweb.exe"
        else "tk"
    )


def installed_exe_path(exe_name=None):
    """Путь установленного exe (совпадает с DefaultDirName={autopf}\\ZapretLauncher в .iss)."""
    name = exe_name or recorded_install_mode().get("exe") or INSTALLED_EXE_NAME
    base = os.environ.get("ProgramFiles") or os.path.join(
        os.environ.get("SystemDrive", "C:") + os.sep, "Program Files"
    )
    return os.path.join(base, INSTALL_DIR_NAME, name)


def installer_update_available(info):
    """Есть ли в манифесте данные установщика (installer_url + installer_sha256)."""
    url = str((info or {}).get("installer_url") or "")
    sha = str((info or {}).get("installer_sha256") or "")
    return bool(url and sha) and is_trusted_update_url(url)


def launch_installer_and_restart(setup_path, components=None):
    """Запускает Setup.exe /SILENT и после установки — установленный exe (detached cmd).

    components: 'web' | 'tk' — сохранить выбор интерфейса при silent-обновлении.
    Вызывающий код после успешного запуска должен немедленно завершиться (os._exit).
    """
    try:
        exe = installed_exe_path()
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = subprocess.SW_HIDE
        cmd = f'start "" /wait "{setup_path}" /SILENT /NORESTART /CLOSEAPPLICATIONS'
        if components in ("web", "tk"):
            cmd += f' /COMPONENTS="{components}" /UI={components}'
        cmd += f' && start "" "{exe}"'
        subprocess.Popen(
            ["cmd", "/c", cmd], startupinfo=si, creationflags=0x08000000, close_fds=True
        )
        return True
    except Exception as e:
        log_error(f"launch_installer_and_restart error: {e}")
        return False


def discord_client_id():
    """G12: Client ID приложения Discord (env override → вшитая константа)."""
    return (
        os.environ.get("ZAPRET_DISCORD_CLIENT_ID") or DISCORD_CLIENT_ID or ""
    ).strip()


def discord_payload(status, strategy, start_time, lang):
    """G12: payload presence (details/state/start) для текущего состояния."""
    texts = TRANSLATIONS_DATA.get(lang, TRANSLATIONS_DATA["EN"])
    if status == "ON":
        uptime = int(time.time() - start_time) if start_time else 0
        state = (
            f"{texts.get('status_on', 'ON')} • "
            f"{uptime // 3600:02d}:{(uptime % 3600) // 60:02d}:{uptime % 60:02d}"
        )
        start = int(start_time) if start_time else None
    elif status in ("BUSY", "TESTING"):
        state = texts.get("status_busy", "...")
        start = None
    else:
        state = "OFF"
        start = None
    details = f"{texts.get('btn_strategy', 'Strategy')}: {strategy or '—'}"
    return {"details": details, "state": state, "start": start}


def manifest_signing_payload(data):
    """Канонический payload манифеста для подписи (без поля signature)."""
    clean = {key: value for key, value in (data or {}).items() if key != "signature"}
    return json.dumps(
        clean, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def manifest_signature_ok(data):
    """E1: проверка подписи манифеста. Пока публичный ключ не задан — проверка пропускается."""
    signature = ((data or {}).get("signature") or "").strip()
    if not UPDATE_PUBKEY_HEX:
        if signature:
            log_error(
                "Манифест подписан, но публичный ключ не задан — проверка подписи пропущена"
            )
        return True
    if not signature:
        log_error("У манифеста нет подписи, а публичный ключ задан")
        return False
    try:
        return ed25519.verify(
            UPDATE_PUBKEY_HEX, manifest_signing_payload(data), signature
        )
    except Exception as e:
        log_error(f"manifest_signature_ok error: {e}")
        return False


ZAPRET_RELEASES_API = (
    "https://api.github.com/repos/Flowseal/zapret-discord-youtube/releases/latest"
)


def fetch_zapret_latest_release():
    """Последний релиз Flowseal zapret-discord-youtube: tag, zip-URL, sha256."""
    try:
        ctx = ssl.create_default_context()
        req = urllib.request.Request(
            ZAPRET_RELEASES_API,
            headers={"User-Agent": f"ZapretLauncher/{CURRENT_VERSION}"},
        )
        with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
            data = json.loads(r.read().decode("utf-8"))
        asset = None
        for item in data.get("assets", []):
            if item.get("name", "").endswith(".zip"):
                asset = item
                break
        if not asset:
            return None
        digest = asset.get("digest") or ""
        sha = digest.split(":", 1)[1].lower() if digest.startswith("sha256:") else ""
        return {
            "tag": data.get("tag_name", ""),
            "url": asset["browser_download_url"],
            "name": asset["name"],
            "sha256": sha,
        }
    except Exception as e:
        log_error(f"fetch_zapret_latest_release error: {e}")
        return None


def update_zapret_data():
    """Скачивает и распаковывает последний пакет стратегий Flowseal. -> (ok, message)."""
    rel = fetch_zapret_latest_release()
    if not rel:
        return False, "Не удалось получить список релизов Flowseal"
    if not rel["sha256"] or not is_trusted_github_url(rel["url"]):
        return False, "Недоверенный URL релиза"

    folder_name = (
        rel["name"][:-4] if rel["name"].lower().endswith(".zip") else rel["name"]
    )
    dest_dir = os.path.join(APP_DATA_DIR, folder_name)
    if payload_complete(dest_dir):
        return True, f"Уже установлено: {folder_name}"

    tmp_zip = os.path.join(os.environ.get("TEMP", "."), rel["name"])
    try:
        ctx = ssl.create_default_context()
        req = urllib.request.Request(
            rel["url"], headers={"User-Agent": f"ZapretLauncher/{CURRENT_VERSION}"}
        )
        with (
            urllib.request.urlopen(req, context=ctx, timeout=120) as resp,
            open(tmp_zip, "wb") as out,
        ):
            shutil.copyfileobj(resp, out)

        if rel["sha256"]:
            actual = sha256_of_file(tmp_zip)
            if actual.lower() != rel["sha256"]:
                os.remove(tmp_zip)
                return False, "Хэш пакета не совпал"

        old_dir = locate_zapret_dir()
        os.makedirs(APP_DATA_DIR, exist_ok=True)
        with zipfile.ZipFile(tmp_zip, "r") as zip_ref:
            _safe_extractall(zip_ref, APP_DATA_DIR)

        if not os.path.isfile(os.path.join(dest_dir, "bin", "winws2.exe")):
            return False, "В архиве нет bin/winws2.exe"
        if os.path.isdir(old_dir) and old_dir != dest_dir:
            shutil.copy2(
                os.path.join(old_dir, TGWS_PROXY_EXE),
                os.path.join(dest_dir, TGWS_PROXY_EXE),
            )

        if os.path.isdir(old_dir) and os.path.realpath(old_dir) != os.path.realpath(
            dest_dir
        ):
            _migrate_user_data(old_dir, dest_dir)

        try:
            os.remove(tmp_zip)
        except Exception:
            pass
        return True, folder_name
    except Exception as e:
        log_error(f"update_zapret_data error: {e}")
        return False, str(e)


def validate_port_range(value):
    """Проверяет диапазон портов в формате service.bat (12 или 1024-1934,1936-65535)."""
    try:
        clean = re.sub(r"\s+", "", value or "")
        if not clean:
            return None
        for item in clean.split(","):
            match = re.fullmatch(r"([1-9]\d{0,4})(?:-([1-9]\d{0,4}))?", item)
            if not match:
                return None
            start = int(match.group(1))
            end = int(match.group(2)) if match.group(2) else start
            if start > 65535 or end > 65535 or start > end:
                return None
        return clean
    except Exception:
        return None


def read_game_filter(zapret_dir):
    r"""Читает utils\game_filter.enabled. Возвращает (tcp, udp, all)."""
    try:
        path = os.path.join(zapret_dir, "utils", GAME_FILTER_FILE)
        data = {}
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    if "=" in line:
                        key, _, value = line.partition("=")
                        data[key.strip().lower()] = value.strip()
        mode = data.get("mode", "disabled").lower()
        tcp_range = validate_port_range(data.get("tcp", "")) or "12"
        udp_range = validate_port_range(data.get("udp", "")) or "12"
        if mode == "all":
            return tcp_range, udp_range, tcp_range
        if mode == "tcp":
            return tcp_range, "12", tcp_range
        if mode == "udp":
            return "12", udp_range, udp_range
    except Exception as e:
        log_error(f"read_game_filter error: {e}")
    return "12", "12", "12"


def parse_strategy_bat(bat_path, zapret_dir):
    """Expand a profile with default settings without running a batch file."""
    values = {
        "gamefiltertcp": "12",
        "gamefilterudp": "12",
        "youtubewsoptions": "",
        "youtubewsprofile": "",
    }
    return flowseal.command_line(zapret_dir, os.path.basename(bat_path), values).split(
        '" ', 1
    )[1]


def _safe_extractall(zip_ref, dest_dir):
    """extractall с защитой от zip-slip и абсолютных путей."""
    dest_root = os.path.realpath(dest_dir)
    for member in zip_ref.infolist():
        name = member.filename.replace("\\", "/")
        if (
            name.startswith("/")
            or re.match(r"^[A-Za-z]:", name)
            or ".." in name.split("/")
        ):
            log_error(f"Пропущена подозрительная запись архива: {member.filename}")
            continue
        target = os.path.realpath(os.path.join(dest_root, name))
        if target != dest_root and not target.startswith(dest_root + os.sep):
            log_error(f"Пропущена запись вне каталога: {member.filename}")
            continue
        zip_ref.extract(member, dest_root)


_tcp_timestamps_done = False


def is_strategy_bat(filename):
    """Стратегия — любой .bat, кроме служебного service.bat (17.5: не фильтруем подстроку)."""
    return (
        str(filename).lower().endswith(".bat")
        and os.path.splitext(str(filename))[0].lower() != "service"
    )


def list_strategies(zapret_dir):
    """Список .bat-стратегий в каталоге данных."""
    try:
        if zapret_dir and os.path.isdir(zapret_dir):
            return sorted(f for f in os.listdir(zapret_dir) if is_strategy_bat(f))
    except Exception as e:
        log_error(f"list_strategies error: {e}")
    return []


def run_strategy_tests(zapret_dir, on_line=None, should_continue=None):
    """Общий PS-раннер тестов стратегий: возвращает имя лучшей .bat или None.

    on_line(clean_line) вызывается по мере вывода; should_continue() может
    прервать обход (для отмены из UI).
    """
    ps1_path = os.path.join(zapret_dir, "utils", "test zapret.ps1")
    if not os.path.exists(ps1_path):
        log_error(f"Test script not found: {ps1_path}")
        return None
    process = None
    best = None
    try:
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = subprocess.SW_HIDE
        env = dict(os.environ, NO_UPDATE_CHECK="1")
        process = subprocess.Popen(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                ps1_path,
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            startupinfo=si,
            creationflags=0x08000000,
            text=True,
            encoding="cp866",
            errors="replace",
            env=env,
        )
        process.stdin.write("1\n1\n")
        process.stdin.flush()
        for line in iter(process.stdout.readline, ""):
            if should_continue is not None and not should_continue():
                break
            line = re.sub(r"\x1b\[[0-9;]*m", "", line.strip())
            if not line:
                continue
            if on_line is not None:
                on_line(line)
            if "Best strategy:" in line and best is None:
                name = line.split("Best strategy:")[-1].strip()
                for f in list_strategies(zapret_dir):
                    if f.lower().removesuffix(".bat") == name.lower().removesuffix(
                        ".bat"
                    ):
                        best = f
                        break
                process.terminate()
                break
    except Exception as e:
        log_error(f"run_strategy_tests error: {e}")
    finally:
        if process:
            try:
                process.terminate()
            except Exception:
                pass
    return best


KNOWN_WINWS_SHA256 = {
    "affb4f69d2ea302a7abccd5325d81826e140ddae014f1e070bc4a6c0dd555188",
}


def check_winws_hash(bin_path):
    """Сверяет winws.exe с известными хэшами. Не блокирует, только предупреждает."""
    try:
        actual = sha256_of_file(bin_path)
        if actual in KNOWN_WINWS_SHA256:
            return True
        log_error(
            f"winws.exe хэш неизвестен: {actual} — возможно, обновлённая или подменённая версия"
        )
        return False
    except Exception as e:
        log_error(f"check_winws_hash error: {e}")
        return False


def list_active_interfaces():
    """Список активных сетевых интерфейсов (для диагностики мультиадаптеров)."""
    try:
        stats = psutil.net_if_stats()
        return sorted(
            name
            for name, st in stats.items()
            if st.isup and name != "Loopback Pseudo-Interface 1"
        )
    except Exception:
        return []


def get_current_network():
    """Текущая сеть: SSID для Wi-Fi или 'ethernet'. -> {ssid, network_key}."""
    ssid = ""
    try:
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = subprocess.SW_HIDE
        result = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True,
            text=True,
            startupinfo=si,
            creationflags=0x08000000,
            encoding="cp866",
            errors="replace",
        )
        for line in (result.stdout or "").splitlines():
            if "SSID" in line and "BSSID" not in line and ":" in line:
                value = line.split(":", 1)[1].strip()
                if value:
                    ssid = value
                    break
    except Exception:
        pass
    if ssid:
        return {"ssid": ssid, "network_key": ssid}
    return {"ssid": "", "network_key": "ethernet"}


SERVICE_PROBES = (
    ("YouTube", "www.youtube.com", 443),
    ("Discord", "discord.com", 443),
    ("Telegram", "telegram.org", 443),
    ("Google", "www.google.com", 443),
)


def probe_services(timeout=2.0):
    """TCP-пробы доступности сервисов. Возвращает {name: ms|-1}."""
    results = {}
    for name, host, port in SERVICE_PROBES:
        results[name] = tcp_connect_ms(host, port, timeout=timeout)
    return results


def score_probe_results(results):
    """Доля доступных сервисов (0..1)."""
    try:
        if not results:
            return 0.0
        return sum(1 for v in results.values() if v >= 0) / len(results)
    except Exception:
        return 0.0


if __name__ == "__main__":
    sys.modules["zapret_new_win"] = sys.modules[__name__]
    from webapp import main

    sys.exit(main())
