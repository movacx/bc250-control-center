"""Power delivery readings through the kernel, without the I2C wires.

Hexxeh's bc250-vrm driver (Liam McLoughlin, GPL-2.0-or-later) reads the
board's voltage regulator (PMIC) through the SMBus master of the fan chip
(NCT6687), so since 1.1.0 it needs none of the I2C modification's wiring. It
publishes the 12 V input, both rails' voltage, current, power and the VRM
temperatures as an ordinary hwmon device, which the Dashboard already reads
(``vrm_telemetry_reader``). Built with ``_dkms``.

The fan chip's embedded controller has two equal register windows, port 0
(base) and port 1 (base + 4). Upstream takes port 0, and that is right: the
nct6687 fan driver reserves the port 0 range but drives port 1 (all its
accesses are at base + 4, + 5, + 6). 1.22.10's first build went by the
reservation, moved bc250-vrm to port 1 and so put both drivers on the same
registers without a shared lock: readings turned to one repeated word (797
everywhere), then the EC's SMBus master stopped answering (2026-11-21). So
bc250-vrm stays on port 0, and the fan driver's idle reservation of it no
longer stops it loading (it is noted, and not released on unload). Patched
after the source's checksum and checked. The fan driver is never touched.

What must not run beside it is the BC250-Telemetry service on the wired bus:
two masters paging the same regulator mix up each other's readings, so the
installer migrates its own service to hwmon before loading the driver. An
externally managed service is left alone and must be stopped first.
"""

from __future__ import annotations

import shlex
from dataclasses import replace
from pathlib import Path

from bc250cc.infrastructure.distros.steamos.steamos_shell import (
    wrap_steamos_writable_command,
)
from bc250cc.infrastructure.telemetry import apu_telemetry_service as telemetry

from . import _dkms

REPOSITORY = "https://github.com/Hexxeh/bc250-vrm-dkms"
AUTHOR = "Liam McLoughlin (Hexxeh)"
REVIEWED_REVISION = "67aea0d9416eec93ec058af3ff519e81af283950"
PACKAGE = "bc250-vrm"
VERSION = "1.1.0"
MODULE = "bc250_vrm"
HWMON_NAME = "bc250_vrm"
SOURCE_DIRECTORY = Path(f"/usr/src/{PACKAGE}-{VERSION}")

SOURCES = {
    "bc250_vrm_core.c": "42f04046ff91ba65157ea8b5542239a9e4ba0fbaedd1bf82ab50dcc638745286",
    "nct6687_smbus.c": "97e173681bbea5fdf7beb4dba70c82519aad46eef915e32d5f078d9d893b6499",
    "nct6687_smbus.h": "ef2c061be372c845a2efee7856c2b4847875fbd0c6de614c08420eeb00a04c17",
    "LICENSE": "edaef632cbb643e4e7a221717a6c441a4c1a7c918e6e4d56debc3d8739b233f6",
}

FAMILIES = _dkms.SENSOR_FAMILIES
BOARD_NAME_PATH = Path("/sys/class/dmi/id/board_name")
BIOS_VERSION_PATH = Path("/sys/class/dmi/id/bios_version")
HWMON_ROOT = Path("/sys/class/hwmon")
TELEMETRY_SERVICE = "apu-telemetry.service"

KBUILD = "obj-m += bc250_vrm.o\nbc250_vrm-y := bc250_vrm_core.o nct6687_smbus.o\n"

