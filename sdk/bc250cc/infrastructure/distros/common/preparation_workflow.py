"""Cross-distribution BC250 preparation command orchestration.

This module only assembles shell text from reviewed repository adapters. It
does not execute commands, open terminals, elevate privileges or touch hardware.
"""

from __future__ import annotations

import shlex
from dataclasses import dataclass
from pathlib import Path

from bc250cc.application.preparation.component_engine import (
    preparation_plan,
    verification_shell,
)
from bc250cc.infrastructure import script_presentation
from bc250cc.infrastructure.distros.steamos.steamos_shell import (
    wrap_steamos_writable_command,
)
from bc250cc.infrastructure.gpu.governors.governor_conflicts import (
    CYAN_GOVERNOR,
    GOVERNOR_SPECS,
    OBERON_GOVERNOR,
)
from bc250cc.infrastructure.memory.memory_autoload import SHELL_DEFER_LOAD

BAZZITE_REBOOT_NOTICE_LINES = (
    "==========================================================================",
    "= REBOOT REQUIRED / REINICIO REQUERIDO / ТРЕБУЕТСЯ ПЕРЕЗАГРУЗКА",
    "=",
    "= EN: Restart the computer once to activate the new Bazzite deployment.",
    "=     After reboot, run ONLY 'NCT sensors and PWM' to finish setup.",
    "=",
    "= ES: Reinicia la computadora una vez para activar el nuevo deployment de Bazzite.",
    "=     Después del reinicio, ejecuta ÚNICAMENTE 'NCT sensors and PWM' para finalizar.",
    "=",
    "= RU: Перезагрузите компьютер один раз, чтобы активировать новое развёртывание Bazzite.",
    "=     После перезагрузки запустите ТОЛЬКО 'NCT sensors and PWM', чтобы завершить настройку.",
    "==========================================================================",
)


@dataclass(frozen=True)
class PreparationContext:
    repository: object
    os_repository: object
    selected_components: frozenset[str]
    selected_governor: str
    conflicts: tuple[dict, ...]
    disable_conflicts: bool
    include_pwm: bool
    paths: dict[str, str]
    tool_dir: Path
    cpu_destination: Path
    core_repository: str
    core_destination: Path
    core_script: Path
    cu_spec: dict
    prepare_cu_backend: str
    cpu_repository: str
    cpu_reviewed_revision: str
    cyan_directory: str
    steamos_fix_directory: str
    gddr6_repository: str = ''
    gddr6_destination: Path | None = None
    #: Components the inventory already found working before this run.
    already_present: frozenset[str] = frozenset()
    #: The boot-service tool prepared beside the temporary unlock, as part of
    #: the same ``core_unlock`` component. Empty when the caller predates it.
    core_persistent_repository: str = ''
    core_persistent_destination: Path | None = None


#: The persistent unlock's executable, at the root of its checkout.
CORE_UNLOCK_PERSISTENT_SCRIPT = 'bc250-core-unlock'


def core_unlock_persistent_commands(repo, repository_url: str, destination: Path, os_repo) -> list[str]:
    """Clone the pinned boot-service tool and secure its one executable.

    Part of the ``core_unlock`` component rather than a component of its own:
    the two tools serve one card, and a board prepared before this existed
    picks the second clone up the next time that component is prepared.
    """
    script = destination / CORE_UNLOCK_PERSISTENT_SCRIPT
    return [
        'echo "== Preparing the persistent core unlock (boot service) source =="',
        repo._hardware_source_checkout_command(repository_url, destination, os_repo),
        f'test -d {shlex.quote(str(destination / ".git"))} || '
        '{ echo "ERROR: core_unlock_bc250 is not a Git clone"; exit 36; }',
        f'test -f {shlex.quote(str(script))} || '
        '{ echo "ERROR: bc250-core-unlock is missing from core_unlock_bc250"; exit 36; }',
        # The helper refuses group- or world-writable code, which a desktop
        # umask of 0002 can leave behind after checkout.
        f'chmod 0755 {shlex.quote(str(script))}',
    ]


