"""Hexxeh's BC-250 kernel drivers, built with DKMS or per kernel on Bazzite.

bc250-vrm (power delivery) and bc250-memory (VRAM temperature) ship the same
way: a few C files, a dkms.conf and a Makefile that always builds with clang.
This builds either one from a pinned, checksummed revision, with a Makefile
that uses the compiler each kernel was built with, so GCC kernels on Arch,
Manjaro, Fedora, Debian and Ubuntu work as well as clang kernels like CachyOS.
MastaG's BC-250 kernels already carry both drivers; the installer then builds
nothing.
"""

from __future__ import annotations

import hashlib
import os
import shlex
import shutil
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from ._shared import command_output, shell_header

#: Distribution families that build them: Arch, Fedora, Debian/Ubuntu and derivatives.
ARCH_FAMILIES = frozenset({"arch", "cachyos", "manjaro", "endeavouros", "garuda"})
DEBIAN_FAMILIES = frozenset({"debian", "ubuntu"})
FEDORA_FAMILIES = frozenset({"fedora"})
FAMILIES = ARCH_FAMILIES | DEBIAN_FAMILIES | FEDORA_FAMILIES | {"steamos"}
SENSOR_FAMILIES = FAMILIES | {"bazzite"}
ATOMIC_MODULES = Path("/var/lib/bc250-control-center/kernel-modules")
BOARD_NAME = "AMD BC-250"

#: Left in the installed source: which Control Center build it is. A copy
#: without it, or with another, was built by an older version and is offered
#: as an update, so a fix in the installer reaches the boards that already
#: have the driver.
BUILD_MARKER = "bc250-control-center.build"

#: Picks the compiler the kernel was built with, for whichever kernel DKMS
#: hands it, instead of upstream's fixed LLVM=1.
MAKEFILE = """\
# Written by BC250 Control Center: build with the compiler this kernel used.
KDIR ?= /lib/modules/$(shell uname -r)/build
LLVM_FLAG := $(if $(shell grep -s '^CONFIG_CC_IS_CLANG=y' $(KDIR)/.config),LLVM=1)

all:
\t$(MAKE) -C $(KDIR) M=$(CURDIR) $(LLVM_FLAG) modules

clean:
\t$(MAKE) -C $(KDIR) M=$(CURDIR) $(LLVM_FLAG) clean
"""


@dataclass(frozen=True)
class Driver:
    """One of Hexxeh's drivers, pinned to the revision Control Center reviewed."""

    title: str
    package: str
    version: str
    module: str
    hwmon: str
    repository: str
    revision: str
    #: Upstream file -> reviewed SHA-256, everything that goes into the build.
    sources: Mapping[str, str]
    kbuild: str
    #: The hwmon attribute and divisor shown once it reads, and its unit.
    reading: tuple[str, int, str] = ("temp1_input", 1000, "°C")
    #: Lower-case BIOS versions it may be installed on; empty means any.
    bios: frozenset[str] = frozenset()
    #: Extra checks, in bash, run before anything is installed.
    preflight: tuple[str, ...] = field(default=())
    #: What the owner reads when it is installed but gives no reading.
    silent_hint: str = ""
    #: Changes made to the verified source before it is built: (file, sed
    #: expression, text that must be there afterwards[, bash condition]). The
    #: check after each one stops the install if the line it expects is not
    #: where it was; a condition limits it to the machines that need it.
    patches: tuple[tuple[str, ...], ...] = field(default=())
    #: Write /etc/modules-load.d/bc250-control-center-<package>.conf so the
    #: module loads reliably on every boot even if DMI coldplug already ran.
    autoload: bool = False

    @property
    def build_id(self) -> str:
        """Changes whenever what this installer builds changes."""
        recipe = "\0".join((self.revision, self.kbuild, MAKEFILE, self.dkms_conf(), repr(self.patches)))
        return hashlib.sha256(recipe.encode()).hexdigest()[:16]

    def installed_build(self) -> str:
        return read(self.source_directory / BUILD_MARKER).split(" ")[0] if self.source_directory.is_dir() else ""

    @property
    def source_directory(self) -> Path:
        return Path(f"/usr/src/{self.package}-{self.version}")

    def dkms_conf(self) -> str:
        return (
            f'PACKAGE_NAME="{self.package}"\n'
            f'PACKAGE_VERSION="{self.version}"\n'
            f'BUILT_MODULE_NAME[0]="{self.module}"\n'
            'DEST_MODULE_LOCATION[0]="/kernel/drivers/hwmon"\n'
            'AUTOINSTALL="yes"\n'
            'MAKE[0]="make KDIR=${kernel_source_dir}"\n'
            'CLEAN="make KDIR=${kernel_source_dir} clean"\n'
        )


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return ""


def hwmon_reading(root: Path, name: str, attribute: str, divisor: int) -> float | None:
    """The driver's first reading, or None when no device of that name reads."""
    try:
        entries = sorted(root.glob("hwmon*"))
    except OSError:
        return None
    for entry in entries:
        if read(entry / "name") != name:
            continue
        try:
            return int(read(entry / attribute)) / divisor
        except ValueError:
            return None
    return None


def _modinfo_executable() -> str:
    resolved = shutil.which("modinfo")
    if resolved:
        return resolved
    for candidate in ("/usr/sbin/modinfo", "/sbin/modinfo"):
        if Path(candidate).is_file():
            return candidate
    return "modinfo"