DRIVER = _dkms.Driver(
    title="Power delivery readings",
    package=PACKAGE,
    version=VERSION,
    module=MODULE,
    hwmon=HWMON_NAME,
    repository=REPOSITORY,
    revision=REVIEWED_REVISION,
    sources=SOURCES,
    kbuild=KBUILD,
    # The CPU VRM temperature: the one value every board reports at idle.
    reading=("temp1_input", 1000, "°C"),
    preflight=(
        f"if systemctl is-active --quiet {TELEMETRY_SERVICE} 2>/dev/null; then "
        "echo 'ERROR: the BC250-Telemetry service is running and reads the same regulator over the I2C "
        "modification. Two readers on one regulator mix up each other'\"'\"'s readings: remove the service "
        "in Settings › Telemetry, then press Install again.'; exit 68; fi",
    ),
    # Port 0, as upstream; only the fan driver's idle reservation of it is
    # made non-fatal, and released only if this driver took it.
    patches=(
        (
            "nct6687_smbus.c",
            r"s|^static u16 nct6687_ec_base = NCT6687_EC_BASE_DEFAULT;$|&\nstatic bool nct6687_ec_reserved = true;|",
            "static bool nct6687_ec_reserved = true;",
        ),
        (
            "nct6687_smbus.c",
            r"/failed to request EC port/{s|pr_err(\"nct6687_smbus: failed to request EC port 0x%04x\\n\"|"
            r"pr_info(\"nct6687_smbus: EC port 0x%04x is reserved by the fan driver, which uses the other port\\n\"|;"
            r"n;s|^\t\treturn -EBUSY;$|\t\tnct6687_ec_reserved = false;|}",
            "nct6687_ec_reserved = false;",
        ),
        (
            "nct6687_smbus.c",
            r"s|^\(\t*\)release_region(nct6687_ec_base, NCT6687_EC_PORT_LEN);$|\1if (nct6687_ec_reserved)\n\1\trelease_region(nct6687_ec_base, NCT6687_EC_PORT_LEN);|",
            "if (nct6687_ec_reserved)",
        ),
    ),
    silent_hint=(
        "The voltage regulator did not answer through the fan chip. Send a report from Support with "
        "these lines; the rest of the board is not affected."
    ),
    autoload=True,
)
DKMS_CONF = DRIVER.dkms_conf()


def cpu_vrm_celsius() -> float | None:
    """The CPU rail's temperature, or None when the regulator gave an impossible word."""
    reading = _dkms.hwmon_reading(HWMON_ROOT, HWMON_NAME, "temp1_input", 1000)
    return reading if reading is not None and 1.0 <= reading <= 150.0 else None


def _module_file() -> str:
    return _dkms.module_file(MODULE)


def inventory(family: str) -> dict:
    """Read-only state for the card and the power readings window."""
    family = str(family or "").strip().lower()
    board = _dkms.read(BOARD_NAME_PATH) == _dkms.BOARD_NAME
    reading = cpu_vrm_celsius()
    installed, build = _dkms.sensor_installation(DRIVER, family, SOURCE_DIRECTORY)
    external = board and not installed and reading is not None
    return {
        "supported": family in FAMILIES and board,
        "version": VERSION,
        "device": board,
        "reading": reading,
        "state": "managed-elsewhere" if external else _dkms.state(
            family=family, board=board, bios_ok=True,
            built_in=_dkms.built_into_kernel(_module_file()),
            installed=installed, reading=reading,
            current=_dkms.is_current(DRIVER, build, reading),
        ),
    }


def _installed_build() -> str:
    return _dkms.read(SOURCE_DIRECTORY / _dkms.BUILD_MARKER).split(" ")[0]



def _header_preflight(family: str) -> list[str]:
    # Validate the running Arch kernel before the optional telemetry upgrade
    # can install packages. Repeat the driver's own check later immediately
    # before DKMS installation, in case the system changed in between.
    header_preflight = []
    normalized = str(family or "").strip().lower()
    if normalized in _dkms.ARCH_FAMILIES or normalized == "steamos":
        setup = _dkms._package_setup_lines(normalized)
        boundary = next(i for i, line in enumerate(setup) if line.startswith('echo "Installing'))
        header_preflight = [
            'bc250_kernel="$(uname -r)"',
            'bc250_current="$(modinfo -F filename bc250_vrm 2>/dev/null || true)"',
            'if [ -z "$bc250_current" ] || [[ "$bc250_current" == */updates/* || "$bc250_current" == */extra/* ]]; then',
            *setup[:boundary],
            'fi',
        ]
    return header_preflight