def secure_checkout_command(destination: Path, label: str, exit_code: int) -> str:
    """Drop group/other write from a reviewed checkout that root will load.

    A desktop umask of 0002 (the default on Ubuntu, Debian and Mint, where
    every user has a private group) leaves a fresh clone group-writable, and
    the privileged helpers rightly refuse group-writable code. Directories
    count too: the GDDR6 reader checks the bc250_smu package directory itself.
    """
    qdestination = shlex.quote(str(destination))
    return (
        f'chmod u+rwx,go+rx,go-w {qdestination}; '
        f'if [ -d {qdestination}/.git ]; then '
        'while IFS= read -r -d "" bc250_checkout_file; do '
        f'  bc250_checkout_path={qdestination}/$bc250_checkout_file; '
        '  [ -e "$bc250_checkout_path" ] || continue; '
        '  [ ! -L "$bc250_checkout_path" ] || '
        f'  {{ echo "ERROR: reviewed {label} file is a symbolic link: $bc250_checkout_file"; exit {exit_code}; }}; '
        '  [ -O "$bc250_checkout_path" ] || '
        f'  {{ echo "ERROR: reviewed {label} file is not owned by the desktop user: $bc250_checkout_file"; exit {exit_code}; }}; '
        '  chmod u+rwX,go+rX,go-w "$bc250_checkout_path"; '
        f'done < <(git -C {qdestination} ls-files -z); '
        f'find {qdestination} -xdev -path {qdestination}/.git -prune -o '
        '-type d -user "$(id -u)" -exec chmod go-w {} +; '
        'else '
        f'find {qdestination} -xdev -user "$(id -u)" '
        '-exec chmod u+rwX,go+rX,go-w {} +; '
        'fi'
    )


def secure_cpu_checkout_command(destination: Path) -> str:
    return secure_checkout_command(destination, 'bc250_smu_oc', 30)


def _immutable_commands(context: PreparationContext) -> list[str]:
    repo = context.repository
    os_repo = context.os_repository
    selected = context.selected_components
    cu_spec = context.cu_spec
    cu_destination = cu_spec['destination']
    cu_upstream_script = cu_spec['upstream_script']
    cu_script = cu_spec['script']
    commands = ['echo "== Preparing selected BC250 tools before the rpm-ostree reboot =="']
    if 'cpu_oc' in selected:
        commands.extend([
            repo._clone_or_update_commit_with_archive_command(
                context.cpu_repository,
                context.cpu_destination,
                context.cpu_reviewed_revision,
            ),
            secure_cpu_checkout_command(context.cpu_destination),
            f'test -f {shlex.quote(str(context.cpu_destination / "bc250_detect.py"))} || '
            '{ echo "ERROR: bc250_detect.py is missing"; exit 30; }',
        ])
    if 'core_unlock' in selected:
        commands.extend([
            'command -v git >/dev/null 2>&1 || { echo "ERROR: git is required to clone bc250-core-unlock"; exit 29; }',
            'echo "== Preparing official bc250-core-unlock source =="',
            repo._hardware_source_checkout_command(
                context.core_repository, context.core_destination, os_repo
            ),
            f'test -f {shlex.quote(str(context.core_script))} || '
            '{ echo "ERROR: bc250-unlock-cores.py is missing"; exit 36; }',
            f'chmod 0755 {shlex.quote(str(context.core_script))}',
        ])
        if context.core_persistent_destination is not None:
            commands.extend(core_unlock_persistent_commands(
                repo, context.core_persistent_repository,
                context.core_persistent_destination, os_repo,
            ))
    if 'cu_manager' in selected or 'umr' in selected:
        commands.extend([
            repo._clone_or_update_commit_with_archive_command(
                cu_spec['repository'], cu_destination, cu_spec['reviewed_commit']
            ),
            f'test -x {shlex.quote(str(cu_upstream_script))} || '
            '{ echo "ERROR: upstream 40CU manager script is missing"; exit 31; }',
            *([context.prepare_cu_backend] if context.prepare_cu_backend else []),
            f'chmod 0755 {shlex.quote(str(cu_script))}',
            f'test -x {shlex.quote(str(cu_script))} || '
            '{ echo "ERROR: 40CU runtime backend is missing"; exit 31; }',
        ])
        if not context.prepare_cu_backend:
            # Both the CU-manager and standalone UMR routes advertise a
            # usable Compute Units preparation. Immutable generic systems
            # therefore promote the reviewed manager in either case.
            commands.append(repo._generic_cu_privileged_backend_stage_command(cu_script))
    commands.append(repo._accept_reboot_required(
        os_repo.prepare_dependencies_command(
            'runtime', cu_manager_script=str(cu_script)
        ),
        'The Bazzite deployment was staged successfully. Reboot once to activate the host packages.',
    ))
    if 'umr' in selected:
        # Immutable preparation does not pass through _mutable_umr_commands.
        # Layer UMR explicitly, otherwise a Bazzite clean install prepares the
        # CU checkout but never installs the ``umr`` executable it requires.
        commands.append(repo._accept_reboot_required(
            os_repo.install_umr_command(str(cu_script)),
            'UMR was staged in the Bazzite deployment. Reboot once to activate it.',
        ))
    if 'governor' in selected:
        if context.selected_governor == OBERON_GOVERNOR:
            commands.append(repo._oberon_install_command(os_repo))
        else:
            commands.append(repo._accept_reboot_required(
                os_repo.prepare_dependencies_command('governor'),
                'The Cyan governor was staged for the next Bazzite deployment.',
            ))
    return commands