def module_file(module: str) -> str:
    """Where the kernel would load the driver from, or ``""`` when it has none."""
    return command_output([_modinfo_executable(), "-F", "filename", module])


def built_into_kernel(filename: str) -> bool:
    """The running kernel ships the driver itself (MastaG's kernels do)."""
    return bool(filename) and "/updates/" not in filename and "/extra/" not in filename


def sensor_installation(driver: Driver, family: str, source: Path) -> tuple[bool, str]:
    """Only a marked module for the booted deployment belongs to this installer."""
    if family == "bazzite":
        directory = ATOMIC_MODULES / os.uname().release
        build = read(directory / f"{driver.module}.build")
        return bool(build) and (directory / f"{driver.module}.ko").is_file(), build
    return source.is_dir(), read(source / BUILD_MARKER).split(" ")[0]


def is_current(driver: Driver, installed_build: str, reading: float | None) -> bool:
    """Whether the installed copy is what this installer builds today.

    A copy from before the build mark existed counts as current while it
    reads: it works, and rebuilding it would change nothing the owner sees.
    One that does not read, or carries another mark, is offered as an update.
    """
    if installed_build:
        return installed_build == driver.build_id
    return reading is not None


def state(*, family: str, board: bool, bios_ok: bool, built_in: bool, installed: bool,
          reading: float | None, current: bool = True) -> str:
    """The accessory state the cards and the power readings window show."""
    if built_in:
        return "managed-elsewhere"
    if installed and not current:
        return "update-available"
    if installed:
        return "active" if reading is not None else "installed"
    if family not in SENSOR_FAMILIES or not board or not bios_ok:
        return "unsupported"
    return "not-installed"


def _patch_line(name: str, expression: str, expected: str, condition: str = "") -> str:
    line = (
        f"sed -i {shlex.quote(expression)} \"$bc250_src/{name}\" && grep -qF {shlex.quote(expected)} "
        f"\"$bc250_src/{name}\" || {{ echo 'ERROR: {name} changed upstream; Control Center did not patch it. "
        "Nothing was installed.'; exit 29; }"
    )
    return f"if {condition}; then {line}; fi" if condition else line


def _write(path: str, content: str) -> str:
    return f"printf '%s' {shlex.quote(content)} > {path}"


def telemetry_build_deps_command(family: str) -> str:
    """Install git and C++ build tools needed to update the telemetry daemon."""
    normalized = str(family or "").strip().lower()
    if normalized == "bazzite":
        return "command -v podman >/dev/null || { echo 'ERROR: Podman is required to update telemetry.'; exit 29; }"
    if normalized in ARCH_FAMILIES or normalized == "steamos":
        return "sudo pacman -S --needed --noconfirm git base-devel"
    if normalized in FEDORA_FAMILIES:
        return "sudo dnf install -y git gcc-c++"
    if normalized in DEBIAN_FAMILIES:
        return "sudo apt-get update && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y git g++"
    raise RuntimeError(
        f"Unsupported distribution family for DKMS telemetry build dependencies: {family or 'unknown'}"
    )


