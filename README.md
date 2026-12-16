<div align="center">

# 🚀 ZapretLauncher v17.6.1

### **Удобный и производительный лаунчер для автоматической настройки и управления обходом блокировок Zapret (YouTube, Discord) и ускорения Telegram в Windows**

[![Версия](https://img.shields.io/github/v/release/Aikiovade/ZapretLauncher?style=for-the-badge&color=7289da&label=Версия)](https://github.com/Aikiovade/ZapretLauncher/releases/latest)
[![Windows](https://img.shields.io/badge/ОС-Windows%2010%2F11-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Aikiovade/ZapretLauncher)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Загрузки](https://img.shields.io/github/downloads/Aikiovade/ZapretLauncher/total?style=for-the-badge&color=brightgreen)](https://github.com/Aikiovade/ZapretLauncher/releases)
[![Лицензия](https://img.shields.io/github/license/Aikiovade/ZapretLauncher?style=for-the-badge)](./LICENSE)

</div>

---

## 🌟 Возможности ZapretLauncher

- ⚡ **Быстрый запуск и смена стратегий:** Запуск winws2 в один клик и мгновенное переключение стратегий обхода без перезапуска.
- ✈️ **Интеграция TgWsProxy:** Встроенный прокси-сервер для убирания задержек и ускорения работы Telegram Desktop.
- 🛡️ **Авто-рестарт (Watchdog):** Фоновый мониторинг работы — если процесс завершится, лаунчер перезапустит его при включённом авторестарте.
- 🔄 **Обновление из настроек:** Быстрая онлайн-проверка версий и установка обновлений с проверкой контрольной суммы.
- 🎨 **Темы и Мультиязычность:** Различные варианты оформления интерфейса и поддержка двух языков (RU / EN).
- 📁 **Экспорт / Импорт:** Сохранение и загрузка настроек лаунчера в один клик.

---

## Установка 17.6.1

Для Windows 10 и 11 x64 [скачайте установщик ZapretLauncher 17.6.1](https://github.com/Aikiovade/ZapretLauncher/releases/download/v17.6.1/ZapretLauncher-17.6.1-setup.exe). Закройте предыдущую версию в трее, запустите установщик и нажмите «Установить». Ярлык ZapretLauncher автоматически появится на рабочем столе всех пользователей. В приложении используется [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).

Откройте список стратегий и нажмите «Проверить все». При успешной проверке лаунчер выберет и запустит лучший профиль. При отмене или отсутствии успешных подключений запуск не выполняется.

В архив входит [Flowseal 2.0.0](https://github.com/Flowseal/zapret-discord-youtube/releases/tag/2.0.0) и TgWsProxy из версии 17.5. Лаунчер запускает профиль без установки постоянной службы.

Для проверки интерфейса без запуска драйвера используйте `python webapp.py --dev`.

---

## Обновления

В настройках нажмите «Обновления». Если доступна новая версия, остановите активную стратегию и нажмите «Установить обновление». Лаунчер сверит SHA-256 установщика и запустит его. После успешной установки приложение откроется снова.

Версия 17.6.1 читает файл `update_info.json` из ветки `main`. Поля `installer_url` и `installer_sha256` относятся к установщику. Поля `download_url` и `hash` нужны старым клиентам для замены исполняемого файла. Обновляйте манифест после публикации файлов релиза.

## ⌨️ Горячие клавиши

- `Ctrl + Shift + Z` — Включение / Выключение обхода.
- `Клик на версию` — История изменений («Что нового»).
- `Колёсико мыши` — Прокрутка списка доступных стратегий.

---

## 🛠️ Сборка из исходного кода

Понадобятся Python 3.11 и Inno Setup 6.7 с командой `iscc` в PATH. Для ручной установки используйте файл `dist/ZapretLauncher-17.6.1-setup.exe`.

```powershell
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm Zapret.spec
iscc installer/zapret_launcher.iss
```

---

## ❤️ Благодарности и Авторство

- **[bol-van/zapret](https://github.com/bol-van/zapret)** — создатель оригинальной утилиты `zapret` и компонента `winws`.
- **[Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube)** — автор набора стратегий для Windows и проекта `tg-ws-proxy`.
- **[Aikiovade/ZapretLauncher](https://github.com/Aikiovade/ZapretLauncher)** — автор GUI-лаунчера.
