# BC250 Control Center

Configurez, réglez et surveillez l'AMD BC-250 sous Linux à partir du bureau, d'un terminal ou d'un navigateur Web.

Voir [ce qui a changé dans la version 2.0.0](../releases/2.0.0.md).

Il couvre le gouverneur du GPU, le réglage du processeur, les unités de calcul, les ventilateurs, la mémoire, les supports de mise à jour du BIOS, la mise à l'échelle et la préparation du système pour les distributions prises en charge. Les interfaces partagent des services applicatifs, des limites matérielles et des assistants privilégiés. Un plugin Decky en option apporte les commandes quotidiennes au mode jeu de Steam.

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

## Choisissez votre interface

| Interfaces | Idéal pour | Lancement |
| --- | --- | --- |
| **Bureau · PyQt6** | Configuration, réglage, diagnostics et administration locale | `bc250-control-center` |
| **TUI · malédictions** | Un terminal, une session Linux TTY ou SSH, sans bureau graphique requis | `bc250-control-center-tui` |
| **Web · Multiplateforme Kotlin** | Un navigateur sur votre téléphone, tablette ou ordinateur sur le même réseau local | `bc250-control-center web setup`, puis ouvrez l'adresse affichée ou l'association QR |
| **Android** | L'interface téléphonique dans une application qui mémorise votre tableau et votre session | Ouvrez l'APK et associez-le au service Web du forum |
| **Decky · Accès rapide** | Panneau d'accès rapide au mode de jeu Steam pour les commandes quotidiennes et la surveillance en direct | Installez depuis **Dashboard › Decky**, puis ouvrez le menu d'accès rapide (`...`) |