def _package_setup_lines(family: str) -> list[str]:
    if family == "steamos":
        return [
            'bc250_build="/usr/lib/modules/$bc250_kernel/build"',
            '[ -f "$bc250_build/Makefile" ] && '
            '[ "$(cat "$bc250_build/include/config/kernel.release" 2>/dev/null || true)" = "$bc250_kernel" ] || { '
            'echo "ERROR: SteamOS requires headers matching the running kernel ($bc250_kernel). '
            'Prepare NCT sensors and PWM first to install the signed matching Neptune headers, then retry the sensors. '
            'No sensor driver was installed."; exit 67; }',
            'bc250_packages=(dkms git base-devel gcc make kmod pahole)',
            'if grep -qs "^CONFIG_CC_IS_CLANG=y" "$bc250_build/.config"; then bc250_packages+=(clang llvm lld); fi',
            'echo "Installing SteamOS build dependencies: ${bc250_packages[*]}..."',
            'sudo pacman -S --needed --noconfirm "${bc250_packages[@]}"',
            '[ "$(cat "$bc250_build/include/config/kernel.release" 2>/dev/null || true)" = "$bc250_kernel" ] || { '
            'echo "ERROR: the SteamOS kernel headers changed during preparation; no sensor driver was installed."; exit 67; }',
        ]
    if family in ARCH_FAMILIES:
        return [
            # The headers package is the running kernel's own, whatever its name
            # (linux, linux-cachyos, linux612...). A custom kernel may not be
            # owned by pacman at all; use its headers only when their recorded
            # kernel release exactly matches the running kernel.
            'bc250_owner="$(pacman -Qqo "/usr/lib/modules/$bc250_kernel/vmlinuz" 2>/dev/null || true)"',
            'if [ -z "$bc250_owner" ] && [ ! -d "/usr/lib/modules/$bc250_kernel" ] && compgen -G "/usr/lib/modules/*/vmlinuz" >/dev/null; then',
            '  echo "ERROR: a system update replaced the running kernel ($bc250_kernel). Restart into the installed kernel and press Install again."',
            '  exit 67',
            'fi',
            'bc250_packages=(dkms git base-devel)',
            'bc250_headers_release="$(cat "/usr/lib/modules/$bc250_kernel/build/include/config/kernel.release" 2>/dev/null || true)"',
            'bc250_headers_package=""',
            'bc250_expected_kernel_version=""',
            'if [ -z "$bc250_owner" ]; then',
            '  case "$bc250_kernel" in',
            '    *-cachyos-rc-bc250) bc250_headers_package=linux-cachyos-rc-bc250-headers; bc250_expected_kernel_version="${bc250_kernel%-cachyos-rc-bc250}" ;;',
            '    *-cachyos-bore-bc250) bc250_headers_package=linux-cachyos-bore-bc250-headers; bc250_expected_kernel_version="${bc250_kernel%-cachyos-bore-bc250}" ;;',
            '    *-cachyos-bc250) bc250_headers_package=linux-cachyos-bc250-headers; bc250_expected_kernel_version="${bc250_kernel%-cachyos-bc250}" ;;',
            '  esac',
            'fi',
            'if [ "$bc250_headers_release" != "$bc250_kernel" ]; then',
            '  if [ -n "$bc250_owner" ]; then',
            # Never let this install move the headers past the kernel: with
            # --needed pacman still upgrades them to the repository's newer
            # version, and the DKMS hook then drops every module built for the
            # running kernel (2026-11-21: linux 7.3.4 with linux-headers
            # 7.3.5). Checked before anything is installed; the Compatibility
            # row repairs it.
            '  bc250_kver="$(pacman -Q "$bc250_owner" | awk \'{print $2}\')"',
            '  bc250_repo="$(LC_ALL=C pacman -Si "${bc250_owner}-headers" 2>/dev/null | awk -F\': \' \'/^Version/{print $2; exit}\' || true)"',
            '  if [ "$bc250_repo" != "$bc250_kver" ]; then',
            '    echo "ERROR: the running kernel ($bc250_owner $bc250_kver) has no headers, and the repository only has '
            '${bc250_repo:-none}. Nothing was installed. Open Additional settings › Compatibility › Kernel headers and '
            'press Repair: it updates the kernel and its headers together."',
            '    exit 67',
            '  fi',
            '  bc250_packages+=("${bc250_owner}-headers")',
            '  elif [ -n "$bc250_headers_package" ]; then',
            '    bc250_repo="$(LC_ALL=C pacman -Si "$bc250_headers_package" 2>/dev/null | awk -F\': \' \'/^Version/{print $2; exit}\' || true)"',
            '    [ "$bc250_repo" = "$bc250_expected_kernel_version" ] || { echo "ERROR: running kernel '
            '$bc250_kernel has no package owner and its companion headers are not an exact match '
            '(expected $bc250_expected_kernel_version, repository has ${bc250_repo:-none}). Nothing was installed. '
            'Update the BC-250 kernel and headers together or boot the matching kernel, then press Install again."; '
            'exit 67; }',
            '    echo "Installing the verified matching headers package $bc250_headers_package ($bc250_repo)."',
            '    bc250_packages+=("$bc250_headers_package")',
            '  else',
            '    echo "ERROR: no package owns the running kernel $bc250_kernel and no exact matching headers are '
            'installed. Nothing was installed. Boot a kernel from your distribution or install matching kernel '
            'development files, then press Install again."',
            '    exit 66',
            '  fi',
            'else',
            '  echo "The installed headers match running kernel $bc250_kernel."',
            'fi',
            # A clang-built kernel (CachyOS) has to build its modules with clang.
            "if grep -qi clang /proc/version; then bc250_packages+=(clang llvm lld); fi",
            'echo "Installing ${bc250_packages[*]}..."',
            'sudo pacman -S --needed --noconfirm "${bc250_packages[@]}"',
            '[ "$(cat "/usr/lib/modules/$bc250_kernel/build/include/config/kernel.release" 2>/dev/null || true)" = '
            '"$bc250_kernel" ] || { echo "ERROR: the installed headers do not match running kernel '
            '$bc250_kernel. Update the system (sudo pacman -Syu), restart into the new kernel and press Install '
            'again."; exit 67; }',
        ]
    if family in FEDORA_FAMILIES:
        return [
            'bc250_packages=(dkms git gcc make elfutils-libelf-devel)',
            'if [ ! -e "/usr/lib/modules/$bc250_kernel/build/Makefile" ] && [ ! -e "/lib/modules/$bc250_kernel/build/Makefile" ]; then',
            '  bc250_packages+=("kernel-devel-$bc250_kernel")',
            'fi',
            "if grep -qi clang /proc/version; then bc250_packages+=(clang llvm lld); fi",
            'echo "Installing ${bc250_packages[*]}..."',
            'if ! sudo dnf install -y "${bc250_packages[@]}"; then',
            '  echo "ERROR: could not install ${bc250_packages[*]}. If kernel-devel-$bc250_kernel is missing or no longer '
            'in the repositories, open Additional settings › Compatibility › Kernel headers and press Repair '
            '(or update the kernel and restart), then press Install again."',
            '  exit 67',
            'fi',
            '[ -d "/usr/lib/modules/$bc250_kernel/build" ] || [ -d "/lib/modules/$bc250_kernel/build" ] || { '
            'echo "ERROR: the headers for $bc250_kernel are still missing after package installation. '
            'Open Additional settings › Compatibility › Kernel headers and press Repair, restart if a newer kernel '
            'was installed, and press Install again."; exit 67; }',
        ]
    return [
        'bc250_packages=(dkms git build-essential bc libelf-dev)',
        'sudo apt-get update',
        'if [ ! -e "/usr/lib/modules/$bc250_kernel/build/Makefile" ] && [ ! -e "/lib/modules/$bc250_kernel/build/Makefile" ]; then',
        '  if ! apt-cache show "linux-headers-$bc250_kernel" >/dev/null 2>&1; then',
        '    echo "ERROR: the running kernel ($bc250_kernel) has no headers installed and linux-headers-$bc250_kernel '
        'is not in the repositories. Nothing was installed. Open Additional settings › Compatibility › Kernel headers '
        'and press Repair: it installs the current kernel with its headers."',
        '    exit 67',
        '  fi',
        '  bc250_packages+=("linux-headers-$bc250_kernel")',
        'fi',
        "if grep -qi clang /proc/version; then bc250_packages+=(clang llvm lld); fi",
        'echo "Installing ${bc250_packages[*]}..."',
        'sudo DEBIAN_FRONTEND=noninteractive apt-get install -y "${bc250_packages[@]}"',
        '[ -d "/usr/lib/modules/$bc250_kernel/build" ] || [ -d "/lib/modules/$bc250_kernel/build" ] || { '
        'echo "ERROR: the headers for $bc250_kernel are still missing after package installation. '
        'Open Additional settings › Compatibility › Kernel headers and press Repair, restart if a newer kernel '
        'was installed, and press Install again."; exit 67; }',
    ]


