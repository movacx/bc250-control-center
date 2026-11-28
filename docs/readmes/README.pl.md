# BC250 Control Center

Skonfiguruj, dostrój i monitoruj AMD BC-250 w systemie Linux z komputera stacjonarnego, terminala lub przeglądarki internetowej.

Obejmuje zarządzanie GPU, dostrajanie CPU, jednostki obliczeniowe, wentylatory, pamięć, nośniki aktualizacji BIOS-u, skalowanie w górę i przygotowanie systemu dla obsługiwanych dystrybucji. Interfejsy współdzielą usługi aplikacyjne, ograniczenia sprzętowe i uprzywilejowane pomocniki. Opcjonalna wtyczka Decky przenosi codzienne sterowanie do trybu gry Steam.

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: Pulpit, urządzenia mobilne, TUI i Decky" width="100%"></a>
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

Więcej zrzutów ekranu znajdziesz w [galeria](https://movacx.github.io/bc250-control-center/gallery/).

## Wybierz swój interfejs

| Interfejs | Zastosowanie | Uruchamianie |
| --- | --- | --- |
| **Pulpit · PyQt6** | Konfiguracja, strojenie, diagnostyka i administracja lokalna | `bc250-control-center` |
| **TUI · curses** | Terminal, konsola TTY Linuksa lub SSH bez środowiska graficznego | `bc250-control-center-tui` |
| **Web · Kotlin Multiplatform** | Przeglądarka telefonu, tabletu lub komputera w tej samej sieci lokalnej | `bc250-control-center web setup`, następnie otwórz wyświetlony adres lub kod QR parowania |
| **Android** | Interfejs mobilny w aplikacji zapamiętującej płytę i sesję | Otwórz APK i sparuj z usługą webową płyty |

Pakiet aplikacji graficznej zawiera TUI i dostęp przez przeglądarkę, ale żaden z nich nie wymaga otwartego okna aplikacji graficznej. Możesz też zainstalować [samą TUI](#terminal-mode) lub [sam dostęp webowy](#web-interface), bez PyQt6 i sesji graficznej. Android i przeglądarki mobilne łączą się z tą niezależną usługą; operacje sprzętowe wykonuje płyta.

## Funkcje

- Pulpit z CPU, GPU, chłodzeniem, obciążeniem rdzeni, temperaturą każdego układu GDDR6, zainstalowanym BIOS-em i liniami zasilania (odczytywanymi przez bc250_vrm lub opcjonalną modyfikację I2C)
- Wykresy wydajności CPU, GPU, VRAM, RAM, dysku i sieci, z widokiem czujników i eksportem do CSV
- Zarządzanie governorem GPU (Cyan, z Oberon jako alternatywą), bezpieczne zakresy częstotliwości i laboratorium napięć
- Strojenie CPU przez SMU, test stabilności i opcjonalne odblokowanie rdzeni
- Jednostki obliczeniowe: diagnostyka routingu i rejestrów, z oddzielnym raportowaniem stanu działania i rozruchu; dostępne jednostki zależą od planszy
- Sterowanie wentylatorami: ręczny PWM, krzywe temperaturowe, trwałe profile lub przekazanie do CoolerControl, fancontrol albo fan2go
- Pamięć: rozmiar VRAM, ZRAM, ZSWAP i swap
- Tworzenie nośnika USB do aktualizacji BIOS-u (P3.00 Chipset Menu, MeiMeiDXE v3, P5.00, P3.00, P2.00), z weryfikacją każdego pliku
- Upscaling dla poszczególnych gier: FSR4 INT8 przez OptiScaler Client i HelixSR, z kopią zapasową i przywracaniem plików gry
- Przygotowanie systemu dostosowane do dystrybucji, uruchamiane w zintegrowanym terminalu
- Poprawki zgodności dla GFX1013, async compute, ACPI i Mesa; Dolby Digital 5.1 przez HDMI; sterowanie telewizorem przez HDMI-CEC
- Zgłoszenia problemów w aplikacji, z kodami błędów, kodami pochodzenia i surowym błędem w załączniku
- 30 języków, jasny i ciemny motyw, skalowanie interfejsu, temperatury w °C lub °F i nawigacja padem
- Interfejs terminala z nawigacją za pomocą klawiatury, obsługą myszy, telemetrią na żywo i wbudowaną konsolą operacyjną
- Interfejs sieciowy HTTPS w sieci lokalnej z układami mobilnymi, parowanie QR i uprawnienia sprzętowe dla poszczególnych urządzeń

## Obsługiwane dystrybucje

- Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite i inne warianty Fedora Atomic
- SteamOS (beta)
- Ubuntu, Linux Mint, Debian 13

Wymagany jest Python 3.11 lub nowszy. Inne dystrybucje, w tym systemy z OpenRC, są wykrywane i obsługiwane w miarę możliwości, ale nie są testowane przy każdym wydaniu.

## Instalacja

### AUR

Dla Arch Linux, CachyOS i SteamOS:

```bash
yay -S bc250-control-center-git
```

### Pakiety wydań

Pobierz pakiet dla swojej dystrybucji z [najnowszego wydania](https://github.com/movacx/bc250-control-center/releases/latest).

Arch Linux, CachyOS, Manjaro:

```bash
sudo pacman -U ./bc250-control-center-*-any.pkg.tar.zst
```

Fedora, Nobara:

```bash
sudo dnf install ./bc250-control-center-*.rpm
```

Bazzite i Fedora Atomic (wymagany restart):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

Ubuntu, Linux Mint, Debian:

```bash
sudo apt install ./bc250-control-center_*.deb
```

Używaj `apt install` zamiast `dpkg -i`, aby zależności zostały zainstalowane. Jeśli pakiet został w połowie zainstalowany przez `dpkg -i`, uruchom `sudo apt --fix-broken install`.

### SteamOS

SteamOS utrzymuje partycję systemową w trybie tylko do odczytu, dlatego pakiet można zainstalować tylko przy wyłączonej tej ochronie. Otwórz Konsole w Trybie Pulpitu i uruchom:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-any.pkg.tar.zst
sudo steamos-readonly enable
```

Linie `pacman-key` i `pacman -Syy` odświeżają klucze i bazy pakietów, które aktualizacja SteamOS resetuje. Jeśli nie ustawiono jeszcze hasła dla użytkownika `deck`, najpierw uruchom `passwd`. Po aktualizacji SteamOS wpis **Reinstall BC250 Control Center** w menu Trybu Pulpitu wykona te kroki za Ciebie.

## Aktualizacje

Aplikacja sprawdza nowe wydania, pokazuje listę zmian, weryfikuje sumę kontrolną pakietu i instaluje aktualizację przez menedżera pakietów systemu.

**SteamOS:** aktualizacja systemu SteamOS usuwa pakiety zainstalowane w systemie, w tym tę aplikację. Po aktualizacji systemu uruchom **Reinstall BC250 Control Center** z menu Trybu Pulpitu, a następnie ponownie uruchom Prepare BC250 system. SteamOS pyta o hasło użytkownika `deck`; jeśli go nie masz, ustaw je poleceniem `passwd`.

**Aktualizacja z 1.19:** aktualizator wersji 1.19 nie potrafi instalować pakietów. Zainstaluj aktualną wersję raz ręcznie; kolejne wersje będą aktualizować się same.

```bash
# Bazzite / Fedora Atomic: replace a layered 1.19 package
sudo rpm-ostree uninstall bc250-control-center --install ./bc250-control-center-*.noarch.rpm
systemctl reboot

# A copy installed with install-local.sh: remove it, then install the package
bash scripts/uninstall-local.sh
```

## Pierwsze kroki

1. Uruchom BC250 Control Center. Ekran pierwszego uruchomienia ustawia język, jednostkę temperatury (°C lub °F) i wygląd oraz proponuje zainstalowanie wymaganych komponentów.
2. Opcjonalnie przejdź przewodnik, który wyjaśnia, co każdy moduł zmienia na płycie.
3. Na pulpicie uruchom **Prepare BC250 system**. Pokaże, co zostanie zainstalowane dla Twojej dystrybucji, i wykona to w zintegrowanym terminalu.
4. Przed zastosowaniem zmian przeczytaj linię stanu modułu; informuje, co jest gotowe, a czego brakuje.

### Zależności jądra MastaG w Arch i CachyOS

W **Ustawienia dodatkowe › Zgodność** wiersz stosu graficznego BC-250 sprawdza, czy nagłówki jądra wymagają zmodyfikowanego `pahole` z CachyOS. Jeśli go brakuje, **Przygotuj zależności** proponuje zbudowanie i instalację sprawdzonego pakietu CachyOS. Potwierdzenie wyjaśnia aktualizację pakietów systemowych i kompilację ze źródeł. Następnie ponów **Aktualizuj / napraw jądro** lub wybraną instalację jądra.

Przed instalacją procedura rozwiązuje zależności i sprawdza obecność wszystkich żądanych pakietów. Brakujące zależności trzeba rozwiązać przed kontynuowaniem instalacji jądra i jego nagłówków.

<a id="terminal-mode"></a>

## Tryb terminala

![Przeprojektowany pulpit terminala](../../assets/screenshots/tui-dashboard.png)

TUI działa w emulatorze terminala, TTY Linux lub w sesji SSH. Udostępnia kontrolę sprzętu i usługi monitorowania aplikacji komputerowej. Python 3.11 lub nowszy, wymagane są `curses` i `psutil`; PyQt6 nie jest.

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
bash scripts/install-tui.sh
```

Instalator umieszcza aplikację w `~/.local` i sprawdza jej zależności w języku Python. Żąda autoryzacji administratora w celu zainstalowania brakujących pakietów i chronionych pomocników sprzętowych. Nie instaluje PyQt6 ani programu uruchamiającego na komputerze. W Bazzite/Fedora Atomic ten skrypt pomija instalację pomocnika systemowego; pomocniki muszą zostać zainstalowane poprzez RPM z `rpm-ostree`, po czym następuje ponowne uruchomienie.

Uruchom interfejs:

```bash
~/.local/bin/bc250-control-center-tui
```

Jeśli `~/.local/bin` jest już w `PATH`, użyj `bc250-control-center-tui`. Aby zaktualizować instalację ze źródeł, wykonaj `git pull --ff-only` w tym samym repozytorium i ponownie uruchom instalator. Aby odinstalować:

```bash
bash scripts/install-tui.sh --uninstall
```

Operacje wyświetlają swoje dane wyjściowe w zintegrowanej konsoli. Hasła administratora są tam wprowadzane na żądanie; `Ctrl+C` przerywa wykonywanie polecenia. Konsola zachowuje wynik i lokalizację dziennika po zakończeniu.

Aby otworzyć określoną stronę lub użyć wydruku monochromatycznego:

```bash
bc250-control-center-tui --page gpu --theme mono
```

W przypadku SSH płyta musi mieć włączony i osiągalny serwer SSH:

```bash
ssh -t user@board-ip bc250-control-center-tui
```

Zastąp `user` i `board-ip` kontem i adresem Linux płytki.

<a id="web-interface"></a>

## Interfejs webowy

![Panel webowy w przeglądarce komputera](../../assets/screenshots/web-dashboard.png)

### Instalacja i uruchamianie

Aby korzystać z płyty wyłącznie przez przeglądarkę, zainstaluj z katalogu repozytorium:

```bash
bash scripts/install-web.sh
```

Przygotowuje to dostęp webowy bez aplikacji graficznej i pokazuje lokalny adres, klucz oraz kod QR parowania. Serwer działa niezależnie od okna aplikacji graficznej. Uruchom go przez `bc250-control-center web setup`; `bc250-control-center web status` ponownie wyświetla dane połączenia.

### Łączenie z innego urządzenia

Otwórz **Dostęp zdalny** w aplikacji komputerowej lub TUI, uruchom dostęp do Internetu i włącz opcję **Osiągalny z sieci lokalnej**, aby połączyć się z innego urządzenia. Wybierz pokazany tam adres lub zeskanuj jego widoczny kod QR. Zachowaj dostępność zarówno nazwy lokalnej, jak i numerycznego adresu IP: rozpoznawanie nazw zależy od klienta i sieci.

### Parowanie i uprawnienia

Zeskanuj kod QR wyświetlony przez płytę, aby sparować telefon, lub wpisz **Klucz dostępu zdalnego** widoczny obok stanu w przeglądarce komputera. W obu przypadkach urządzenie otrzymuje sterowanie sprzętem i pozostaje zalogowane. Kod QR działa raz i odnawia się automatycznie; klucz pozostaje ważny do zmiany. Zachowaj go w tajemnicy: osoba znająca go w twojej sieci może sterować sprzętem. To uprawnienie jest niezależne od hasła administratora Linuksa wymaganego przez operacje chronione. **Rozłącz** wylogowuje urządzenie, ale dopiero **Nowy klucz dostępu** blokuje ponowne logowanie starym kluczem i wylogowuje wszystkie urządzenia.

W Internecie dostępny jest pulpit nawigacyjny, CPU, jednostki obliczeniowe, GPU, laboratorium napięcia, wentylatory, wydajność, czarna skrzynka i ustawienia. Wydajność obejmuje historię CPU, GPU, pamięci, dysku, sieci i poszczególnych czujników. Motywy i język są zapisywane dla każdej przeglądarki.

### HTTPS w sieci lokalnej

Dostęp do sieci LAN wykorzystuje protokół HTTPS. Każda instalacja tworzy lokalny urząd certyfikacji; przeglądarki mogą ostrzegać, dopóki ich certyfikat publiczny nie będzie zaufany na tym urządzeniu. Porównaj wyświetlony odcisk palca, zanim mu zaufasz. Przy wyłączonym dostępie do sieci LAN tylko sama płyta może połączyć się poprzez pętlę zwrotną. Aplikacja nie otwiera portów routera ani nie konfiguruje tunelu publicznego.

Użytkownicy nie potrzebują Node.js: pakiety dostarczają zbudowane zasoby internetowe.

## Aplikacja Android

Aplikacja Android ma taki sam układ jak mobilna wersja webowa: pulpit, CPU, jednostki obliczeniowe, GPU, zgodność, pamięć i swap, sterowniki oraz wydajność. Uruchom dostęp webowy na BC-250, podłącz telefon do tej samej sieci i sparuj go przez wyświetlony kod QR lub adres. Aplikacja zapamiętuje sesję i sprawdza certyfikat płyty. Okno aplikacji graficznej może pozostać zamknięte.

Pobierz APK z załączników wydania i zezwól na instalację, gdy Android o to poprosi. APK instaluje wyłącznie klienta telefonu; dostęp webowy na BC-250 przygotuj osobno według powyższych kroków. Oba urządzenia muszą być w tej samej sieci lokalnej. Jeśli Android zgłosi konflikt podpisu z deweloperskim APK, odinstaluj tę kopię przed zainstalowaniem APK wydania.

![Panel mobilny i sterowanie sprzętem](../../assets/screenshots/mobile-interface.png)

## Wtyczka Decky

![Decky Quick Access: GPU, napięcie, CPU i jednostki obliczeniowe](../../assets/screenshots/decky-quick-access.png)

BC250 Quick Access to opcjonalny panel w menu szybkiego dostępu Trybu Gry Steam. Zapewnia sterowanie GPU, Compute Units, CPU, wentylatorami i VRAM, profile GPU i wentylatorów dla poszczególnych gier oraz odczyty async compute na żywo. Zaawansowana konfiguracja pozostaje w aplikacji desktopowej.

Zainstaluj ją z sekcji **Decky** na pulpicie. Decky Loader zostanie zainstalowany, jeśli go brakuje; żadna inna część aplikacji nie instaluje Decky. Szczegóły znajdziesz w [README wtyczki](../../integrations/decky/bc250-quick-access/README.md).

## Zgłaszanie problemów

Okna błędów pokazują kod diagnostyczny (na przykład `BC250-UPSCALE-001`), kod pochodzenia wskazujący funkcję, w której wystąpił błąd (na przykład `GPU-0142`), oraz surowy błąd wraz ze śladem stosu.

Użyj **Zgłoś ten problem** w oknie błędu lub **Ustawienia › Diagnostyka › Wyślij raport**. Formularz otwiera się w aplikacji z już wypełnionymi kodami, surowym błędem, danymi systemu i ostatnimi błędami. Możesz wszystko przejrzeć przed wysłaniem; ścieżki do katalogu domowego są zamieniane na `~`. Jeśli formularza nie da się wysłać, otworzy się w przeglądarce z zachowanymi odpowiedziami. Formularz jest też [dostępny w sieci](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

Raport dołącza również diagnostykę sprzętu, zbieraną bez roota na każdej dystrybucji: jądro i nagłówki, załadowane moduły czujników i ich komunikaty z jądra (NCT6687, amdgpu), odczyty hwmon i `sensors`, wiersze GPU i awarii z logu jądra, sposób zakończenia poprzedniego uruchomienia (czyste wyłączenie lub nagły reset), usługi, pakiety oraz koniec ostatniego logu przepływu pracy. Gdy log jądra jest niedostępny dla Twojego użytkownika, pulpit raz zapyta o hasło przez polkit. Raporty zbyt duże dla formularza są automatycznie skracane, zaczynając od najmniej ważnych części; **Otwórz w przeglądarce** nadal kopiuje pełny tekst.

Aby przeczytać wszystko, co raport jest załączony przed jego wysłaniem, otwórz **Ustawienia > Diagnostyka > Wyświetl pełną diagnostykę**: każdą sekcję (jądro, poprzednie uruchomienie, czarna skrzynka, czujniki, GPU, usługi, konfiguracja, pakiety, logi) można rozwijać, sortować w zakładkach, przeszukiwać i można je kopiować lub zapisywać jako plik. Terminal wyświetla to samo z `bc250-control-center-cli diagnose --full`.

**Ustawienia › Informacje › Wsparcie › Znane błędy** otwiera podręcznik offline z wyszukiwaniem poradników i wyborem modułu. Każdy artykuł uwzględnia wykrytą dystrybucję. Rozwiązania są opisane tekstem i poleceniami do skopiowania, a uwagi dla programistów znajdują się na osobnej karcie. Odpowiednie okna błędów prowadzą do powiązanego artykułu. Podręcznik nigdy nie wykonuje poleceń automatycznie.

Zgłoszenia na GitHubie są również mile widziane. Podaj swoją dystrybucję, wersję jądra i wynik terminala.

## Bezpieczeństwo

Overclocking, odblokowywanie Compute Units, zmiana sterowania wentylatorami i flashowanie BIOS-u mogą spowodować niestabilność systemu, utratę danych lub uszkodzenie płyty. Zmieniaj jedno ustawienie naraz i miej sposób na cofnięcie zmiany. Sprawdzenia aplikacji wychwytują typowe błędy, ale nie dają gwarancji.

## Podziękowania

Ten projekt opiera się na pracy społeczności BC-250. Poniższe projekty należą do ich autorów; aplikacja integruje je przez sprawdzone, przypięte do wersji przepływy. Licencje i zakres każdej integracji są opisane w [uwagach o komponentach firm trzecich](../THIRD_PARTY_NOTICES.md).

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu): governor GPU
- [Oberon Governor](https://gitlab.com/mothenjoyer69/oberon-governor): alternatywny governor
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) i [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): kernel i Mesa/RADV dla GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): kernel i Mesa/RADV dla Arch i CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): obliczenia asynchroniczne na Bazzite 44, z RADV poprawki zbudowane także dla Arch, CachyOS i Fedora na jądrze 7.2 lub nowszym

**Upscaling**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) i [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): OptiScaler Client, FSR4 dla każdej gry
- [HelixSR](https://github.com/lonewolf0622/HelixSR): rekonstrukcja DLSS Model E w grach z FSR 3.1

**CPU i Compute Units**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): wykrywanie i strojenie CPU przez SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) i [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): odblokowywanie rdzeni
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): stany wydajności CPU przez ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): poradnik społeczności dotyczący chłodzenia, firmware i diagnostyki
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) i [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): Compute Units

