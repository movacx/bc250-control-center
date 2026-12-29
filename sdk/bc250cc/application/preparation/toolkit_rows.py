"""The SteamOS providers' rows: what each is called, what it offers and what its state says.

Qt-free: the desktop draws these as cards and the terminal as rows.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from bc250cc.infrastructure.distros.steamos.steamos_real_toolkit import (
    COMBINED_GLIBC_REASON as COMBINED_GLIBC_REASON,
)
from bc250cc.infrastructure.distros.steamos.steamos_real_toolkit import (
    COMBINED_NATIVE_ROUTE as COMBINED_NATIVE_ROUTE,
)
from bc250cc.infrastructure.distros.steamos.steamos_real_toolkit_recovery import (
    RECOVERY_REMOVE as RECOVERY_REMOVE,
)

from .steamos_providers import protected_actions

REAL_TOOLKIT_SCOPE = 'SteamOS · rpf16rj'
ALTERNATIVE_SCOPE = 'SteamOS · keyboardspecialist'
NATIVE_SCOPE = 'SteamOS · BC250 Control Center'

LABELS = {
    'verify': ('Verify the installed setup', 'Verificar la instalación'),
    'acpi-install': ('Install ACPI fix', 'Instalar corrección ACPI'),
    'acpi-revert': ('Remove ACPI fix', 'Quitar corrección ACPI'),
    'keyring': ('Repair package signing keys', 'Reparar claves de paquetes'),
    'combined-install': ('Install combined display, audio and graphics fixes', 'Instalar correcciones de pantalla, audio y gráficos'),
    'combined-revert': ('Revert combined graphics fix', 'Revertir correcciones de gráficos'),
    'proton-install': ('Install or update FSR4 Proton variants', 'Instalar o actualizar variantes de Proton FSR4'),
    'proton-revert': ('Remove FSR4 Proton', 'Quitar Proton FSR4'),
    'video-install': ('Install VA-API video driver', 'Instalar driver de vídeo VA-API'),
    'video-revert': ('Remove VA-API video driver', 'Quitar driver de vídeo VA-API'),
    'ac3-install': ('Install Dolby Digital AC-3 audio', 'Instalar audio Dolby Digital AC-3'),
    'ac3-revert': ('Remove Dolby Digital AC-3 audio', 'Quitar audio Dolby Digital AC-3'),
    'dual-install': ('Install dual-output audio', 'Instalar audio con salida doble'),
    'dual-revert': ('Remove dual-output audio', 'Quitar audio con salida doble'),
    'cec-setup': ('Set up television and receiver control', 'Configurar control del televisor y receptor'),
    'cec-status': ('Check HDMI-CEC configuration', 'Verificar configuración HDMI-CEC'),
    'cec-wake-install': ('Wake the TV at session start', 'Encender el televisor al iniciar sesión'),
    'cec-wake-remove': ('Remove TV wake automation', 'Quitar encendido automático del televisor'),
    'cec-poweroff-install': ('Standby TV at console power-off', 'Apagar televisor al apagar la consola'),
    'cec-poweroff-remove': ('Remove TV power-off automation', 'Quitar apagado automático del televisor'),
    'cec-clear-overrides': ('Restore Steam HDMI-CEC toggles', 'Restaurar opciones HDMI-CEC de Steam'),
    'cec-install': ('Install link retrain', 'Instalar reentrenamiento del enlace'),
    'cec-remove': ('Remove link retrain', 'Quitar reentrenamiento del enlace'),
    'cec-retrain-status': ('Check link retrain', 'Comprobar reentrenamiento del enlace'),
    'recovery-remove': ('Remove', 'Quitar'),
    'recovery-status': ('Check status', 'Comprobar estado'),
    'recovery-toggle': ('Show or hide the boot menu', 'Mostrar u ocultar el menú de arranque'),
    'recovery-timeout': ('Boot menu wait time', 'Tiempo de espera del menú de arranque'),
    'aic8800-install': ('Install', 'Instalar'),
    'aic8800-legacy-install': ('Install for the older chip (MCU1)', 'Instalar para el chip antiguo (MCU1)'),
    'aic8800-remove': ('Remove', 'Quitar'),
    'aic8800-status': ('Check status', 'Comprobar estado'),
    'be200-install': ('Install', 'Instalar'),
    'be200-remove': ('Remove', 'Quitar'),
    'be200-status': ('Check status', 'Comprobar estado'),
    'dualsense-install': ('Install', 'Instalar'),
    'dualsense-remove': ('Remove', 'Quitar'),
    'dualsense-status': ('Check status', 'Comprobar estado'),
    'dualsense-chords-install': ('Install button combinations', 'Instalar combinaciones de botones'),
    'dualsense-chords-remove': ('Remove button combinations', 'Quitar combinaciones de botones'),
    'dualsense-chords-status': ('Check button combinations', 'Comprobar combinaciones de botones'),
    'xbox-adapter-install': ('Install', 'Instalar'),
    'xbox-adapter-remove': ('Remove', 'Quitar'),
    'xbox-adapter-status': ('Check status', 'Comprobar estado'),
    'put-back': ('Put back what the update removed', 'Reponer lo que quitó la actualización'),
    'openlinkhub-install': ('Install OpenLinkHub', 'Instalar OpenLinkHub'),
    'openlinkhub-revert': ('Remove OpenLinkHub', 'Quitar OpenLinkHub'),
}

# One component per row; secondary operations stay in the native More menu.
# The closed action registry below is preserved in full by the coverage test.
TOOLS = (
    ('toolkit', ('Toolkit management', 'Administración del toolkit'), ('Check the installed toolkit setup.', 'Comprueba la instalación del toolkit.'), ('verify', 'put-back')),
    ('system', ('ACPI power management', 'Gestión de energía · ACPI'), ('Install or remove the toolkit ACPI correction.', 'Instala o retira la corrección ACPI del toolkit.'), ('acpi-install', 'acpi-revert')),
    ('system', ('Boot recovery · GRUB', 'Recuperación de arranque · GRUB'), ('Remove recovery entries and adjust the boot menu. They are not installed from here: their boot script can be changed without administrator rights.', 'Retira las entradas de recuperación y ajusta el menú de arranque. No se instalan desde aquí: su script de arranque se puede cambiar sin permisos de administrador.'), ('recovery-remove', 'recovery-status', 'recovery-toggle', 'recovery-timeout')),
    ('system', ('Package signing keys', 'Claves de firma de paquetes'), ('Repair the SteamOS package keyring.', 'Repara el llavero de paquetes de SteamOS.'), ('keyring',)),
    ('graphics', ('Kernel and Mesa · GFX1013', 'Kernel y Mesa · GFX1013'), ('Select kernel patches, graphics, display and audio corrections.', 'Selecciona parches de kernel y correcciones de gráficos, pantalla y audio.'), ('combined-install', 'combined-revert')),
    ('graphics', ('Proton · FSR4', 'Proton · FSR4'), ('Manage the toolkit Proton variants for FSR4.', 'Gestiona las variantes de Proton del toolkit para FSR4.'), ('proton-install', 'proton-revert')),
    ('video', ('Hardware video · VA-API', 'Vídeo por hardware · VA-API'), ('Install or remove the toolkit video driver.', 'Instala o retira el controlador de vídeo del toolkit.'), ('video-install', 'video-revert')),
    ('audio', ('Dolby Digital · AC-3', 'Dolby Digital · AC-3'), ('Configure encoded surround audio over HDMI.', 'Configura audio envolvente codificado por HDMI.'), ('ac3-install', 'ac3-revert')),
    ('audio', ('Dual audio output', 'Salida de audio doble'), ('Install or remove the dual-output audio configuration.', 'Instala o retira la configuración de salida de audio doble.'), ('dual-install', 'dual-revert')),
    ('audio', ('Television control · HDMI-CEC', 'Control del televisor · HDMI-CEC'), ('Configure television control, wake and standby automation.', 'Configura el control del televisor y las automatizaciones de encendido y apagado.'), ('cec-setup', 'cec-status', 'cec-install', 'cec-remove', 'cec-retrain-status', 'cec-wake-install', 'cec-wake-remove', 'cec-poweroff-install', 'cec-poweroff-remove', 'cec-clear-overrides')),
    ('drivers', ('AIC8800 · Wi-Fi / Bluetooth', 'AIC8800 · Wi-Fi / Bluetooth'), ('Select the driver for the connected AIC8800 adapter.', 'Selecciona el controlador del adaptador AIC8800 conectado.'), ('aic8800-install', 'aic8800-legacy-install', 'aic8800-remove', 'aic8800-status')),
    ('drivers', ('Intel BE200', 'Intel BE200'), ('Manage Wi-Fi firmware for Intel BE200.', 'Gestiona el firmware Wi-Fi de Intel BE200.'), ('be200-install', 'be200-remove', 'be200-status')),
    ('drivers', ('DualSense', 'DualSense'), ('Configure the controller bridge and button combinations.', 'Configura el puente del mando y sus combinaciones de botones.'), ('dualsense-install', 'dualsense-chords-install', 'dualsense-remove', 'dualsense-chords-remove', 'dualsense-status', 'dualsense-chords-status')),
    ('drivers', ('Xbox wireless adapter', 'Adaptador inalámbrico Xbox'), ('Manage the wireless receiver driver.', 'Gestiona el controlador del receptor inalámbrico.'), ('xbox-adapter-install', 'xbox-adapter-remove', 'xbox-adapter-status')),
    ('drivers', ('OpenLinkHub', 'OpenLinkHub'), ('Install or remove support for compatible accessories.', 'Instala o retira el soporte para accesorios compatibles.'), ('openlinkhub-install', 'openlinkhub-revert')),
)

ALTERNATIVE_TOOLS = (
    ('graphics', ('Kernel compatibility', 'Compatibilidad del kernel'), ('Prepare the reviewed kernel patch or restore the stock module.', 'Prepara el parche revisado de kernel o restaura el módulo original.'), ('kernel-install', 'kernel-status', 'kernel-rollback')),
    ('graphics', ('Mesa / RADV · GFX1013', 'Mesa / RADV · GFX1013'), ('Maintain the alternative graphics runtime and per-game FSR4 profile.', 'Gestiona el runtime gráfico alternativo y el perfil FSR4 por juego.'), ('graphics-install', 'graphics-status', 'graphics-uninstall-fsr4', 'graphics-uninstall')),
    ('graphics', ('BC-250 GE-Proton', 'BC-250 GE-Proton'), ('Maintain the compatibility tool installed by this provider.', 'Gestiona la herramienta de compatibilidad instalada por este proveedor.'), ('proton-install', 'proton-status', 'proton-uninstall')),
)


#: Its build takes Python from Valve's newest branch, made for a newer glibc
#: than the installed SteamOS has (R-6d239d09; upstream issue 57).
COMBINED_GLIBC_NOTE = (
    "On this SteamOS version the kernel part may stop while building, because the toolkit downloads build "
    "tools made for a newer system. Nothing is changed when that happens."
)
#: A hint only: nothing is started, and it is shown only where that route has the kernel.
COMBINED_OTHER_ROUTE = (
    "keyboardspecialist's Kernel compatibility supports this kernel and builds with this system's own tools. "
    "Use one of the two, not both."
)
AC3_NEEDS_COMBINED_NOTE = (
    "Needs the combined display, audio and graphics fixes first: install them from Kernel and Mesa and restart."
)
#: The combined fix replaces the same amdgpu module and RADV library.
FOREIGN_GRAPHICS_ACTIONS = frozenset({'combined-install', 'combined-revert'})
FOREIGN_GRAPHICS_NOTE = (
    "keyboardspecialist's kernel fix or Mesa / RADV is installed. Remove them first with its rows "
    "(Restore the stock module for the running kernel, then Remove Mesa / RADV), restart, and install this one."
)
NATIVE_OWNER_NOTE = (
    "BC250 Control Center already manages this component. Use its own controls to avoid conflicting changes."
)
TOOLKIT_RADV_NOTE = (
    "Needs this toolkit's own patched Mesa / RADV, which is not set up: install Kernel and Mesa · GFX1013 "
    "first. keyboardspecialist's Mesa does not count."
)
TOOLKIT_KERNEL_73_NOTE = (
    "SteamOS 3.10 Preview (kernel 7.3+) is blocked by Real Toolkit due to upstream 7.3 game stalls. "
    "Switch SteamOS to Beta (3.9, kernel 7.2), or use keyboardspecialist's Kernel compatibility row."
)
ORPHANED_RUNTIME_NOTE = (
    "Its files are still in the system partition, but its install record in /home is gone "
    "(a SteamOS factory reset erases /home only). Remove Mesa / RADV checks those files and removes them."
)
ALTERNATIVE_FOREIGN_ACTIONS = frozenset({
    'kernel-install', 'kernel-rollback', 'graphics-install',
    'graphics-uninstall', 'graphics-uninstall-fsr4', 'proton-install',
})
ALTERNATIVE_FOREIGN_NOTE = (
    "Real Toolkit's combined graphics fix is installed. Revert it first from Kernel and Mesa · GFX1013 "
    "(rpf16rj), restart, and then use this provider."
)
ALTERNATIVE_UNSUPPORTED_KERNEL_NOTE = (
    "The running SteamOS kernel is outside the reviewed patch series (6.16, 6.18, 7.2, 7.3)."
)
ALTERNATIVE_REBOOT_FIRST_NOTE = (
    "Restart SteamOS to activate the patched AMDGPU kernel module first, then install Mesa / RADV."
)
ALTERNATIVE_NEEDS_KERNEL_NOTE = (
    "Needs keyboardspecialist's patched AMDGPU kernel module first: install Kernel compatibility, "
    "restart, and then install Mesa / RADV."
)
ALTERNATIVE_NEEDS_RADV_NOTE = (
    "Needs keyboardspecialist's Mesa / RADV runtime first: install Kernel compatibility and Mesa / RADV "
    "before installing BC-250 GE-Proton."
)
#: Rows whose installation the toolkit probe can prove from files on disk.
_COMPONENT_EVIDENCE = {'acpi-install': 'acpi', 'video-install': 'video',
                       'dual-install': 'dual-audio', 'recovery-remove': 'recovery',
                       'aic8800-install': 'aic8800', 'be200-install': 'be200',
                       'dualsense-install': 'dualsense', 'xbox-adapter-install': 'xbox-adapter'}


def installed_status(key, state):
    """(status, tone) from what is on disk, or None when nothing proves either way."""
    if key in _COMPONENT_EVIDENCE:
        present = (state.get('components') or {}).get(_COMPONENT_EVIDENCE[key])
        if present is None:
            return None
        return ('Installed', 'blue') if present else ('Not installed', 'gray')
    if key == 'combined-install':
        graphics = state.get('graphics') or {}
        # Both halves: Mesa alone is what a kernel update leaves behind.
        if graphics.get('state') == 'configured' and graphics.get('kernel_override_installed') is not False:
            return 'Installed', 'blue'
        if graphics.get('state') == 'configured' or graphics.get('kernel_override_installed'):
            return 'Incomplete', 'orange'
        return ('Not installed', 'gray') if graphics else None
    if key == 'proton-install':
        proton = (state.get('proton') or {}).get('state')
        return {'installed': ('Installed', 'blue'), 'incomplete': ('Incomplete', 'orange'),
                'not-installed': ('Not installed', 'gray')}.get(proton)
    return None


@dataclass(frozen=True)
class ToolkitState:
    """What the probe's reading means for the rows."""

    protected: frozenset[str] = frozenset()
    blocked: frozenset[str] = frozenset()
    foreign: bool = False
    notes: Mapping[str, object] = field(default_factory=dict)


