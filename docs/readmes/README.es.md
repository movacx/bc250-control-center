# BC250 Control Center

Configura, ajusta y supervisa el AMD BC-250 en Linux desde el escritorio, una terminal o un navegador web.

Consulta [qué cambió en la versión 2.0.0](../releases/2.0.0.md).

Cubre el gobernador de GPU, el ajuste de CPU, las Unidades de Cómputo (CU), los ventiladores, la memoria, la creación de USB para actualización de BIOS, el reescalado por juego y la preparación del sistema para las distribuciones compatibles. Todas las interfaces comparten los mismos servicios, límites de hardware y asistentes privilegiados. Un complemento opcional de Decky lleva los controles diarios al Modo Juego de Steam.

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: escritorio, móvil, TUI y Decky" width="100%"></a>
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

## Elige tu interfaz

| Interfaz | Uso recomendado | Inicio |
| --- | --- | --- |
| **Escritorio · PyQt6** | Configuración, ajuste, diagnóstico y administración local | `bc250-control-center` |
| **TUI · curses** | Terminal, TTY de Linux o sesión SSH, sin escritorio gráfico | `bc250-control-center-tui` |
| **Decky · Quick Access** | Panel de acceso rápido en el Modo Juego de Steam para controles diarios y monitoreo en vivo | Instalar desde **Panel de control › Decky** y abrir el menú Quick Access (`...`) |
| **Web · Kotlin Multiplatform** | Navegador en teléfono, tableta o PC dentro de la misma red local | `bc250-control-center web setup` y abrir la dirección o el QR de emparejamiento |
| **Android** | Interfaz móvil en una app que recuerda tu placa y tu sesión | Abrir el APK y emparejarlo con el servicio web de la placa |