def _mutable_commands(context: PreparationContext) -> list[str]:
    os_repo = context.os_repository
    selected = context.selected_components
    sensor_only = selected == {'runtime', 'board_sensors'} and 'runtime' in context.already_present
    commands = [
        (
            'echo "== Runtime already verified; preparing only the board sensors =="'
            if sensor_only else os_repo.prepare_dependencies_command('runtime')
        ),
        'command -v git >/dev/null 2>&1 || '
        '{ echo "ERROR: git is unavailable after dependency preparation"; exit 29; }',
    ]
    commands.extend(_mutable_governor_commands(context))
    commands.extend(_mutable_source_commands(context))
    commands.extend(_mutable_umr_commands(context))
    commands.extend(_steamos_user_space_commands(context))
    selected_binary = str(GOVERNOR_SPECS[context.selected_governor]['binary'])
    if context.selected_governor != CYAN_GOVERNOR and 'governor' in selected:
        commands.append(
            f'command -v {shlex.quote(selected_binary)} >/dev/null 2>&1 || '
            f'{{ echo "ERROR: {selected_binary} is unavailable after governor installation"; exit 33; }}'
        )
    return commands


def _mutable_governor_commands(context: PreparationContext) -> list[str]:
    if 'governor' not in context.selected_components:
        return []
    repo = context.repository
    os_repo = context.os_repository
    command = (
        wrap_steamos_writable_command(
            repo._oberon_install_command(os_repo), family=os_repo.info.family
        )
        if context.selected_governor == OBERON_GOVERNOR
        else os_repo.prepare_dependencies_command('governor')
    )
    commands = [command]
    if context.selected_governor == CYAN_GOVERNOR:
        commands.extend([
            repo._cyan_upstream_runtime_command(os_repo),
            repo._cyan_runtime_verification_command(),
        ])
    return commands


