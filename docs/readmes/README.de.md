# BC250 Control Center

Richten Sie den AMD BC-250 unter Linux über den Desktop, ein Terminal oder einen Webbrowser ein, optimieren und überwachen Sie ihn.

Siehe [was sich in Version 2.0.0 geändert hat](../releases/2.0.0.md).

Es umfasst den GPU-Governor, CPU-Tuning, Recheneinheiten, Lüfter, Speicher, BIOS-Update-Medien, Upscaling und Systemvorbereitung für die unterstützten Distributionen. Die Schnittstellen teilen sich Anwendungsdienste, Hardwarebeschränkungen und privilegierte Helfer. Ein optionales Decky-Plugin bringt die alltäglichen Steuerelemente in den Spielemodus von Steam.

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

## Wählen Sie Ihre Schnittstelle

| Schnittstelle | Am besten geeignet für | Starten |
| --- | --- | --- |
| **Desktop · PyQt6** | Einrichtung, Tuning, Diagnose und lokale Administration | `bc250-control-center` |
| **TUI · Flüche** | Eine Terminal-, Linux-TTY- oder SSH-Sitzung, ohne dass ein grafischer Desktop erforderlich ist | `bc250-control-center-tui` |
| **Web · Kotlin Multiplattform** | Ein Browser auf Ihrem Telefon, Tablet oder Computer im selben lokalen Netzwerk | `bc250-control-center web setup`, dann öffnen Sie die angezeigte Adresse oder den Kopplungs-QR |
| **Android** | Die Telefonschnittstelle in einer App, die sich Ihr Board und Ihre Sitzung merkt | Öffnen Sie die APK und koppeln Sie sie mit dem Webdienst des Boards |
| **Decky · Schnellzugriff** | Steam-Spielemodus-Schnellzugriffsfeld für alltägliche Steuerung und Live-Überwachung | Von **Dashboard › Decky** installieren, dann das Schnellzugriffsmenü (`...`) | öffnen