def toolkit_presentation(state: Mapping) -> ToolkitState:
    protected = frozenset(protected_actions(state.get('native_ownership')))
    # keyboardspecialist's kernel fix or Mesa: the privileged runtime refuses
    # the combined fix over them, so say it here instead of after the password.
    foreign = bool(state.get('foreign_graphics'))
    preview_73 = bool(state.get('kernel_73_preview'))
    # The toolkit's FSR4 Proton refuses to install without its own RADV.
    needs_radv = (state.get('proton') or {}).get('radv_ready') is False
    # AC-3 refuses without the combined fix's amdgpu, minutes into the run.
    needs_combined = (state.get('graphics') or {}).get('kernel_override_installed') is False
    blocked = (protected | (FOREIGN_GRAPHICS_ACTIONS if foreign else frozenset())
               | ({'combined-install'} if preview_73 else frozenset())
               | ({'proton-install'} if needs_radv else frozenset())
               | ({'ac3-install'} if needs_combined else frozenset()))
    notes = {key: NATIVE_OWNER_NOTE for key in protected}
    if foreign:
        notes['combined-install'] = FOREIGN_GRAPHICS_NOTE
    if not foreign and preview_73:
        notes['combined-install'] = TOOLKIT_KERNEL_73_NOTE
    elif not foreign and state.get('old_glibc'):
        notes['combined-install'] = (
            (COMBINED_GLIBC_NOTE, COMBINED_OTHER_ROUTE) if state.get('alternative_kernel') else COMBINED_GLIBC_NOTE
        )
    if needs_combined:
        notes['ac3-install'] = AC3_NEEDS_COMBINED_NOTE
    if needs_radv:
        notes['proton-install'] = TOOLKIT_RADV_NOTE
    return ToolkitState(protected, frozenset(blocked), foreign, notes)