def _mutable_source_commands(context: PreparationContext) -> list[str]:
    repo = context.repository
    os_repo = context.os_repository
    selected = context.selected_components
    cu_spec = context.cu_spec
    cu_destination = cu_spec['destination']
    cu_upstream_script = cu_spec['upstream_script']
    cu_script = cu_spec['script']
    commands = []
    if 'cpu_oc' in selected:
        commands.extend([
            'echo "== Preparing bc250_smu_oc source =="',
            repo._hardware_source_checkout_command(
                context.cpu_repository, context.cpu_destination, os_repo
            ),
            # Runtime detector artifacts are untracked and may have been
            # created by an older privileged workflow. Secure the reviewed
            # Git files without trying to chmod those unrelated artifacts.
            secure_cpu_checkout_command(context.cpu_destination),
            f'test -f {shlex.quote(str(context.cpu_destination / "bc250_detect.py"))} || '
            '{ echo "ERROR: bc250_detect.py is missing"; exit 30; }',
        ])
    if 'core_unlock' in selected:
        commands.extend([
            'echo "== Preparing official bc250-core-unlock source =="',
            repo._hardware_source_checkout_command(
                context.core_repository, context.core_destination, os_repo
            ),
            f'test -d {shlex.quote(str(context.core_destination / ".git"))} || '
            '{ echo "ERROR: bc250-core-unlock is not a Git clone"; exit 36; }',
            f'test -f {shlex.quote(str(context.core_script))} || '
            '{ echo "ERROR: bc250-unlock-cores.py is missing"; exit 36; }',
            f'chmod 0755 {shlex.quote(str(context.core_script))}',
        ])
        if context.core_persistent_destination is not None:
            commands.extend(core_unlock_persistent_commands(
                repo, context.core_persistent_repository,
                context.core_persistent_destination, os_repo,
            ))
    if 'gddr6_temp' in selected and context.gddr6_destination is not None:
        commands.extend([
            'echo "== Preparing reviewed GDDR6 memory-temperature source =="',
            repo._hardware_source_checkout_command(
                context.gddr6_repository, context.gddr6_destination, os_repo
            ),
            f'test -d {shlex.quote(str(context.gddr6_destination / ".git"))} || '
            '{ echo "ERROR: bc250-memory-temperature is not a Git clone"; exit 37; }',
            # The privileged reader imports this package directly, and refuses
            # it unless every file belongs to the desktop user and is not
            # group-writable.
            secure_checkout_command(
                context.gddr6_destination, 'bc250-memory-temperature', 37
            ),
            f'test -d {shlex.quote(str(context.gddr6_destination / "bc250_smu"))} || '
            '{ echo "ERROR: the reviewed bc250_smu package is missing"; exit 37; }',
            f'test -f {shlex.quote(str(context.gddr6_destination / "SMUPayload.bin"))} || '
            '{ echo "ERROR: SMUPayload.bin is missing"; exit 37; }',
            f'test -f {shlex.quote(str(context.gddr6_destination / "SMUPayload.symbols"))} || '
            '{ echo "ERROR: SMUPayload.symbols is missing"; exit 37; }',
        ])
    if 'cu_manager' in selected:
        commands.extend([
            'echo "== Preparing 40CU live manager =="',
            repo._hardware_source_checkout_command(
                cu_spec['repository'], cu_destination, os_repo
            ),
            f'test -x {shlex.quote(str(cu_upstream_script))} || '
            '{ echo "ERROR: upstream 40CU manager script is missing"; exit 31; }',
            *([context.prepare_cu_backend] if context.prepare_cu_backend else []),
            f'chmod 0755 {shlex.quote(str(cu_script))}',
            f'test -x {shlex.quote(str(cu_script))} || '
            '{ echo "ERROR: 40CU runtime backend is missing"; exit 31; }',
        ])
        if not context.prepare_cu_backend:
            # Generic systemd and OpenRC integrations both execute only the
            # reviewed root-owned manager, never the mutable checkout above.
            commands.append(repo._generic_cu_privileged_backend_stage_command(cu_script))
    return commands


def _mutable_umr_commands(context: PreparationContext) -> list[str]:
    if 'umr' not in context.selected_components:
        return []
    repo = context.repository
    os_repo = context.os_repository
    selected = context.selected_components
    cu_spec = context.cu_spec
    cu_destination = cu_spec['destination']
    cu_script = cu_spec['script']
    commands = []
    if 'umr' in selected:
        if 'cu_manager' not in selected:
            commands.extend([
                'echo "== Preparing 40CU backend required for UMR validation =="',
                repo._hardware_source_checkout_command(
                    cu_spec['repository'], cu_destination, os_repo
                ),
                *([context.prepare_cu_backend] if context.prepare_cu_backend else []),
            ])
        commands.extend([
            os_repo.install_umr_command(str(cu_script)),
            'command -v umr >/dev/null 2>&1 || '
            '{ echo "ERROR: UMR is still unavailable"; exit 32; }',
        ])
        if 'cu_manager' not in selected and os_repo.info.family != 'steamos':
            # The standalone UMR action is exposed from the Compute Units
            # page.  On a clean generic installation it must leave that page
            # usable, not merely install the register utility while keeping
            # the reviewed manager in the user's writable checkout.
            commands.append(
                repo._generic_cu_privileged_backend_stage_command(cu_script)
            )
    return commands