def _load_sensor(command: str, driver: Driver) -> str:
    # Standalone repairs have no preparation preflight. Preserve their error
    # and keep a missing key distinct from a permission refusal.
    return (
        f'if ! bc250_load_error="$({command} 2>&1)"; then '
        'printf "%s\\n" "$bc250_load_error"; '
        'if [[ "${bc250_sensor_integrity:-0}" = 1 ]] && '
        'grep -qiF "Operation not permitted" <<<"$bc250_load_error"; then '
        f'echo "ERROR: BC250_SENSOR_LOCKDOWN_INTEGRITY: {driver.module}"; exit 62; fi; '
        f'echo "ERROR: {driver.module} could not be loaded; inspect the kernel log."; exit 69; fi'
    )


def _reading_check(driver: Driver, hwmon_root: Path) -> list[str]:
    attribute, divisor, unit = driver.reading
    commands = [
        "bc250_reading=''",
        "for _ in 1 2 3 4 5; do",
        f"  for bc250_hwmon in {hwmon_root}/hwmon*; do",
        f"    if [ \"$(cat \"$bc250_hwmon/name\" 2>/dev/null)\" = {driver.hwmon} ]; then",
        f'      bc250_reading="$(cat "$bc250_hwmon/{attribute}" 2>/dev/null || true)"',
        "    fi",
        "  done",
        '  [[ "$bc250_reading" =~ ^[0-9]{1,6}$ ]] && (( 10#$bc250_reading >= 1000 && 10#$bc250_reading <= 150000 )) && break',
        '  bc250_reading=""',
        "  sleep 1",
        "done",
        'if [ -n "$bc250_reading" ]; then',
        f'  echo "OK: first reading $((10#$bc250_reading / {divisor})) {unit}."',
        "else",
        f"  bc250_messages=$(sudo dmesg | grep -i {driver.module} | tail -n 5 || true)",
    ]
    if driver.module == "bc250_memory" and driver.silent_hint:
        commands.extend([
            '  if [[ "$bc250_messages" == *"SMU debug access is locked"* ]]; then',
            '    if [[ "${bc250_prepare_gddr6:-0}" == 1 ]]; then',
            "      echo 'PENDING: bc250_memory is installed. SMU debug access is locked. Use Monitor live on the Dashboard after power-on to initialize GDDR6 readings.'",
            '      exit 0',
            '    fi',
            "    echo 'ERROR: bc250_memory: SMU debug access is locked. The driver is installed but cannot read GDDR6 yet.'",
            f"    echo {shlex.quote('[ERROR] ' + driver.silent_hint)}",
            '    printf "%s\\n" "$bc250_messages"',
            "    exit 69",
            "  fi",
        ])
    commands.extend([
        "  echo 'ERROR: The driver is installed but is not reading yet. Its kernel messages:'",
        '  printf "%s\\n" "$bc250_messages"',
    ])
    if driver.silent_hint and driver.module != "bc250_memory":
        commands.append(f"  echo {shlex.quote('[WARN] ' + driver.silent_hint)}")
    commands.extend(["  exit 69", "fi"])
    return commands