def install_command(family: str) -> str:
    driver_script = _dkms.install_command(
        replace(DRIVER, preflight=()), family,
        board_name_path=BOARD_NAME_PATH, bios_version_path=BIOS_VERSION_PATH,
        hwmon_root=HWMON_ROOT,
    )
    unit = shlex.quote(str(telemetry.UNIT_PATH))
    marker = shlex.quote(telemetry.MARKER)
    binary = shlex.quote(str(telemetry.binary_path_for(family)))
    start = shlex.quote(telemetry._exec_start(telemetry.binary_path_for(family)))
    revision = shlex.quote(telemetry.REVISION_PREFIX + telemetry.APU_TELEMETRY_REVIEWED_COMMIT)
    # A subshell keeps the driver's staging cleanup separate from restoring
    # telemetry, including when a build, modprobe, or cancellation fails.
    # Only our own units are upgraded. Never replace an external service.
    update = telemetry._install(
        Path.home() / ".cache/bc250-control-center/bc250-telemetry", family, activate=False,
    )
    header_preflight = _header_preflight(family)
    command = "\n".join((
        "set -Eeuo pipefail",
        "bc250_restore_telemetry=0",
        "bc250_restore_reader() {",
        "  bc250_result=$?; trap - EXIT",
        "  if [ \"$bc250_restore_telemetry\" = 1 ]; then",
        "    sudo systemctl start apu-telemetry.service || { bc250_restart=$?; "
        "[ \"$bc250_result\" != 0 ] || bc250_result=$bc250_restart; }",
        "  fi",
        "  exit \"$bc250_result\"",
        "}",
        "trap bc250_restore_reader EXIT",
        f'[ "$(cat {shlex.quote(str(BOARD_NAME_PATH))} 2>/dev/null)" = {shlex.quote(_dkms.BOARD_NAME)} ] '
        "|| { echo 'ERROR: this is not an AMD BC-250 board; the driver only works there.'; exit 64; }",
        *header_preflight,
        "if systemctl is-active --quiet apu-telemetry.service 2>/dev/null; then bc250_restore_telemetry=1; fi",
        f"if grep -qxF {marker} {unit} 2>/dev/null; then",
        f"  if [ ! -x {binary} ] || ! grep -qxF {revision} {unit} || ! grep -qxF {start} {unit}; then",
        f"    {_dkms.telemetry_build_deps_command(family)}",
        "    (",
        update,
        "    )",
        "  fi",
        f"  if ! {{ grep -qxF {marker} {unit} && grep -qxF {revision} {unit} && grep -qxF {start} {unit}; }}; then",
        "    bc250_restore_telemetry=0; exit 68",
        "  fi",
        # A system-wide service.d drop-in makes "systemctl cat" succeed even
        # when the unit is absent. Only a real unit or effective command counts.
        f"elif [ \"$bc250_restore_telemetry\" = 1 ] || [ -e {unit} ] || "
        "systemctl cat apu-telemetry.service 2>/dev/null | grep -E '^ExecStart=.' >/dev/null; then",
        "  bc250_restore_telemetry=0",
        "  echo 'ERROR: Cannot verify apu-telemetry.service. Inspect its unit and overrides with systemctl cat apu-telemetry.service before retrying.'; exit 68",
        "fi",
        # A user drop-in can replace ExecStart even when our main unit is current.
        f"if [ -e {unit} ] && [ \"$(systemctl cat apu-telemetry.service 2>/dev/null | "
        "sed -n '/^ExecStart=./h;${g;p;}')\" != " + start + " ]; then",
        "  bc250_restore_telemetry=0",
        "  echo 'ERROR: Cannot verify apu-telemetry.service. Inspect its unit and overrides with systemctl cat apu-telemetry.service before retrying.'; exit 68",
        "fi",
        "if [ \"$bc250_restore_telemetry\" = 1 ]; then sudo systemctl stop apu-telemetry.service; fi",
        "(",
        driver_script,
        ")",
    ))
    return wrap_steamos_writable_command(command, family=family)


def remove_command(family: str) -> str:
    command = _dkms.remove_command(DRIVER, family, after=(
        "echo 'OK: the power delivery driver was removed. The Dashboard stops showing the rails until it is "
        "installed again.'",
    ))
    return wrap_steamos_writable_command(command, family=family)