def _steamos_user_space_commands(context: PreparationContext) -> list[str]:
    if context.os_repository.info.family != 'steamos':
        return []
    repo = context.repository
    selected = context.selected_components
    cu_script = context.cu_spec['script']
    commands = []
    if 'umr' in selected:
        commands.append(repo._steamos_umr_database_repair_command())
    if 'cu_manager' in selected:
        # Staging writes to /usr/libexec on SteamOS. Keep this operation inside
        # the same guarded writable-root window as the other privileged steps;
        # otherwise SteamOS remounts /usr read-only between components.
        commands.append(wrap_steamos_writable_command(
            repo._steamos_cu_privileged_backend_stage_command(cu_script),
            family='steamos',
        ))
        commands.append(wrap_steamos_writable_command(
            repo._steamos_cu_service_backend_update_command(cu_script),
            family='steamos',
        ))
    if {'umr', 'cu_manager'} <= selected:
        commands.append(repo._steamos_cu_status_probe_command(cu_script))
    return commands


def _presence_notes(selected: frozenset[str], present: frozenset[str]) -> list[str]:
    """Say up front what is already there and what this run will add.

    A board set up by hand or by another toolkit looked, from the output
    alone, as if everything was being installed again. Every step still runs,
    because each one checks its own state and leaves a working tool in place;
    this only tells the person which ones will.
    """
    kept = sorted(key for key in selected if key in present)
    added = sorted(key for key in selected if key not in present)
    notes = []
    if kept:
        notes.append(script_presentation.note(
            'Already present (checked and kept): ' + ', '.join(kept)
        ))
    if added:
        notes.append(script_presentation.note('To prepare now: ' + ', '.join(added)))
    return notes


