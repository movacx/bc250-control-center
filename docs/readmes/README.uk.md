# BC250 Control Center

Налаштуйте, налаштуйте та відстежуйте AMD BC-250 у Linux із робочого столу, терміналу чи веб-браузера.

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: desktop, mobile, TUI and Decky" width="100%"></a>
</p>

<p align="center">
  <a href="../../README.md"><img src="https://img.shields.io/badge/English-238636?style=for-the-badge" alt="Read in English"></a>
  <a href="README.es.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-1f6feb?style=for-the-badge" alt="Leer en español"></a>
  <a href="README.pt-BR.md"><img src="https://img.shields.io/badge/Portugu%C3%AAs-8250df?style=for-the-badge" alt="Ler em português"></a>
  <a href="README.ru.md"><img src="https://img.shields.io/badge/%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-bb2f7b?style=for-the-badge" alt="Читать на русском"></a>
  <a href="README.uk.md"><img src="https://img.shields.io/badge/%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%B0-0969da?style=for-the-badge" alt="Читати українською"></a>
  <a href="README.de.md"><img src="https://img.shields.io/badge/Deutsch-57606a?style=for-the-badge" alt="Auf Deutsch lesen"></a>
  <a href="README.fr.md"><img src="https://img.shields.io/badge/Fran%C3%A7ais-c9510c?style=for-the-badge" alt="Lire en français"></a>
  <a href="README.pl.md"><img src="https://img.shields.io/badge/Polski-0a7d6c?style=for-the-badge" alt="Czytaj po polsku"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-9a6700?style=for-the-badge" alt="阅读中文说明"></a>
  <a href="README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-0550ae?style=for-the-badge" alt="日本語で読む"></a>
</p>

<p align="center">
  <a href="https://ko-fi.com/movacx"><img src="https://img.shields.io/badge/Ko--fi-Donate-ff5e5b?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a>
</p>

## Виберіть свій інтерфейс

| Інтерфейс | Найкраще підходить для | Запуск |
| --- | --- | --- |
| **Робочий стіл · PyQt6** | Налагодження, налаштування, діагностика та локальне адміністрування | `bc250-control-center` |
| **TUI · прокляття** | Термінал, сеанс Linux TTY або SSH без графічного робочого столу | `bc250-control-center-tui` |
| **Веб · Мультиплатформенний Kotlin** | Браузер на телефоні, планшеті чи комп’ютері в одній локальній мережі | `bc250-control-center web setup`, а потім відкрийте відображену адресу або сполучення QR |
| **Android** | Телефонний інтерфейс у додатку, який запам’ятовує вашу дошку та сесію | Відкрийте APK і з’єднайте його з веб-службою дошки |
| **Decky · Швидкий доступ** | Панель швидкого доступу до ігрового режиму Steam для повсякденного керування та моніторингу | Встановіть із **Інформаційної панелі › Decky**, потім відкрийте меню швидкого доступу (`...`) |

