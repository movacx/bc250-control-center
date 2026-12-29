# BC250 Control Center

Skonfiguruj, dostrój i monitoruj AMD BC-250 w systemie Linux z poziomu komputera stacjonarnego, terminala lub przeglądarki internetowej.

Zobacz [co zmieniło się w wersji 2.0.0](../releases/2.0.0.md).

Obejmuje zarządzanie procesorem graficznym, dostrajanie procesora, jednostki obliczeniowe, wentylatory, pamięć, nośniki aktualizacji BIOS-u, skalowanie w górę i przygotowanie systemu dla obsługiwanych dystrybucji. Interfejsy współdzielą usługi aplikacyjne, ograniczenia sprzętowe i uprzywilejowane pomocniki. Opcjonalna wtyczka Decky przenosi codzienne sterowanie do trybu gry Steam.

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

## Wybierz interfejs

| Interfejs | Najlepiej nadaje się do | Uruchom |
| --- | --- | --- |
| **Pulpit · PyQt6** | Konfiguracja, strojenie, diagnostyka i administracja lokalna | `bc250-control-center` |
| **TUI · przekleństwa** | Terminal, sesja Linux TTY lub SSH, bez wymaganego pulpitu graficznego | `bc250-control-center-tui` |
| **Sieć · Kotlin Wieloplatformowy** | Przeglądarka na telefonie, tablecie lub komputerze w tej samej sieci lokalnej | `bc250-control-center web setup`, a następnie otwórz wyświetlony adres lub sparuj QR |
| **Android** | Interfejs telefonu w aplikacji zapamiętującej Twoją tablicę i sesję | Otwórz plik APK i sparuj go z usługą internetową tablicy |
| **Pokładowy · Szybki dostęp** | Panel szybkiego dostępu do trybu gry Steam do codziennej kontroli i monitorowania na żywo | Zainstaluj z **Dashboard › Decky**, a następnie otwórz menu szybkiego dostępu (`...`) |