def install_command(driver: Driver, family: str, *, board_name_path: Path, bios_version_path: Path,
                    hwmon_root: Path, defer_load: str = "") -> str:
    family = str(family or "").strip().lower()
    if family == "bazzite":
        return bazzite_install_command(
            driver, board_name_path=board_name_path, bios_version_path=bios_version_path,
            hwmon_root=hwmon_root, persist=driver.autoload, defer_load=defer_load,
        )
    if family not in FAMILIES:
        raise RuntimeError(
            f"{driver.title} is built with DKMS on SteamOS, Arch, CachyOS, Manjaro, Fedora, Debian, Ubuntu "
            "and their derivatives only."
        )
    directory = driver.source_directory
    checks = "\n".join(
        f"printf '%s  %s\\n' {digest} \"$bc250_src/{name}\" | sha256sum --check --status "
        f"|| {{ echo 'ERROR: {name} is not the file Control Center reviewed. Nothing was installed.'; exit 29; }}"
        for name, digest in driver.sources.items()
    )
    files = " ".join(f'"$bc250_src/{name}"' for name in ("Kbuild", "Makefile", "dkms.conf", *driver.sources))
    commands = shell_header(f"{driver.title} · {driver.package} {driver.version} by Liam McLoughlin (Hexxeh)")
    commands.append(
        f"[ \"$(cat {board_name_path} 2>/dev/null)\" = {shlex.quote(BOARD_NAME)} ] "
        "|| { echo 'ERROR: this is not an AMD BC-250 board; the driver only works there.'; exit 64; }"
    )
    if driver.bios:
        allowed = "|".join(sorted(driver.bios))
        commands += [
            f"bc250_bios=\"$(cat {bios_version_path} 2>/dev/null)\"",
            f"case \"${{bc250_bios,,}}\" in {allowed}) ;; *) "
            "echo \"ERROR: BIOS ${bc250_bios:-unknown} is not supported. The driver patches the SMU firmware at "
            "fixed addresses that were reviewed for BIOS P3.00 only; on another BIOS it could hang the board.\"; "
            "exit 65 ;; esac",
        ]
    commands += list(driver.preflight)
    commands += [
        *([defer_load] if defer_load else []),
        'export PATH="$PATH:/usr/sbin:/sbin"',
        'bc250_kernel="$(uname -r)"',
        # MastaG's kernels carry the driver already: building a second copy
        # would only shadow it.
        f"bc250_current=\"$(modinfo -F filename {driver.module} 2>/dev/null || true)\"",
        'if [ -n "$bc250_current" ] && [[ "$bc250_current" != */updates/* && "$bc250_current" != */extra/* ]]; then',
        *(['  if $bc250_defer_load; then echo "OK: the kernel driver is available on demand."; exit 0; fi']
          if defer_load else []),
        f"  echo 'OK: this kernel already includes {driver.module}. Nothing to build; loading it.'",
        _load_sensor(f"sudo modprobe {driver.module}", driver),
        *_reading_check(driver, hwmon_root),
        "  exit 0",
        "fi",
        f'if [[ "$bc250_current" == */updates/* || "$bc250_current" == */extra/* ]] && '
        f'[ "$(cat {directory}/{BUILD_MARKER} 2>/dev/null || true)" = {shlex.quote(driver.build_id)} ]; then',
        *(['  if $bc250_defer_load; then echo "OK: the driver is available on demand."; exit 0; fi']
          if defer_load else []),
        f'  for bc250_hwmon in {hwmon_root}/hwmon*; do',
        f'    if [ "$(cat "$bc250_hwmon/name" 2>/dev/null)" = {driver.hwmon} ] && '
        f'bc250_value="$(cat "$bc250_hwmon/{driver.reading[0]}" 2>/dev/null)" && '
        '[[ "$bc250_value" =~ ^[0-9]{1,6}$ ]] && (( 10#$bc250_value >= 1000 && 10#$bc250_value <= 150000 )); then',
        f'      echo "OK: {driver.module} is current and already reading."; exit 0',
        '    fi',
        '  done',
        'fi',
        'echo "== Checking build dependencies and matching kernel headers =="',
        *_package_setup_lines(family),
        'echo "== Build dependencies ready. Downloading and verifying the driver source =="',
        'bc250_stage="$(mktemp -d /tmp/bc250-driver.XXXXXX)"',
        "trap 'rm -rf -- \"$bc250_stage\"' EXIT",
        'bc250_src="$bc250_stage/src"',
        f"git clone --quiet {driver.repository} \"$bc250_src\"",
        f"git -C \"$bc250_src\" checkout --quiet --detach {driver.revision}",
        f"[ \"$(git -C \"$bc250_src\" rev-parse HEAD)\" = {driver.revision} ] "
        "|| { echo 'ERROR: the source is not at the reviewed revision. Nothing was installed.'; exit 29; }",
        checks,
        *(_patch_line(*patch) for patch in driver.patches),
        _write('"$bc250_src/Kbuild"', driver.kbuild),
        _write('"$bc250_src/Makefile"', MAKEFILE),
        _write('"$bc250_src/dkms.conf"', driver.dkms_conf()),
        f'bc250_registered="$(sudo dkms status {driver.package}/{driver.version} 2>/dev/null || dkms status {driver.package}/{driver.version} 2>/dev/null || true)"',
        f'if [ -n "$bc250_registered" ] || sudo test -e "/var/lib/dkms/{driver.package}/{driver.version}"; then',
        f'  echo "== Removing the previous {driver.module} DKMS registration before compilation =="',
        '  echo "DKMS may regenerate the initramfs during removal. Wait for its post-transaction command to finish."',
        f'  sudo dkms remove {driver.package}/{driver.version} --all || '
        f'{{ echo "ERROR: DKMS could not remove the previous {driver.module} registration. Check dkms status."; exit 67; }}',
        'fi',
        f'echo "== Registering the reviewed {driver.module} source with DKMS =="',
        f"sudo rm -rf -- {directory}",
        f"sudo install -d -m 0755 {directory}",
        f"sudo install -m 0644 {files} {directory}/",
        f"printf '%s\\n' {shlex.quote(driver.build_id)} | sudo tee {directory}/{BUILD_MARKER} >/dev/null",
        f"sudo dkms add {driver.package}/{driver.version}",
        '(',
        f'  bc250_dkms_root="/var/lib/dkms/{driver.package}/{driver.version}"',
        '  bc250_live_log="$bc250_dkms_root/build/make.log"',
        '  bc250_saved_log="$bc250_dkms_root/$bc250_kernel/$(uname -m)/log/make.log"',
        f'  echo "== Compiling {driver.module} for kernel $bc250_kernel =="',
        '  tail -s 0.2 -n +1 -F "$bc250_live_log" 2>/dev/null &',
        '  bc250_dkms_tail_pid=$!',
        """  trap 'kill "$bc250_dkms_tail_pid" 2>/dev/null || true; wait "$bc250_dkms_tail_pid" 2>/dev/null || true' EXIT""",
        f'  sudo dkms build {driver.package}/{driver.version} -k "$bc250_kernel" || {{',
        '    bc250_dkms_status=$?',
        '    echo "ERROR: DKMS could not build the driver for $bc250_kernel. Last build output:"',
        '    tail -n 60 "$bc250_live_log" 2>/dev/null || tail -n 60 "$bc250_saved_log" 2>/dev/null || true',
        '    exit "$bc250_dkms_status"',
        '  }',
        ')',
        f'echo "== Installing {driver.module} and running distribution post-install hooks =="',
        'echo "DKMS may regenerate the initramfs here; this step is separate from compilation."',
        f'sudo dkms install {driver.package}/{driver.version} -k "$bc250_kernel"',
        'for bc250_tree in /usr/lib/modules/*/build/Makefile /lib/modules/*/build/Makefile; do',
        '  [ -f "$bc250_tree" ] || continue',
        '  bc250_other="$(basename "$(dirname "$(dirname "$bc250_tree")")")"',
        '  [ -n "$bc250_other" ] && [ "$bc250_other" != "$bc250_kernel" ] || continue',
        '  bc250_rel="$(cat "$(dirname "$bc250_tree")/include/config/kernel.release" 2>/dev/null || true)"',
        '  [ -z "$bc250_rel" ] || [ "$bc250_rel" = "$bc250_other" ] || continue',
        f'  sudo dkms install {driver.package}/{driver.version} -k "$bc250_other" >/dev/null 2>&1 || true',
        'done',
        *([
            'sudo install -d -m 0755 /etc/modules-load.d',
            f"printf '%s\\n' '# Managed by BC250 Control Center' {shlex.quote(driver.module)} "
            f"| sudo tee /etc/modules-load.d/bc250-control-center-{driver.package}.conf >/dev/null",
            f"sudo chmod 0644 /etc/modules-load.d/bc250-control-center-{driver.package}.conf",
        ] if driver.autoload else []),
        *(['if $bc250_defer_load; then echo "OK: the driver is installed for on-demand use."; exit 0; fi']
          if defer_load else []),
        f'echo "== Loading {driver.module} and checking the first reading =="',
        # An older copy still in memory would keep running instead of this one.
        f'if [ -d "/sys/module/{driver.module}" ]; then',
        f"  sudo modprobe -r {driver.module} || "
        f"{{ echo 'ERROR: {driver.module} is in use. Close its readers before reloading the driver.'; exit 69; }}",
        'fi',
        _load_sensor(f"sudo modprobe {driver.module}", driver),
    ]
    commands.extend(_reading_check(driver, hwmon_root))
    if family == "steamos":
        commands.append("echo '[INFO] A SteamOS update can replace kernel modules or headers; prepare the sensors again after updating.'")
    return "\n".join(commands)