@dataclass(frozen=True)
class AlternativeState:
    """Dynamic readiness, ownership conflicts and row notes for keyboardspecialist."""

    blocked: frozenset[str] = frozenset()
    foreign: bool = False
    notes: Mapping[str, object] = field(default_factory=dict)


def alternative_state_from_gfx(gfx_state: Mapping | None) -> dict[str, object]:
    """Normalize keyboardspecialist's kernel and RADV snapshot from gfx1013_compute."""
    gfx = dict(gfx_state or {})
    alt_graphics = gfx.get('steamos_alternative_graphics')
    base = dict(alt_graphics) if isinstance(alt_graphics, Mapping) else {}
    return {
        **base,
        'kernel': {
            'installed': bool(gfx.get('steamos_kernel_installed')),
            'ready': bool(gfx.get('steamos_kernel_ready')),
            'reboot_pending': bool(gfx.get('steamos_kernel_reboot_pending')),
        },
    }


def alternative_installed_status(
    key: str, alternative: Mapping, toolkit: Mapping | None = None
) -> tuple[str, str] | None:
    """(status, tone) for each keyboardspecialist row."""
    if key == 'kernel-install':
        kernel = dict(alternative.get('kernel') or {})
        if kernel.get('reboot_pending'):
            return 'Reboot required', 'orange'
        if kernel.get('ready'):
            return 'Installed', 'blue'
        if kernel.get('installed'):
            return 'Incomplete', 'orange'
        return 'Not installed', 'gray'
    if key == 'graphics-install':
        radv = dict(alternative.get('radv') or {})
        orphaned = bool(alternative.get('orphaned'))
        state = radv.get('state')
        if state == 'ready':
            return 'Installed', 'blue'
        if orphaned or state == 'invalid':
            return 'Incomplete', 'orange'
        if state == 'not-installed' or not state:
            return 'Not installed', 'gray'
        return 'Unknown', 'gray'
    if key == 'proton-install':
        tk = dict(toolkit or {})
        if 'alternative_proton' in tk:
            return ('Installed', 'blue') if tk.get('alternative_proton') else ('Not installed', 'gray')
        return None
    return None