Pakiet na komputer stacjonarny obejmuje TUI i dostęp do Internetu, ale żaden z nich nie potrzebuje komputera stacjonarnego
okno, aby pozostać otwarte. Możesz także zainstalować [tylko TUI](#terminal-mode) lub
[tylko dostęp do Internetu](#web-interface), bez PyQt6 i sesji graficznej. Androida
i przeglądarki mobilne łączą się z tą oddzielną usługą internetową; zarząd to robi
praca sprzętowa.

## Funkcje

- Panel kontrolny z procesorem, kartą graficzną, chłodzeniem, obciążeniem na rdzeń, temperaturą GDDR6 na chip, zainstalowanym BIOS-em i szynami zasilającymi (przy użyciu sterownika jądra `bc250_vrm`, jeśli jest dostępny, z opcjonalnym demonem telemetrii zmodyfikowanym I²C jako rozwiązaniem awaryjnym)
- Wykresy wydajności procesora, karty graficznej, pamięci VRAM, pamięci RAM, dysku i sieci, z widokiem czujnika i eksportem CSV
- Zarządzanie gubernatorami GPU (Cyan, alternatywnie Oberon), bezpiecznymi zakresami częstotliwości i laboratorium napięć
- Strojenie procesora poprzez SMU, test stabilności i opcjonalne odblokowanie rdzenia
- Jednostki obliczeniowe: diagnostyka routingu i rejestrów, z oddzielnym raportowaniem stanu działania i rozruchu; dostępne jednostki zależą od planszy
- Sterowanie wentylatorem: ręczne PWM, krzywe temperatury, profile trwałe lub przekazanie do CoolerControl, fancontrol lub fan2go
- Pamięć: rozmiar VRAM, ZRAM, ZSWAP i swap
- Tworzenie aktualizacji BIOS-u przez USB (menu chipsetu P3.00, MeiMeiDXE v3, P5.00, P3.00, P2.00) przy weryfikacji każdego pliku
- Skalowanie w poszczególnych grach: FSR4 INT8 poprzez klienta OptiScaler i HelixSR, z kopią zapasową i przywracaniem plików gry
- Przygotowanie systemu dla każdej dystrybucji, uruchamiane we wbudowanym terminalu
- Poprawki kompatybilności dla GFX1013, obliczeń asynchronicznych, ACPI i Mesa; Dolby Digital 5.1 przez HDMI; Sterowanie telewizorem przez HDMI-CEC
- Raporty o problemach w aplikacji z załączonymi kodami błędów, kodami pochodzenia i pierwotnymi błędami
- 30 języków, jasne i ciemne motywy, skalowanie interfejsu użytkownika, temperatury w °C lub °F i nawigacja kontrolera
- Interfejs terminala z nawigacją za pomocą klawiatury, obsługą myszy, telemetrią na żywo i wbudowaną konsolą operacyjną
- Interfejs sieciowy HTTPS w sieci lokalnej z układami mobilnymi, parowanie QR i uprawnienia sprzętowe dla poszczególnych urządzeń

## Obsługiwane dystrybucje

- Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite i inne warianty Fedory Atomic
- SteamOS (beta)
- Ubuntu, Linux Mint, Debian 13

Wymagany jest Python 3.11 lub nowszy. Inne dystrybucje, w tym systemy OpenRC, są wykrywane i obsługiwane tam, gdzie to możliwe, ale nie są testowane w każdym wydaniu.

## Instalacja

### AUR (Arch Linux, CachyOS, Artix / OpenRC, SteamOS)

W przypadku dystrybucji Arch Linux, CachyOS, OpenRC opartych na Arch (takich jak Artix) i SteamOS:

```bash
yay -S bc250-control-center-git
```

### Wydanie pakietów (Bazzite / Fedora Atomic)

Pobierz pakiet `.rpm` dla swojej dystrybucji z [najnowszej wersji](https://github.com/movacx/bc250-control-center/releases/latest).

Bazzite i Fedora Atomic (wymagane jest ponowne uruchomienie):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

### SteamOS

SteamOS utrzymuje partycję systemową w trybie tylko do odczytu, więc pakiet można zainstalować tylko wtedy, gdy ochrona jest wyłączona. Otwórz Konsolę w trybie pulpitu i uruchom:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

Linie `pacman-key` i `pacman -Syy` odświeżają bazę kluczy i pakiety, co resetuje aktualizacja SteamOS. Jeśli nie ustawiłeś jeszcze hasła dla użytkownika `deck`, najpierw uruchom `passwd`. Po aktualizacji SteamOS **Zainstaluj ponownie BC250 Control Center** w menu Tryb pulpitu wykona te kroki za Ciebie.

## Pierwsze kroki

1. **Pierwsze uruchomienie:** wybierz język, jednostkę temperatury (°C lub °F) i motyw, a następnie przejrzyj opcjonalną konfigurację zależności.
2. **Wycieczka z przewodnikiem:** omówienie na tablicy tego, co każdy moduł czyta i zmienia.
3. **Przygotuj system BC250:** uruchom proces przygotowania Dashboardu, aby zainstalować wymagane narzędzia dla swojej dystrybucji we wbudowanym terminalu.
4. **Sprawdź przed zastosowaniem:** przeczytaj linię stanu każdego modułu przed zmianą zegarów, napięć, argumentów rozruchowych lub usług.

## Tryb terminala

![Interfejs terminala: pulpit nawigacyjny, strojenie procesora, jednostki obliczeniowe, regulator GPU, sterowanie wentylatorami, wydajność i kompatybilność](../../assets/screenshots/tui/demo-tui.gif)

TUI działa w emulatorze terminala, sesji Linux TTY lub SSH. Dzieli się
kontrolę sprzętu i usługi monitorowania aplikacji komputerowej. Pyton
3.11 lub nowszy, wymagane są `curses` i `psutil`; PyQt6 nie jest.

### Z zainstalowaną aplikacją komputerową

Standardowy pakiet zawiera TUI. Zacznij od:

```bash
bc250-control-center-tui
```

### Instalacja wyłącznie na terminalu

Sklonuj repozytorium i uruchom instalator jako zwykły użytkownik:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

Instalator umieszcza aplikację w `~/.local` i sprawdza jej język Python
zależności. Żąda autoryzacji administratora do zainstalowania brakującego
pakiety i chronione pomocniki sprzętowe. Nie instaluje PyQt6 ani pulpitu
program uruchamiający. W Bazzite/Fedora Atomic ten skrypt pomija instalację pomocnika systemowego;
pomocnicy muszą zostać zainstalowani poprzez RPM z `rpm-ostree`, po czym następuje ponowne uruchomienie.

Uruchom interfejs:

```bash
~/.local/bin/bc250-control-center-tui
```

Jeśli `~/.local/bin` jest już w Twoim `PATH`, użyj `bc250-control-center-tui`.
Aby zaktualizować instalację źródłową, uruchom `git pull --ff-only` w tej samej kasie
i ponownie uruchom instalator. Aby go usunąć:

```bash
bash tools/install-tui.sh --uninstall
```

Operacje wyświetlają swoje dane wyjściowe w zintegrowanej konsoli. Administrator
hasła są tam wprowadzane na żądanie; `Ctrl+C` przerywa działanie
polecenie. Konsola zachowuje wynik i lokalizację dziennika po zakończeniu.

Aby otworzyć określoną stronę lub użyć wydruku monochromatycznego:

```bash
bc250-control-center-tui --page gpu --theme mono
```

W przypadku SSH płyta musi mieć włączony i osiągalny serwer SSH:

```bash
ssh -t user@board-ip bc250-control-center-tui
```

Zastąp `user` i `board-ip` kontem i adresem Linux płyty.

## Wtyczka Decky

![Szybki dostęp do Decky: menu, karta graficzna, napięcie, procesor, wentylatory, jednostki obliczeniowe, pamięć, parametry rozruchu, monitorowanie, profile dla poszczególnych gier i tryb uśpienia](../../assets/screenshots/decky/demo-decky.gif)

BC250 Szybki dostęp to opcjonalny panel menu szybkiego dostępu w trybie gry Steam. Zapewnia monitorowanie na żywo, procesor graficzny, jednostkę obliczeniową, procesor, wentylator, pamięć, parametry rozruchu (w tym `nvme.poll_queues=1`, rezygnację z dynamicznego UMA i SMT na żywo) oraz natywną kontrolę uśpienia, profile GPU/fanów/społeczności dla poszczególnych gier, wbudowane raporty o błędach i ręczny wybór języka w **Ustawienia › Wygląd** (wraz z automatycznym wykrywaniem języka Steam). Zaawansowana konfiguracja pozostaje w aplikacji desktopowej.

Zainstaluj go z sekcji **Decky** na pulpicie nawigacyjnym. Decky Loader jest również zainstalowany, jeśli go brakuje; nic innego w aplikacji nie instaluje Decky'ego. Aby uzyskać szczegółowe informacje, zobacz [README wtyczki](../../apps/decky/README.md).

## Interfejs sieciowy

![Panel sieciowy w przeglądarce komputerowej](../../assets/screenshots/web/web-dashboard.png)

### Zainstaluj i uruchom

Sklonuj repozytorium i uruchom instalator dostępny tylko przez Internet jako zwykły użytkownik:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-web.sh
```

Przygotowuje to dostęp do Internetu bez PyQt6 lub pulpitu graficznego i drukuje plik
adres lokalny, klucz dostępu i parowanie QR. Serwer WWW działa niezależnie od
okno pulpitu.

Uruchom, sprawdź lub zatrzymaj usługę internetową w dowolnym momencie:

```bash
# Start or reconfigure web access
bc250-control-center web setup

# Show the current address, access key and status
bc250-control-center web status
```

Aby usunąć instalację internetową:

```bash
bash tools/install-web.sh --uninstall
```

### Połącz się z innego urządzenia

Otwórz **Dostęp zdalny** w aplikacji komputerowej lub TUI, uruchom dostęp do sieci i włącz
**Możliwość połączenia z sieci lokalnej** w celu połączenia z innego urządzenia. Wybierz
podany tam adres lub zeskanuj jego widoczny kod QR. Zachowaj zarówno nazwę lokalną, jak i numer
Dostępny adres IP: rozpoznawanie nazw zależy od klienta i sieci.

### Parowanie i uprawnienia

Zeskanuj kod QR widoczny na tablicy, aby sparować telefon, lub wpisz **Klucz zdalnego dostępu**
wyświetlany obok stanu w przeglądarce na komputerze. Tak czy inaczej, urządzenie dostaje
kontrola sprzętu i pozostaje zalogowany. QR działa raz i sam się odnawia; the
klucz pozostaje taki sam, dopóki go nie zastąpisz, więc zachowaj go dla siebie: dla każdego, kto go ma
Twoja sieć uzyskuje kontrolę nad sprzętem. Kontrola sprzętu jest oddzielna od Linuksa
hasło administratora wymagane do operacji uprzywilejowanych. **Rozłącz** znaki a
urządzenie wyłączone, ale tylko **Nowy klucz dostępu** powstrzymuje kogoś, kto zna klucz
zaloguje się ponownie i wyloguje każde urządzenie.

Interfejs sieciowy udostępnia pulpit nawigacyjny, procesor, jednostki obliczeniowe, procesor graficzny i napięcie
laboratorium, Wentylatory, Pamięć i zamiana, Parametry rozruchu (ujednolicona tabela 4-kolumnowa),
Wydajność, czarna skrzynka i ustawienia. Wydajność obejmuje procesor, procesor graficzny, pamięć,
historie dysków, sieci i poszczególnych czujników. Motywy i język są zapisywane
na przeglądarkę.

### HTTPS w Twojej sieci lokalnej

Dostęp do sieci LAN wykorzystuje protokół HTTPS. Każda instalacja tworzy lokalny urząd certyfikacji;
przeglądarki mogą ostrzegać, dopóki ich certyfikat publiczny nie będzie zaufany na tym urządzeniu.
Porównaj wyświetlony odcisk palca, zanim mu zaufasz. Przy wyłączonym dostępie do sieci LAN,
tylko sama płyta może łączyć się poprzez pętlę zwrotną. Aplikacja tego nie robi
otwórz porty routera lub skonfiguruj tunel publiczny.

Użytkownicy nie potrzebują Node.js: pakiety dostarczają zbudowane zasoby internetowe.

## Dokumentacja

- [Indeks dokumentacji](../README.md) — przegląd wszystkich przewodników i odnośników do sprzętu zewnętrznego
- [Podręcznik użytkownika](../USER_GUIDE.md) — wymagania wstępne BIOS, rozmiar UMA, obsługa dystrybucji, regulatory, czujniki, natywny tryb uśpienia, parametry rozruchu, Decky i Internet
- [Zgodność i odzyskiwanie SteamOS](../STEAMOS_COMPATIBILITY.md) — Nagłówki jądra Neptune/`nofrl`, limity Real Toolkit i odzyskiwanie slotów
- [Znane błędy (hiszpański)](../errors/README.md) — kody błędów z możliwością wyszukiwania (`BC250-AREA-NNN`) i poprawki specyficzne dla dystrybucji
- [Architektura](../ARCHITECTURE.md) — granice warstw, `bc250d` demon IPC i pomocnicy root
- [Przewodnik programisty](../DEVELOPMENT.md) — testy, umowa uprzywilejowana, kompilacje internetowe Kotlin/WASM, pakiet Decky i kontrole lokalizacji
- [Polityka bezpieczeństwa](../SECURITY.md) — granice uprawnień i raportowanie prywatnych podatności

## Aplikacja na Androida

Aplikacja na Androida korzysta z tego samego układu telefonu, co internet mobilny: pulpit nawigacyjny, procesor,
jednostki obliczeniowe, procesor graficzny, kompatybilność, pamięć i zamiana, sterowniki i wydajność.
Uruchom dostęp do Internetu w BC-250, podłącz telefon do tej samej sieci i sparuj
z wyświetlonym kodem QR lub adresem. Aplikacja zapamiętuje sesję i sprawdza
certyfikat zarządu. Okno pulpitu może pozostać zamknięte.

Pobierz plik APK z załączników do wersji i poczekaj na instalację telefonu
to, gdy Android o to poprosi. Zainstalowanie pakietu APK powoduje jedynie zainstalowanie klienta telefonicznego; przygotować
uzyskać dostęp do Internetu na BC-250 oddzielnie, wykonując powyższe kroki. Pozostaw oba urządzenia włączone
tej samej sieci lokalnej. Jeśli Android zgłosi konflikt podpisów z plikiem Development
APK, odinstaluj tę kopię rozwojową przed zainstalowaniem wersji APK.

![Mobilny pulpit nawigacyjny i elementy sterujące sprzętem](../../assets/screenshots/mobile/mobile-interface.png)

## Zgłaszanie problemów

Okna błędów pokazują kod diagnostyczny (na przykład `BC250-UPSCALE-001`), kod pochodzenia identyfikujący funkcję, w której wystąpił błąd (na przykład `GPU-0142`) oraz nieprzetworzony błąd wraz z jego śledzeniem.

Użyj opcji **Zgłoś ten problem** w oknie błędu lub **Ustawienia › Diagnostyka › Wyślij raport**. W aplikacji otwiera się formularz raportu z wypełnionymi kodami, pierwotnym błędem, specyfikacjami systemu i ostatnimi błędami. Możesz sprawdzić wszystko przed wysłaniem; ścieżki katalogu domowego są zastępowane przez `~`. Jeżeli formularz nie może zostać przesłany, otworzy się on w przeglądarce z zachowanymi odpowiedziami. Formularz jest również dostępny [w internecie](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

Raport zawiera również diagnostykę sprzętu, zebraną bez rootowania w każdej dystrybucji: jądro i nagłówki, załadowane moduły czujników i ich komunikaty jądra (NCT6687, amdgpu), odczyty hwmon i `sensors`, procesor graficzny i linie awarii z dziennika jądra, sposób zakończenia poprzedniego rozruchu (czyste zamknięcie lub nagły reset), stan `bc250-native-sleep`, usługi, pakiety i koniec ostatniego dziennika przepływu pracy. Kiedy dziennik jądra jest zamknięty dla użytkownika, pulpit pyta raz o hasło poprzez polkit. Raporty zbyt duże dla formularza są przycinane automatycznie, najpierw najmniej ważne części; **Otwórz w przeglądarce** nadal kopiuje pełny tekst.

Aby przeczytać wszystko, co raport dołącza do raportu, przed jego wysłaniem otwórz **Ustawienia > Diagnostyka > Wyświetl pełną diagnostykę**: każdą sekcję (jądro, poprzednie uruchomienie, czarna skrzynka, czujniki, procesor graficzny, usługi, konfiguracja, pakiety, dzienniki) można rozwijać, sortować w zakładkach, przeszukiwać i można je kopiować lub zapisywać jako plik. Terminal drukuje to samo z `bc250-control-center-cli diagnose --full`.

**Ustawienia > Informacje > Wsparcie > Znane błędy** otwiera podręcznik offline z przeszukiwalnymi przewodnikami i selektorem modułów. Każdy artykuł wykorzystuje wykrytą dystrybucję. Przedstawia rozwiązanie w postaci poleceń tekstowych i możliwych do skopiowania, z notatkami dla programistów w osobnej zakładce. Pasujące okna błędów prowadzą do odpowiedniego artykułu. Podręcznik nigdy nie uruchamia poleceń automatycznie.

Mile widziane są także zgłoszenia na GitHubie. Podaj swoją dystrybucję, wersję jądra i wyjście terminala.

Zobacz [politykę bezpieczeństwa](../SECURITY.md), aby uzyskać raporty o prywatnych lukach w zabezpieczeniach.

## Bezpieczeństwo

Podkręcanie, odblokowywanie jednostek obliczeniowych, zmiana sterowania wentylatorem i flashowanie BIOS-u może spowodować niestabilność systemu, utratę danych lub uszkodzenie płyty głównej. Zmieniaj jedno ustawienie na raz i pamiętaj o możliwości jego przywrócenia. Kontrole aplikacji wychwytują typowe błędy, ale nie stanowią gwarancji.

## Kredyty

Projekt ten opiera się na pracy społeczności BC-250. Poniższe projekty są własnością ich autorów; aplikacja integruje je poprzez sprawdzone, przypięte przepływy pracy. Licencje i zakres każdej integracji są wymienione w [powiadomieniach stron trzecich](../THIRD_PARTY_NOTICES.md).

**GPU**
- [cyan-skillfish-gubernator](https://github.com/filippor/cyan-skillfish-governor/tree/smu): gubernator GPU
- [Gubernator Oberon](https://gitlab.com/mothenjoyer69/oberon-governor): alternatywny gubernator
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) i [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): jądro i Mesa/RADV dla GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): jądro i Mesa/RADV dla Arch i CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): obliczenia asynchroniczne na Bazzite 44, z poprawkami RADV zbudowanymi także dla Arch, CachyOS i Fedora na jądrze 7.2 lub nowszym

**Skalowanie**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) i [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): Klient OptiScaler, FSR4 na grę
- [HelixSR](https://github.com/lonewolf0622/HelixSR): Rekonstrukcja DLSS Model E w grach FSR 3.1

**CPU i jednostki obliczeniowe**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): wykrywanie i dostrajanie procesora poprzez SMU
- [odblokowanie rdzenia bc250](https://github.com/rw-r-r-0644/bc250-core-unlock) i [odblokowanie rdzenia-bc250-efi](https://github.com/Hexxeh/bc250-efi-core-unlock): odblokowanie rdzenia
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): Stany wydajności procesora poprzez ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): przewodnik społeczności dotyczący chłodzenia, oprogramowania sprzętowego i diagnostyki
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) i [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): jednostki obliczeniowe

**Czujniki, pamięć i wentylatory**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): Telemetria VRM i zdjęcia użyte w przewodniku I2C
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms): moduł jądra telemetrii kolejowej VRM (`bc250_vrm`, DKMS)
- [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms): moduł jądra temperatury chipa GDDR6 (`bc250_memory`, DKMS)
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): ładunek SMU i czytnik w temperaturze GDDR6
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): Rozmiar VRAM przez CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): czujniki NCT i PWM wentylatora
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, demon HDMI-CEC firmy Valve

**Zarządzanie energią**
- [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep): natywny tryb uśpienia ACPI S3, hibernacja S4, szybka pauza i wybudzenie USB S5

**Oprogramowanie sprzętowe**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): wersja P3.00 i BIOS z menu chipsetu
- [AMD-BC-250-UEFI-v2.2-Skrypt menu oprogramowania sprzętowego](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): Powłoka UEFI i MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): kopia lustrzana zestawu aktualizacyjnego ASRock (P2.00 i P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): niestandardowe logo startowe

**Powiązane projekty** (nieużywane przez aplikację; licencje według GitHuba)
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): pakiet instalacyjny Bazzite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) i [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): badania nad kodowaniem wideo VCN i otwarty sterownik dla systemu Windows (bez zadeklarowanej licencji; tylko łącze)

### Integracja MastaG BC-250 (`linux-cachyos-bc250`)

W Arch Linux i CachyOS (nigdy nie włączone w Manjaro) BC250 Control Center integruje repozytorium [MastaG `linux-cachyos-bc250`](https://github.com/MastaG/linux-cachyos-bc250) jako jawną opcję opcjonalną. Wszystkie pakiety są budowane i hostowane przez MastaG; Centrum sterowania konfiguruje tylko zweryfikowany adres URL repozytorium (`SigLevel = Optional TrustAll`) i uruchamia `pacman` ze sprawdzaniem zależności:

- **Jądra i nagłówki:** Warianty `stable`, `rc` i `bore` BC-250 z obliczeniami asynchronicznymi GFX1013 i wbudowanymi poprawkami (standardowe jądro CachyOS pozostaje zainstalowane jako rezerwowe rozwiązanie rozruchowe).
- **Grafika i Proton:** dopasowane pakiety BC-250 Mesa/RADV i opcjonalne kompilacje Proton BC-250 (`proton-cachyos-native-bc250`, `protonge-latest-bc250`, `proton-cachyos-slr-bc250`), a także ustawienia wstępne Proton MastaG dla poszczególnych gier.
- **Parametry rozruchu jądra:** dedykowane elementy sterujące dla `amdgpu.bc250_cc_write_mode=3` (odblokowanie 40-CU), `amdgpu.bc250_dynamic_uma=1`, `amdgpu.bc250_hdmi21=0`, `amdgpu.cs_relink_ms=0`, dziwactwa CH7218/DSC, `amdgpu.bc250_cc_wgp_mask` i `amdgpu.bc250_hdr10plus_vsif`.
- **`pahole` sprawdzenie zależności:** w **Dodatkowe ustawienia › Zgodność**, wiersz stosu graficznego BC-250 sprawdza, czy nagłówki jądra LTO wymagają łaty CachyOS `pahole`. Jeśli brakuje, **Przygotuj zależności** kompiluje i instaluje je przed ponowną próbą instalacji jądra.

## Struktura projektu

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

Zobacz [indeks dokumentacji](../README.md), [podręcznik użytkownika](../USER_GUIDE.md),
[architektura](../ARCHITECTURE.md), [przewodnik programisty](../DEVELOPMENT.md),
i [frontendy](../../apps/README.md) dla poleceń konfiguracyjnych, granic warstw i programistycznych.
