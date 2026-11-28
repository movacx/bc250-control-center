# BC250 Control Center

Configure, ajuste y supervise el AMD BC-250 en Linux desde el escritorio, un terminal o un navegador web.

Cubre el regulador de GPU, el ajuste de CPU, las unidades de cómputo, los ventiladores, la memoria, los medios de actualización del BIOS, la ampliación y la preparación del sistema para las distribuciones compatibles. Las interfaces comparten servicios de aplicaciones, límites de hardware y ayudantes privilegiados. Un complemento opcional Decky trae los controles cotidianos al modo de juego de Steam.

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: Escritorio, móvil, TUI y Decky" width="100%"></a>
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

Hay más capturas de pantalla en la [galería](https://movacx.github.io/bc250-control-center/gallery/).

## Elige tu interfaz

| Interfaz | Uso recomendado | Inicio |
| --- | --- | --- |
| **Escritorio · PyQt6** | Configuración, ajustes, diagnóstico y administración local | `bc250-control-center` |
| **TUI · curses** | Terminal, TTY de Linux o SSH, sin necesitar un escritorio gráfico | `bc250-control-center-tui` |
| **Web · Kotlin Multiplatform** | Navegador del teléfono, tableta u ordenador en la misma red local | `bc250-control-center web setup`; después abre la dirección o el QR que aparece |
| **Android** | La interfaz móvil en una app que recuerda tu placa y tu sesión | Abre el APK y emparéjalo con el servicio web de la placa |

El paquete de escritorio incluye la TUI y el acceso web, pero ninguno necesita que la ventana de escritorio permanezca abierta. También puedes instalar [solo la TUI](#terminal-mode) o [solo el acceso web](#web-interface), sin PyQt6 ni una sesión gráfica. Android y los navegadores móviles se conectan a ese servicio web independiente; la placa realiza las operaciones sobre el hardware.

## Funciones

- Panel con CPU, GPU, refrigeración, carga por núcleo, temperatura GDDR6 por chip, BIOS instalada y alimentación eléctrica (las líneas de alimentación se leen mediante bc250_vrm o la modificación I2C opcional)
- Gráficas de rendimiento de CPU, GPU, VRAM, RAM, disco y red, con vista de sensores y exportación a CSV
- Gestión del gobernador de la GPU (Cyan, con Oberon como alternativa), rangos de frecuencia seguros y un laboratorio de voltaje
- Ajuste de la CPU mediante la SMU, prueba de estabilidad y desbloqueo opcional de núcleos
- Unidades de cómputo: diagnóstico de enrutamiento y registro, con estados en vivo y de arranque informados por separado; Las unidades disponibles dependen del tablero.
- Control de ventiladores: PWM manual, curvas por temperatura, perfiles persistentes, o cesión a CoolerControl, fancontrol o fan2go
- Memoria: tamaño de la VRAM, ZRAM, ZSWAP y swap
- Creación de USB para actualizar la BIOS (P3.00 Chipset Menu, MeiMeiDXE v3, P5.00, P3.00, P2.00) con cada archivo verificado
- Escalado por juego: FSR4 INT8 mediante OptiScaler Client y HelixSR, con copia de seguridad y restauración de los archivos del juego
- Preparación del sistema según la distribución, ejecutada en una terminal integrada
- Correcciones de compatibilidad para GFX1013, async compute, ACPI y Mesa; Dolby Digital 5.1 por HDMI; control de la TV por HDMI-CEC
- Informes de problemas dentro de la aplicación, con códigos de error, códigos de origen y el error sin procesar adjunto
- 30 idiomas, temas claro y oscuro, escalado de la interfaz, temperaturas en °C o °F y navegación con mando
- Interfaz de terminal con navegación por teclado, compatibilidad con mouse, telemetría en vivo y una consola de operación integrada
- Interfaz web HTTPS de red local con diseños móviles, emparejamiento de QR y permisos de hardware por dispositivo

## Distribuciones compatibles

- Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite y otras variantes atómicas de Fedora
- SteamOS (beta)
- Ubuntu, Linux Mint, Debian 13

Se necesita Python 3.11 o posterior. Otras distribuciones, incluidos los sistemas con OpenRC, se detectan y se tratan en lo posible, pero no se prueban en cada versión.

## Instalación

### AUR

Para Arch Linux, CachyOS y SteamOS:

```bash
yay -S bc250-control-center-git
```

### Paquetes de cada versión

Descarga el paquete de tu distribución desde la [última versión](https://github.com/movacx/bc250-control-center/releases/latest).

Arch Linux, CachyOS, Manjaro:

```bash
sudo pacman -U ./bc250-control-center-*-any.pkg.tar.zst
```

Fedora, Nobara:

```bash
sudo dnf install ./bc250-control-center-*.rpm
```

Bazzite y Fedora Atomic (hace falta reiniciar):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

Ubuntu, Linux Mint, Debian:

```bash
sudo apt install ./bc250-control-center_*.deb
```

Usa `apt install` en lugar de `dpkg -i` para que se instalen las dependencias. Si un paquete quedó a medias por `dpkg -i`, ejecuta `sudo apt --fix-broken install`.

### SteamOS

SteamOS mantiene su partición del sistema en solo lectura, así que el paquete solo se puede instalar mientras esa protección está desactivada. Abre Konsole en el Modo Escritorio y ejecuta:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-any.pkg.tar.zst
sudo steamos-readonly enable
```

Las líneas de `pacman-key` y `pacman -Syy` actualizan el llavero y las bases de datos de paquetes, que una actualización de SteamOS reinicia. Si todavía no has puesto contraseña al usuario `deck`, ejecuta `passwd` antes. Tras una actualización de SteamOS, **Reinstall BC250 Control Center** en el menú del Modo Escritorio hace estos pasos por ti.

## Actualizaciones

La aplicación busca nuevas versiones, muestra el registro de cambios, verifica la suma de comprobación del paquete e instala la actualización con el gestor de paquetes del sistema.

**SteamOS:** una actualización del sistema de SteamOS elimina los paquetes instalados en el sistema, incluido este. Después de una actualización del sistema, ejecuta **Reinstall BC250 Control Center** desde el menú del Modo Escritorio y luego vuelve a ejecutar Prepare BC250 system. SteamOS pide la contraseña del usuario `deck`; si no la tienes, créala con `passwd`.

**Desde la 1.19:** el actualizador de la 1.19 no puede instalar paquetes. Instala una vez la versión actual a mano; las siguientes se actualizan solas.

```bash
# Bazzite / Fedora Atomic: replace a layered 1.19 package
sudo rpm-ostree uninstall bc250-control-center --install ./bc250-control-center-*.noarch.rpm
systemctl reboot

# A copy installed with install-local.sh: remove it, then install the package
bash scripts/uninstall-local.sh
```

## Primeros pasos

1. Abre BC250 Control Center. La pantalla de primer inicio elige el idioma, la unidad de temperatura (°C o °F) y la apariencia, y ofrece instalar los componentes necesarios.
2. Opcionalmente, haz el recorrido guiado, que explica qué cambia cada módulo en la placa.
3. En el Panel, ejecuta **Prepare BC250 system**. Muestra lo que se instalará para tu distribución y lo ejecuta en la terminal integrada.
4. Lee la línea de estado de un módulo antes de aplicar cambios; indica qué está listo y qué falta.

### Dependencias del kernel de MastaG en Arch y CachyOS

En **Ajustes adicionales › Compatibilidad**, la fila de la pila gráfica BC-250 comprueba si los headers del kernel necesitan el `pahole` modificado de CachyOS. Si falta, **Preparar dependencias** ofrece compilar e instalar el paquete revisado de CachyOS. La confirmación explica la actualización de paquetes del sistema y la compilación desde el código fuente. Al terminar, vuelve a intentar **Actualizar / reparar kernel** o la instalación del kernel que hayas elegido.

El proceso resuelve las dependencias y comprueba que estén incluidos todos los paquetes solicitados antes de instalar. Hay que resolver cualquier dependencia faltante antes de continuar con el kernel y sus headers.

<a id="terminal-mode"></a>

## Modo terminal

![Panel de terminal rediseñado](../../assets/screenshots/tui-dashboard.png)

TUI funciona en un emulador de terminal, una TTY de Linux o una sesión SSH. Comparte los controles de hardware y los servicios de monitorización del escritorio. Requiere Python 3.11 o posterior, `curses` y `psutil`; no necesita PyQt6.

### Con la aplicación de escritorio instalada

El paquete normal incluye TUI. Para abrirla:

```bash
bc250-control-center-tui
```

### Instalar únicamente TUI

Clona el repositorio y ejecuta el instalador como tu usuario normal:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash scripts/install-tui.sh
```

El instalador guarda la aplicación en `~/.local` y comprueba sus dependencias de Python. Solicita autorización de administrador para instalar los paquetes que falten y los helpers protegidos. No instala PyQt6 ni un lanzador de escritorio. En Bazzite/Fedora Atomic, el script omite instalar los helpers del sistema: se necesitan los del RPM instalado mediante `rpm-ostree` y reiniciar después.

Abre la interfaz:

```bash
~/.local/bin/bc250-control-center-tui
```

Si `~/.local/bin` ya está en tu `PATH`, usa `bc250-control-center-tui`. Para actualizar una instalación desde el código fuente, ejecuta `git pull --ff-only` en el mismo repositorio y vuelve a ejecutar el instalador. Para desinstalar:

```bash
bash scripts/install-tui.sh --uninstall
```

Las operaciones muestran su salida en la consola integrada. Las contraseñas de administrador se ingresan allí cuando se solicitan; `Ctrl+C` interrumpe el comando en ejecución. La consola conserva el resultado y la ubicación del registro una vez finalizado.

Para abrir una página específica o utilizar salida monocromática:

```bash
bc250-control-center-tui --page gpu --theme mono
```

Para SSH, la placa debe tener un servidor SSH habilitado y accesible:

```bash
ssh -t user@board-ip bc250-control-center-tui
```

Reemplace `user` y `board-ip` con la cuenta y dirección Linux de la placa.

<a id="web-interface"></a>

## Interfaz web

![Panel web en un navegador de escritorio](../../assets/screenshots/web-dashboard.png)

### Instalar e iniciar

Si solo quieres usar la placa desde un navegador, instala desde la carpeta del repositorio con:

```bash
bash scripts/install-web.sh
```

Esto prepara el acceso web sin la aplicación gráfica y muestra la dirección local, la clave y el QR de emparejamiento. El servidor funciona por separado de la ventana de escritorio. Usa `bc250-control-center web setup` para iniciarlo y `bc250-control-center web status` para volver a consultar los datos de conexión.

### Conectarse desde otro dispositivo

Abra **Acceso remoto** en la aplicación de escritorio o TUI, inicie el acceso web y habilite **Accesible desde la red local** para conectarse desde otro dispositivo. Elige la dirección que allí se muestra o escanea su QR visible. Mantenga disponibles tanto el nombre local como la IP numérica: la resolución del nombre depende del cliente y la red.

### Emparejamiento y permisos

Escanea el QR que muestra la placa para emparejar un teléfono, o escribe la **Clave de acceso remoto** que aparece junto al estado en el navegador de un ordenador. En ambos casos, el dispositivo recibe control del hardware y conserva la sesión. El QR sirve una vez y se renueva automáticamente; la clave permanece hasta que la reemplazas. Guárdala en privado: quien la conozca y esté en tu red puede controlar el hardware. Este acceso es independiente de la contraseña de administrador de Linux que necesitan las operaciones protegidas. **Desconectar** cierra la sesión de un dispositivo, pero solo **Nueva clave de acceso** impide que alguien que conoce la clave vuelva a conectarse y cierra todas las sesiones.

La web proporciona Panel de control, CPU, Unidades de cómputo, GPU, Laboratorio de voltaje, Ventiladores, Rendimiento, Caja negra y Configuración. El rendimiento incluye CPU, GPU, memoria, disco, red e historiales de sensores individuales. Los temas y el idioma se guardan por navegador.

### HTTPS en tu red local

El acceso LAN utiliza HTTPS. Cada instalación crea una autoridad certificadora local; Los navegadores pueden avisar hasta que su certificado público sea confiable en ese dispositivo. Compare la huella digital mostrada antes de confiar en ella. Con el acceso a LAN deshabilitado, solo la propia placa puede conectarse a través de loopback. La aplicación no abre puertos del enrutador ni configura un túnel público.

Los usuarios no necesitan Node.js: los paquetes envían los recursos web creados.

## Aplicación Android

La app Android utiliza el mismo diseño que la web móvil: Panel, CPU, unidades de cómputo, GPU, compatibilidad, memoria y swap, controladores y rendimiento. Inicia el acceso web en la BC-250, conecta el teléfono a la misma red y emparéjalo mediante el QR o la dirección mostrados. La app recuerda la sesión y comprueba el certificado de la placa. La ventana de escritorio puede permanecer cerrada.

Descarga el APK adjunto a la versión y permite su instalación cuando Android lo solicite. El APK solo instala el cliente del teléfono; prepara el acceso web en la BC-250 por separado siguiendo los pasos anteriores. Mantén ambos dispositivos en la misma red local. Si Android indica un conflicto de firmas con un APK de desarrollo, desinstala esa copia de desarrollo antes de instalar el APK de la versión publicada.

![Panel móvil y controles del hardware](../../assets/screenshots/mobile-interface.png)

## Plugin de Decky

![Decky Quick Access: GPU, voltajes, CPU y unidades de cómputo](../../assets/screenshots/decky-quick-access.png)

BC250 Quick Access es un panel opcional para el menú de acceso rápido del Modo Juego de Steam. Ofrece controles de GPU, Unidades de Cómputo, CPU, ventiladores y VRAM, perfiles de GPU y ventiladores por juego, y lecturas en vivo de async compute. La configuración avanzada se queda en la aplicación de escritorio.

Instálalo desde la sección **Decky** del Panel. También se instala Decky Loader si falta; nada más de la aplicación instala Decky. Consulta el [README del plugin](../../integrations/decky/bc250-quick-access/README.md) para más detalles.

## Informar de problemas

Las ventanas de error muestran un código de diagnóstico (por ejemplo, `BC250-UPSCALE-001`), un código de origen que identifica la función donde ocurrió el error (por ejemplo, `GPU-0142`) y el error sin procesar con su traza.

Usa **Reportar este problema** en la ventana de error, o **Ajustes › Diagnóstico › Enviar un informe**. El formulario se abre dentro de la aplicación con los códigos, el error sin procesar, las especificaciones del sistema y los errores recientes ya rellenados. Puedes revisarlo todo antes de enviarlo; las rutas de tu carpeta personal se sustituyen por `~`. Si el formulario no se puede enviar, se abre en el navegador con tus respuestas. El formulario también está [en la web](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

El informe adjunta además un diagnóstico del hardware, recopilado sin root en todas las distribuciones: kernel y cabeceras, módulos de sensores cargados y sus mensajes del kernel (NCT6687, amdgpu), lecturas de hwmon y `sensors`, líneas de GPU y de fallos del registro del kernel, cómo terminó el arranque anterior (apagado limpio o reinicio brusco), servicios, paquetes y el final del último registro de flujo de trabajo. Si el registro del kernel no es legible para tu usuario, el escritorio pide la contraseña una vez mediante polkit. Los informes demasiado grandes para el formulario se recortan automáticamente, empezando por las partes menos importantes; **Abrir en el navegador** sigue copiando el texto completo.

Para leer todo lo que adjunta un informe antes de enviarlo, abra **Configuración › Diagnóstico › Ver diagnóstico completo**: cada sección (kernel, arranque anterior, caja negra, sensores, GPU, servicios, configuración, paquetes, registros) se puede expandir, ordenar en pestañas, buscar y se puede copiar o guardar como un archivo. El terminal imprime lo mismo con `bc250-control-center-cli diagnose --full`.

**Configuración › Acerca de › Soporte › Errores conocidos** abre un manual sin conexión con guías que puedes buscar y un selector de módulos. Cada artículo utiliza tu distribución detectada. Incluye la solución como texto y comandos que puedes copiar, con notas para desarrolladores en una pestaña aparte. Los errores relacionados enlazan al artículo correspondiente. El manual nunca ejecuta comandos automáticamente.

Los problemas en GitHub también son bienvenidos. Incluye tu distribución, la versión del kernel y la salida de la terminal.

## Seguridad

El overclocking, desbloquear Unidades de Cómputo, cambiar el control de ventiladores o grabar una BIOS pueden dejar el sistema inestable, causar pérdida de datos o dañar la placa. Cambia una cosa cada vez y ten forma de revertirla. Las comprobaciones de la aplicación detectan errores comunes, pero no son una garantía.

## Créditos

Este proyecto se apoya en el trabajo de la comunidad de la BC-250. Los proyectos de abajo pertenecen a sus autores; la aplicación los integra mediante flujos revisados y fijados a una versión concreta. Las licencias y el alcance de cada integración están en los [avisos de terceros](../THIRD_PARTY_NOTICES.md).

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu): gobernador de la GPU
- [Oberon Governor](https://gitlab.com/mothenjoyer69/oberon-governor): gobernador alternativo
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) y [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): kernel y Mesa/RADV para GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): kernel y Mesa/RADV para Arch y CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): async compute en Bazzite 44, con parches de RADV también compilados para Arch, CachyOS y Fedora con kernel 7.2 o posterior

**Escalado**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) y [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): OptiScaler Client, FSR4 por juego
- [HelixSR](https://github.com/lonewolf0622/HelixSR): reconstrucción DLSS Model E en juegos con FSR 3.1

**CPU y Unidades de Cómputo**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): detección y ajuste de la CPU mediante la SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) y [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): desbloqueo de núcleos
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): estados de rendimiento de la CPU mediante ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): guía de la comunidad sobre refrigeración, firmware y diagnóstico
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) y [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): Unidades de Cómputo