**Czujniki, pamięć i wentylatory**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): telemetria regulatorów napięcia (VRM) i zdjęcia z przewodnika I2C
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): temperatura GDDR6
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): rozmiar VRAM przez CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): czujniki NCT i PWM wentylatorów
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, demon HDMI-CEC firmy Valve

**Firmware**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): oryginalny BIOS P3.00 i Chipset Menu
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI Shell i MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): lustro zestawu aktualizacyjnego ASRock (P2.00 i P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): niestandardowe logo startowe

**Powiązane projekty** (aplikacja ich nie używa; licencje wg GitHuba)
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms) i [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms) (GPL-2.0): temperatury VRM i pamięci jako moduły jądra
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): zestaw konfiguracyjny dla Bazzite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) i [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): badania nad kodowaniem wideo VCN i otwarty sterownik dla Windows (brak zadeklarowanej licencji; tylko linki)

## Struktura projektu

```text
bc250-control-center/
├── src/bc250cc/              Rdzeń, bez interfejsu graficznego
│   ├── domain/               Reguły i limity każdego modułu (GPU, CPU, CU, wentylatory, firmware…)
│   ├── application/          Przypadki użycia łączące te reguły
│   ├── infrastructure/       Dostęp do systemu: czujniki, usługi, pakiety, GitHub
│   ├── platform/             Różnice między dystrybucjami i systemami rozruchu
│   └── shared/               Wersja, ścieżki i kontrakty wspólne dla wszystkich procesów
├── frontends/
│   ├── desktop/              Aplikacja desktopowa w Qt
│   │   ├── pages/            Jeden plik na moduł (pulpit, GPU, CPU, wentylatory, firmware…)
│   │   ├── components/       Wielokrotnego użytku elementy interfejsu
│   │   ├── onboarding/       Ekran powitalny i przewodnik
│   │   ├── console/          Zintegrowany terminal
│   │   ├── theme/            Motywy, style, kolory i ikony
│   │   └── i18n/             Tłumaczenia na 30 języków
│   ├── tui/                  Interfejs terminala: ekran curses, strony i konsola operacyjna
│   ├── web/                  Backend HTTPS, sprawdzone procesy robocze i interfejs przeglądarki
│   │   ├── app/              Klient Kotlin Multiplatform dla przeglądarek i Androida
│   │   └── dist/             Skompilowane zasoby obsługiwane przez Python i dostarczane w paczkach
│   └── cli.py                Tryb wiersza poleceń
├── integrations/
│   ├── decky/                Wtyczka Decky Quick Access dla Trybu Gry
│   └── report-endpoint/      Punkt końcowy Cloudflare dla raportów przesyłanych przez użytkowników
├── privileged/               To, co działa jako root: odizolowane i sprawdzone
│   ├── helpers/              Jeden pomocnik na zadanie uprzywilejowane
│   ├── lib/                  Kod wspólny dla tych pomocników
│   └── policies/             Uprawnienia Polkit
├── packaging/                Pakiety .pkg.tar.zst, .rpm i .deb oraz PKGBUILD dla AUR
├── scripts/
│   ├── entrypoints/          Programy uruchamiające pulpit, CLI, demony i TUI
│   ├── development/          Narzędzia do tworzenia i programowania stron internetowych
│   ├── system/               Przepływy pracy związane z dystrybucją i przygotowaniem systemu
│   └── qa/                   Kontrole pakowania, integracji i dystrybucji
├── assets/                   Ikony, zrzuty ekranu i galeria internetowa
├── docs/                     Dokumentacja, uwagi o komponentach firm trzecich i tłumaczenia tego README
└── tests/                    Kontrole jednostek, usług, komputerów stacjonarnych, TUI, sieci i opakowań
```

Zobacz [Architektura](../ARQUITECTURA_MVC.md), aby zapoznać się z granicami warstw i [Frontends](../../frontends/README.md), aby zapoznać się z punktami wejścia interfejsu i poleceniami programistycznymi.
