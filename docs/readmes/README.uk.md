# BC250 Control Center

Налаштуйте, налаштуйте та контролюйте AMD BC-250 у Linux із робочого столу, терміналу чи веб-браузера.

Він охоплює регулятор GPU, налаштування CPU, обчислювальні блоки, вентилятори, пам’ять, носії оновлення BIOS, масштабування та підготовку системи для підтримуваних дистрибутивів. Інтерфейси спільно використовують служби додатків, апаратні обмеження та привілейовані помічники. Додатковий плагін Decky переносить щоденні елементи керування в ігровий режим Steam.

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: Робочий стіл, мобільний інтерфейс, TUI та Decky" width="100%"></a>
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

Більше знімків екрана можна знайти в [gallery](https://movacx.github.io/bc250-control-center/gallery/).

## Виберіть свій інтерфейс

| Інтерфейс | Призначення | Запуск |
| --- | --- | --- |
| **Робочий стіл · PyQt6** | Налаштування, діагностика та локальне адміністрування | `bc250-control-center` |
| **TUI · curses** | Термінал, консоль Linux TTY або SSH без графічного робочого столу | `bc250-control-center-tui` |
| **Веб · Kotlin Multiplatform** | Браузер телефона, планшета або комп'ютера в тій самій локальній мережі | `bc250-control-center web setup`, потім відкрийте показану адресу або QR-код сполучення |
| **Android** | Мобільний інтерфейс у застосунку, що запам'ятовує плату й сеанс | Відкрийте APK і з'єднайте його з вебслужбою плати |

Пакет настільного застосунку містить TUI та вебдоступ, але їм не потрібне відкрите вікно настільного застосунку. Можна встановити [лише TUI](#terminal-mode) або [лише вебдоступ](#web-interface), без PyQt6 і графічного сеансу. Android і мобільні браузери підключаються до цієї окремої вебслужби; операції з обладнанням виконує плата.

## Можливості

- Панель із CPU, GPU, охолодженням, навантаженням ядер, температурою кожного чипа GDDR6, установленою BIOS і лініями живлення (зчитуються через bc250_vrm або необов'язкову модифікацію I2C)
- Графіки продуктивності CPU, GPU, VRAM, RAM, диска й мережі, з оглядом датчиків і експортом у CSV
- Керування governor GPU (Cyan, з Oberon як альтернативою), безпечні діапазони частот і лабораторія напруги
- Налаштування CPU через SMU, тест стабільності та необов’язкове розблокування ядер
- Обчислювальні блоки: маршрутизація та діагностика реєстрів, з окремим звітом про поточний стан і стан завантаження; доступні одиниці залежать від дошки
- Керування вентиляторами: ручний PWM, температурні криві, сталі профілі або передача CoolerControl, fancontrol чи fan2go
- Пам’ять: розмір VRAM, ZRAM, ZSWAP і swap
- Створення USB-носія для оновлення BIOS (P3.00 Chipset Menu, MeiMeiDXE v3, P5.00, P3.00, P2.00) з перевіркою кожного файлу
- Апскейлінг для окремих ігор: FSR4 INT8 через OptiScaler Client і HelixSR, з резервним копіюванням і відновленням файлів гри
- Підготовка системи залежно від дистрибутива, яка виконується у вбудованому терміналі
- Виправлення сумісності для GFX1013, async compute, ACPI та Mesa; Dolby Digital 5.1 через HDMI; керування телевізором через HDMI-CEC
- Звіти про проблеми в застосунку, з кодами помилок, кодами джерела та прикріпленою сирою помилкою
- 30 мов, світла й темна теми, масштабування інтерфейсу, температура в °C або °F та навігація з геймпада
- Інтерфейс терміналу з клавіатурною навігацією, підтримкою миші, телеметрією в реальному часі та вбудованою операційною консоллю
- Веб-інтерфейс HTTPS локальної мережі з мобільними макетами, підключенням QR і дозволами апаратного забезпечення для кожного пристрою

## Підтримувані дистрибутиви

- Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite та інші варіанти Fedora Atomic
- SteamOS (бета)
- Ubuntu, Linux Mint, Debian 13

Потрібен Python 3.11 або новіший. Інші дистрибутиви, зокрема системи з OpenRC, розпізнаються й обробляються, наскільки це можливо, але тестуються не в кожному випуску.

## Встановлення

### AUR

Для Arch Linux, CachyOS і SteamOS:

```bash
yay -S bc250-control-center-git
```

### Пакети випусків

Завантажте пакет для свого дистрибутива з [останнього випуску](https://github.com/movacx/bc250-control-center/releases/latest).

Arch Linux, CachyOS, Manjaro:

```bash
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
```

Fedora, Nobara:

```bash
sudo dnf install ./bc250-control-center-*.rpm
```

Bazzite і Fedora Atomic (потрібне перезавантаження):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

Ubuntu, Linux Mint, Debian:

```bash
sudo apt install ./bc250-control-center_*.deb
```

Використовуйте `apt install`, а не `dpkg -i`, щоб залежності встановилися автоматично. Якщо пакет лишився напіввстановленим після `dpkg -i`, виконайте `sudo apt --fix-broken install`.

### SteamOS

SteamOS тримає системний розділ у режимі лише для читання, тож пакет можна встановити лише з вимкненим захистом. Відкрийте Konsole у режимі робочого столу й виконайте:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

Рядки `pacman-key` і `pacman -Syy` оновлюють ключі та бази пакетів, які скидає оновлення SteamOS. Якщо пароль для користувача `deck` ще не задано, спершу виконайте `passwd`. Після оновлення SteamOS пункт **Reinstall BC250 Control Center** у меню режиму робочого столу виконає ці кроки за вас.

## Оновлення

Застосунок перевіряє нові випуски, показує список змін, перевіряє контрольну суму пакета й встановлює оновлення менеджером пакетів системи.

**SteamOS:** системне оновлення SteamOS видаляє пакети, встановлені в систему, зокрема цей застосунок. Після системного оновлення виконайте **Reinstall BC250 Control Center** у меню режиму робочого столу, а потім знову запустіть Prepare BC250 system. SteamOS запитує пароль користувача `deck`; якщо його немає, задайте його командою `passwd`.

**Перехід із 1.19:** програма оновлення 1.19 не може встановлювати пакети. Встановіть поточну версію вручну один раз; наступні оновлюватимуться самі.

```bash
# Bazzite / Fedora Atomic: replace a layered 1.19 package
sudo rpm-ostree uninstall bc250-control-center --install ./bc250-control-center-*.x86_64.rpm
systemctl reboot

# A copy installed with install-local.sh: remove it, then install the package
bash tools/uninstall-local.sh
```

## Перші кроки

1. Запустіть BC250 Control Center. Екран першого запуску визначає мову, одиницю температури (°C або °F) й оформлення та пропонує встановити потрібні компоненти.
2. За бажанням пройдіть екскурсію, яка пояснює, що кожен модуль змінює на платі.
3. На панелі запустіть **Prepare BC250 system**. Застосунок покаже, що буде встановлено для вашого дистрибутива, і виконає це у вбудованому терміналі.
4. Перед застосуванням змін читайте рядок стану модуля: там зазначено, що готово, а чого бракує.

### Залежності ядра MastaG в Arch і CachyOS

У **Додаткові налаштування › Сумісність** рядок графічного стека BC-250 перевіряє, чи потрібен заголовкам ядра змінений `pahole` із CachyOS. Якщо його немає, **Підготувати залежності** пропонує зібрати й установити перевірений пакет CachyOS. Підтвердження пояснює оновлення системних пакетів і збирання з вихідного коду. Після цього повторіть **Оновити / відновити ядро** або вибране встановлення ядра.

Перед установленням процедура розв'язує залежності й перевіряє наявність усіх запитаних пакетів. Відсутні залежності потрібно усунути перед продовженням установлення ядра та його заголовків.

<a id="terminal-mode"></a>

## Термінальний режим

![Оновлена панель термінала](../../assets/screenshots/tui/tui-dashboard.png)

TUI працює в емуляторі терміналу, TTY Linux або сеансі SSH. Він ділиться апаратним керуванням і службами моніторингу настільної програми. Python 3.11 або новіша версія, потрібні `curses` і `psutil`; PyQt6 – ні.

### З встановленою програмою для робочого столу

Стандартний пакет включає TUI. Почніть це з:

```bash
bc250-control-center-tui
```

### Інсталяція лише через термінал

Клонуйте репозиторій і запустіть інсталятор як звичайний користувач:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

Інсталятор розміщує програму в `~/.local` і перевіряє її залежності Python. Він запитує авторизацію адміністратора для встановлення відсутніх пакетів і захищених апаратних помічників. Він не встановлює PyQt6 або програму запуску робочого столу. У Bazzite/Fedora Atomic цей сценарій пропускає встановлення помічника системи; помічники мають бути встановлені за допомогою RPM за допомогою `rpm-ostree` з наступним перезавантаженням.

Запустіть інтерфейс:

```bash
~/.local/bin/bc250-control-center-tui
```

Якщо `~/.local/bin` уже є в `PATH`, використовуйте `bc250-control-center-tui`. Щоб оновити встановлення з вихідного коду, виконайте `git pull --ff-only` у тому самому репозиторії та знову запустіть інсталятор. Для видалення:

```bash
bash tools/install-tui.sh --uninstall
```

Операції відображають свої результати на інтегрованій консолі. Там за запитом вводяться паролі адміністратора; `Ctrl+C` перериває виконання команди. Консоль зберігає результат і розташування журналу після завершення.

Щоб відкрити певну сторінку або використовувати монохромний вихід:

```bash
bc250-control-center-tui --page gpu --theme mono
```

Для SSH на дошці повинен бути увімкнений і доступний сервер SSH:

```bash
ssh -t user@board-ip bc250-control-center-tui
```

Замініть `user` і `board-ip` обліковим записом і адресою ради Linux.

<a id="web-interface"></a>

## Вебінтерфейс

![Вебпанель у браузері комп'ютера](../../assets/screenshots/web/web-dashboard.png)

### Установлення та запуск

Для використання плати лише через браузер установіть із каталогу репозиторію:

```bash
bash tools/install-web.sh
```

Це підготує вебдоступ без графічного застосунку й покаже локальну адресу, ключ і QR-код сполучення. Сервер працює незалежно від вікна настільного застосунку. Використовуйте `bc250-control-center web setup` для запуску та `bc250-control-center web status` для повторного перегляду даних підключення.

### Підключення з іншого пристрою

Відкрийте **Віддалений доступ** у настільній програмі або TUI, запустіть веб-доступ і ввімкніть **Досяжність із локальної мережі** для підключення з іншого пристрою. Виберіть указану там адресу або відскануйте її видимий QR-код. Залиште доступними як локальне ім’я, так і числовий IP: дозвіл імен залежить від клієнта та мережі.

### Сполучення та дозволи

Відскануйте QR-код на платі для сполучення телефона або введіть **Ключ віддаленого доступу**, показаний поруч зі станом, у браузері комп'ютера. В обох випадках пристрій отримує керування обладнанням і зберігає сеанс. QR-код діє один раз і поновлюється автоматично; ключ діє до заміни. Тримайте його в таємниці: той, хто знає ключ у вашій мережі, може керувати обладнанням. Цей дозвіл не замінює пароль адміністратора Linux для захищених операцій. **Від'єднати** завершує сеанс пристрою, але лише **Новий ключ доступу** забороняє повторний вхід зі старим ключем і завершує всі сеанси.

Інтернет містить інформаційну панель, CPU, обчислювальні блоки, GPU, лабораторію напруги, вентилятори, продуктивність, чорний ящик і налаштування. Продуктивність включає CPU, GPU, пам'ять, диск, мережу та історії окремих датчиків. Теми та мова зберігаються для кожного браузера.

### HTTPS у локальній мережі

Для доступу до локальної мережі використовується HTTPS. Кожне встановлення створює локальний центр сертифікації; браузери можуть попереджати, доки його публічний сертифікат не стане довіреним на цьому пристрої. Порівняйте показаний відбиток пальця, перш ніж довіряти йому. Якщо доступ до локальної мережі вимкнено, лише сама плата може підключитися через петлю. Програма не відкриває порти маршрутизатора та не налаштовує публічний тунель.

Користувачам не потрібен Node.js: пакети надсилають створені веб-активи.

## Застосунок Android

Застосунок Android використовує той самий мобільний інтерфейс, що й вебверсія: панель, CPU, обчислювальні блоки, GPU, сумісність, пам'ять і swap, драйвери та продуктивність. Запустіть вебдоступ на BC-250, підключіть телефон до тієї самої мережі та виконайте сполучення через показаний QR-код або адресу. Застосунок запам'ятовує сеанс і перевіряє сертифікат плати. Вікно настільного застосунку може залишатися закритим.

Завантажте APK із вкладень випуску й дозвольте встановлення, коли Android запитає. APK установлює лише клієнт телефона; вебдоступ на BC-250 підготуйте окремо за наведеними вище кроками. Обидва пристрої мають бути в одній локальній мережі. Якщо Android повідомляє про конфлікт підписів з APK для розробки, видаліть цю тестову копію перед установленням APK опублікованого випуску.

![Мобільна панель і керування обладнанням](../../assets/screenshots/mobile/mobile-interface.png)

## Плагін Decky

![Decky Quick Access: GPU, напруга, CPU та обчислювальні блоки](../../assets/screenshots/decky/demo-decky.gif)

BC250 Quick Access — необов’язкова панель у меню швидкого доступу ігрового режиму Steam. Вона дає керування GPU, Compute Units, CPU, вентиляторами та VRAM, профілі GPU й вентиляторів для кожної гри та показники async compute наживо. Розширені налаштування лишаються в настільному застосунку.

Встановіть його з розділу **Decky** на панелі. Decky Loader також встановиться, якщо його немає; більше ніщо в застосунку не встановлює Decky. Детальніше — у [README плагіна](../../apps/decky/README.md).

## Повідомлення про проблеми

У вікнах помилок показано діагностичний код (наприклад, `BC250-UPSCALE-001`), код джерела, що вказує функцію, де сталася помилка (наприклад, `GPU-0142`), і сиру помилку з трасуванням.

Скористайтеся **Повідомити про проблему** у вікні помилки або **Налаштування › Діагностика › Надіслати звіт**. Форма відкривається в застосунку з уже заповненими кодами, сирою помилкою, характеристиками системи та останніми помилками. Перед надсиланням усе можна переглянути; шляхи до домашньої теки замінюються на `~`. Якщо форму не вдалося надіслати, вона відкриється в браузері зі збереженими відповідями. Форма також доступна [у мережі](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

До звіту також додається апаратна діагностика, яку збирають без root на будь-якому дистрибутиві: ядро та заголовки, завантажені модулі датчиків і їхні повідомлення ядра (NCT6687, amdgpu), показники hwmon і `sensors`, рядки GPU та збоїв із журналу ядра, як завершилося попереднє завантаження (чисте вимкнення або раптове скидання), служби, пакети та кінець останнього журналу робочого процесу. Якщо журнал ядра недоступний вашому користувачу, робочий стіл один раз запитає пароль через polkit. Звіти, завеликі для форми, автоматично скорочуються, починаючи з найменш важливих частин; **Відкрити в браузері** все одно копіює повний текст.

Щоб прочитати все, що додається до звіту перед його надсиланням, відкрийте **Налаштування › Діагностика › Переглянути повну діагностику**: кожен розділ (ядро, попереднє завантаження, чорна скринька, датчики, GPU, служби, конфігурація, пакунки, журнали) розширюється, сортується на вкладки, доступний для пошуку та може бути скопійований або збережено як файл. Термінал друкує те саме за допомогою `bc250-control-center-cli diagnose --full`.

**Налаштування › Про програму › Підтримка › Відомі помилки** відкриває автономний довідник із пошуком інструкцій та вибором модуля. Кожна стаття враховує виявлений дистрибутив. Рішення подано текстом і командами для копіювання, а примітки для розробників — на окремій вкладці. Відповідні вікна помилок посилаються на потрібну статтю. Довідник ніколи не виконує команди автоматично.

Повідомлення про проблеми на GitHub також вітаються. Вкажіть дистрибутив, версію ядра та вивід терміналу.

## Безпека

Розгін, розблокування Compute Units, зміна керування вентиляторами та прошивка BIOS можуть зробити систему нестабільною, призвести до втрати даних або пошкодити плату. Змінюйте одне налаштування за раз і майте спосіб відкотити зміну. Перевірки застосунку ловлять типові помилки, але не є гарантією.

## Подяки

Цей проєкт спирається на роботу спільноти BC-250. Проєкти нижче належать їхнім авторам; застосунок інтегрує їх через перевірені процеси, закріплені за конкретною версією. Ліцензії та обсяг кожної інтеграції наведено в [повідомленнях про сторонні компоненти](../THIRD_PARTY_NOTICES.md).

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu): governor GPU
- [Oberon Governor](https://gitlab.com/mothenjoyer69/oberon-governor): альтернативний governor
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) і [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): ядро та Mesa/RADV для GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): ядро та Mesa/RADV для Arch і CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): async compute на Bazzite 44, з патчами RADV, які також збираються для Arch, CachyOS і Fedora з ядром 7.2 або новішим

**Апскейлінг**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) і [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): OptiScaler Client, FSR4 для кожної гри
- [HelixSR](https://github.com/lonewolf0622/HelixSR): реконструкція DLSS Model E в іграх із FSR 3.1

**CPU і Compute Units**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): визначення та налаштування CPU через SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) і [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): розблокування ядер
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): стани продуктивності CPU через ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): посібник спільноти з охолодження, прошивки та діагностики
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) і [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): Compute Units

**Датчики, пам’ять і вентилятори**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): телеметрія регуляторів напруги (VRM) і фото для інструкції I2C
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): температура GDDR6
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): розмір VRAM через CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): датчики NCT і PWM вентиляторів
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, демон HDMI-CEC від Valve

**Прошивка**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): оригінальний BIOS P3.00 і Chipset Menu
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI Shell і MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): дзеркало набору оновлення ASRock (P2.00 і P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): власний логотип завантаження

**Пов’язані проєкти** (застосунок їх не використовує; ліцензії за даними GitHub)
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms) і [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms) (GPL-2.0): температури VRM і пам’яті як модулі ядра
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): набір для налаштування Bazzite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) і [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): дослідження кодування відео VCN і відкритий драйвер для Windows (ліцензію не оголошено; лише посилання)

## Структура проєкту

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

Перегляньте [Architecture](../ARCHITECTURE.md), щоб дізнатися про межі шару, і [Frontends](../../apps/README.md), щоб дізнатися про точки входу в інтерфейс і команди розробки.