def _alternative_has_foreign_graphics(alternative: Mapping, toolkit: Mapping | None) -> bool:
    tk = dict(toolkit or {})
    explicit = tk.get('alternative_foreign_graphics')
    if explicit is not None:
        return bool(explicit)
    kernel = dict(alternative.get('kernel') or {})
    if kernel.get('installed') or kernel.get('ready'):
        return False
    graphics = dict(tk.get('graphics') or {})
    return bool(
        graphics.get('state') in {'configured', 'incomplete'}
        or graphics.get('kernel_toolkit_marker')
    )


def toolkit_row_offered(head: str, state: Mapping, presented: ToolkitState) -> bool:
    if head not in presented.blocked:
        return True
    status = installed_status(head, state)
    return bool(status and status[0] != "Not installed")


def alternative_row_offered(head: str, alternative: Mapping, toolkit: Mapping, presented: AlternativeState) -> bool:
    """Keep existing installations manageable during a provider conflict."""
    status = alternative_installed_status(head, alternative, toolkit)
    if status and status[0] not in {"Not installed", "Unknown"}:
        return True
    if head == "graphics-install" and (alternative.get("fsr4") or {}).get("present"):
        return True
    if presented.foreign:
        return False
    if head == "kernel-install":
        return toolkit.get("alternative_kernel") is not False
    if head == "graphics-install":
        return bool((alternative.get("kernel") or {}).get("ready"))
    if head == "proton-install":
        return bool((alternative.get("radv") or {}).get("state") == "ready")
    return True