Пакет робочого столу включає TUI та доступ до Інтернету, але жодному з них не потрібен робочий стіл
вікно залишатися відкритим. Ви також можете встановити [лише TUI](#terminal-mode) або
[лише веб-доступ](#web-interface), без PyQt6 або графічного сеансу. Android
і мобільні браузери підключаються до цієї окремої веб-служби; дошка робить
апаратна робота.

> **Пріоритет підтримки:** основна розробка та тестування зосереджені на **Desktop (PyQt6)** і **Decky Quick Access**. Інтерфейси **TUI** і **Web / Android** додано на прохання користувачів; вони й надалі підтримуються, а помилки виправляються в міру надходження звітів.

## Особливості

- Інформаційна панель із центральним процесором, графічним процесором, охолодженням, навантаженням на кожне ядро, температурою GDDR6 на чіп, встановленим BIOS і шинами живлення (з використанням драйвера ядра `bc250_vrm`, якщо він доступний, із додатковим демоном телеметрії, модифікованим I²C, як резервний варіант)
- Діаграми продуктивності ЦП, ГП, відеопам'яті, оперативної пам'яті, диска та мережі, із сенсорним зображенням і експортом CSV
- Управління регулятором GPU (Cyan, з Oberon як альтернатива), безпечні частотні діапазони та лабораторія напруги
- Налаштування ЦП через SMU, тест стабільності та додаткове розблокування ядра
- Обчислювальні блоки: маршрутизація та діагностика реєстрів із окремим звітом про живий і завантажувальний стани; доступні одиниці залежать від дошки
- Керування вентилятором: ручний ШІМ, температурні криві, постійні профілі або передача на CoolerControl, fancontrol або fan2go
- Пам'ять: розмір VRAM, ZRAM, ZSWAP і swap
- Створення оновлення BIOS USB (P3.00 Chipset Menu, MeiMeiDXE v3, P5.00, P3.00, P2.00) з перевіркою кожного файлу
- Розширення для кожної гри: FSR4 INT8 через OptiScaler Client і HelixSR, з резервним копіюванням і відновленням файлів гри.
- Підготовка системи на розподіл, запуск у вбудованому терміналі
— Виправлення сумісності для GFX1013, async compute, ACPI та Mesa; Dolby Digital 5.1 через HDMI; Керування телевізором через HDMI-CEC
- Звіти про проблеми в додатку з доданими кодами помилок, кодами походження та необробленими помилками
- 30 мов, світлі та темні теми, масштабування інтерфейсу користувача, температури в °C або °F і навігація контролера
- Інтерфейс терміналу з навігацією з клавіатури, підтримкою миші, телеметрією в реальному часі та вбудованою операційною консоллю
- Веб-інтерфейс HTTPS локальної мережі з мобільними макетами, підключенням QR і дозволами апаратного забезпечення для кожного пристрою

## Підтримувані дистрибутиви

- Arch Linux, CachyOS, Manjaro
- Федора, Нобара
- Bazzite та інші варіанти Fedora Atomic
- SteamOS ([`keyboardspecialist`](https://github.com/keyboardspecialist/bc250-steamos) / [`rpf16rj` Real Toolkit](https://github.com/rpf16rj/bc250-steamos-real-toolkit))
- Ubuntu, Linux Mint, Debian 13

Потрібен Python 3.11 або новіший. Інші дистрибутиви, у тому числі системи OpenRC, виявляються та обробляються, де це можливо, але не перевіряються в кожному випуску.

## Встановлення

### AUR (Arch Linux, CachyOS, Artix / OpenRC, SteamOS)

Для Arch Linux, CachyOS, дистрибутивів OpenRC на основі Arch (наприклад, Artix) і SteamOS:

```bash
yay -S bc250-control-center-git
```

### Пакети випусків (Bazzite / Fedora Atomic)

Завантажте пакет `.rpm` для свого дистрибутива з [останнього випуску](https://github.com/movacx/bc250-control-center/releases/latest).

Bazzite та Fedora Atomic (потрібне перезавантаження):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

### SteamOS

SteamOS зберігає свій системний розділ лише для читання, тому пакет можна встановити, лише коли цей захист вимкнено. Відкрийте Konsole у робочому режимі та запустіть:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

Рядки `pacman-key` та `pacman -Syy` оновлюють брелок і бази даних пакунків, які оновлення SteamOS скидає. Якщо ви ще не встановили пароль для користувача `deck`, спочатку запустіть `passwd`. Після оновлення SteamOS **Переінсталюйте BC250 Control Center** у меню режиму робочого столу виконайте ці кроки за вас.

## Початок роботи

1. **Перший запуск:** виберіть мову, одиницю температури (°C або °F) і тему, а також перегляньте додаткові налаштування залежностей.
2. **Огляд:** ознайомтеся з тим, що кожен модуль читає та змінює на дошці.
3. **Підготуйте систему BC250:** запустіть робочий процес підготовки інформаційної панелі, щоб установити необхідні інструменти для вашого дистрибутива у вбудованому терміналі.
4. **Перевірте перед застосуванням:** прочитайте рядок стану кожного модуля перед зміною годинника, напруги, параметрів завантаження або служб.

## Режим термінала

![Інтерфейс термінала: панель, CPU, обчислювальні блоки, регулятор GPU, вентилятори, продуктивність і сумісність](../../assets/screenshots/tui/demo-tui.gif)

Працює в будь-якому терміналі, Linux TTY або SSH-сесії з тими самими елементами керування й телеметрією, що й Desktop. Потрібні Python 3.11+, `curses` і `psutil` (без PyQt6).

### Запуск (якщо Desktop встановлено)

```bash
bc250-control-center-tui
```

### Встановлення лише термінала

Встановлюється в `~/.local` без PyQt6 та ярлика робочого столу. На Bazzite/Fedora Atomic привілейовані хелпери все одно встановлюються з RPM через `rpm-ostree` із перезавантаженням.

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

```bash
# Запуск (використовуйте bc250-control-center-tui, якщо ~/.local/bin у PATH)
~/.local/bin/bc250-control-center-tui

# Оновлення з тієї самої копії
git pull --ff-only && bash tools/install-tui.sh

# Видалення
bash tools/install-tui.sh --uninstall
```

### Параметри та SSH

```bash
# Відкрити певну сторінку або монохромну тему
bc250-control-center-tui --page gpu --theme mono

# Запуск через SSH
ssh -t user@board-ip bc250-control-center-tui
```

Тривалі операції виконуються у вбудованій консолі (пароль адміністратора вводиться там, `Ctrl+C` перериває, шлях до логу зберігається).

## Плагін Decky

![Decky Quick Access: меню, GPU, напруга, CPU, вентилятори, обчислювальні блоки, пам'ять, параметри завантаження, моніторинг, профілі ігор і сон](../../assets/screenshots/decky/demo-decky.gif)

Необов'язкова панель для ігрового режиму Steam: моніторинг наживо, керування GPU/CPU/CU/вентиляторами/пам'яттю, параметри завантаження, Native Sleep, ігрові профілі, вбудовані звіти та ручний вибір мови (**Налаштування › Вигляд**).

- **З Desktop (рекомендовано):** встановіть через **Панель › Decky** (за потреби встановить і Decky Loader).
- **З термінала (якщо Decky Loader уже встановлено):**

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-decky-quick-access.sh
sudo systemctl restart plugin_loader.service
```

Задайте `DECKY_PLUGIN_ROOT=/path/to/plugins`, якщо каталог плагінів нестандартний. Деталі в [README плагіна](../../apps/decky/README.md).

## Веб-інтерфейс

![Веб-панель інструментів у браузері комп’ютера](../../assets/screenshots/web/web-dashboard.png)

### Встановіть і запустіть

Клонуйте репозиторій і запустіть лише веб-інсталятор як звичайний користувач:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-web.sh
```

Це готує доступ до Інтернету без PyQt6 або графічного робочого столу та друкує
локальна адреса, ключ доступу та сполучення QR. Веб-сервер працює окремо від
вікно робочого столу.

Запустіть, перевірте або зупиніть веб-службу в будь-який час:

```bash
# Start or reconfigure web access
bc250-control-center web setup

# Show the current address, access key and status
bc250-control-center web status
```

Щоб видалити інсталяцію лише через Інтернет:

```bash
bash tools/install-web.sh --uninstall
```

### Підключіться з іншого пристрою

Відкрийте **Віддалений доступ** у настільній програмі або TUI, запустіть веб-доступ і ввімкніть
**Доступний з локальної мережі** для підключення з іншого пристрою. Виберіть
вказану там адресу або відскануйте її видимий QR-код. Зберігайте локальну назву та цифри
Доступний IP: дозвіл імен залежить від клієнта та мережі.

### Сполучення та дозволи

Відскануйте QR-код, показаний на дошці, щоб підключити телефон, або введіть **Ключ віддаленого доступу**
відображається поруч із статусом у браузері на комп’ютері. У будь-якому випадку пристрій отримує
контроль апаратного забезпечення та залишається в системі. QR працює один раз і оновлюється самостійно; в
ключ залишається незмінним, доки ви його не заміните, тому зберігайте його в секреті: усі, хто його має
ваша мережа отримує апаратний контроль. Управління апаратним забезпеченням відокремлено від Linux
пароль адміністратора, необхідний для привілейованих операцій. Знаки **Відключити** a
пристрій вимкнено, але лише **Новий ключ доступу** зупиняє того, хто знає ключ
увійшовши знову, і це завершить вихід з кожного пристрою.

Веб-інтерфейс показує інформаційну панель, процесор, обчислювальні блоки, графічний процесор, напругу
лабораторія, Вентилятори, Пам'ять і підкачка, Параметри завантаження (уніфікована 4-колонкова таблиця),
Продуктивність, чорний ящик і налаштування. Продуктивність включає процесор, графічний процесор, пам'ять,
історії диска, мережі та окремих датчиків. Теми та мова збережені
на браузер.

### HTTPS у вашій локальній мережі

Для доступу до локальної мережі використовується HTTPS. Кожне встановлення створює локальний центр сертифікації;
браузери можуть попереджати, доки його публічний сертифікат не стане довіреним на цьому пристрої.
Порівняйте показаний відбиток пальця, перш ніж довіряти йому. Якщо доступ до локальної мережі вимкнено,
лише сама плата може підключитися через петлю. Додаток ні
відкрити порти маршрутизатора або налаштувати публічний тунель.

Користувачам не потрібен Node.js: пакети надсилають створені веб-активи.

## Документація

- [Індекс документації](../README.md) — огляд усіх посібників і зовнішніх довідників про апаратне забезпечення
- [Посібник користувача](../USER_GUIDE.md) — передумови BIOS, розмір UMA, підтримка розповсюдження, регулятори, датчики, власний сон, параметри завантаження, Decky та Web
- [Сумісність і відновлення SteamOS](../STEAMOS_COMPATIBILITY.md) — заголовки ядра Neptune/`nofrl`, обмеження Real Toolkit і відновлення слота
- [Архітектура](../ARCHITECTURE.md) — межі шару, `bc250d` daemon IPC і root-помічники
- [Посібник із розробки](../DEVELOPMENT.md) — тести, привілейований контракт, веб-збірки Kotlin/WASM, пакет Decky та перевірки локалізації
- [Політика безпеки](../SECURITY.md) — обмеження привілеїв і приватні звіти про вразливості

## Додаток для Android

Програма Android використовує таку саму розкладку телефону, що й мобільний Інтернет: інформаційна панель, ЦП,
обчислювальні блоки, графічний процесор, сумісність, пам'ять і обмін, драйвери та продуктивність.
Запустіть веб-доступ на BC-250, підключіть телефон до тієї ж мережі та з’єднайте
з відображеним QR або адресою. Програма запам'ятовує сеанс і перевіряє
сертифікат правління. Вікно робочого столу може залишатися закритим.

Завантажте файл APK із вкладених файлів випуску та дозвольте встановити свій телефон
коли запитує Android. Встановлення APK встановлює лише телефонний клієнт; підготувати
веб-доступ на BC-250 окремо, використовуючи описані вище дії. Тримайте обидва пристрої ввімкненими
та сама локальна мережа. Якщо Android повідомляє про конфлікт підпису з розробкою
APK, видаліть цю розробну копію перед встановленням випуску APK.

![Мобільна інформаційна панель і елементи керування обладнанням](../../assets/screenshots/mobile/mobile-interface.png)

## Повідомлення про проблеми

У вікнах помилок відображається діагностичний код (наприклад, `BC250-UPSCALE-001`), вихідний код, який ідентифікує функцію, де сталася помилка (наприклад, `GPU-0142`), і необроблена помилка з її трасуванням.

Використовуйте **Повідомити про цю проблему** у вікні помилки або **Налаштування › Діагностика › Надіслати звіт**. Форма звіту відкривається всередині програми із заповненими кодами, необробленою помилкою, специфікаціями системи та останніми помилками. Ви можете переглянути все перед надсиланням; шлях до домашнього каталогу замінено на `~`. Якщо форму неможливо надіслати, вона відкриється у браузері зі збереженням ваших відповідей. Форма також доступна [в Інтернеті](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

До звіту також додається діагностика апаратного забезпечення, зібрана без root для кожного дистрибутива: ядро та заголовки, завантажені модулі датчиків і їхні повідомлення ядра (NCT6687, amdgpu), показання hwmon і `sensors`, графічний процесор і рядки аварійного завершення роботи з журналу ядра, як завершилося попереднє завантаження (чисте завершення роботи або різке скидання), статус `bc250-native-sleep`, служби, пакети та кінець останнього журналу робочого процесу. Коли журнал ядра закритий для вашого користувача, робочий стіл один раз запитує пароль через polkit. Звіти, завеликі для форми, обрізаються автоматично, спочатку найменш важливі частини; **Відкрити у браузері** все ще копіює повний текст.

Щоб прочитати все, що додається до звіту, перш ніж надсилати його, відкрийте **Налаштування › Діагностика › Переглянути повну діагностику**: кожен розділ (ядро, попереднє завантаження, чорний ящик, датчики, графічний процесор, служби, конфігурація, пакети, журнали) можна розгортати, сортувати по вкладках, шукати, і його можна скопіювати або зберегти як файл. Термінал друкує те саме з `bc250-control-center-cli diagnose --full`.

**Налаштування › Про › Підтримка › Відомі помилки** відкриває офлайн-довідник із посібниками з можливістю пошуку та вибором модулів. Кожна стаття використовує ваш виявлений розподіл. Він представляє рішення у вигляді тексту та команд, які можна копіювати, з примітками розробника в окремій вкладці. Вікна відповідних помилок посилаються на відповідну статтю. Підручник ніколи не запускає команди автоматично.

Також вітаються проблеми на GitHub. Додайте свій дистрибутив, версію ядра та вихід терміналу.

Перегляньте [політику безпеки](../SECURITY.md), щоб отримати приватні звіти про вразливості.

## Безпека

Розгін, розблокування обчислювальних модулів, зміна керування вентилятором і перепрошивка BIOS можуть призвести до нестабільності системи, втрати даних або пошкодження плати. Змінюйте одне налаштування за раз і залишайте спосіб повертати його. Перевірки програми виявляють типові помилки, але не є гарантією.

## Кредити

Цей проект базується на роботі спільноти BC-250. Наведені нижче проекти належать їх авторам; програма інтегрує їх через перевірені, закріплені робочі процеси. Ліцензії та обсяг кожної інтеграції перераховані в [повідомленнях третіх сторін](../THIRD_PARTY_NOTICES.md).

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu): регулятор GPU
- [Оберонський губернатор](https://gitlab.com/mothenjoyer69/oberon-governor): альтернативний губернатор
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) і [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): ядро та Mesa/RADV для GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): ядро та Mesa/RADV для Arch і CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): асинхронні обчислення на Bazzite 44, з виправленнями RADV, створеними також для Arch, CachyOS і Fedora на ядрі 7.2 або новішої версії.

**Підвищення масштабу**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) і [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): клієнт OptiScaler, FSR4 на гру
- [HelixSR](https://github.com/lonewolf0622/HelixSR): реконструкція DLSS Model E в іграх FSR 3.1

**ЦП і обчислювальні блоки**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): виявлення та налаштування ЦП через SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) і [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): розблокування ядра
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): стан продуктивності ЦП через ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): довідник спільноти щодо охолодження, прошивки та діагностики
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) і [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): обчислювальні одиниці