El paquete de escritorio incluye la TUI y el acceso web, pero ninguno requiere
que la ventana gráfica permanezca abierta. También puedes instalar
[solo la TUI](#modo-terminal) o [solo la interfaz web](#interfaz-web), sin
PyQt6 ni sesión gráfica. Android y los navegadores móviles se conectan a ese
servicio web independiente; la placa ejecuta todo el trabajo de hardware.

## Características

- Panel de control con CPU, GPU, refrigeración, carga por núcleo, temperatura GDDR6 por chip, BIOS instalada y rieles de alimentación (usando `bc250_vrm` cuando está disponible, con el daemon opcional I²C como respaldo)
- Gráficas de rendimiento de CPU, GPU, VRAM, RAM, disco y red, con vista de sensores y exportación CSV
- Gestión del gobernador de GPU (Cyan, con Oberon como alternativa), rangos seguros de frecuencia y laboratorio de voltaje
- Ajuste de CPU mediante SMU, prueba de estabilidad y desbloqueo opcional de núcleos
- Unidades de cómputo (CU): enrutamiento y diagnóstico de registros, mostrando por separado el estado en vivo y al arranque
- Control de ventiladores: PWM manual, curvas de temperatura, perfiles persistentes o delegación a CoolerControl, fancontrol o fan2go
- Memoria: tamaño de VRAM, TTM, ZRAM, ZSWAP y swap
- Creación de USB de actualización de BIOS (P3.00 Chipset Menu, MeiMeiDXE v3, P5.00, P3.00, P2.00) con verificación SHA-256
- Reescalado por juego: FSR4 INT8 mediante OptiScaler Client y HelixSR, con copia de seguridad y restauración de archivos
- Preparación del sistema por distribución ejecutada en una terminal integrada
- Correcciones de compatibilidad para GFX1013, async compute, ACPI y Mesa; Dolby Digital 5.1 por HDMI y control de TV por HDMI-CEC
- Reportes de problemas integrados con código de diagnóstico, código de origen y error crudo adjunto
- 30 idiomas, tema claro y oscuro, escala de interfaz, °C o °F y navegación con mando
- Interfaz de terminal con teclado, ratón, telemetría en vivo y consola integrada
- Interfaz web HTTPS para red local con diseño móvil, emparejamiento por QR y permisos por dispositivo

## Distribuciones compatibles

- Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite y otras variantes Fedora Atomic
- SteamOS (beta)
- Ubuntu, Linux Mint, Debian 13

Se requiere Python 3.11 o superior. Otras distribuciones, incluidos sistemas con OpenRC, se detectan y gestionan cuando es posible, pero no se prueban en cada lanzamiento.

## Instalación

### AUR (Arch Linux, CachyOS, Artix / OpenRC, SteamOS)

Para Arch Linux, CachyOS, distribuciones basadas en Arch con OpenRC (como Artix) y SteamOS:

```bash
yay -S bc250-control-center-git
```

### Paquetes de lanzamiento (Bazzite / Fedora Atomic)

Descarga el paquete `.rpm` para tu distribución desde el [último lanzamiento](https://github.com/movacx/bc250-control-center/releases/latest).

Bazzite y Fedora Atomic (se requiere reiniciar):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

### SteamOS

SteamOS mantiene su partición del sistema en modo de solo lectura, por lo que el paquete solo puede instalarse con esa protección desactivada. Abre Konsole en el Modo Escritorio y ejecuta:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

Las líneas `pacman-key` y `pacman -Syy` actualizan el llavero y las bases de datos de paquetes que una actualización de SteamOS restablece. Si aún no has definido contraseña para el usuario `deck`, ejecuta `passwd` primero. Tras una actualización de SteamOS, **Reinstalar BC250 Control Center** en el menú del Modo Escritorio realiza estos pasos por ti.

## Primeros pasos

1. **Primer inicio:** elige idioma, unidad de temperatura (°C o °F) y tema, y revisa la instalación opcional de dependencias.
2. **Recorrido guiado:** revisa qué lee y qué modifica cada módulo en la placa.
3. **Preparar el sistema BC250:** ejecuta el flujo de preparación del Panel de control para instalar las herramientas necesarias de tu distribución en la terminal integrada.
4. **Verifica antes de aplicar:** lee la línea de estado de cada módulo antes de cambiar frecuencias, voltajes, parámetros de arranque o servicios.

## Modo terminal

![Interfaz de terminal: panel de control, CPU, unidades de cómputo, gobernador de GPU, ventiladores, rendimiento y compatibilidad](../../assets/screenshots/tui/demo-tui.gif)

La TUI funciona en un emulador de terminal, un TTY de Linux o una sesión SSH.
Comparte los mismos controles de hardware y servicios de monitoreo que la
aplicación de escritorio. Requiere Python 3.11+, `curses` y `psutil`; no
necesita PyQt6.

### Con la aplicación de escritorio instalada

El paquete normal ya incluye la TUI. Iníciala con:

```bash
bc250-control-center-tui
```

### Instalación solo de terminal

Clona el repositorio y ejecuta el instalador como usuario normal:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

El instalador coloca la aplicación en `~/.local` y comprueba sus dependencias
de Python. Solicita autorización de administrador para instalar paquetes
faltantes y helpers protegidos de hardware. No instala PyQt6 ni lanzador de
escritorio. En Bazzite/Fedora Atomic, este script omite la instalación de
helpers del sistema; deben instalarse mediante el RPM con `rpm-ostree` y
reinicio posterior.

Inicia la interfaz:

```bash
~/.local/bin/bc250-control-center-tui
```

Si `~/.local/bin` ya está en tu `PATH`, basta con `bc250-control-center-tui`.
Para actualizar una instalación desde código fuente, ejecuta `git pull --ff-only`
en la misma copia y vuelve a ejecutar el instalador. Para desinstalar:

```bash
bash tools/install-tui.sh --uninstall
```

Las operaciones muestran su salida en la consola integrada. Las contraseñas de
administrador se introducen ahí cuando se solicitan; `Ctrl+C` interrumpe el
comando en ejecución. Al finalizar se conserva el resultado y la ruta del log.

Para abrir una página concreta o usar modo monocromo:

```bash
bc250-control-center-tui --page gpu --theme mono
```

Por SSH, la placa debe tener un servidor SSH activo y accesible:

```bash
ssh -t usuario@ip-de-la-placa bc250-control-center-tui
```

Sustituye `usuario` e `ip-de-la-placa` por la cuenta y dirección Linux de la placa.

## Plugin de Decky

![Decky Quick Access: menú, GPU, voltaje, CPU, ventiladores, unidades de cómputo, memoria, parámetros de arranque, monitoreo, perfiles por juego y suspensión](../../assets/screenshots/decky/demo-decky.gif)

BC250 Quick Access es un panel opcional para el menú Quick Access del Modo Juego de Steam. Ofrece monitoreo en vivo, controles de GPU, Unidades de Cómputo, CPU, ventiladores, memoria, parámetros de arranque (incluidos `nvme.poll_queues=1`, desactivación temporal de Dynamic UMA y SMT en vivo) y Native Sleep, perfiles por juego (GPU/ventiladores/comunidad), envío integrado de reportes y un selector manual de idioma en **Configuración › Apariencia** (además de la detección automática del idioma de Steam). La configuración avanzada permanece en la aplicación de escritorio.

Instálalo desde la sección **Decky** del Panel de control. Si falta Decky Loader, también se instala allí; ninguna otra parte de la app instala Decky. Consulta el [README del plugin](../../apps/decky/README.md) para más detalles.

## Interfaz web

![Panel web en un navegador de escritorio](../../assets/screenshots/web/web-dashboard.png)

### Instalar e iniciar

Clona el repositorio y ejecuta el instalador solo-web como usuario normal:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-web.sh
```

Esto prepara el acceso web sin PyQt6 ni escritorio gráfico e imprime la
dirección local, la clave de acceso y el QR de emparejamiento. El servidor web
funciona de forma independiente a la ventana de escritorio.

Inicia o consulta el servicio web en cualquier momento:

```bash
# Iniciar o reconfigurar el acceso web
bc250-control-center web setup

# Mostrar la dirección actual, clave de acceso y estado
bc250-control-center web status
```

Para desinstalar una instalación solo-web:

```bash
bash tools/install-web.sh --uninstall
```

### Conectar desde otro dispositivo

Abre **Acceso remoto** en la aplicación de escritorio o la TUI, inicia el acceso
web y activa **Accesible desde la red local**. Usa la dirección mostrada o
escanea su QR visible. Mantén disponibles tanto el nombre local como la IP
numérica: la resolución de nombres depende del cliente y de la red.

### Emparejamiento y permisos

Escanea el QR mostrado en la placa para emparejar un teléfono, o introduce la
**Clave de acceso remoto** en el navegador de un ordenador. En ambos casos el
dispositivo obtiene control de hardware y mantiene la sesión iniciada. El QR es
de un solo uso y se renueva solo; la clave se mantiene igual hasta que la
cambies, así que mantenla privada. El control de hardware es independiente de
la contraseña de administrador de Linux que requieren las operaciones
privilegiadas. **Desconectar** cierra la sesión de un dispositivo, pero solo
**Nueva clave de acceso** impide volver a entrar a quien conozca la clave y
cierra la sesión de todos los dispositivos.

La interfaz web incluye Panel de control, CPU, Unidades de cómputo, GPU,
Laboratorio de voltaje, Ventiladores, Memoria y swap, Parámetros de arranque
(tabla unificada de 4 columnas), Rendimiento, Caja negra y Configuración.
Rendimiento incluye históricos de CPU, GPU, memoria, disco, red y sensores
individuales. El tema y el idioma se guardan por navegador.

### HTTPS en tu red local

El acceso LAN utiliza HTTPS. Cada instalación genera una autoridad certificadora
local; los navegadores pueden mostrar un aviso hasta confiar en su certificado
público en ese dispositivo. Compara la huella mostrada antes de confiar en él.
Con el acceso LAN desactivado, solo la propia placa puede conectarse por
loopback. La aplicación no abre puertos en el router ni configura túneles
públicos.

No se necesita Node.js: los paquetes incluyen los archivos web ya compilados.

## Documentación

- [Índice de documentación](../README.md) — resumen de todas las guías y referencias externas de hardware
- [Guía de usuario](../USER_GUIDE.md) — requisitos de BIOS, UMA, soporte por distribución, gobernadores, sensores, suspensión nativa, parámetros de arranque, Decky y Web
- [Compatibilidad y recuperación en SteamOS](../STEAMOS_COMPATIBILITY.md) — cabeceras Neptune/`nofrl`, límites de Real Toolkit y cambio de imagen
- [Errores conocidos](../errors/README.md) — códigos de error buscables (`BC250-AREA-NNN`) y soluciones por distribución
- [Arquitectura](../ARCHITECTURE.md) — fronteras de capas, IPC del daemon `bc250d` y helpers root
- [Guía de desarrollo](../DEVELOPMENT.md) — pruebas, contrato privilegiado, compilación Kotlin/WASM, bundle de Decky y validaciones de idioma
- [Política de seguridad](../SECURITY.md) — fronteras de privilegio y reporte privado de vulnerabilidades

## App de Android

La aplicación de Android usa el mismo diseño móvil que la web: Panel de control,
CPU, unidades de cómputo, GPU, compatibilidad, memoria y swap, controladores y
rendimiento. Inicia el acceso web en la BC-250, conecta el teléfono a la misma
red y emparéjalo con el QR o la dirección mostrada. La app recuerda la sesión y
verifica el certificado de la placa. La ventana de escritorio puede permanecer
cerrada.

Descarga el APK de los adjuntos del lanzamiento y permite la instalación cuando
Android lo solicite. Instalar el APK solo instala el cliente móvil; prepara el
acceso web en la BC-250 con los pasos anteriores. Mantén ambos dispositivos en
la misma red local. Si Android indica un conflicto de firma con un APK de
desarrollo, desinstala esa copia antes de instalar el APK final.

![Panel móvil y controles de hardware](../../assets/screenshots/mobile/mobile-interface.png)

## Reportar problemas

Las ventanas de error muestran un código de diagnóstico (por ejemplo `BC250-UPSCALE-001`), un código de origen que identifica la función donde ocurrió el fallo (por ejemplo `GPU-0142`) y el error crudo con su traza.

Usa **Reportar este problema** en la ventana de error o **Configuración › Diagnóstico › Enviar reporte**. El formulario se abre dentro de la aplicación con los códigos, el error crudo, las especificaciones del sistema y los errores recientes ya rellenos. Puedes revisar todo antes de enviar; las rutas de tu carpeta personal se reemplazan por `~`. Si el formulario no puede enviarse, se abre en el navegador conservando tus respuestas. También está disponible [en la web](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

El reporte también adjunta un diagnóstico de hardware recogido sin root en todas las distribuciones: kernel y cabeceras, módulos de sensores cargados y sus mensajes de kernel (NCT6687, amdgpu), lecturas de hwmon y `sensors`, líneas de GPU y fallos del registro del kernel, cómo terminó el arranque anterior (apagado limpio o reinicio brusco), estado de `bc250-native-sleep`, servicios, paquetes y el final del último log de flujo. Cuando el registro del kernel está cerrado a tu usuario, la app pide contraseña una vez mediante polkit. Si el reporte excede el límite del formulario se recorta automáticamente; **Abrir en el navegador** conserva el texto completo.

Para revisar todo antes de enviar, abre **Configuración › Diagnóstico › Ver diagnóstico completo**. La terminal imprime lo mismo con `bc250-control-center-cli diagnose --full`.

**Configuración › Acerca de › Soporte › Errores conocidos** abre un manual sin conexión con guías buscables y selector de módulos adaptadas a tu distribución. Nunca ejecuta comandos automáticamente.

Los issues en GitHub también son bienvenidos. Incluye tu distribución, versión de kernel y la salida de terminal.

Consulta la [política de seguridad](../SECURITY.md) para reportes privados de vulnerabilidades.

## Seguridad

El overclock, el desbloqueo de Unidades de Cómputo, el cambio de control de ventiladores y el flasheo de BIOS pueden provocar inestabilidad, pérdida de datos o daños en la placa. Cambia un ajuste a la vez y conserva una forma de revertirlo. Las comprobaciones de la aplicación evitan errores comunes, pero no constituyen una garantía.

## Créditos

Este proyecto se apoya en el trabajo de la comunidad BC-250. Los proyectos siguientes pertenecen a sus autores y la aplicación los integra mediante flujos revisados y fijados. Sus licencias y alcance están en los [avisos de terceros](../THIRD_PARTY_NOTICES.md).

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu): gobernador de GPU
- [Oberon Governor](https://gitlab.com/mothenjoyer69/oberon-governor): gobernador alternativo
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) y [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): kernel y Mesa/RADV para GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): kernel y Mesa/RADV para Arch y CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): async compute en Bazzite 44 y parches RADV para Arch, CachyOS y Fedora con kernel 7.2+

**Reescalado**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) y [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): OptiScaler Client y FSR4 por juego
- [HelixSR](https://github.com/lonewolf0622/HelixSR): reconstrucción DLSS Model E en juegos FSR 3.1

**CPU y Unidades de Cómputo**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): detección y ajuste de CPU mediante SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) y [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): desbloqueo de núcleos
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): estados de rendimiento de CPU mediante ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): guía comunitaria de refrigeración, firmware y diagnóstico
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) y [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): Unidades de Cómputo

**Sensores, memoria y ventiladores**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): telemetría VRM y fotos de la guía I2C
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms): módulo de kernel para telemetría VRM (`bc250_vrm`, DKMS)
- [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms): módulo de kernel para temperatura GDDR6 (`bc250_memory`, DKMS)
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): payload SMU y lector de temperatura GDDR6
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): tamaño de VRAM por CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): sensores NCT y PWM de ventiladores
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, daemon HDMI-CEC de Valve

**Gestión de energía**
- [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep): suspensión nativa ACPI S3, hibernación S4, Pausa rápida y encendido por USB (S5)

**Firmware**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): BIOS P3.00 stock y Chipset Menu
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI Shell y MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): espejo del kit de actualización de ASRock (P2.00 y P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): logotipo de arranque personalizado

**Proyectos relacionados** (no usados por la aplicación; licencias según GitHub)
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): suite de configuración para Bazzite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) y [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): investigación de codificación VCN y controlador abierto para Windows

### Integración BC-250 de MastaG (`linux-cachyos-bc250`)

En Arch Linux y CachyOS (nunca se habilita en Manjaro), BC250 Control Center integra el repositorio [`linux-cachyos-bc250` de MastaG](https://github.com/MastaG/linux-cachyos-bc250) de forma explícita y opcional. MastaG compila y aloja todos los paquetes; Control Center solo configura la URL verificada del repositorio (`SigLevel = Optional TrustAll`) y ejecuta `pacman` comprobando dependencias:

- **Kernels y cabeceras:** variantes BC-250 `stable`, `rc` y `bore` con soporte GFX1013 async compute y correcciones integradas (el kernel estándar de CachyOS se conserva como respaldo de arranque).
- **Gráficos y Proton:** paquetes Mesa/RADV emparejados para BC-250 y compilaciones opcionales de Proton BC-250 (`proton-cachyos-native-bc250`, `protonge-latest-bc250`, `proton-cachyos-slr-bc250`), además de presets por juego de Proton MastaG.
- **Parámetros de arranque del kernel:** controles dedicados para `amdgpu.bc250_cc_write_mode=3` (desbloqueo 40 CU), `amdgpu.bc250_dynamic_uma=1`, `amdgpu.bc250_hdmi21=0`, `amdgpu.cs_relink_ms=0`, quirks CH7218/DSC, `amdgpu.bc250_cc_wgp_mask` y `amdgpu.bc250_hdr10plus_vsif`.
- **Verificación de `pahole`:** en **Ajustes adicionales › Compatibilidad**, la fila del stack gráfico BC-250 comprueba si las cabeceras LTO requieren el `pahole` parcheado de CachyOS. Si falta, **Preparar dependencias** lo compila e instala antes de reintentar el kernel.

## Estructura del proyecto

```text
bc250-control-center/
├── daemon/                   Broker de hardware y telemetría en Rust
├── sdk/bc250cc/              Servicios de aplicación, dominio y adaptadores
├── sdk/contract/             Contrato privilegiado compartido
├── apps/                     Interfaces de escritorio, terminal, web, CLI y Decky
├── platform/                 Unidades systemd, Polkit, scripts y helpers
├── packaging/                Empaquetado Arch, RPM y Debian
├── tools/                    Instaladores, lanzadores y utilidades de QA/desarrollo
├── cloud/                    Endpoint de reportes en Cloudflare
├── assets/                   Iconos, capturas y galería
├── docs/                     Documentación y avisos de terceros
└── tests/                    Pruebas unitarias, de integración y empaquetado
```

Consulta el [índice de documentación](../README.md), la [guía de usuario](../USER_GUIDE.md),
la [arquitectura](../ARCHITECTURE.md), la [guía de desarrollo](../DEVELOPMENT.md)
y las [interfaces](../../apps/README.md) para configuración, fronteras de capas y comandos de desarrollo.