def _board_sensor_commands(family: str) -> list[str]:
    """Use the reviewed installers; never build DKMS into immutable hosts."""
    from bc250cc.infrastructure.accessories import _dkms, vram_sensor, vrm_sensor

    if family == 'bazzite':
        # Immutable Bazzite never runs DKMS or modifies /usr/lib/modules; build
        # reviewed drivers per kernel under /var/lib/bc250-control-center just
        # like platform/distros/bazzite/prepare-fan-pwm.sh.
        from bc250cc.infrastructure.memory import memory_autoload

        vrm_cmd = _dkms.bazzite_install_command(
            vrm_sensor.DRIVER,
            board_name_path=vrm_sensor.BOARD_NAME_PATH,
            bios_version_path=vrm_sensor.BIOS_VERSION_PATH,
            hwmon_root=vrm_sensor.HWMON_ROOT,
            persist=True,
        )
        vram_cmd = _dkms.bazzite_install_command(
            vram_sensor.DRIVER,
            board_name_path=vram_sensor.BOARD_NAME_PATH,
            bios_version_path=vram_sensor.BIOS_VERSION_PATH,
            hwmon_root=vram_sensor.HWMON_ROOT,
            defer_load=memory_autoload.SHELL_DEFER_LOAD,
        )
        return [
            'if [ "${BC250_REBOOT_REQUIRED:-0}" = 1 ] && { ! command -v git >/dev/null 2>&1 || ! command -v make >/dev/null 2>&1 || { ! command -v gcc >/dev/null 2>&1 && ! command -v clang >/dev/null 2>&1; }; }; then',
            '  echo "PENDING: power and VRAM kernel sensors will be built after the Bazzite reboot activates the staged build tools."',
            'else',
            '  echo "== Preparing the power sensor (Bazzite per-kernel build) =="',
            '  (\n' + vrm_cmd + '\n  )',
            '  echo "== Power sensor preparation finished. Checking VRAM support =="',
            '  bc250_sensor_bios="$(tr "[:upper:]" "[:lower:]" < /sys/class/dmi/id/bios_version 2>/dev/null || true)"',
            (
                '  if [ "$bc250_sensor_bios" = p3.0 ] || [ "$bc250_sensor_bios" = p3.00 ]; then\n'
                '    echo "== Preparing the VRAM temperature sensor (Bazzite per-kernel build) =="\n'
                '    (\n'
                + vram_cmd
                + '\n    )\n'
                '  else\n'
                '    echo "SKIPPED: power readings are prepared; GDDR6 temperature needs the reviewed P3.00 BIOS."\n'
                '  fi'
            ),
            'fi',
        ]
    if family not in _dkms.FAMILIES:
        # Immutable hosts may already ship the drivers with their kernel.
        # Loading an existing module is supported without replacing the kernel
        # or trying to build DKMS into the read-only deployment.
        return [
            'echo "== Power and VRAM kernel sensors =="',
            '[ "$(cat /sys/class/dmi/id/board_name 2>/dev/null)" = "AMD BC-250" ] || '
            '{ echo "ERROR: power and VRAM drivers are supported only on an AMD BC-250."; exit 64; }',
            'bc250_sensor_bios="$(tr "[:upper:]" "[:lower:]" < /sys/class/dmi/id/bios_version 2>/dev/null || true)"',
            'bc250_sensors_missing=0',
            SHELL_DEFER_LOAD,
            'bc250_sensors=(bc250_vrm)',
            'if [ "$bc250_sensor_bios" = p3.0 ] || [ "$bc250_sensor_bios" = p3.00 ]; then '
            'bc250_sensors+=(bc250_memory); else '
            'echo "SKIPPED: power readings can be prepared, but GDDR6 temperature needs BIOS P3.00."; fi',
            'if [[ " ${bc250_sensors[*]} " == *" bc250_memory "* ]] && '
            'command -v systemctl >/dev/null 2>&1 && systemctl is-active --quiet bc250-memory.service; then '
            'echo "ERROR: bc250-memory.service is reading the SMU. Stop the external GDDR6 collector before using the kernel driver."; exit 68; fi',
            'for bc250_sensor in "${bc250_sensors[@]}"; do '
            'if [ "$bc250_sensor" = bc250_memory ] && $bc250_defer_load && '
            'command -v modinfo >/dev/null 2>&1 && modinfo "$bc250_sensor" >/dev/null 2>&1; then '
            'echo "Detected bc250_memory for on-demand use."; continue; fi; '
            'if [ ! -d "/sys/module/$bc250_sensor" ] && command -v modinfo >/dev/null 2>&1 && '
            'modinfo "$bc250_sensor" >/dev/null 2>&1; then '
            'if [ "$bc250_sensor" = bc250_vrm ] && command -v systemctl >/dev/null 2>&1 && '
            'systemctl is-active --quiet apu-telemetry.service; then '
            'echo "PENDING: stop the external telemetry service before loading bc250_vrm."; '
            'else sudo modprobe "$bc250_sensor" || echo "WARNING: could not load $bc250_sensor."; fi; fi; '
            'if [ -d "/sys/module/$bc250_sensor" ]; then '
            'echo "Detected kernel driver: $bc250_sensor"; '
            'else echo "NOT INSTALLED: $bc250_sensor; use a compatible kernel or the sensor guide. No kernel driver was installed."; '
            'bc250_sensors_missing=1; fi; done',
            '[ "$bc250_sensors_missing" = 0 ] || { echo "ERROR: one or more requested sensor drivers remain unavailable."; exit 67; }',
        ]
    return [
        'echo "== Preparing the power sensor =="',
        '(\n' + vrm_sensor.install_command(family) + '\n)',
        'echo "== Power sensor preparation finished. Checking VRAM support =="',
        'bc250_sensor_bios="$(tr "[:upper:]" "[:lower:]" < /sys/class/dmi/id/bios_version 2>/dev/null || true)"',
        (
            'if [ "$bc250_sensor_bios" = p3.0 ] || [ "$bc250_sensor_bios" = p3.00 ]; then\n'
            '  echo "== Preparing the VRAM temperature sensor =="\n'
            '  (\n'
            + vram_sensor.install_command(family)
            + '\n  )\n'
            'else\n'
            '  echo "SKIPPED: power readings are prepared; GDDR6 temperature needs the reviewed P3.00 BIOS."\n'
            'fi'
        ),
    ]