def bazzite_install_command(
    driver: Driver, *, board_name_path: Path, bios_version_path: Path,
    hwmon_root: Path, defer_load: str = "", persist: bool = False,
) -> str:
    """Build and load one reviewed driver per kernel on immutable Bazzite.

    ``persist`` also installs a boot service that loads the stored module of the
    running kernel (an insmod is gone after a reboot, and modprobe cannot see
    a file under /var).

    Mirrors ``platform/distros/bazzite/prepare-fan-pwm.sh``: never touches
    ``/usr/lib/modules`` or runs DKMS/depmod. The compiled ``.ko`` is placed
    under ``/var/lib/bc250-control-center/kernel-modules/<kver>/``, labeled
    with SELinux ``modules_object_t`` when available, and loaded via ``insmod``.
    """
    checks = "\n".join(
        f"printf '%s  %s\\n' {digest} \"$bc250_src/{name}\" | sha256sum --check --status "
        f"|| {{ echo 'ERROR: {name} is not the file Control Center reviewed. Nothing was installed.'; exit 29; }}"
        for name, digest in driver.sources.items()
    )
    commands = shell_header(f"{driver.title} · {driver.package} {driver.version} (Bazzite per-kernel build)")
    commands.append(
        f"[ \"$(cat {board_name_path} 2>/dev/null)\" = {shlex.quote(BOARD_NAME)} ] "
        "|| { echo 'ERROR: this is not an AMD BC-250 board; the driver only works there.'; exit 64; }"
    )
    if driver.bios:
        allowed = "|".join(sorted(driver.bios))
        commands += [
            f"bc250_bios=\"$(cat {bios_version_path} 2>/dev/null)\"",
            f"case \"${{bc250_bios,,}}\" in {allowed}) ;; *) "
            "echo \"ERROR: BIOS ${bc250_bios:-unknown} is not supported. The driver patches the SMU firmware at "
            "fixed addresses that were reviewed for BIOS P3.00 only; on another BIOS it could hang the board.\"; "
            "exit 65 ;; esac",
        ]
    commands += list(driver.preflight)
    commands += [
        *([defer_load] if defer_load else []),
        'export PATH="$PATH:/usr/sbin:/sbin"',
        'bc250_kernel="$(uname -r)"',
        'bc250_module_dir="/var/lib/bc250-control-center/kernel-modules/$bc250_kernel"',
        f'bc250_module_dest="$bc250_module_dir/{driver.module}.ko"',
        f'bc250_marker_dest="$bc250_module_dir/{driver.module}.build"',
        f'bc250_current="$(modinfo -F filename {driver.module} 2>/dev/null || true)"',
        'if [ -n "$bc250_current" ]; then',
        *(['  if $bc250_defer_load; then echo "OK: the kernel driver is available on demand."; exit 0; fi']
          if defer_load else []),
        f"  echo 'OK: this kernel already includes {driver.module}. Nothing to build; loading it.'",
        _load_sensor(f"sudo modprobe {driver.module}", driver),
        *_reading_check(driver, hwmon_root),
        "  exit 0",
        "fi",
        f'if [ -f "$bc250_module_dest" ] && [ "$(cat "$bc250_marker_dest" 2>/dev/null || true)" = {shlex.quote(driver.build_id)} ]; then',
        *(['  if $bc250_defer_load; then echo "OK: the driver is available on demand."; exit 0; fi']
          if defer_load else []),
        f'  for bc250_hwmon in {hwmon_root}/hwmon*; do',
        f'    if [ "$(cat "$bc250_hwmon/name" 2>/dev/null)" = {driver.hwmon} ] && '
        f'bc250_value="$(cat "$bc250_hwmon/{driver.reading[0]}" 2>/dev/null)" && '
        '[[ "$bc250_value" =~ ^[0-9]{1,6}$ ]] && (( 10#$bc250_value >= 1000 && 10#$bc250_value <= 150000 )); then',
        f'      echo "OK: {driver.module} is current and already reading."; exit 0',
        '    fi',
        '  done',
        'fi',
        'echo "== Checking matching kernel headers for Bazzite ($bc250_kernel) =="',
        'bc250_build=""',
        'for bc250_candidate in "/usr/lib/modules/$bc250_kernel/build" "/lib/modules/$bc250_kernel/build"; do',
        '  [ -f "$bc250_candidate/Makefile" ] || continue',
        '  bc250_declared="$(cat "$bc250_candidate/include/config/kernel.release" 2>/dev/null || true)"',
        '  if [ -n "$bc250_declared" ] && [ "$bc250_declared" != "$bc250_kernel" ]; then',
        '    echo "[INFO] Skipping headers at $bc250_candidate (release $bc250_declared != $bc250_kernel)"',
        '    continue',
        '  fi',
        '  bc250_build="$bc250_candidate"',
        '  break',
        'done',
        'if [ -z "$bc250_build" ]; then',
        '  echo "ERROR: matching kernel-devel is unavailable for $bc250_kernel. Reboot into the staged deployment if one is pending, or boot a Bazzite kernel with matching kernel-devel."',
        '  exit 67',
        'fi',
        'command -v make >/dev/null 2>&1 || { echo "ERROR: make is unavailable; reboot after layering build dependencies."; exit 67; }',
        'command -v gcc >/dev/null 2>&1 || command -v clang >/dev/null 2>&1 || { echo "ERROR: no kernel compiler is available; reboot after layering build dependencies."; exit 67; }',
        'command -v git >/dev/null 2>&1 || { echo "ERROR: git is unavailable; reboot after layering build dependencies."; exit 67; }',
        'echo "== Downloading and verifying the driver source =="',
        'bc250_stage="$(mktemp -d /tmp/bc250-driver.XXXXXX)"',
        "trap 'rm -rf -- \"$bc250_stage\"' EXIT",
        'bc250_src="$bc250_stage/src"',
        f"git clone --quiet {driver.repository} \"$bc250_src\"",
        f"git -C \"$bc250_src\" checkout --quiet --detach {driver.revision}",
        f"[ \"$(git -C \"$bc250_src\" rev-parse HEAD)\" = {driver.revision} ] "
        "|| { echo 'ERROR: the source is not at the reviewed revision. Nothing was installed.'; exit 29; }",
        checks,
        *(_patch_line(*patch) for patch in driver.patches),
        _write('"$bc250_src/Kbuild"', driver.kbuild),
        _write('"$bc250_src/Makefile"', MAKEFILE),
        'bc250_flags=()',
        'if grep -qs "^CONFIG_CC_IS_CLANG=y" "$bc250_build/.config"; then bc250_flags=(LLVM=1); fi',
        f'echo "== Compiling {driver.module} for Bazzite kernel $bc250_kernel =="',
        'make -C "$bc250_build" M="$bc250_src" "${bc250_flags[@]}" modules',
        f'bc250_built_ko="$bc250_src/{driver.module}.ko"',
        f'[ -f "$bc250_built_ko" ] || {{ echo "ERROR: build did not produce {driver.module}.ko for $bc250_kernel"; exit 22; }}',
        'if command -v modinfo >/dev/null 2>&1; then',
        '  bc250_vermagic="$(modinfo -F vermagic "$bc250_built_ko" 2>/dev/null || true)"',
        '  bc250_mod_release="${bc250_vermagic%% *}"',
        '  if [ -n "$bc250_mod_release" ] && [ "$bc250_mod_release" != "$bc250_kernel" ]; then',
        '    echo "ERROR: built module vermagic ($bc250_mod_release) does not match running kernel ($bc250_kernel)."',
        '    exit 22',
        '  fi',
        'fi',
        'sudo install -d -m 0755 "$bc250_module_dir"',
        'sudo install -m 0644 "$bc250_built_ko" "$bc250_module_dest"',
        f"printf '%s\\n' {shlex.quote(driver.build_id)} | sudo tee \"$bc250_marker_dest\" >/dev/null",
        'if command -v chcon >/dev/null 2>&1; then sudo chcon -t modules_object_t "$bc250_module_dest" || echo "[WARN] Could not apply SELinux modules_object_t label"; fi',
        *(['if $bc250_defer_load; then echo "OK: the driver is built and stored for on-demand use."; exit 0; fi']
          if defer_load else []),
        f'echo "== Loading {driver.module} and checking the first reading =="',
        f'if [ -d "/sys/module/{driver.module}" ]; then',
        f"  sudo rmmod {driver.module} || sudo modprobe -r {driver.module} || "
        f"{{ echo 'ERROR: {driver.module} is in use. Close its readers before reloading the driver.'; exit 69; }}",
        'fi',
        _load_sensor('sudo insmod "$bc250_module_dest"', driver),
    ]
    if persist:
        unit = f"bc250-load-{driver.module.replace('_', '-')}.service"
        commands += [
            f"sudo tee /etc/systemd/system/{unit} >/dev/null <<'BC250_UNIT'",
            "[Unit]",
            f"Description=Load {driver.module} for the running Bazzite kernel",
            "After=local-fs.target systemd-modules-load.service nct6687-load.service",
            "[Service]",
            "Type=oneshot",
            "RemainAfterExit=yes",
            "ExecStart=/bin/sh -c 'f=/var/lib/bc250-control-center/kernel-modules/$(uname -r)/"
            f"{driver.module}.ko; [ -f \"$f\" ] || exit 0; grep -q \"^{driver.module} \" /proc/modules || insmod \"$f\"'",
            "[Install]",
            "WantedBy=multi-user.target",
            "BC250_UNIT",
            f"sudo systemctl daemon-reload && sudo systemctl enable {unit} >/dev/null 2>&1 || "
            "echo '[WARN] Could not enable the boot loader service for this sensor driver.'",
        ]
    commands.extend(_reading_check(driver, hwmon_root))
    commands.append(
        "echo '[INFO] A Bazzite kernel update replaces the running kernel; re-run sensor preparation after updating.'"
    )
    return "\n".join(commands)