Le package de bureau comprend TUI et l'accès Web, mais aucun des deux n'a besoin du bureau.
fenêtre pour rester ouverte. Vous pouvez également installer [uniquement le TUI](#terminal-mode) ou
[accès Web uniquement](#web-interface), sans PyQt6 ni session graphique. Android
et les navigateurs mobiles se connectent à ce service Web distinct ; le conseil fait le
travail matériel.

## Fonctionnalités

- Tableau de bord avec CPU, GPU, refroidissement, charge par cœur, température GDDR6 par puce, BIOS installé et rails d'alimentation (en utilisant le pilote de noyau `bc250_vrm` lorsqu'il est disponible, avec le démon de télémétrie modifié I²C en option comme solution de secours)
- Graphiques de performances pour CPU, GPU, VRAM, RAM, disque et réseau, avec vue capteur et exportation CSV
- Gestion du gouverneur GPU (Cyan, avec Oberon en alternative), des plages de fréquences sécurisées et un laboratoire de tension
- Réglage du processeur via le SMU, test de stabilité et déverrouillage du noyau en option
- Unités de calcul : diagnostics de routage et de registre, avec état en direct et de démarrage signalé séparément ; les unités disponibles dépendent de la carte
- Contrôle du ventilateur : PWM manuel, courbes de température, profils persistants ou transfert vers CoolerControl, fancontrol ou fan2go
- Mémoire : taille VRAM, ZRAM, ZSWAP et swap
- Création USB de mise à jour du BIOS (Menu Chipset P3.00, MeiMeiDXE v3, P5.00, P3.00, P2.00) avec chaque fichier vérifié
- Mise à l'échelle par jeu : FSR4 INT8 via OptiScaler Client et HelixSR, avec sauvegarde et restauration des fichiers du jeu
- Préparation du système par distribution, exécuté dans un terminal intégré
- Correctifs de compatibilité pour GFX1013, calcul asynchrone, ACPI et Mesa ; Dolby Digital 5.1 sur HDMI ; Contrôle du téléviseur via HDMI-CEC
- Rapports de problèmes dans l'application avec les codes d'erreur, les codes d'origine et l'erreur brute jointe
- 30 langues, thèmes clairs et sombres, mise à l'échelle de l'interface utilisateur, températures en °C ou °F et navigation dans le contrôleur
- Interface de terminal avec navigation au clavier, prise en charge de la souris, télémétrie en direct et console de commande intégrée
- Interface Web HTTPS de réseau local avec mises en page mobiles, association des autorisations QR et matérielles par appareil

## Distributions prises en charge

-Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite et autres variantes de Fedora Atomic
- SteamOS (bêta)
-Ubuntu, Linux Mint, Debian 13

Python 3.11 ou plus récent est requis. D'autres distributions, y compris les systèmes OpenRC, sont détectées et gérées dans la mesure du possible, mais ne sont pas testées sur chaque version.

##Installation

### AUR (Arch Linux, CachyOS, Artix/OpenRC, SteamOS)

Pour Arch Linux, CachyOS, les distributions OpenRC basées sur Arch (telles que Artix) et SteamOS :

```bash
yay -S bc250-control-center-git
```

### Packages de version (Bazzite / Fedora Atomic)

Téléchargez le package `.rpm` pour votre distribution à partir de la [dernière version](https://github.com/movacx/bc250-control-center/releases/latest).

Bazzite et Fedora Atomic (un redémarrage est nécessaire) :

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

### SteamOS

SteamOS conserve sa partition système en lecture seule, de sorte que le package ne peut être installé que lorsque cette protection est désactivée. Ouvrez Konsole en mode bureau et exécutez :

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

Les lignes `pacman-key` et `pacman -Syy` actualisent le trousseau de clés et les bases de données de packages, qu'une mise à jour SteamOS réinitialise. Si vous n'avez pas encore défini de mot de passe pour l'utilisateur `deck`, exécutez d'abord `passwd`. Après une mise à jour de SteamOS, **Réinstaller le centre de contrôle BC250** dans le menu Mode Bureau effectue ces étapes pour vous.

## Commencer

1. **Première exécution :** sélectionnez votre langue, votre unité de température (°C ou °F) et votre thème, puis examinez la configuration facultative des dépendances.
2. **Visite guidée :** parcourez ce que chaque module lit et modifie au tableau.
3. **Préparez le système BC250 :** exécutez le workflow de préparation du tableau de bord pour installer les outils requis pour votre distribution dans le terminal intégré.
4. **Vérifiez avant d'appliquer :** lisez la ligne d'état de chaque module avant de modifier les horloges, les tensions, les arguments de démarrage ou les services.

## Mode terminal

![Interface du terminal : tableau de bord, réglage du processeur, unités de calcul, gouverneur GPU, contrôle des ventilateurs, performances et compatibilité](../../assets/screenshots/tui/demo-tui.gif)

Le TUI s'exécute dans un émulateur de terminal, un TTY Linux ou une session SSH. Il partage
les contrôles matériels et les services de surveillance de l'application de bureau. Python
3.11 ou version ultérieure, `curses` et `psutil` sont requis ; PyQt6 ne l'est pas.

### Avec l'application de bureau installée

Le forfait régulier comprend le TUI. Commencez-le avec :

```bash
bc250-control-center-tui
```

### Installation sur terminal uniquement

Clonez le référentiel et exécutez le programme d'installation en tant qu'utilisateur normal :

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

L'installateur place l'application dans `~/.local` et vérifie son Python
dépendances. Il demande l'autorisation de l'administrateur pour installer les fichiers manquants
packages et aides matérielles protégées. Il n'installe pas PyQt6 ni un bureau
lanceur. Sur Bazzite/Fedora Atomic, ce script ignore l'installation de l'assistant système ;
les assistants doivent être installés via le RPM avec `rpm-ostree`, suivi d'un redémarrage.

Démarrez l'interface :

```bash
~/.local/bin/bc250-control-center-tui
```

Si `~/.local/bin` est déjà dans votre `PATH`, utilisez `bc250-control-center-tui`.
Pour mettre à jour une installation source, exécutez `git pull --ff-only` dans la même extraction
et réexécutez le programme d'installation. Pour le supprimer :

```bash
bash tools/install-tui.sh --uninstall
```

Les opérations affichent leur sortie dans la console intégrée. Administrateur
les mots de passe y sont saisis sur demande ; `Ctrl+C` interrompt le fonctionnement
commande. La console conserve le résultat et l'emplacement du journal une fois l'opération terminée.

Pour ouvrir une page spécifique ou utiliser une sortie monochrome :

```bash
bc250-control-center-tui --page gpu --theme mono
```

Pour SSH, la carte doit avoir un serveur SSH activé et accessible :

```bash
ssh -t user@board-ip bc250-control-center-tui
```

Remplacez `user` et `board-ip` par le compte Linux et l'adresse de la carte.

## Plugin Decky

![Accès rapide Decky : menu, GPU, tension, CPU, ventilateurs, unités de calcul, mémoire, paramètres de démarrage, surveillance, profils par jeu et veille](../../assets/screenshots/decky/demo-decky.gif)

BC250 Quick Access est un panneau optionnel pour le menu d'accès rapide du mode jeu de Steam. Il fournit une surveillance en direct, un GPU, une unité de calcul, un processeur, un ventilateur, une mémoire, un paramètre de démarrage (y compris `nvme.poll_queues=1`, la désactivation de l'UMA dynamique et un SMT en direct) et des commandes de veille native, des profils GPU/fan/communauté par jeu, des rapports d'erreur intégrés et un sélecteur de langue manuel sous **Paramètres > Apparence** (en plus de la détection automatique de la langue Steam). La configuration avancée reste dans l'application de bureau.

Installez-le à partir de la section **Decky** du tableau de bord. Decky Loader est également installé s'il est manquant ; rien d'autre dans l'application n'installe Decky. Consultez le [plugin README](../../apps/decky/README.md) pour plus de détails.

##Interface Web

![Tableau de bord Web dans un navigateur de bureau](../../assets/screenshots/web/web-dashboard.png)

### Installer et démarrer

Clonez le référentiel et exécutez le programme d'installation Web uniquement en tant qu'utilisateur normal :

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-web.sh
```

Cela prépare l'accès au Web sans PyQt6 ni bureau graphique et imprime le
adresse locale, clé d'accès et QR d'appariement. Le serveur Web fonctionne séparément de
la fenêtre du bureau.

Démarrez, inspectez ou arrêtez le service Web à tout moment :

```bash
# Start or reconfigure web access
bc250-control-center web setup

# Show the current address, access key and status
bc250-control-center web status
```

Pour supprimer une installation Web uniquement :

```bash
bash tools/install-web.sh --uninstall
```

### Se connecter depuis un autre appareil

Ouvrez **Accès à distance** dans l'application de bureau ou TUI, démarrez l'accès Web et activez
**Accessible depuis le réseau local** pour se connecter depuis un autre appareil. Choisissez le
l'adresse qui y est indiquée ou scannez son QR visible. Conservez à la fois le nom local et le numéro numérique
IP disponible : la résolution du nom dépend du client et du réseau.

### Couplage et autorisations

Scannez le QR affiché sur le tableau pour coupler un téléphone, ou tapez la **Clé d'accès à distance**
affiché à côté de l’état dans un navigateur sur un ordinateur. Quoi qu'il en soit, l'appareil obtient
contrôle du matériel et reste connecté. Le QR fonctionne une fois et se renouvelle tout seul ; le
la clé reste la même jusqu'à ce que vous la remplaciez, alors gardez-la privée : toute personne qui la possède
votre réseau obtient le contrôle matériel. Le contrôle matériel est distinct de Linux
mot de passe administrateur requis par les opérations privilégiées. **Déconnecter** signe un
l'appareil est sorti, mais seule **Nouvelle clé d'accès** empêche quelqu'un qui connaît la clé de
reconnectez-vous et déconnectez chaque appareil.

L'interface Web expose le tableau de bord, le processeur, les unités de calcul, le GPU, la tension
laboratoire, Ventilateurs, Mémoire et swap, Paramètres de démarrage (tableau unifié à 4 colonnes),
Performances, boîte noire et paramètres. Les performances incluent le CPU, le GPU, la mémoire,
historiques de disque, de réseau et de capteur individuel. Les thèmes et la langue sont enregistrés
par navigateur.

### HTTPS sur votre réseau local

L'accès au réseau local utilise HTTPS. Chaque installation crée une autorité de certification locale ;
les navigateurs peuvent avertir jusqu'à ce que son certificat public soit approuvé sur cet appareil.
Comparez l'empreinte digitale affichée avant de lui faire confiance. Avec l'accès LAN désactivé,
seule la carte elle-même peut se connecter via un bouclage. L'application ne
ouvrez les ports du routeur ou configurez un tunnel public.

Les utilisateurs n'ont pas besoin de Node.js : les packages expédient les ressources Web créées.

##Documents

- [Index de la documentation](../README.md) — aperçu de tous les guides et références de matériel externe
- [Guide de l'utilisateur](../USER_GUIDE.md) — Prérequis du BIOS, dimensionnement UMA, prise en charge de la distribution, gouverneurs, capteurs, veille native, paramètres de démarrage, Decky et Web
- [Compatibilité et récupération SteamOS](../STEAMOS_COMPATIBILITY.md) — En-têtes du noyau Neptune/`nofrl`, limites de Real Toolkit et récupération des emplacements
- [Erreurs connues (espagnol)](../errors/README.md) — codes d'erreur consultables (`BC250-AREA-NNN`) et correctifs spécifiques à la distribution
- [Architecture](../ARCHITECTURE.md) — limites des couches, démon `bc250d` IPC et assistants racine
- [Guide de développement](../DEVELOPMENT.md) — tests, contrat privilégié, builds Web Kotlin/WASM, bundle Decky et vérifications de localisation
- [Politique de sécurité](../SECURITY.md) — limites de privilèges et rapports de vulnérabilité privés

## Application Android

L'application Android utilise la même présentation de téléphone que le Web mobile : tableau de bord, processeur,
unités de calcul, GPU, compatibilité, mémoire et swap, pilotes et performances.
Démarrez l'accès Web sur le BC-250, connectez le téléphone au même réseau et associez-le
avec le QR ou l'adresse affichée. L'application mémorise la session et vérifie le
certificat du conseil d'administration. La fenêtre du bureau peut rester fermée.

Téléchargez l'APK à partir des pièces jointes de la version et autorisez l'installation de votre téléphone.
quand Android le demande. L'installation de l'APK installe uniquement le client du téléphone ; préparer
accédez au Web sur le BC-250 séparément en suivant les étapes ci-dessus. Gardez les deux appareils allumés
le même réseau local. Si Android signale un conflit de signature avec un développement
APK, désinstallez cette copie de développement avant d’installer la version APK.

![Tableau de bord mobile et commandes matérielles](../../assets/screenshots/mobile/mobile-interface.png)

## Signaler des problèmes

Les fenêtres d'erreur affichent un code de diagnostic (par exemple `BC250-UPSCALE-001`), un code d'origine qui identifie la fonction où l'erreur s'est produite (par exemple `GPU-0142`) et l'erreur brute avec son traçage.

Utilisez **Signaler ce problème** dans la fenêtre d'erreur ou **Paramètres › Diagnostics › Envoyer un rapport**. Le formulaire de rapport s'ouvre dans l'application avec les codes, l'erreur brute, les spécifications du système et les erreurs récentes renseignées. Vous pouvez tout vérifier avant l'envoi ; les chemins du répertoire personnel sont remplacés par `~`. Si le formulaire ne peut pas être soumis, il s'ouvre dans le navigateur avec vos réponses conservées. Le formulaire est également disponible [sur le Web](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

Le rapport joint également un diagnostic matériel, collecté sans racine sur chaque distribution : noyau et en-têtes, modules de capteurs chargés et leurs messages du noyau (NCT6687, amdgpu), lectures hwmon et `sensors`, GPU et lignes de crash du journal du noyau, comment le démarrage précédent s'est terminé (arrêt propre ou réinitialisation brutale), état `bc250-native-sleep`, services, packages et fin du dernier journal de workflow. Lorsque le journal du noyau est fermé à votre utilisateur, le bureau demande une fois le mot de passe via polkit. Les rapports trop volumineux pour le formulaire sont automatiquement tronqués, les parties les moins importantes en premier ; **Ouvrir dans le navigateur** copie toujours le texte intégral.

Pour lire tout ce qu'un rapport joint avant de l'envoyer, ouvrez **Paramètres › Diagnostics › Afficher le diagnostic complet** : chaque section (noyau, démarrage précédent, boîte noire, capteurs, GPU, services, configuration, packages, journaux) est extensible, triée en onglets, consultable et peut être copiée ou enregistrée sous forme de fichier. Le terminal imprime la même chose avec `bc250-control-center-cli diagnose --full`.

**Paramètres › À propos › Assistance › Erreurs connues ** ouvre un manuel hors ligne avec des guides consultables et un sélecteur de module. Chaque article utilise votre distribution détectée. Il présente la solution sous forme de texte et de commandes copiables, avec des notes du développeur dans un onglet séparé. Les fenêtres d’erreur correspondantes renvoient à l’article concerné. Le manuel n'exécute jamais de commandes automatiquement.

Les problèmes sur GitHub sont également les bienvenus. Veuillez inclure votre distribution, la version du noyau et la sortie du terminal.

Consultez la [politique de sécurité](../SECURITY.md) pour les rapports de vulnérabilité privés.

## Sécurité

L'overclocking, le déverrouillage des unités de calcul, la modification du contrôle du ventilateur et le flashage d'un BIOS peuvent rendre le système instable, entraîner une perte de données ou endommager la carte. Modifiez un paramètre à la fois et gardez un moyen de l'annuler. Les contrôles de l'application détectent les erreurs courantes mais ne constituent pas une garantie.

## Crédits

Ce projet s'appuie sur le travail de la communauté BC-250. Les projets ci-dessous appartiennent à leurs auteurs ; l'application les intègre via des flux de travail révisés et épinglés. Les licences et la portée de chaque intégration sont répertoriées dans les [avis tiers](../THIRD_PARTY_NOTICES.md).

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu) : gouverneur du GPU
- [Gouverneur Oberon](https://gitlab.com/mothenjoyer69/oberon-governor) : gouverneur alternatif
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) et [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos) : noyau et Mesa/RADV pour GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) : noyau et Mesa/RADV pour Arch et CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite) : calcul asynchrone sur Bazzite 44, avec des correctifs RADV également construits pour Arch, CachyOS et Fedora sur le noyau 7.2 ou plus récent

**Mise à l'échelle**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) et [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork) : Client OptiScaler, FSR4 par jeu
- [HelixSR](https://github.com/lonewolf0622/HelixSR) : reconstruction DLSS Model E dans les jeux FSR 3.1

**CPU et unités de calcul**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc) : détection et réglage du processeur via le SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) et [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock) : déverrouillage du noyau
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix) : états de performances du processeur via ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide) : guide communautaire sur le refroidissement, le firmware et les diagnostics
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) et [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock) : unités de calcul

**Capteurs, mémoire et ventilateurs**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry) : télémétrie VRM et les photos utilisées dans le guide I2C
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms) : module de noyau de télémétrie ferroviaire VRM (`bc250_vrm`, DKMS)
- [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms) : module de noyau de température de puce GDDR6 (`bc250_memory`, DKMS)
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature) : charge utile et lecteur SMU de température GDDR6
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg) : taille de la VRAM via CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d) : capteurs NCT et ventilateur PWM
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec) : cecd, le démon HDMI-CEC de Valve

**Gestion de l'alimentation**
- [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep) : veille ACPI S3 native, hibernation S4, pause rapide et réveil USB S5

**Micrologiciel**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios) : stock P3.00 et BIOS du menu Chipset
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script) : UEFI Shell et MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250) : miroir du kit de mise à jour d'ASRock (P2.00 et P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo) : logo de démarrage personnalisé

**Projets associés** (non utilisés par l'application ; licences telles que signalées par GitHub)
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0) : suite de configuration Bazzite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) et [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm) : recherche d'encodage vidéo VCN et un pilote Windows ouvert (aucune licence déclarée ; lié uniquement)

### Intégration MastaG BC-250 (`linux-cachyos-bc250`)

Sur Arch Linux et CachyOS (jamais activé sur Manjaro), BC250 Control Center intègre le référentiel [`linux-cachyos-bc250`](https://github.com/MastaG/linux-cachyos-bc250) de MastaG en tant qu'option explicite et opt-in. Tous les packages sont construits et hébergés par MastaG ; Control Center configure uniquement l'URL du référentiel vérifié (`SigLevel = Optional TrustAll`) et exécute `pacman` avec des contrôles de dépendance :

- **Noyaux et en-têtes :** variantes `stable`, `rc` et `bore` BC-250 avec calcul asynchrone GFX1013 et correctifs intégrés (le noyau CachyOS d'origine reste installé comme solution de secours au démarrage).
- **Graphiques et Proton :** packages BC-250 Mesa/RADV correspondants et versions Proton BC-250 en option (`proton-cachyos-native-bc250`, `protonge-latest-bc250`, `proton-cachyos-slr-bc250`), plus préréglages Proton MastaG par jeu.
- **Paramètres de démarrage du noyau :** commandes dédiées pour `amdgpu.bc250_cc_write_mode=3` (déverrouillage 40-CU), `amdgpu.bc250_dynamic_uma=1`, `amdgpu.bc250_hdmi21=0`, `amdgpu.cs_relink_ms=0`, bizarreries CH7218/DSC, `amdgpu.bc250_cc_wgp_mask` et `amdgpu.bc250_hdr10plus_vsif`.
- **Vérification des dépendances `pahole` :** dans **Paramètres supplémentaires › Compatibilité**, la ligne de la pile graphique BC-250 vérifie si les en-têtes du noyau LTO nécessitent le correctif `pahole` de CachyOS. S'il est manquant, **Préparer les dépendances** le construit et l'installe avant de réessayer l'installation du noyau.

## Structure du projet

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

Voir l'[index de la documentation](../README.md), le [guide de l'utilisateur](../USER_GUIDE.md),
[architecture](../ARCHITECTURE.md), [guide de développement](../DEVELOPMENT.md),
et [frontends](../../apps/README.md) pour la configuration, les limites des couches et les commandes de développement.