def reload_command(*, atomic: bool = False) -> str:
    """Restart a wedged bc250_vrm, then check that the readings are real again.

    The driver talks to the regulator through the fan chip's SMBus master;
    when that master wedges it hands back one stale word for every register
    (2026-11-21: 797 for VIN, VOUT, IOUT and TEMP alike). Unloading and
    loading the driver resets it. Plausible means what a BC-250 rail can
    produce; when it still is not, only a full power cycle resets the chip.
    """
    module = MODULE
    load = f"sudo modprobe {module}"
    unload = f"sudo modprobe -r {module}"
    if atomic:
        load = f'sudo insmod "{_dkms.ATOMIC_MODULES}/$(uname -r)/{module}.ko"'
        unload = f"sudo rmmod {module}"
    return "\n".join((
        "set -u",
        'echo "== Power sensor (bc250_vrm): restart the driver =="',
        f"if ! grep -q '^{module} ' /proc/modules; then",
        '  echo "ERROR: the bc250_vrm driver is not loaded, so there is nothing to restart."',
        '  echo "Install it in Additional settings › Compatibility › Board sensors."',
        "  exit 1",
        "fi",
        f"{unload} || {{",
        '  echo "ERROR: the driver could not be stopped. Unplug the computer for 30 seconds to reset the sensor."',
        "  exit 1",
        "}",
        "sleep 1",
        f"{load} || {{",
        '  echo "ERROR: the driver did not start again. Unplug the computer for 30 seconds and start it again."',
        "  exit 1",
        "}",
        "sleep 2",
        "bc250_dir=''",
        "for bc250_hwmon in /sys/class/hwmon/hwmon*; do",
        f'  [ "$(cat "$bc250_hwmon/name" 2>/dev/null)" = {module} ] && bc250_dir="$bc250_hwmon" && break',
        "done",
        'if [ -z "$bc250_dir" ]; then',
        '  echo "ERROR: the driver started but no regulator answered. Unplug the computer for 30 seconds and start it again."',
        "  exit 2",
        "fi",
        'bc250_temp="$(cat "$bc250_dir/temp1_input" 2>/dev/null || echo -1)"',
        'bc250_vin="$(cat "$bc250_dir/in0_input" 2>/dev/null || echo -1)"',
        'if [ "$bc250_temp" -ge 1000 ] && [ "$bc250_temp" -le 150000 ] '
        '&& [ "$bc250_vin" -ge 9000 ] && [ "$bc250_vin" -le 14000 ]; then',
        '  echo "OK: the power sensor reads again: $((bc250_temp / 1000)) °C on the CPU rail, '
        '$((bc250_vin / 1000)).$(( (bc250_vin % 1000) / 10 )) V input."',
        "  exit 0",
        "fi",
        'if [ "$bc250_temp" -lt 0 ]; then',
        '  echo "ERROR: the sensor still does not answer after the restart."',
        "else",
        '  echo "ERROR: the sensor still returns impossible values ($((bc250_temp / 1000)) °C, $bc250_vin mV input)."',
        "fi",
        'echo "Shut down, unplug the computer (or switch the power supply off) for 30 seconds and start it again. The chip the sensor is read through stays powered while the computer is only turned off."',
        "exit 2",
    ))


def needs_rebuild() -> bool:
    """The installed build is not this version's (1.22.10's first build shared
    the fan driver's EC port, which is what wedges the sensor)."""
    installed = _installed_build()
    return bool(installed) and installed != DRIVER.build_id


def repair_command(family: str) -> str:
    """Repair sensor: rebuild an out-of-date driver, otherwise restart it."""
    if family == "bazzite" and not _module_file():
        installed, build = _dkms.sensor_installation(DRIVER, family, SOURCE_DIRECTORY)
        if not installed or build != DRIVER.build_id:
            return install_command(family)
        return reload_command(atomic=True)
    if needs_rebuild():
        return "\n".join((
            'echo "The installed power sensor driver shares a port with the fan driver; rebuilding it on its own port."',
            install_command(family),
            'echo "If the readings do not come back, unplug the computer for 30 seconds and start it again: '
            'the old driver left the fan chip stuck."',
        ))
    return reload_command()