def remove_command(driver: Driver, family: str, *, after: Iterable[str] = ()) -> str:
    family = str(family or "").strip().lower()
    if family == "bazzite":
        commands = shell_header(f"{driver.title} · remove {driver.package}")
        commands += [
            'export PATH="$PATH:/usr/sbin:/sbin"',
            "command -v modinfo >/dev/null 2>&1 || "
            "{ echo 'ERROR: modinfo is required to check for a system driver.'; exit 69; }",
            f'base="{ATOMIC_MODULES}/$(uname -r)/{driver.module}"',
            '[ -s "$base.build" ] && [ -f "$base.ko" ] || '
            "{ echo 'ERROR: no managed module for this kernel.'; exit 69; }",
            f'if modinfo -F filename {driver.module} >/dev/null 2>&1; then '
            "echo 'ERROR: this kernel provides its own driver.'; exit 69; fi",
            f'if [ -d /sys/module/{driver.module} ]; then sudo rmmod {driver.module} || exit 69; fi',
        ]
        if driver.autoload:
            unit = f"bc250-load-{driver.module.replace('_', '-')}.service"
            commands += [
                f'if [ -f /etc/systemd/system/{unit} ] && grep -qxF '
                f'"Description=Load {driver.module} for the running Bazzite kernel" /etc/systemd/system/{unit}; then',
                f'  sudo systemctl disable --now {unit}',
                f'  sudo rm -f -- /etc/systemd/system/{unit}',
                '  sudo systemctl daemon-reload',
                'fi',
            ]
        return "\n".join([*commands, 'sudo rm -f -- "$base.ko" "$base.build"', *after])
    if family not in FAMILIES:
        raise RuntimeError(f"{driver.title} was not installed by Control Center on this distribution.")
    commands = shell_header(f"{driver.title} · remove {driver.package}")
    commands += [
        'export PATH="$PATH:/usr/sbin:/sbin"',
        f"sudo rm -f -- /etc/modules-load.d/bc250-control-center-{driver.package}.conf",
        f"sudo modprobe -r {driver.module} 2>/dev/null || true",
        f"if dkms status {driver.package}/{driver.version} 2>/dev/null | grep -q .; then "
        f"sudo dkms remove {driver.package}/{driver.version} --all; fi",
        f"sudo rm -rf -- {driver.source_directory}",
        *after,
    ]
    return "\n".join(commands)