Das Desktop-Paket beinhaltet TUI und Webzugriff, benötigt aber keinen Desktop
Fenster bleibt offen. Sie können auch [nur die TUI](#terminal-mode) installieren oder
[nur Webzugriff](#web-interface), ohne PyQt6 oder eine grafische Sitzung. Android
und mobile Browser stellen eine Verbindung zu diesem separaten Webdienst her; Das macht der Vorstand
Hardware-Arbeit.

## Funktionen

- Dashboard mit CPU, GPU, Kühlung, Auslastung pro Kern, GDDR6-Temperatur pro Chip, installiertem BIOS und Stromschienen (unter Verwendung des Kerneltreibers `bc250_vrm`, sofern verfügbar, mit dem optionalen I²C-modifizierten Telemetrie-Daemon als Fallback)
- Leistungsdiagramme für CPU, GPU, VRAM, RAM, Festplatte und Netzwerk, mit Sensoransicht und CSV-Export
- GPU-Reglerverwaltung (Cyan, alternativ Oberon), sichere Frequenzbereiche und ein Spannungslabor
- CPU-Tuning durch die SMU, Stabilitätstest und optionale Kernfreischaltung
- Recheneinheiten: Routing- und Registerdiagnose, wobei Live- und Boot-Status separat gemeldet werden; Die verfügbaren Einheiten hängen von der Platine ab
- Lüftersteuerung: manuelles PWM, Temperaturkurven, dauerhafte Profile oder Übergabe an CoolerControl, fancontrol oder fan2go
- Speicher: VRAM-Größe, ZRAM, ZSWAP und Swap
- BIOS-Update-USB-Erstellung (P3.00-Chipsatzmenü, MeiMeiDXE v3, P5.00, P3.00, P2.00) mit überprüfter Datei
- Hochskalierung pro Spiel: FSR4 INT8 über OptiScaler Client und HelixSR, mit Sicherung und Wiederherstellung von Spieldateien
- Systemvorbereitung pro Distribution, Ausführung in einem integrierten Terminal
– Kompatibilitätskorrekturen für GFX1013, Async Compute, ACPI und Mesa; Dolby Digital 5.1 über HDMI; TV-Steuerung über HDMI-CEC
- In-App-Problemberichte mit Fehlercodes, Ursprungscodes und dem Rohfehler im Anhang
- 30 Sprachen, helle und dunkle Themen, Skalierung der Benutzeroberfläche, Temperaturen in °C oder °F und Controller-Navigation
- Terminalschnittstelle mit Tastaturnavigation, Mausunterstützung, Live-Telemetrie und einer eingebetteten Bedienkonsole
- HTTPS-Webschnittstelle für lokale Netzwerke mit mobilen Layouts, Kopplung von QR- und Hardwareberechtigungen pro Gerät

## Unterstützte Distributionen

- Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite und andere Fedora Atomic-Varianten
- SteamOS (Beta)
- Ubuntu, Linux Mint, Debian 13

Python 3.11 oder neuer ist erforderlich. Andere Distributionen, einschließlich OpenRC-Systeme, werden nach Möglichkeit erkannt und behandelt, aber nicht bei jeder Veröffentlichung getestet.

## Installation

### AUR (Arch Linux, CachyOS, Artix / OpenRC, SteamOS)

Für Arch Linux, CachyOS, Arch-basierte OpenRC-Distributionen (wie Artix) und SteamOS:

```bash
yay -S bc250-control-center-git
```

### Release-Pakete (Bazzite / Fedora Atomic)

Laden Sie das Paket `.rpm` für Ihre Distribution aus der [neuesten Version](https://github.com/movacx/bc250-control-center/releases/latest) herunter.

Bazzite und Fedora Atomic (ein Neustart ist erforderlich):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

### SteamOS

SteamOS behält seine Systempartition schreibgeschützt, sodass das Paket nur installiert werden kann, während dieser Schutz deaktiviert ist. Öffnen Sie Konsole im Desktop-Modus und führen Sie Folgendes aus:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

Die Zeilen `pacman-key` und `pacman -Syy` aktualisieren den Schlüsselbund und die Paketdatenbanken, die durch ein SteamOS-Update zurückgesetzt werden. Wenn Sie noch kein Passwort für den Benutzer `deck` festgelegt haben, führen Sie zuerst `passwd` aus. Nach einem SteamOS-Update führt **BC250 Control Center neu installieren** im Desktop-Modus-Menü diese Schritte für Sie aus.

## Erste Schritte

1. **Erster Start:** Wählen Sie Ihre Sprache, Temperatureinheit (°C oder °F) und Ihr Thema aus und überprüfen Sie die optionale Abhängigkeitseinrichtung.
2. **Führung:** Gehen Sie durch, was jedes Modul auf der Tafel liest und ändert.
3. **BC250-System vorbereiten:** Führen Sie den Dashboard-Vorbereitungsworkflow aus, um die erforderlichen Tools für Ihre Verteilung im integrierten Terminal zu installieren.
4. **Vor der Anwendung prüfen:** Lesen Sie die Statuszeile jedes Moduls, bevor Sie Takte, Spannungen, Boot-Argumente oder Dienste ändern.

## Terminalmodus

![Terminalschnittstelle: Dashboard, CPU-Tuning, Recheneinheiten, GPU-Regler, Lüftersteuerung, Leistung und Kompatibilität](../../assets/screenshots/tui/demo-tui.gif)

Die TUI läuft in einem Terminalemulator, einer Linux-TTY- oder einer SSH-Sitzung. Es teilt
die Hardwaresteuerungs- und Überwachungsdienste der Desktop-Anwendung. Python
3.11 oder neuer, `curses` und `psutil` sind erforderlich; PyQt6 ist nicht.

### Mit installierter Desktop-Anwendung

Im regulären Paket ist die TUI enthalten. Beginnen Sie mit:

```bash
bc250-control-center-tui
```

### Nur-Terminal-Installation

Klonen Sie das Repository und führen Sie das Installationsprogramm als Ihr normaler Benutzer aus:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

Das Installationsprogramm platziert die Anwendung in `~/.local` und überprüft ihr Python
Abhängigkeiten. Für die Installation wird keine Administratorberechtigung angefordert
Pakete und geschützte Hardware-Helfer. Es installiert weder PyQt6 noch einen Desktop
Launcher. Auf Bazzite/Fedora Atomic überspringt dieses Skript die Installation des Systemhilfsprogramms;
Die Hilfsprogramme müssen über das RPM mit `rpm-ostree` installiert werden, gefolgt von einem Neustart.

Starten Sie die Schnittstelle:

```bash
~/.local/bin/bc250-control-center-tui
```

Wenn `~/.local/bin` bereits in Ihrem `PATH` enthalten ist, verwenden Sie `bc250-control-center-tui`.
Um eine Quellinstallation zu aktualisieren, führen Sie `git pull --ff-only` im selben Checkout aus
und führen Sie das Installationsprogramm erneut aus. Um es zu entfernen:

```bash
bash tools/install-tui.sh --uninstall
```

Operationen zeigen ihre Ausgabe in der integrierten Konsole an. Administrator
Passwörter werden dort auf Anfrage eingegeben; `Ctrl+C` unterbricht den Lauf
Befehl. Die Konsole behält das Ergebnis und den Protokollspeicherort nach Abschluss bei.

So öffnen Sie eine bestimmte Seite oder verwenden die monochrome Ausgabe:

```bash
bc250-control-center-tui --page gpu --theme mono
```

Für SSH muss auf dem Board ein SSH-Server aktiviert und erreichbar sein:

```bash
ssh -t user@board-ip bc250-control-center-tui
```

Ersetzen Sie `user` und `board-ip` durch das Linux-Konto und die Linux-Adresse des Boards.

## Decky-Plugin

![Decky-Schnellzugriff: Menü, GPU, Spannung, CPU, Lüfter, Recheneinheiten, Speicher, Startparameter, Überwachung, spielspezifische Profile und Ruhezustand](../../assets/screenshots/decky/demo-decky.gif)

BC250 Quick Access ist ein optionales Panel für das Quick Access-Menü im Steam-Spielemodus. Es bietet Live-Überwachung, GPU, Recheneinheit, CPU, Lüfter, Speicher, Boot-Parameter (einschließlich `nvme.poll_queues=1`, dynamisches UMA-Opt-out und Live-SMT) und native Schlafsteuerung, GPU-/Lüfter-/Community-Profile pro Spiel, integrierte Fehlerberichte und eine manuelle Sprachauswahl unter **Einstellungen › Darstellung** (neben der automatischen Steam-Spracherkennung). Die erweiterte Konfiguration bleibt in der Desktop-Anwendung.

Installieren Sie es über den Abschnitt **Decky** des Dashboards. Decky Loader wird ebenfalls installiert, wenn er fehlt; Nichts anderes in der Anwendung installiert Decky. Weitere Informationen finden Sie in der [Plugin-README](../../apps/decky/README.md).

## Weboberfläche

![Web-Dashboard in einem Desktop-Browser](../../assets/screenshots/web/web-dashboard.png)

### Installieren und starten

Klonen Sie das Repository und führen Sie das reine Web-Installationsprogramm als Ihr normaler Benutzer aus:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-web.sh
```

Dadurch wird der Webzugriff ohne PyQt6 oder einen grafischen Desktop vorbereitet und ausgedruckt
lokale Adresse, Zugangsschlüssel und Pairing-QR. Der Webserver läuft separat von
das Desktop-Fenster.

Starten, überprüfen oder stoppen Sie den Webdienst jederzeit:

```bash
# Start or reconfigure web access
bc250-control-center web setup

# Show the current address, access key and status
bc250-control-center web status
```

So entfernen Sie eine reine Webinstallation:

```bash
bash tools/install-web.sh --uninstall
```

### Verbindung von einem anderen Gerät herstellen

Öffnen Sie **Fernzugriff** in der Desktop-Anwendung oder TUI, starten Sie den Webzugriff und aktivieren Sie ihn
**Erreichbar über das lokale Netzwerk**, um eine Verbindung von einem anderen Gerät aus herzustellen. Wählen Sie die
Adresse dort angezeigt oder scannen Sie den sichtbaren QR. Behalten Sie sowohl den lokalen Namen als auch die Nummer bei
IP verfügbar: Namensauflösung abhängig vom Client und Netzwerk.

### Kopplung und Berechtigungen

Scannen Sie den auf der Tafel angezeigten QR, um ein Telefon zu koppeln, oder geben Sie den **Fernzugriffsschlüssel** ein.
wird neben dem Status in einem Browser auf einem Computer angezeigt. So oder so bekommt das Gerät
Hardware-Kontrolle und bleibt angemeldet. Der QR funktioniert einmal und erneuert sich von selbst; die
Der Schlüssel bleibt derselbe, bis Sie ihn ersetzen. Halten Sie ihn also privat: für jeden, der ihn trägt
Ihr Netzwerk erhält die Hardware-Kontrolle. Die Hardwaresteuerung erfolgt getrennt von Linux
Administratorkennwort, das für privilegierte Vorgänge erforderlich ist. **Disconnect**-Schilder a
Gerät aus, aber nur **Neuer Zugriffsschlüssel** stoppt jemanden, der den Schlüssel kennt
erneut anmelden und jedes Gerät abmelden.

Die Weboberfläche stellt Dashboard, CPU, Recheneinheiten, GPU und Spannung bereit
Labor, Lüfter, Speicher und Swap, Boot-Parameter (einheitliche 4-Spalten-Tabelle),
Leistung, Blackbox und Einstellungen. Die Leistung umfasst CPU, GPU, Speicher,
Festplatten-, Netzwerk- und individuelle Sensorhistorien. Themen und Sprache werden gespeichert
pro Browser.

### HTTPS in Ihrem lokalen Netzwerk

Der LAN-Zugriff erfolgt über HTTPS. Bei jeder Installation wird eine lokale Zertifizierungsstelle erstellt.
Browser geben möglicherweise eine Warnung aus, bis das öffentliche Zertifikat auf dem Gerät vertrauenswürdig ist.
Vergleichen Sie den angezeigten Fingerabdruck, bevor Sie ihm vertrauen. Wenn der LAN-Zugriff deaktiviert ist,
Nur die Platine selbst kann über Loopback eine Verbindung herstellen. Die Anwendung nicht
Öffnen Sie Router-Ports oder konfigurieren Sie einen öffentlichen Tunnel.

Benutzer benötigen kein Node.js: Pakete liefern die erstellten Web-Assets.

## Dokumentation

- [Dokumentationsindex](../README.md) – Übersicht aller Handbücher und externen Hardware-Referenzen
- [Benutzerhandbuch](../USER_GUIDE.md) – BIOS-Voraussetzungen, UMA-Größe, Verteilungsunterstützung, Regler, Sensoren, nativer Ruhezustand, Startparameter, Decky und Web
- [SteamOS-Kompatibilität und Wiederherstellung](../STEAMOS_COMPATIBILITY.md) – Neptune/`nofrl` Kernel-Header, Real Toolkit-Grenzwerte und Slot-Wiederherstellung
- [Bekannte Fehler (Spanisch)](../errors/README.md) – durchsuchbare Fehlercodes (`BC250-AREA-NNN`) und distrospezifische Korrekturen
- [Architektur](../ARCHITECTURE.md) – Ebenengrenzen, `bc250d` Daemon-IPC und Root-Helfer
- [Entwicklungsleitfaden](../DEVELOPMENT.md) – Tests, privilegierter Vertrag, Kotlin/WASM-Web-Builds, Decky-Bundle und Lokalisierungsprüfungen
- [Sicherheitsrichtlinie](../SECURITY.md) – Berechtigungsgrenzen und private Schwachstellenberichterstattung

## Android-App

Die Android-App verwendet das gleiche Telefonlayout wie das mobile Web: Dashboard, CPU,
Recheneinheiten, GPU, Kompatibilität, Speicher und Swap, Treiber und Leistung.
Starten Sie den Webzugriff auf dem BC-250, verbinden Sie das Telefon mit demselben Netzwerk und koppeln Sie es
mit dem angezeigten QR oder der Adresse. Die App merkt sich die Sitzung und überprüft sie
Urkunde des Vorstandes. Das Desktop-Fenster kann geschlossen bleiben.

Laden Sie die APK aus den Veröffentlichungsanhängen herunter und lassen Sie die Installation auf Ihrem Telefon zu
es, wenn Android fragt. Durch die Installation des APK wird nur der Telefon-Client installiert. vorbereiten
Web-Zugriff auf dem BC-250 mithilfe der oben genannten Schritte separat einrichten. Lassen Sie beide Geräte eingeschaltet
demselben lokalen Netzwerk. Wenn Android einen Signaturkonflikt mit einer Entwicklung meldet
APK, deinstallieren Sie diese Entwicklungskopie, bevor Sie die Release-APK installieren.

![Mobiles Dashboard und Hardware-Steuerelemente](../../assets/screenshots/mobile/mobile-interface.png)

## Probleme melden

Fehlerfenster zeigen einen Diagnosecode (z. B. `BC250-UPSCALE-001`), einen Ursprungscode, der die Funktion identifiziert, bei der der Fehler aufgetreten ist (z. B. `GPU-0142`), und den Rohfehler mit seiner Rückverfolgung.

Verwenden Sie **Dieses Problem melden** im Fehlerfenster oder **Einstellungen › Diagnose › Bericht senden**. Das Berichtsformular wird in der Anwendung geöffnet und enthält die Codes, den Rohfehler, die Systemspezifikationen und die jüngsten Fehler. Sie können alles vor dem Senden überprüfen. Home-Verzeichnispfade werden durch `~` ersetzt. Wenn das Formular nicht gesendet werden kann, wird es im Browser geöffnet und Ihre Antworten bleiben erhalten. Das Formular ist auch [im Internet] verfügbar (https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

Der Bericht enthält außerdem eine Hardware-Diagnose, die ohne Root auf jeder Distribution erfasst wird: Kernel und Header, geladene Sensormodule und ihre Kernel-Meldungen (NCT6687, amdgpu), Hwmon- und `sensors`-Messwerte, GPU- und Absturzzeilen aus dem Kernel-Protokoll, wie der vorherige Start beendet wurde (sauberes Herunterfahren oder abruptes Zurücksetzen), `bc250-native-sleep`-Status, Dienste, Pakete und das Ende des letzten Workflow-Protokolls. Wenn das Kernel-Protokoll für Ihren Benutzer geschlossen wird, fragt der Desktop einmal über Polkit nach dem Passwort. Berichte, die zu groß für das Formular sind, werden automatisch zugeschnitten, wobei die unwichtigsten Teile zuerst angezeigt werden. **Im Browser öffnen** kopiert weiterhin den vollständigen Text.

Um alles zu lesen, was ein Bericht anhängt, bevor er ihn sendet, öffnen Sie **Einstellungen › Diagnose › Vollständige Diagnose anzeigen**: Jeder Abschnitt (Kernel, vorheriger Start, Blackbox, Sensoren, GPU, Dienste, Konfiguration, Pakete, Protokolle) ist erweiterbar, in Registerkarten sortiert, durchsuchbar und kann kopiert oder als Datei gespeichert werden. Das Terminal druckt dasselbe mit `bc250-control-center-cli diagnose --full`.

**Einstellungen › Über › Support › Bekannte Fehler** öffnet ein Offline-Handbuch mit durchsuchbaren Handbüchern und einer Modulauswahl. Jeder Artikel verwendet Ihre erkannte Verteilung. Die Lösung wird als Text und kopierbare Befehle präsentiert, mit Entwicklerhinweisen in einer separaten Registerkarte. Passende Fehlerfenster verweisen auf den entsprechenden Artikel. Das Handbuch führt niemals Befehle automatisch aus.

Auch Probleme auf GitHub sind willkommen. Bitte geben Sie Ihre Distribution, Kernel-Version und die Terminalausgabe an.

Private Schwachstellenberichte finden Sie in der [Sicherheitsrichtlinie](../SECURITY.md).

## Sicherheit

Übertakten, Entsperren von Recheneinheiten, Ändern der Lüftersteuerung und Flashen eines BIOS können das System instabil machen, Datenverlust verursachen oder die Platine beschädigen. Ändern Sie jeweils eine Einstellung und behalten Sie eine Möglichkeit bei, sie wiederherzustellen. Die Prüfungen der Anwendung decken häufige Fehler auf, sind jedoch keine Garantie.

## Credits

Dieses Projekt baut auf der Arbeit der BC-250-Community auf. Die folgenden Projekte gehören ihren Autoren; Die Anwendung integriert sie durch überprüfte, angeheftete Arbeitsabläufe. Lizenzen und der Umfang jeder Integration sind in den [Hinweisen zu Drittanbietern](../THIRD_PARTY_NOTICES.md) aufgeführt.

**GPU**
– [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu): GPU-Governor
– [Oberon-Gouverneur](https://gitlab.com/mothenjoyer69/oberon-governor): alternativer Gouverneur
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) und [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): Kernel und Mesa/RADV für GFX1013
– [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): Kernel und Mesa/RADV für Arch und CachyOS
– [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): asynchrone Berechnung auf Bazzite 44, mit RADV-Patches, die auch für Arch, CachyOS und Fedora auf Kernel 7.2 oder neuer erstellt wurden

**Hochskalierung**
– [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) und [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): OptiScaler Client, FSR4 pro Spiel
– [HelixSR](https://github.com/lonewolf0622/HelixSR): DLSS Model E-Rekonstruktion in FSR 3.1-Spielen

**CPU und Recheneinheiten**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): CPU-Erkennung und -Optimierung durch die SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) und [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): Kern entsperren
– [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): CPU-Leistungsstatus über ACPI
- [bc250-inoffizieller-Community-Guide](https://github.com/katzzero/bc250-unofficial-community-guide): Community-Leitfaden zu Kühlung, Firmware und Diagnose
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) und [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): Recheneinheiten

**Sensoren, Speicher und Lüfter**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): VRM-Telemetrie und die im I2C-Handbuch verwendeten Fotos
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms): VRM-Schienentelemetrie-Kernelmodul (`bc250_vrm`, DKMS)
- [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms): GDDR6-Chiptemperatur-Kernelmodul (`bc250_memory`, DKMS)
– [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): GDDR6-Temperatur-SMU-Nutzlast und Lesegerät
– [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): VRAM-Größe durch CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): NCT-Sensoren und Lüfter-PWM
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, Valves HDMI-CEC-Daemon

**Energieverwaltung**
– [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep): nativer ACPI-S3-Ruhezustand, S4-Ruhezustand, schnelle Pause und S5-USB-Wake

**Firmware**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): Standard-P3.00 und Chipsatz-Menü-BIOS
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI Shell und MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): Spiegel des Update-Kits von ASRock (P2.00 und P5.00)
– [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): benutzerdefiniertes Boot-Logo

**Verwandte Projekte** (von der Anwendung nicht verwendet; Lizenzen wie von GitHub gemeldet)
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): Bazzite-Setup-Suite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) und [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): VCN-Videokodierungsforschung und ein offener Windows-Treiber (keine Lizenz deklariert; nur verlinkt)

### MastaG BC-250-Integration (`linux-cachyos-bc250`)

Unter Arch Linux und CachyOS (nie auf Manjaro aktiviert) integriert BC250 Control Center das Repository `linux-cachyos-bc250`](https://github.com/MastaG/linux-cachyos-bc250) von [MastaG als explizite Opt-in-Option. Alle Pakete werden von MastaG erstellt und gehostet; Control Center konfiguriert nur die verifizierte Repository-URL (`SigLevel = Optional TrustAll`) und führt `pacman` mit Abhängigkeitsprüfungen aus:

- **Kernel und Header:** BC-250-Varianten `stable`, `rc` und `bore` mit asynchroner GFX1013-Berechnung und integrierten Korrekturen (der Standard-CachyOS-Kernel bleibt als Boot-Fallback installiert).
- **Grafik & Proton:** passende BC-250 Mesa/RADV-Pakete und optionale Proton BC-250-Builds (`proton-cachyos-native-bc250`, `protonge-latest-bc250`, `proton-cachyos-slr-bc250`) sowie Proton MastaG-Voreinstellungen pro Spiel.
- **Kernel-Boot-Parameter:** dedizierte Steuerelemente für `amdgpu.bc250_cc_write_mode=3` (40-CU-Entsperrung), `amdgpu.bc250_dynamic_uma=1`, `amdgpu.bc250_hdmi21=0`, `amdgpu.cs_relink_ms=0`, CH7218/DSC-Macken, `amdgpu.bc250_cc_wgp_mask` und `amdgpu.bc250_hdr10plus_vsif`.
- **`pahole` Abhängigkeitsprüfung:** in **Zusätzliche Einstellungen › Kompatibilität** überprüft die BC-250-Grafik-Stack-Zeile, ob die LTO-Kernel-Header den gepatchten `pahole` von CachyOS benötigen. Wenn es fehlt, wird es von **Abhängigkeiten vorbereiten** erstellt und installiert, bevor die Kernel-Installation erneut versucht wird.

## Projektstruktur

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

Siehe den [Dokumentationsindex](../README.md), [Benutzerhandbuch](../USER_GUIDE.md),
[Architektur](../ARCHITECTURE.md), [Entwicklungsleitfaden](../DEVELOPMENT.md),
und [Frontends](../../apps/README.md) für Setup, Ebenengrenzen und Entwicklungsbefehle.