**Датчики, пам'ять і вентилятори**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): телеметрія VRM і фотографії, використані в посібнику I2C
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms): Модуль ядра залізничної телеметрії VRM (`bc250_vrm`, DKMS)
- [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms): модуль ядра температури мікросхеми GDDR6 (`bc250_memory`, DKMS)
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): корисне навантаження SMU і зчитувач температури GDDR6
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): розмір VRAM через CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): датчики NCT і PWM вентилятора
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, демон HDMI-CEC від Valve

**Керування живленням**
- [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep): власний режим сну ACPI S3, сплячий режим S4, швидка пауза та пробудження через USB S5

**Прошивка**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): базовий P3.00 і BIOS меню набору мікросхем
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI Shell і MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): дзеркало комплекту оновлення ASRock (P2.00 і P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): спеціальний логотип завантаження

**Пов’язані проекти** (не використовуються програмою; ліцензії, як повідомляє GitHub)
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): пакет налаштування Bazzite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) і [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): дослідження кодування відео VCN і відкритий драйвер Windows (ліцензія не оголошена; лише за посиланнями)

### Інтеграція MastaG BC-250 (`linux-cachyos-bc250`)

У Arch Linux і CachyOS (ніколи не ввімкнено в Manjaro) BC250 Control Center інтегрує репозиторій [MastaG `linux-cachyos-bc250`](https://github.com/MastaG/linux-cachyos-bc250) як явну опцію для вибору. Усі пакети створені та розміщені MastaG; Центр керування налаштовує лише перевірену URL-адресу сховища (`SigLevel = Optional TrustAll`) і запускає `pacman` з перевіркою залежностей:

- **Ядра та заголовки:** `stable`, `rc` і `bore` варіанти BC-250 з асинхронним обчисленням GFX1013 і вбудованими виправленнями (стандартне ядро ​​CachyOS залишається встановленим як запасний варіант завантаження).
- **Графіка та Proton:** відповідні пакети BC-250 Mesa/RADV і додаткові збірки Proton BC-250 (`proton-cachyos-native-bc250`, `protonge-latest-bc250`, `proton-cachyos-slr-bc250`), а також налаштування Proton MastaG для кожної гри.
- **Параметри завантаження ядра:** спеціальні елементи керування для `amdgpu.bc250_cc_write_mode=3` (розблокування 40-CU), `amdgpu.bc250_dynamic_uma=1`, `amdgpu.bc250_hdmi21=0`, `amdgpu.cs_relink_ms=0`, CH7218/DSC quirks, `amdgpu.bc250_cc_wgp_mask` та `amdgpu.bc250_hdr10plus_vsif`.
- **`pahole` перевірка залежностей:** у **Додаткові налаштування › Сумісність** рядок графічного стеку BC-250 перевіряє, чи потрібні заголовки ядра LTO виправленого `pahole` CachyOS. Якщо його немає, **Підготувати залежності** збирає та встановлює його перед повторною спробою встановлення ядра.

## Структура проекту

```text
bc250-control-center/
├── daemon/                   Rust hardware broker and telemetry
├── sdk/bc250cc/              Application services, domain and system adapters
├── sdk/contract/             Shared privileged contract
├── apps/                     Desktop, terminal, web, CLI and Decky interfaces
├── platform/                 System units, Polkit, distro scripts and helpers
├── packaging/                Arch, RPM and Debian package builders
├── tools/                    Installers, launchers, development and QA utilities
├── cloud/                    Cloudflare report endpoint
├── assets/                   Icons, screenshots and gallery
├── docs/                     Documentation and third-party notices
└── tests/                    Unit, integration and packaging checks
```

Див. [індекс документації](../README.md), [посібник користувача](../USER_GUIDE.md),
[архітектура](../ARCHITECTURE.md), [керівництво з розробки](../DEVELOPMENT.md),
і [frontends](../../apps/README.md) для налаштування, меж шарів і команд розробки.