def alternative_presentation(
    alternative: Mapping, toolkit: Mapping | None = None
) -> AlternativeState:
    """Compute blocked actions and explanatory notes for keyboardspecialist."""
    tk = dict(toolkit or {})
    kernel = dict(alternative.get('kernel') or {})
    radv = dict(alternative.get('radv') or {})
    fsr4 = dict(alternative.get('fsr4') or {})
    orphaned = bool(alternative.get('orphaned'))
    foreign = _alternative_has_foreign_graphics(alternative, tk)

    blocked: set[str] = set()
    notes: dict[str, object] = {}
    if orphaned:
        notes['graphics-install'] = ORPHANED_RUNTIME_NOTE

    if foreign:
        blocked.update(ALTERNATIVE_FOREIGN_ACTIONS)
        notes['kernel-install'] = ALTERNATIVE_FOREIGN_NOTE
        if not orphaned:
            notes['graphics-install'] = ALTERNATIVE_FOREIGN_NOTE
        notes['proton-install'] = ALTERNATIVE_FOREIGN_NOTE
        return AlternativeState(frozenset(blocked), True, notes)

    if tk.get('alternative_kernel') is False:
        blocked.add('kernel-install')
        notes['kernel-install'] = ALTERNATIVE_UNSUPPORTED_KERNEL_NOTE
    if not kernel.get('installed') and not kernel.get('ready'):
        blocked.add('kernel-rollback')

    radv_ready = radv.get('state') == 'ready'
    radv_present = bool(radv.get('present') or radv.get('state') in {'ready', 'invalid'} or orphaned)
    fsr4_present = bool(fsr4.get('present') or fsr4.get('state') in {'ready', 'invalid'})

    if not kernel.get('ready'):
        blocked.add('graphics-install')
        if not orphaned:
            notes['graphics-install'] = (
                ALTERNATIVE_REBOOT_FIRST_NOTE
                if kernel.get('reboot_pending')
                else ALTERNATIVE_NEEDS_KERNEL_NOTE
            )
    if not radv_present:
        blocked.add('graphics-uninstall')
    if not fsr4_present:
        blocked.add('graphics-uninstall-fsr4')

    if not radv_ready:
        blocked.add('proton-install')
        notes['proton-install'] = ALTERNATIVE_NEEDS_RADV_NOTE
    if 'alternative_proton' in tk and not tk.get('alternative_proton'):
        blocked.add('proton-uninstall')

    return AlternativeState(frozenset(blocked), False, notes)


def primary_label(key: str) -> str:
    """The row's first button, in English (a catalog key)."""
    if key in {'proton-install', 'gpu-install', 'cpu-install', 'graphics-install', 'kernel-install'}:
        return 'Install / update'
    if key.endswith('-install') or key == 'decky-plugin-only':
        return 'Install'
    if key == 'recovery-remove':
        return 'Remove'
    if key == 'keyring':
        return 'Repair'
    return 'Configure'


def is_removal(key: str) -> bool:
    return 'revert' in key or '-remove' in key or 'uninstall' in key or key == 'kernel-rollback'


def reads_only(key: str) -> bool:
    return key == 'verify' or key.endswith('-status')