def build_preparation_command(context: PreparationContext) -> str:
    repo = context.repository
    os_repo = context.os_repository
    selected = context.selected_components
    cu_script = context.cu_spec['script']
    commands = [
        'set -Eeuo pipefail',
        'export LC_ALL=C LANG=C',
        'if command -v flock >/dev/null 2>&1; then exec 9>"${XDG_RUNTIME_DIR:-/tmp}/bc250-control-center-$(id -u).lock"; flock -n 9 || { echo "ERROR: another BC250 system preparation is already running"; exit 40; }; fi',
        'BC250_REBOOT_REQUIRED=0',
        'export BC250_CREDITS_MARK="${XDG_RUNTIME_DIR:-/tmp}/bc250-credits-$$"',
        'rm -f "$BC250_CREDITS_MARK"; trap \'rm -f "$BC250_CREDITS_MARK"\' EXIT',
        f'mkdir -p {shlex.quote(str(context.tool_dir))}',
        # A framed header with the detected system and the plan, so the user
        # can see what is about to happen instead of watching raw tool output
        # scroll past with no context.
        script_presentation.banner(
            'BC-250 Control Center - Prepare dependencies',
            f'{os_repo.info.label} - {os_repo.info.family}',
        ),
        script_presentation.note(
            'Components: ' + ', '.join(sorted(selected))
        ),
        script_presentation.note(
            'Plan: ' + ', '.join(
                item['component']
                for item in preparation_plan(selected, os_repo.info.family)
            )
        ),
        *_presence_notes(selected, context.already_present),
        script_presentation.progress_note(
            'Downloads and builds can take several minutes; this is normal.'
        ),
    ]
    if context.disable_conflicts and context.conflicts:
        commands.append(repo._comando_desactivar_gobernadores_incompatibles(
            context.conflicts
        ))
    if 'cpu_oc' in selected:
        stress = os_repo.prepare_dependencies_command('stress')
        commands.append(
            repo._accept_reboot_required(
                stress,
                'The CPU stress dependency is staged for the next deployment.',
            )
            if os_repo.info.family == 'bazzite'
            else stress
        )
    commands.extend(
        _immutable_commands(context)
        if os_repo.info.family == 'bazzite'
        else _mutable_commands(context)
    )
    if (
        os_repo.info.family == 'bazzite'
        and context.selected_governor == CYAN_GOVERNOR
        and 'governor' in selected
    ):
        commands.append(repo._cyan_upstream_runtime_command(os_repo))
        binary = str(GOVERNOR_SPECS[context.selected_governor]['binary'])
        managed = f'/usr/local/bin/{binary}'
        commands.append(
            f'test -x {shlex.quote(managed)} || '
            f'{{ echo "ERROR: {managed} is unavailable after the verified Cyan runtime installation"; exit 33; }}'
        )
        commands.append(repo._cyan_runtime_verification_command())
    if context.include_pwm:
        pwm_builder = getattr(repo, '_comando_preparar_nct6687_control_pwm', None)
        if not callable(pwm_builder):
            raise RuntimeError(
                'The integrated nct6687 preparation workflow is unavailable.'
            )
        pwm_command = wrap_steamos_writable_command(
            pwm_builder(), family=os_repo.info.family
        )
        if os_repo.info.family == 'bazzite':
            # Kernel headers and the compiler toolchain are layered into the deployment
            # above.  They do not exist in the currently booted deployment, so
            # a clean Bazzite installation must not try to build a module until
            # the required one-time reboot has activated them.
            commands.append(
                'if [ "$BC250_REBOOT_REQUIRED" = "1" ]; then '
                'echo "PENDING: fan PWM preparation will run after the Bazzite reboot activates the build dependencies."; '
                'else echo "== Automatic setup: preparing CPU sensors and fan PWM =="; '
                + pwm_command
                + '; fi'
            )
        else:
            commands.extend([
                'echo "== Automatic setup: preparing CPU sensors and fan PWM =="',
                pwm_command,
            ])
    if 'board_sensors' in selected:
        sensor_commands = _board_sensor_commands(os_repo.info.family)
        if os_repo.info.family == 'bazzite' and selected != {'runtime', 'board_sensors'}:
            # Kernel headers and compiler tools are layered into the pending
            # rpm-ostree deployment above, so wait for the reboot before
            # compiling bc250_vrm and bc250_memory.
            sensor_subshell = repo._join_shell_commands(sensor_commands)
            commands.append(
                'if [ "$BC250_REBOOT_REQUIRED" = "1" ]; then '
                'echo "PENDING: power and VRAM kernel sensors will be built after the Bazzite reboot activates kernel-devel."; '
                'else bc250_sensor_status=0; set +e; (\n'
                + sensor_subshell
                + '\n); bc250_sensor_status=$?; set -e; '
                'if [ "$bc250_sensor_status" -eq 67 ]; then '
                'echo "SKIPPED: matching kernel-devel is not active on this Bazzite kernel yet; re-run sensor preparation after updating or rebooting."; '
                'elif [ "$bc250_sensor_status" -ne 0 ]; then '
                'echo "WARNING: the optional power/VRAM sensors were not prepared (code $bc250_sensor_status); '
                'everything else finished. Fix the message above and press Prepare again for the sensors only."; fi; fi'
            )
        else:
            commands.extend(sensor_commands)
    verification = verification_shell(
        selected,
        governor_binary=str(GOVERNOR_SPECS[context.selected_governor]['binary']),
        cpu_oc_script=context.cpu_destination / 'bc250_detect.py',
        core_unlock_script=context.core_script,
        cu_manager_script=cu_script,
    )
    report_lines = (
        f"Tools: {context.tool_dir}",
        f"Config: {context.paths.get('config', '')}",
        f"Profiles: {context.paths.get('perfiles', '')}",
        f"History: {context.paths.get('historial', '')}",
        f"CPU OC repo: {context.cpu_destination}",
        f"Cyan SMU repo: {context.tool_dir / context.cyan_directory}",
        f"CPU core unlock repo: {context.core_destination}",
        f"40CU repo: {context.cu_spec['destination']}",
    )
    commands.extend([
        'echo',
        'echo "== BC250 dependency verification =="',
        'if [ "$BC250_REBOOT_REQUIRED" = "1" ]; then echo "PENDING: host packages will be verified after reboot."; else '
        + repo._join_shell_commands(verification) + '; fi',
        *(f"printf '%s\\n' {shlex.quote(line)}" for line in report_lines),
    ])
    if os_repo.info.family == 'steamos':
        commands.append(
            f"printf '%s\\n' "
            f"{shlex.quote(f'SteamOS fixes repo: {context.tool_dir / context.steamos_fix_directory}') }"
        )
    if os_repo.info.family == 'bazzite':
        reboot_notice = "printf '%s\\n' " + " ".join(
            shlex.quote(line) for line in BAZZITE_REBOOT_NOTICE_LINES
        )
        commands.append(
            'if [ "$BC250_REBOOT_REQUIRED" = "1" ]; then '
            + reboot_notice
            + '; '
            'else echo "== Finished successfully =="; fi'
        )
    else:
        commands.append(
            'if [ "$BC250_REBOOT_REQUIRED" = "1" ] || [ "${BC250_PWM_DEFERRED:-0}" = "1" ]; then echo "== Finished: reboot required =="; else echo "== Finished successfully =="; fi'
        )
    return repo._join_shell_commands(commands)