**Sensores, memoria y ventiladores**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): telemetría de los reguladores de voltaje (VRM) y las fotos de la guía I2C
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): temperatura de la GDDR6
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): tamaño de la VRAM mediante CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): sensores NCT y PWM de los ventiladores
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, el demonio HDMI-CEC de Valve

**Firmware**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): BIOS P3.00 original y Chipset Menu
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI Shell y MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): copia del kit de actualización de ASRock (P2.00 y P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): logotipo de arranque personalizado

**Proyectos relacionados** (la aplicación no los usa; licencias según GitHub)
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms) y [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms) (GPL-2.0): temperaturas del VRM y de la memoria como módulos del kernel
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): suite de configuración para Bazzite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) y [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): investigación de la codificación de vídeo VCN y un driver abierto para Windows (sin licencia declarada; solo enlazados)

## Estructura del proyecto

```text
bc250-control-center/
├── src/bc250cc/              El núcleo, sin interfaz gráfica
│   ├── domain/               Reglas y límites de cada módulo (GPU, CPU, CU, ventiladores, firmware…)
│   ├── application/          Casos de uso que combinan esas reglas
│   ├── infrastructure/       Acceso al sistema: sensores, servicios, paquetes, GitHub
│   ├── platform/             Diferencias entre distribuciones y sistemas de arranque
│   └── shared/               Versión, rutas y contratos compartidos por todos los procesos
├── frontends/
│   ├── desktop/              Aplicación de escritorio en Qt
│   │   ├── pages/            Un archivo por módulo (panel, GPU, CPU, ventiladores, firmware…)
│   │   ├── components/       Piezas reutilizables de la interfaz
│   │   ├── onboarding/       Pantalla de bienvenida y tour guiado
│   │   ├── console/          Terminal integrada
│   │   ├── theme/            Temas, estilos, colores e iconos
│   │   └── i18n/             Traducciones a 30 idiomas
│   ├── tui/                  Interfaz de terminal: pantalla de curses, páginas y consola de operación
│   ├── web/                  Backend HTTPS, trabajadores de acción validados e interfaz de navegador
│   │   ├── app/              Cliente Kotlin Multiplatform para navegadores y Android
│   │   └── dist/             Activos compilados servidos por Python y enviados en paquetes
│   └── cli.py                Modo de línea de comandos
├── integrations/
│   ├── decky/                Plugin Decky Quick Access para el modo Juego
│   └── report-endpoint/      Punto final de Cloudflare para informes enviados por usuarios
├── privileged/               Lo que se ejecuta como root, aislado y revisado
│   ├── helpers/              Un ayudante por tarea privilegiada
│   ├── lib/                  Código compartido por esos ayudantes
│   └── policies/             Permisos de Polkit
├── packaging/                Paquetes .pkg.tar.zst, .rpm y .deb, y el PKGBUILD del AUR
├── scripts/
│   ├── entrypoints/          Lanzadores de escritorio, CLI, demonio y TUI
│   ├── development/          Utilidades de creación y desarrollo web
│   ├── system/               Flujos de trabajo de distribución y preparación del sistema.
│   └── qa/                   Controles de embalaje, integración y distribución.
├── assets/                   Iconos, capturas y galería web
├── docs/                     Documentación, avisos de terceros y traducciones de este README
└── tests/                    Verificaciones unitarias, de servicio, de escritorio, TUI, web y de embalaje.
```

Consulte [Arquitectura](../ARQUITECTURA_MVC.md) para conocer los límites de las capas y [Frontends](../../frontends/README.md) para conocer los puntos de entrada de la interfaz y los comandos de desarrollo.
