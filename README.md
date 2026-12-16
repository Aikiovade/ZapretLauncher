<div align="center">

# 🚀 ZapretLauncher v17.6 (локальная сборка)

### **Удобный и производительный лаунчер для автоматической настройки и управления обходом блокировок Zapret (YouTube, Discord) и ускорения Telegram в Windows**

[![Версия](https://img.shields.io/github/v/release/Aikiovade/ZapretLauncher?style=for-the-badge&color=7289da&label=Версия)](https://github.com/Aikiovade/ZapretLauncher/releases/latest)
[![Windows](https://img.shields.io/badge/ОС-Windows%2010%2F11-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Aikiovade/ZapretLauncher)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Загрузки](https://img.shields.io/github/downloads/Aikiovade/ZapretLauncher/total?style=for-the-badge&color=brightgreen)](https://github.com/Aikiovade/ZapretLauncher/releases)
[![Лицензия](https://img.shields.io/github/license/Aikiovade/ZapretLauncher?style=for-the-badge)](./LICENSE)

</div>

---

## 🌟 Возможности ZapretLauncher

- ⚡ **Быстрый запуск и смена стратегий:** Запуск winws2 в один клик и мгновенное переключение стратегий обхода без перезапуска.
- ✈️ **Интеграция TgWsProxy:** Встроенный прокси-сервер для убирания задержек и ускорения работы Telegram Desktop.
- 🛡️ **Авто-рестарт (Watchdog):** Фоновый мониторинг работы — если процесс завершится, лаунчер перезапустит его при включённом авторестарте.
- 🔄 **Автоматическое обновление:** Быстрая онлайн-проверка версий и установка обновлений с проверкой контрольной суммы.
- 🎨 **Темы и Мультиязычность:** Различные варианты оформления интерфейса и поддержка двух языков (RU / EN).
- 📁 **Экспорт / Импорт:** Сохранение и загрузка настроек лаунчера в один клик.

---

## Локальная версия 17.6

Окно работает на Microsoft Edge WebView2 Runtime через pywebview. Входная точка — webapp.py. В zapret_new_win.py находятся настройки, диагностика и управление процессами. Профили Flowseal загружает flowseal.py. Разметка, анимация и стили находятся в webui/index.html.

Для просмотра интерфейса без драйвера используйте `Zapret.exe --dev` или `python webapp.py --dev`. В этом режиме кнопка запуска переключает имитацию процесса. Обычный запуск запрашивает права администратора. Переключатель звуков находится в настройках.

За основу взят WebView2-интерфейс из тега v17.5. Конструктор стратегий для старого winws, установщик и управление постоянной службой в эту сборку не входят.


В архиве находится [Flowseal 2.0.0](https://github.com/Flowseal/zapret-discord-youtube/releases/tag/2.0.0) и TgWsProxy из [релиза 17.5](https://github.com/Aikiovade/ZapretLauncher/releases/tag/v17.5). Папка 1.10.0 оставлена для старой версии. Запуск профиля создаёт дочерний процесс без установки службы. Перед запуском завершите старый экземпляр из его приложения.

Автозагрузка доступна в собранном EXE. Существующий ярлык старой версии можно переключить на новый файл, выключив и включив настройку в новом EXE. Встроенный тест стратегий запускается вручную и использует PowerShell-скрипт Flowseal. Во время теста не запускайте параллельно другие экземпляры Zapret, поскольку скрипт может остановить их.

## 🚀 Опубликованные версии

1. Перейдите в раздел **[Релизы](https://github.com/Aikiovade/ZapretLauncher/releases/latest)**.
2. Скачайте файл **`Zapret.exe`**.
3. Запустите файл от имени Администратора.
4. Включите обход нажатием на центральную кнопку и выберите рабочую стратегию.

---

## ⌨️ Горячие клавиши

- `Ctrl + Shift + Z` — Включение / Выключение обхода.
- `Клик на версию` — История изменений («Что нового»).
- `Колёсико мыши` — Прокрутка списка доступных стратегий.

---

## 🛠️ Сборка из исходного кода

```bash
python -m pip install -r requirements.txt pytest pyinstaller
python -m pytest -q
python -m PyInstaller --noconfirm Zapret.spec
```

---

## ❤️ Благодарности и Авторство

- **[bol-van/zapret](https://github.com/bol-van/zapret)** — создатель оригинальной утилиты `zapret` и компонента `winws`.
- **[Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube)** — автор набора стратегий для Windows и проекта `tg-ws-proxy`.
- **[Aikiovade/ZapretLauncher](https://github.com/Aikiovade/ZapretLauncher)** — автор GUI-лаунчера.
