#!/usr/bin/env bash
set -euo pipefail

if (( $# )); then
  case "$1" in
    -h|--help)
      if (( $# != 1 )); then
        echo "Error: --help does not accept additional arguments." >&2
        exit 2
      fi
      echo "Usage: install-local.sh"
      echo "Install BC250 Control Center for the current user; set PREFIX to choose another location."
      exit 0
      ;;
    *) echo "Error: unknown argument: $1" >&2; exit 2 ;;
  esac
fi

SCRIPT_PATH="$(readlink -f "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(dirname "$SCRIPT_PATH")"
ROOT_DIR="$(dirname "$(dirname "$SCRIPT_DIR")")"
STEAMOS_ROOT_HELPER="$ROOT_DIR/tools/system/steamos-root.sh"
USER_PATHS_HELPER="$ROOT_DIR/tools/lib/user-paths.sh"
if [[ ! -f "$USER_PATHS_HELPER" ]]; then
  echo "Error: missing user path helper: $USER_PATHS_HELPER" >&2
  exit 1
fi
# shellcheck source=lib/user-paths.sh
source "$USER_PATHS_HELPER"
bc250_resolve_user_paths
if [[ -f "$STEAMOS_ROOT_HELPER" ]]; then
  # shellcheck source=steamos-root.sh
  source "$STEAMOS_ROOT_HELPER"
fi

restore_steamos_install_root() {
  local status="${1:-0}"
  if declare -F bc250_steamos_restore_root >/dev/null 2>&1; then
    bc250_steamos_restore_root "$status"
    return $?
  fi
  return "$status"
}

early_install_cleanup() {
  local status=$?
  trap - EXIT
  if restore_steamos_install_root "$status"; then exit 0; else exit $?; fi
}
trap early_install_cleanup EXIT

if [[ -z "${PREFIX:-}" ]]; then
  if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    PREFIX="/usr/local"
  else
    PREFIX="$HOME/.local"
  fi
fi

# BC250_INSTALL_PROFILE=tui (tools/install-tui.sh) installs the same tree,
# launchers and helpers without PyQt6 or a desktop entry: the terminal
# interface needs only Python's curses and psutil.
INSTALL_PROFILE="${BC250_INSTALL_PROFILE:-desktop}"
if [[ "$INSTALL_PROFILE" != "desktop" && "$INSTALL_PROFILE" != "tui" ]]; then
  echo "Error: BC250_INSTALL_PROFILE must be desktop or tui, not '$INSTALL_PROFILE'." >&2
  exit 64
fi

APP_DIR="$PREFIX/share/bc250-control-center"
BIN_DIR="$PREFIX/bin"
DESKTOP_DIR="$PREFIX/share/applications"
ICON_DIR="$PREFIX/share/icons/hicolor"
METAINFO_DIR="$PREFIX/share/metainfo"
SYSTEMD_USER_DIR="$PREFIX/lib/systemd/user"
DOC_DIR="$PREFIX/share/doc/bc250-control-center"
SYSTEM_PRIV_HELPER="/usr/libexec/bc250-control-center/bc250-fan-pwm-helper"
SYSTEM_STEAMOS_GAME_HELPER="/usr/libexec/bc250-control-center/bc250-steamos-game-helper"
SYSTEM_STEAMOS_TOOLKIT_RUNNER="/usr/libexec/bc250-control-center/bc250-steamos-toolkit"
SYSTEM_STEAMOS_TOOLKIT_CHECK="/usr/libexec/bc250-control-center/bc250-steamos-toolkit-check"
SYSTEM_STEAMOS_TOOLKIT_RUNTIME="/usr/libexec/bc250-control-center/lib/bc250_steamos_toolkit_runtime.zip"
SYSTEM_GOVERNOR_CONFIG_HELPER="/usr/libexec/bc250-control-center/bc250-governor-config-helper"
SYSTEM_CORE_UNLOCK_HELPER="/usr/libexec/bc250-control-center/bc250-core-unlock-helper"
SYSTEM_CORE_UNLOCK_BOOT="/usr/libexec/bc250-control-center/bc250-core-unlock"
SYSTEM_CPU_SMU_HELPER="/usr/libexec/bc250-control-center/bc250-cpu-smu-helper"
SYSTEM_GDDR6_TEMP_HELPER="/usr/libexec/bc250-control-center/bc250-gddr6-temp-helper"
SYSTEM_GDDR6_TEMP_READER="/usr/libexec/bc250-control-center/bc250-gddr6-temp-reader"
SYSTEM_OPENRC_SERVICE_HELPER="/usr/libexec/bc250-control-center/bc250-openrc-service-helper"
SYSTEM_SERVICE_HELPER="/usr/libexec/bc250-control-center/bc250-service-helper"
SYSTEM_MAINTENANCE_HELPER="/usr/libexec/bc250-control-center/bc250-maintenance-helper"
# Installed here, not only by the Decky installer: uninstall-local.sh has
# always removed it, so a local install followed by a local uninstall used
# to delete a root helper this script never placed. The package
# (stage-package-root.sh) already ships it, so this makes the two
# installation paths agree.
SYSTEM_QUICK_ACCESS_HELPER="/usr/libexec/bc250-control-center/bc250-quick-access-helper"
SYSTEM_GPU_LAB_SCRIPT="/usr/libexec/bc250-control-center/bc250-gpu-voltage-lab.sh"
SYSTEM_STEAMOS_AMDGPU_OVERLAY="/usr/libexec/bc250-control-center/bc250-steamos-amdgpu-overlay"
SYSTEM_CYAN_OVERLAY_PREFLIGHT="/usr/libexec/bc250-control-center/bc250-cyan-overlay-preflight"
SYSTEM_CYAN_OVERLAY_DROPIN="/etc/systemd/system/cyan-skillfish-governor-smu.service.d/91-bc250-control-center-overlay-preflight.conf"
SYSTEM_CPU_SMU_VENDOR="/usr/libexec/bc250-control-center/lib/bc250_smu_oc_vendor.zip"
SYSTEM_CPU_SMU_CONFIG="/etc/bc250-smu-oc.conf"
SYSTEM_GOVERNOR_TOML_IMPLEMENTATION="/usr/libexec/bc250-control-center/lib/governor_toml.py"
LEGACY_CORE_UNLOCK_IMPLEMENTATION="/usr/libexec/bc250-control-center/lib/core_unlock.py"
SYSTEM_POLKIT_ACTION="/usr/share/polkit-1/actions/io.github.movacx.bc250-control-center.policy"

BC250_STEAMOS_INSTALL_PACMAN_PREPARED=0

is_steamos_install_local() {
  local text=""
  if [[ -r /etc/os-release ]]; then
    text="$(cat /etc/os-release)"
  elif [[ -r /usr/lib/os-release ]]; then
    text="$(cat /usr/lib/os-release)"
  fi
  printf '%s' "$text" | tr '[:upper:]' '[:lower:]' | grep -Eq 'steamos|steamdeck|holo'
}

prepare_steamos_pacman_install_local() {
  if ! is_steamos_install_local || ! command -v pacman >/dev/null 2>&1; then
    return 0
  fi
  echo "SteamOS detected: preparing writable pacman/keyring layer for GUI dependencies..."
  if declare -F bc250_steamos_unlock_root >/dev/null 2>&1; then
    bc250_steamos_unlock_root
  else
    echo "Error: SteamOS root-state guard is unavailable; refusing host package changes." >&2
    return 70
  fi
  [[ "$BC250_STEAMOS_INSTALL_PACMAN_PREPARED" == "1" ]] && return 0
  sudo timedatectl set-ntp true || true
  sudo pacman-key --init
  sudo pacman-key --populate holo 2>/dev/null || sudo pacman-key --populate
  sudo pacman-key --populate archlinux 2>/dev/null || true
  sudo rm -f /var/cache/pacman/pkg/python-pyqt6-*.pkg.tar.zst /var/cache/pacman/pkg/python-pyqt6-sip-*.pkg.tar.zst 2>/dev/null || true
  sudo pacman -Syy --noconfirm
  BC250_STEAMOS_INSTALL_PACMAN_PREPARED=1
}

if [[ "${EUID:-$(id -u)}" -ne 0 && "$PREFIX" == "$HOME/.local" ]]; then
  SYSTEMD_USER_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
fi

if [[ ! -d "$ROOT_DIR/tools" || ! -d "$ROOT_DIR/platform" ]]; then
  echo "Error: no se encontro la raiz del proyecto BC250 Control Center." >&2
  echo "Script: $SCRIPT_PATH" >&2
  echo "Raiz detectada: $ROOT_DIR" >&2
  echo "Ejecuta el instalador desde el repo/tarball o revisa que existan tools/ y platform/." >&2
  exit 1
fi

# Fail before package-manager or root-filesystem changes when the source tree
# is incomplete. The full Python/vendor check runs after dependency recovery.
bash "$ROOT_DIR/tools/qa/validate-install-source.sh" "$ROOT_DIR" --structure-only

require_supported_python() {
  if command -v python3 >/dev/null 2>&1 && \
     ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
    echo "Error: BC250 Control Center needs Python 3.11 or newer; this system has $(python3 -V 2>&1)." >&2
    echo "Ubuntu 22.04 and Linux Mint 21 ship Python 3.10. Use Ubuntu 24.04 / Linux Mint 22 or newer, or a newer Python." >&2
    exit 2
  fi
}
require_supported_python


check_python_gui_runtime() {
  python3 - <<'PY' >/dev/null 2>&1
from PyQt6.QtGui import QImageReader
from PyQt6.QtWidgets import QApplication
from PyQt6.QtSvg import QSvgRenderer
import psutil, pip, venv, ssl
def _certificates_present():
    # Python 3.14 on Fedora reads a hashed directory lazily, so the store
    # reports 0 even though verification works: look at the files instead.
    import os
    if ssl.create_default_context().cert_store_stats()["x509_ca"] > 0:
        return True
    paths = ssl.get_default_verify_paths()
    files = (paths.cafile, paths.openssl_cafile)
    if any(item and os.path.isfile(item) and os.path.getsize(item) > 0 for item in files):
        return True
    directory = paths.capath or paths.openssl_capath
    return bool(directory and os.path.isdir(directory) and any(os.scandir(directory)))
assert _certificates_present(), "CA certificates are missing"
assert tuple(map(int, pip.__version__.split(".")[:2])) >= (22, 3), "pip >=22.3 is required"
formats = {bytes(fmt).decode("ascii", "ignore").lower() for fmt in QImageReader.supportedImageFormats()}
assert "svg" in formats, "Qt SVG image plugin is missing"
PY
}

# The same probes one by one, naming each that fails. The aggregate check
# above once reported "the GUI runtime is still incomplete" on a Fedora whose
# packages were all installed (R-1aad1216), and nothing said which import or
# plugin was the one missing.
explain_python_gui_runtime() {
  python3 - <<'PY' 2>/dev/null
import importlib

failed = []
def probe(name, check):
    try:
        check()
    except Exception as exc:  # noqa: BLE001 - every failure is reported, none hidden
        failed.append(f"{name}: {type(exc).__name__}: {exc}")

probe("PyQt6.QtWidgets", lambda: importlib.import_module("PyQt6.QtWidgets"))
probe("PyQt6.QtGui", lambda: importlib.import_module("PyQt6.QtGui"))
probe("PyQt6.QtSvg", lambda: importlib.import_module("PyQt6.QtSvg"))
for module in ("psutil", "pip", "venv"):
    probe(module, lambda module=module: importlib.import_module(module))
def certificates():
    import ssl
    import os
    if ssl.create_default_context().cert_store_stats()["x509_ca"] > 0:
        return
    paths = ssl.get_default_verify_paths()
    # A hashed directory is read lazily (Python 3.14 on Fedora): count files.
    present = any(item and os.path.isfile(item) and os.path.getsize(item) > 0
                  for item in (paths.cafile, paths.openssl_cafile))
    directory = paths.capath or paths.openssl_capath
    present = present or bool(directory and os.path.isdir(directory) and any(os.scandir(directory)))
    assert present, "CA certificates are missing"
probe("ssl", certificates)
def pip_version():
    import pip
    assert tuple(map(int, pip.__version__.split(".")[:2])) >= (22, 3), f"pip {pip.__version__} is older than 22.3"
probe("pip", pip_version)
def svg_plugin():
    from PyQt6.QtGui import QImageReader
    formats = {bytes(fmt).decode("ascii", "ignore").lower() for fmt in QImageReader.supportedImageFormats()}
    assert "svg" in formats, "Qt SVG image plugin is missing (qt6-svg / qt6-qtsvg / libqt6svg6)"
probe("Qt SVG plugin", svg_plugin)
for line in failed:
    print(f"[ERROR]   {line}")
PY
}

# Root for the terminal profile's optional steps: sudo, or doas where that is what there is.
# It never stops the installation: without it the interface still reads everything.
TUI_ROOT=()
tui_can_elevate() {
  [[ "${EUID:-$(id -u)}" -ne 0 ]] || return 0
  if command -v sudo >/dev/null 2>&1; then
    TUI_ROOT=(sudo)
    if [[ ! -t 0 ]]; then sudo -n true 2>/dev/null; else sudo -v; fi
  elif command -v doas >/dev/null 2>&1; then
    TUI_ROOT=(doas)
    if [[ ! -t 0 ]]; then doas -n true 2>/dev/null; else doas true; fi
  else
    return 1
  fi
}

# A path a distribution package installed is that package's to change.
tui_refuse_package_files() {
  local path owner
  for path in "$BIN_DIR/bc250-control-center-tui" "$APP_DIR/apps/tui/app.py"; do
    [[ -e "$path" ]] || continue
    owner=""
    if { command -v pacman >/dev/null 2>&1 && owner="$(LC_ALL=C pacman -Qoq -- "$path" 2>/dev/null)"; } ||
       { command -v rpm >/dev/null 2>&1 && owner="$(LC_ALL=C rpm -qf --qf '%{NAME}\n' -- "$path" 2>/dev/null)"; } ||
       { command -v dpkg-query >/dev/null 2>&1 && owner="$(LC_ALL=C dpkg-query -S -- "$path" 2>/dev/null)"; } ||
       { command -v xbps-query >/dev/null 2>&1 && owner="$(xbps-query -o "$path" 2>/dev/null)"; } ||
       { command -v apk >/dev/null 2>&1 && owner="$(apk info --who-owns "$path" 2>/dev/null)"; }; then
      if [[ -n "$owner" ]]; then
        echo "Error: $path belongs to the system package $owner. Upgrade that package, or choose another PREFIX." >&2
        return 6
      fi
    fi
  done
}
if [[ "$INSTALL_PROFILE" == "tui" ]]; then
  if [[ "$PREFIX" != /* || "$PREFIX" == / ]]; then
    echo "Error: PREFIX must be an absolute directory other than /." >&2
    exit 64
  fi
  tui_refuse_package_files
fi

missing_python_deps=0
missing_python_deps_command=()
missing_python_deps_command_text=""
missing_python_deps_reboot_notice=0
python_gui_deps_missing=0
# Installed privileged files are verified byte for byte with cmp. It belongs
# to diffutils, which a minimal Arch, CachyOS or openSUSE install need not
# carry, and its absence read as "does not match this build". It is installed
# here like the GUI dependencies below; the installer stops only when that
# is not possible.
if [[ "${BC250_SKIP_PRIVILEGED_HELPER:-0}" != "1" ]] && ! command -v cmp >/dev/null 2>&1 && [[ "${BC250_TUI_CHECK:-0}" != "1" ]]; then
  diffutils_command=()
  if [[ -e /run/ostree-booted ]]; then
    : # Image-based systems ship diffutils; layering it would need a reboot.
  elif command -v pacman >/dev/null 2>&1; then
    diffutils_command=(pacman -S --needed --noconfirm diffutils)
  elif command -v apt-get >/dev/null 2>&1; then
    diffutils_command=(apt-get install -y diffutils)
  elif command -v dnf >/dev/null 2>&1; then
    diffutils_command=(dnf install -y diffutils)
  elif command -v zypper >/dev/null 2>&1; then
    diffutils_command=(zypper --non-interactive install diffutils)
  elif command -v emerge >/dev/null 2>&1; then
    diffutils_command=(emerge --ask=n --getbinpkg sys-apps/diffutils)
  elif command -v apk >/dev/null 2>&1; then
    diffutils_command=(apk add --no-progress diffutils)
  fi
  if [[ ${#diffutils_command[@]} -gt 0 && "${BC250_SKIP_DEPENDENCY_INSTALL:-0}" != "1" ]]; then
    echo "Installing diffutils, needed to verify the installed files..."
    if [[ "${diffutils_command[0]}" == "pacman" ]]; then
      prepare_steamos_pacman_install_local
    fi
    if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
      "${diffutils_command[@]}" || true
    elif command -v sudo >/dev/null 2>&1; then
      sudo "${diffutils_command[@]}" || true
    fi
    if is_steamos_install_local; then
      restore_steamos_install_root 0
    fi
  fi
  if ! command -v cmp >/dev/null 2>&1 && [[ "$INSTALL_PROFILE" == "tui" ]]; then
    # The interface itself does not need it; only the protected helpers do.
    echo "Warning: cmp (package diffutils) is missing: the interface is installed without its protected helpers." >&2
    BC250_SKIP_PRIVILEGED_HELPER=1
  elif ! command -v cmp >/dev/null 2>&1; then
    echo "Error: the cmp command (package diffutils) is required to verify the installed files." >&2
    echo "Install diffutils with your package manager, then run this installer again." >&2
    exit 2
  fi
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "Warning: python3 is not installed or is not in PATH." >&2
  python_gui_deps_missing=1
elif [[ "$INSTALL_PROFILE" == "tui" ]]; then
  if ! python3 -c 'import curses, psutil' >/dev/null 2>&1; then
    echo "Warning: Python's curses module or psutil is missing; the terminal interface needs both." >&2
    python_gui_deps_missing=1
  fi
elif ! check_python_gui_runtime; then
  echo "Warning: Python GUI dependencies, QtSvg bindings or web bootstrap tools are missing." >&2
  python_gui_deps_missing=1
fi

# In-place source updates require Git even when the GUI imports already work.
if [[ "$INSTALL_PROFILE" == "desktop" ]] && { ! command -v git >/dev/null 2>&1 || ! command -v openssl >/dev/null 2>&1; }; then
  python_gui_deps_missing=1
fi

# A source install on Debian/Ubuntu must cover the same runtime boundary as
# the .deb.  Check the non-Python tools independently: a host may already have
# PyQt6 while still lacking jq or the pkexec authentication frontend.
if command -v apt-get >/dev/null 2>&1 && {
  [[ "$python_gui_deps_missing" -eq 1 ]] ||
  { [[ "$INSTALL_PROFILE" == "desktop" ]] && { ! command -v jq >/dev/null 2>&1 || ! command -v pkexec >/dev/null 2>&1; }; }
}; then
  debian_polkit_package="pkexec"
  if command -v apt-cache >/dev/null 2>&1 && ! apt-cache show pkexec >/dev/null 2>&1 && apt-cache show policykit-1 >/dev/null 2>&1; then
    debian_polkit_package="policykit-1"
  fi
  missing_python_deps_command=(apt-get install -y python3 python3-psutil git jq)
  # The terminal interface authorizes with sudo: it needs neither polkit nor Qt.
  [[ "$INSTALL_PROFILE" == "tui" ]] || missing_python_deps_command+=("$debian_polkit_package" python3-pyqt6 python3-pyqt6.qtsvg libqt6svg6 python3-pip python3-venv openssl ca-certificates)
  missing_python_deps=1
elif [[ "$python_gui_deps_missing" -eq 1 ]]; then
  # The GUI packages; the terminal profile drops them below. curses ships with
  # Python everywhere except openSUSE, which splits it out.
  gui_packages=()
  if [[ -e /run/ostree-booted ]] && command -v rpm-ostree >/dev/null 2>&1; then
    missing_python_deps_command=(rpm-ostree install --idempotent python3-psutil git)
    gui_packages=(python3-pyqt6 qt6-qtsvg python3-pip openssl ca-certificates)
    missing_python_deps_reboot_notice=1
  elif [[ "$INSTALL_PROFILE" == "tui" ]] && command -v transactional-update >/dev/null 2>&1; then
    missing_python_deps_command=(transactional-update --non-interactive pkg install python3-psutil python3-curses git)
    missing_python_deps_reboot_notice=1
  elif command -v dnf >/dev/null 2>&1; then
    missing_python_deps_command=(dnf install -y python3-psutil git)
    gui_packages=(python3-pyqt6 qt6-qtsvg python3-pip openssl ca-certificates)
  elif command -v pacman >/dev/null 2>&1; then
    missing_python_deps_command=(pacman -S --needed python-psutil git)
    gui_packages=(python-pyqt6 qt6-svg python-pip openssl ca-certificates)
  elif command -v zypper >/dev/null 2>&1; then
    missing_python_deps_command=(zypper --non-interactive install python3-psutil python3-curses git)
    gui_packages=(python3-PyQt6 python3-pip openssl ca-certificates)
  elif [[ "$INSTALL_PROFILE" == "tui" ]] && command -v xbps-install >/dev/null 2>&1; then
    missing_python_deps_command=(xbps-install -Sy python3 python3-psutil git)
  elif command -v emerge >/dev/null 2>&1; then
    missing_python_deps_command=(emerge --ask=n --getbinpkg dev-lang/python dev-python/psutil dev-vcs/git)
    gui_packages=(dev-python/pyqt6 dev-qt/qtsvg dev-python/pip dev-libs/openssl app-misc/ca-certificates)
  elif command -v apk >/dev/null 2>&1; then
    # The same packages the Alpine dependency preparation installs
    # (platform/distros/alpine/prepare-dependencies.sh).
    missing_python_deps_command=(apk add --no-progress bash python3 py3-psutil git jq)
    gui_packages=(polkit py3-qt6 qt6-qtbase qt6-qtsvg py3-pip openssl ca-certificates)
  fi
  if [[ "$INSTALL_PROFILE" == "desktop" && ${#missing_python_deps_command[@]} -gt 0 ]]; then
    missing_python_deps_command+=("${gui_packages[@]}")
  fi
  missing_python_deps=1
fi
if [[ "$missing_python_deps" -eq 1 ]]; then
  if [[ ${#missing_python_deps_command[@]} -gt 0 ]]; then
    printf -v missing_python_deps_command_text '%q ' "${missing_python_deps_command[@]}"
    echo "Install command: sudo ${missing_python_deps_command_text% }" >&2
  fi
fi

if [[ "$INSTALL_PROFILE" == "tui" && "$missing_python_deps" -eq 1 && ${#missing_python_deps_command[@]} -eq 0 ]]; then
  echo "This system's package manager is not known to the installer. Install Python 3.11+ with curses and psutil" >&2
  echo "(Gentoo: USE=ncurses; Batocera ships both), then run it again. Nothing is installed with pip." >&2
fi
if [[ "${BC250_TUI_CHECK:-0}" == "1" ]]; then
  if [[ "$missing_python_deps" -eq 1 ]]; then echo "Runtime: incomplete (Python curses and psutil)."; else echo "Runtime: ready."; fi
  echo "Plan: application in $APP_DIR, launchers in $BIN_DIR, protected helpers in /usr/libexec/bc250-control-center when root is available."
  echo "Nothing was changed."
  exit 0
fi

if [[ ${#missing_python_deps_command[@]} -gt 0 && "${BC250_SKIP_DEPENDENCY_INSTALL:-0}" != "1" ]]; then
  if [[ "$INSTALL_PROFILE" == "tui" ]] && ! tui_can_elevate; then
    echo "[ERROR] Administrator access is needed to install those packages (no sudo or doas, or no password was given)." >&2
    echo "[ERROR] Run the command above as root, then this installer again. No installed code was replaced." >&2
    exit 2
  fi
  prepare_steamos_pacman_install_local
  echo "Installing missing runtime dependencies..."
  if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    [[ "${missing_python_deps_command[0]}" != "apt-get" ]] || apt-get update
    "${missing_python_deps_command[@]}"
  elif [[ "$INSTALL_PROFILE" == "tui" ]]; then
    [[ "${missing_python_deps_command[0]}" != "apt-get" ]] || "${TUI_ROOT[@]}" apt-get update
    "${TUI_ROOT[@]}" "${missing_python_deps_command[@]}"
  elif command -v sudo >/dev/null 2>&1; then
    [[ "${missing_python_deps_command[0]}" != "apt-get" ]] || sudo apt-get update
    sudo "${missing_python_deps_command[@]}"
  else
    echo "Warning: sudo is not available. Install manually: ${missing_python_deps_command_text% }" >&2
  fi
  if is_steamos_install_local; then
    restore_steamos_install_root 0
  fi
elif [[ ${#missing_python_deps_command[@]} -gt 0 ]]; then
  echo "Skipping host dependency installation because BC250_SKIP_DEPENDENCY_INSTALL=1."
fi

if [[ "${BC250_SKIP_DEPENDENCY_INSTALL:-0}" != "1" && "$missing_python_deps_reboot_notice" -eq 0 ]]; then
  if [[ "$INSTALL_PROFILE" == "desktop" ]]; then
    if ! check_python_gui_runtime; then
      # [ERROR] lines are the terminal's own explanation; "Error:" was not,
      # so the installer's exit 2 read as a helper version mismatch.
      echo "[ERROR] The GUI runtime is still incomplete after dependency installation. Probes that failed:" >&2
      # The explainer must never abort this path (set -e): the closing line
      # and the exit status matter more than the detail.
      explain_python_gui_runtime >&2 || true
      echo "[ERROR] No installed application code was replaced. Repair the native packages named above and run the installer again." >&2
      exit 2
    fi
  elif ! python3 -c 'import curses, psutil' >/dev/null 2>&1; then
    echo "[ERROR] The terminal runtime is still incomplete after dependency installation (Python curses or psutil)." >&2
    echo "[ERROR] No installed application code was replaced. Install those packages and run the installer again." >&2
    exit 2
  fi
  missing_python_deps=0
fi

bash "$ROOT_DIR/tools/qa/validate-install-source.sh" "$ROOT_DIR"
require_supported_python

install -dm755 "$APP_DIR" "$BIN_DIR" "$SYSTEMD_USER_DIR" "$DOC_DIR"

# Validate a complete staging copy before replacing the installed Python tree.
# Configuration, profiles and ResourceTools are never component names in this
# swap. They remain untouched even when the default XDG data directory and the
# local application directory share the same parent.
APP_STAGE="$(mktemp -d "${APP_DIR}.update.XXXXXX")"
APP_BACKUP="${APP_DIR}.tree.previous.$$"
VERSION_BACKUP="${APP_DIR}.VERSION.previous.$$"
APP_SWAP_COMPLETE=0
TUI_FILES_READY=0
TUI_FILES=("$BIN_DIR/bc250-control-center" "$BIN_DIR/bc250-control-center-cli"
  "$BIN_DIR/bc250-control-center-tui" "$BIN_DIR/bc250-control-centerd"
  "$DOC_DIR/README.md" "$DOC_DIR/LICENSE" "$DOC_DIR/THIRD_PARTY_NOTICES.md")
APP_HAD_VERSION=0
APP_COMPONENTS=(sdk apps platform packaging assets tools daemon requirements-web.txt BUILD_REVISION BUILD_TYPE)
# Retire only shipped code trees; user data and configuration remain in place.
# Include them in the same backup/rollback transaction as the new layout.
LEGACY_COMPONENTS=(mvc src frontends privileged integrations scripts)
cleanup_application_swap() {
  local status=$?
  trap - EXIT
  if [[ "$status" -ne 0 && "$APP_SWAP_COMPLETE" -eq 1 ]]; then
    echo "Installation failed; rolling back the application code." >&2
    for component in "${APP_COMPONENTS[@]}" "${LEGACY_COMPONENTS[@]}"; do
      rm -rf -- "${APP_DIR:?}/$component"
      if [[ -e "$APP_BACKUP/$component" ]]; then
        mv -- "$APP_BACKUP/$component" "$APP_DIR/$component"
      fi
    done
    rm -f -- "$APP_DIR/VERSION"
    if [[ "$APP_HAD_VERSION" -eq 1 && -f "$VERSION_BACKUP" ]]; then
      mv -- "$VERSION_BACKUP" "$APP_DIR/VERSION"
    fi
  fi
  if [[ "$status" -ne 0 && "$TUI_FILES_READY" -eq 1 ]]; then
    for index in "${!TUI_FILES[@]}"; do
      rm -f -- "${TUI_FILES[$index]}"
      if [[ -e "$APP_BACKUP/files/$index" ]]; then
        cp -a -- "$APP_BACKUP/files/$index" "${TUI_FILES[$index]}"
      fi
    done
  fi
  rm -rf -- "$APP_STAGE"
  if [[ "$status" -eq 0 || "$INSTALL_PROFILE" == "tui" ]]; then
    rm -rf -- "$APP_BACKUP"
    rm -f -- "$VERSION_BACKUP"
  fi
  if restore_steamos_install_root "$status"; then
    exit 0
  else
    exit $?
  fi
}
trap cleanup_application_swap EXIT
if [[ "$INSTALL_PROFILE" == "tui" ]]; then  # an interrupted update puts the launchers back too
  trap 'exit 130' INT
  trap 'exit 143' TERM HUP
  install -d -m700 "$APP_BACKUP/files"
  for index in "${!TUI_FILES[@]}"; do
    if [[ -e "${TUI_FILES[$index]}" ]]; then
      cp -a -- "${TUI_FILES[$index]}" "$APP_BACKUP/files/$index"
    fi
  done
  TUI_FILES_READY=1
fi
# The desktop and the terminal work without it: only the web page is missing then.
python3 "$ROOT_DIR/tools/lib/fetch_web.py" \
  || echo "Warning: the web interface was not installed; run this again when there is a connection." >&2
for component in sdk platform packaging assets; do
  cp -a "$ROOT_DIR/$component" "$APP_STAGE/"
done
# Exclude development-only trees before copying: node_modules can be hundreds
# of megabytes and the Kotlin sources and build cache are not runtime assets.
install -d "$APP_STAGE/apps"
tar -C "$ROOT_DIR/apps" --exclude='./decky/node_modules' --exclude='./web/app' \
  --exclude='__pycache__' --exclude='*.pyc' --exclude='*.pyo' -cf - . \
  | tar -C "$APP_STAGE/apps" -xf -
install -d "$APP_STAGE/daemon"
cp -a "$ROOT_DIR/daemon/Cargo.toml" "$ROOT_DIR/daemon/Cargo.lock" "$ROOT_DIR/daemon/src" "$APP_STAGE/daemon/"
# The web interface ships built (apps/web/dist); its Kotlin sources are development only.
rm -rf -- "$APP_STAGE/apps/web/app"
# Version 1.18 installed its complete Python application in mvc/. Keep it in
# the same rollback transaction, then discard it only after 1.19 is fully
# installed. This prevents a failed privileged-helper update from leaving a
# half-upgraded local installation.
LEGACY_MVC_DETECTED=0
for component in "${LEGACY_COMPONENTS[@]}"; do
  if [[ -e "$APP_DIR/$component" ]]; then
    LEGACY_MVC_DETECTED=1
  fi
done
if [[ "$LEGACY_MVC_DETECTED" -eq 1 ]]; then
  migration_dir="$BC250_USER_STATE_DIR/migration-backups/1.18-to-1.19-$(date -u +%Y%m%dT%H%M%SZ)"
  install -d -m700 "$migration_dir"
  for migration_file in \
    "$BC250_USER_CONFIG_DIR/config.json" \
    "$BC250_USER_CONFIG_DIR/perfiles.json" \
    "$BC250_USER_CONFIG_DIR/ui.conf"; do
    if [[ -f "$migration_file" ]]; then
      install -m600 "$migration_file" "$migration_dir/$(basename "$migration_file")"
    fi
  done
  printf '%s\n' 'BC250 Control Center 1.18 to 1.19 configuration snapshot' > "$migration_dir/README.txt"
fi
# Stage the small opt-in Decky runtime and installed maintenance scripts as
# part of the same application transaction. Development dependencies are
# deliberately excluded.
install -Dm755 "$ROOT_DIR/tools/install-decky-quick-access.sh" \
  "$APP_STAGE/tools/install-decky-quick-access.sh"
install -Dm755 "$ROOT_DIR/tools/uninstall-local.sh" "$APP_STAGE/tools/uninstall-local.sh"
cp -a -- "$ROOT_DIR/tools/install" "$APP_STAGE/tools/install"
install -Dm755 "$ROOT_DIR/tools/maintenance/update-local.sh" \
  "$APP_STAGE/tools/maintenance/update-local.sh"
install -Dm644 "$ROOT_DIR/tools/lib/user-paths.sh" "$APP_STAGE/tools/lib/user-paths.sh"
cp -a -- "$ROOT_DIR/tools/system" "$APP_STAGE/tools/system"
find "$APP_STAGE/tools/system" -type d -name __pycache__ -prune -exec rm -rf -- {} +
find "$APP_STAGE/tools/system" -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete
for decky_runtime in plugin.json package.json main.py dist/index.js \
  bc250cc/__init__.py bc250cc/domain/__init__.py \
  bc250cc/domain/gpu/__init__.py bc250cc/domain/gpu/profiles.py; do
  install -Dm644 \
    "$ROOT_DIR/apps/decky/$decky_runtime" \
    "$APP_STAGE/apps/decky/$decky_runtime"
done
install -m644 "$ROOT_DIR/packaging/VERSION" "$APP_STAGE/VERSION"
bash "$ROOT_DIR/packaging/build-revision.sh" "$ROOT_DIR" > "$APP_STAGE/BUILD_REVISION"
bash "$ROOT_DIR/packaging/build-revision.sh" "$ROOT_DIR" --type > "$APP_STAGE/BUILD_TYPE"
install -m644 "$ROOT_DIR/apps/web/requirements-web.txt" "$APP_STAGE/requirements-web.txt"
PYTHONPYCACHEPREFIX="$APP_STAGE/pycache" python3 -m compileall -q \
  "$APP_STAGE/sdk" "$APP_STAGE/apps" "$APP_STAGE/platform"
rm -rf -- "$APP_STAGE/pycache"
# Same normalisation as stage-package-root.sh: one file left 0600 in the
# source tree (editors create them) made a root install under /usr/local
# unreadable to the desktop user, and the window failed to start.
chmod -R a+rX "$APP_STAGE"
for component in "${APP_COMPONENTS[@]}"; do
  if [[ -e "$APP_DIR/$component" ]]; then
    install -d -m700 "$APP_BACKUP"
    cp -a -- "$APP_DIR/$component" "$APP_BACKUP/$component"
  fi
done
for component in "${LEGACY_COMPONENTS[@]}"; do
  if [[ -e "$APP_DIR/$component" ]]; then
    install -d -m700 "$APP_BACKUP"
    cp -a -- "$APP_DIR/$component" "$APP_BACKUP/$component"
  fi
done
if [[ -f "$APP_DIR/VERSION" ]]; then
  APP_HAD_VERSION=1
  cp -a -- "$APP_DIR/VERSION" "$VERSION_BACKUP"
fi
APP_SWAP_COMPLETE=1
for component in "${APP_COMPONENTS[@]}" "${LEGACY_COMPONENTS[@]}"; do
  rm -rf -- "${APP_DIR:?}/$component"
done
rm -f -- "$APP_DIR/VERSION"
for component in "${APP_COMPONENTS[@]}"; do
  mv -- "$APP_STAGE/$component" "$APP_DIR/$component"
done
mv -- "$APP_STAGE/VERSION" "$APP_DIR/VERSION"
install -Dm644 "$ROOT_DIR/README.md" "$DOC_DIR/README.md"
install -Dm644 "$ROOT_DIR/LICENSE" "$DOC_DIR/LICENSE"
install -Dm644 "$ROOT_DIR/docs/THIRD_PARTY_NOTICES.md" "$DOC_DIR/THIRD_PARTY_NOTICES.md"
for doc in README.md PROVENANCE.md; do
  install -Dm644 "$ROOT_DIR/docs/core-unlock/$doc" "$DOC_DIR/core-unlock/$doc"
done
install -Dm644 "$ROOT_DIR/platform/provisioners/core-unlock/LICENSE" "$DOC_DIR/core-unlock/LICENSE"
# A system package may already own the privileged helpers (pacman -U of a local
# build, the AUR, an RPM or a .deb). Installing over them leaves two versions:
# the package's launcher keeps starting its own, older interface against this
# build's helpers, and removing the package later deletes the helpers this
# install relies on. Say so before the helpers are replaced. Exit statuses only: the
# managers translate their sentences (Spanish SteamOS: "está contenido en").
system_package_owner() {
  local path="$1" owner=""
  if command -v pacman >/dev/null 2>&1 && owner="$(LC_ALL=C pacman -Qoq -- "$path" 2>/dev/null)" && [[ -n "$owner" ]]; then
    printf '%s\n' "${owner%%$'\n'*}"; return 0
  fi
  if command -v rpm >/dev/null 2>&1 && owner="$(LC_ALL=C rpm -qf --qf '%{NAME}\n' -- "$path" 2>/dev/null)" && [[ -n "$owner" ]]; then
    printf '%s\n' "${owner%%$'\n'*}"; return 0
  fi
  if command -v dpkg-query >/dev/null 2>&1 && owner="$(LC_ALL=C dpkg-query -S -- "$path" 2>/dev/null)" && [[ "$owner" == *:* ]]; then
    owner="${owner%%$'\n'*}"; printf '%s\n' "${owner%%:*}"; return 0
  fi
  return 1
}

install_privileged_pwm_components() {
  local helper_source="$ROOT_DIR/platform/provisioners/legacy/bc250-fan-pwm-helper"
  local system_setup_helper_source="$ROOT_DIR/platform/provisioners/system/bc250-system-setup-helper"
  local steamos_helper_source="$ROOT_DIR/platform/provisioners/steamos/bc250-steamos-game-helper"
  local governor_helper_source="$ROOT_DIR/platform/provisioners/governor-config/bc250-governor-config-helper"
  local core_unlock_boot_source="$ROOT_DIR/platform/provisioners/core-unlock/bc250-core-unlock"
  local core_unlock_helper_source="$ROOT_DIR/platform/provisioners/core-unlock/bc250-core-unlock-helper"
  local cpu_smu_helper_source="$ROOT_DIR/platform/provisioners/cpu-oc/bc250-cpu-smu-helper"
  local gddr6_temp_helper_source="$ROOT_DIR/platform/provisioners/legacy/bc250-gddr6-temp-helper"
  local gddr6_temp_reader_source="$ROOT_DIR/platform/provisioners/legacy/bc250-gddr6-temp-reader"
  local openrc_service_helper_source="$ROOT_DIR/platform/provisioners/openrc/bc250-openrc-service-helper"
  local service_helper_source="$ROOT_DIR/platform/provisioners/legacy/bc250-service-helper"
  local maintenance_helper_source="$ROOT_DIR/platform/provisioners/legacy/bc250-maintenance-helper"
  local package_maintenance_source="$ROOT_DIR/packaging/bc250-package-maintenance"
  local package_maintenance_target="/usr/libexec/bc250-control-center/bc250-package-maintenance"
  local quick_access_helper_source="$ROOT_DIR/platform/provisioners/legacy/bc250-quick-access-helper"
  local cu_helper_source="$ROOT_DIR/platform/provisioners/legacy/bc250-cu-helper"
  local cu_helper_target="/usr/libexec/bc250-control-center/bc250-cu-helper"
  local gpu_lab_source="$ROOT_DIR/tools/system/bc250-gpu-voltage-lab.sh"
  local steamos_amdgpu_overlay_source="$ROOT_DIR/tools/system/prepare-steamos-telemetry-oc-overlay.py"
  local cyan_overlay_preflight_source="$ROOT_DIR/platform/provisioners/legacy/bc250-cyan-overlay-preflight"
  local cpu_smu_vendor_source="$ROOT_DIR/platform/provisioners/cpu-oc/bc250_smu_oc_vendor.zip"
  local governor_toml_source="$ROOT_DIR/platform/provisioners/governor-config/governor_toml.py"
  local fan_engine_source="$ROOT_DIR/platform/provisioners/legacy/bc250_fan_engine.py"
  local policy_source="$ROOT_DIR/platform/polkit/io.github.movacx.bc250-control-center.policy"
  local -a elevate=()

  if [[ "${BC250_SKIP_PRIVILEGED_HELPER:-0}" == "1" ]]; then
    echo "Skipping privileged PWM helper because BC250_SKIP_PRIVILEGED_HELPER=1."
    return 0
  fi

  if [[ -e /run/ostree-booted ]]; then
    echo "Warning: immutable rpm-ostree system detected; install the RPM with rpm-ostree for the hardened PWM helper." >&2
    return 0
  fi

  if [[ "$PREFIX" != "/usr" ]] && package_name="$(system_package_owner /usr/libexec/bc250-control-center/bc250-fan-pwm-helper)"; then
    echo "[WARN] BC250 Control Center is also installed as the system package '$package_name'." >&2
    echo "[WARN] This local install replaces that package's privileged helpers in /usr/libexec with this build's," >&2
    echo "[WARN] while the package's own launcher (/usr/bin/bc250-control-center) keeps starting its older interface." >&2
    echo "[WARN] To keep one version: upgrade the package instead (packaging/build-local-pkg.sh, then" >&2
    echo "[WARN] sudo pacman -U dist/bc250-control-center-*-x86_64.pkg.tar.zst), or remove it first (sudo pacman -R $package_name)." >&2
  fi

  if [[ "${EUID:-$(id -u)}" -ne 0 ]]; then
    if [[ "$INSTALL_PROFILE" == "tui" ]] && ! tui_can_elevate; then
      echo "Warning: the protected helpers were not installed: there is no sudo or doas, or no password was given." >&2
      echo "         The interface reads everything; to change hardware settings, run this installer again with" >&2
      echo "         administrator access. A SteamOS account without a password needs one first: passwd" >&2
      return 0
    fi
    if [[ "$INSTALL_PROFILE" != "tui" ]] && ! command -v sudo >/dev/null 2>&1; then
      echo "Warning: sudo is unavailable; the hardened PWM helper and Polkit action were not installed." >&2
      return 0
    fi
    elevate=(sudo)
    [[ "$INSTALL_PROFILE" != "tui" ]] || elevate=("${TUI_ROOT[@]}")
  fi

  # Never report an upgrade as complete with an old or missing system daemon.
  # This check precedes privileged mutations; the application transaction
  # restores the previous release when the required build tool is absent.
  if ! command -v cargo >/dev/null 2>&1 || [[ ! -f "$ROOT_DIR/daemon/Cargo.toml" ]]; then
    echo "Error: Rust cargo and the daemon sources are required to install or upgrade the system service. Install cargo and retry; the previous installation will be restored." >&2
    return 69
  fi

  if is_steamos_install_local; then
    echo "SteamOS detected: temporarily opening the root filesystem for Control Center's privileged helpers..."
    if declare -F bc250_steamos_unlock_root >/dev/null 2>&1; then
      bc250_steamos_unlock_root
    else
      echo "Error: SteamOS root-state guard is unavailable; refusing privileged helper installation." >&2
      return 70
    fi
  fi

  "${elevate[@]}" bash "$ROOT_DIR/packaging/bc250-package-maintenance" repair-permissions

  echo "Installing root-owned privileged helpers and Polkit action..."
  local privileged_backup_dir privileged_status rollback_failed target index
  local -a managed_targets=(
    "/usr/libexec/bc250-control-center/bc250d"
    "/usr/local/bin/bc250ctl"
    "/etc/systemd/system/bc250d.service"
    "/etc/tmpfiles.d/bc250-control-center.conf"
    "/usr/libexec/bc250-control-center/bc250-system-setup-helper"
    "/usr/libexec/bc250-control-center/lib/system_setup_web_firewall.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_quick_auth.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_mdns.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_common.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_memory.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_acpi.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_telemetry.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_kernel_args.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_bazzite_boot.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_ttm.py"
    "/usr/libexec/bc250-control-center/lib/system_setup_vram.py"
    "/usr/libexec/bc250-control-center/lib/acpi_payload.py"
    "/usr/libexec/bc250-control-center/lib/bc250_contract.py"
    "/usr/libexec/bc250-control-center/lib/bc250_fan_engine.py"
    "$cu_helper_target"
    "$SYSTEM_PRIV_HELPER"
    "$SYSTEM_STEAMOS_GAME_HELPER"
    "$SYSTEM_STEAMOS_TOOLKIT_RUNNER"
    "$SYSTEM_STEAMOS_TOOLKIT_CHECK"
    "$SYSTEM_STEAMOS_TOOLKIT_RUNTIME"
    "$SYSTEM_QUICK_ACCESS_HELPER"
    "$SYSTEM_GOVERNOR_CONFIG_HELPER"
    "$SYSTEM_CORE_UNLOCK_HELPER"
    "$SYSTEM_CORE_UNLOCK_BOOT"
    "$SYSTEM_CPU_SMU_HELPER"
    "$SYSTEM_GDDR6_TEMP_HELPER"
    "$SYSTEM_GDDR6_TEMP_READER"
    "$SYSTEM_OPENRC_SERVICE_HELPER"
    "$SYSTEM_SERVICE_HELPER"
    "$SYSTEM_MAINTENANCE_HELPER"
    "$package_maintenance_target"
    "$SYSTEM_GPU_LAB_SCRIPT"
    "$SYSTEM_STEAMOS_AMDGPU_OVERLAY"
    "$SYSTEM_CYAN_OVERLAY_PREFLIGHT"
    "$SYSTEM_CYAN_OVERLAY_DROPIN"
    "$SYSTEM_CPU_SMU_VENDOR"
    "$SYSTEM_CPU_SMU_CONFIG"
    "$SYSTEM_GOVERNOR_TOML_IMPLEMENTATION"
    "$LEGACY_CORE_UNLOCK_IMPLEMENTATION"
    "$SYSTEM_POLKIT_ACTION"
    "/etc/cyan-skillfish-governor-smu/config.toml"
  )
  local -a target_existed=()
  # Keep rollback material outside the caller's writable namespace. Otherwise
  # a user could tamper with a saved helper and have sudo restore it as root.
  privileged_backup_dir="$("${elevate[@]}" mktemp -d /var/tmp/bc250-privileged-backup.XXXXXX)"
  "${elevate[@]}" chmod 0700 "$privileged_backup_dir"

  # Snapshot every privileged file that this function can mutate.  The
  # application tree has its own transaction above; this gives /usr/libexec,
  # Polkit and the optional Cyan config the same fail-closed behavior.
  for index in "${!managed_targets[@]}"; do
    target="${managed_targets[$index]}"
    if "${elevate[@]}" test -e "$target"; then
      target_existed[$index]=1
      "${elevate[@]}" cp -a -- "$target" "$privileged_backup_dir/$index"
    else
      target_existed[$index]=0
    fi
  done

  set +e
  (
    set -e
    # Normalize parent directories as well as helper files.  An older package
    # built under a permissive umask could leave this trust boundary writable
    # by the group, causing every hardened helper to reject its own imports.
    "${elevate[@]}" install -d -m0755 /usr/libexec/bc250-control-center /usr/libexec/bc250-control-center/lib
    "${elevate[@]}" install -Dm755 "$system_setup_helper_source" /usr/libexec/bc250-control-center/bc250-system-setup-helper
  for setup_module in system_setup_web_firewall.py system_setup_quick_auth.py system_setup_mdns.py system_setup_common.py system_setup_memory.py system_setup_acpi.py system_setup_telemetry.py system_setup_kernel_args.py system_setup_bazzite_boot.py system_setup_ttm.py system_setup_vram.py acpi_payload.py; do
      "${elevate[@]}" install -Dm644 "$ROOT_DIR/platform/provisioners/system/$setup_module" "/usr/libexec/bc250-control-center/lib/$setup_module"
    done
    "${elevate[@]}" install -Dm644 "$ROOT_DIR/sdk/contract/bc250_contract.py" "/usr/libexec/bc250-control-center/lib/bc250_contract.py"
    "${elevate[@]}" install -Dm644 "$ROOT_DIR/platform/provisioners/legacy/bc250_fan_engine.py" "/usr/libexec/bc250-control-center/lib/bc250_fan_engine.py"
    "${elevate[@]}" install -Dm755 "$helper_source" "$SYSTEM_PRIV_HELPER"
    "${elevate[@]}" install -Dm755 "$cu_helper_source" "$cu_helper_target"
    "${elevate[@]}" install -Dm755 "$steamos_helper_source" "$SYSTEM_STEAMOS_GAME_HELPER"
    "${elevate[@]}" install -Dm755 "$ROOT_DIR/tools/system/run-steamos-real-toolkit.py" "$SYSTEM_STEAMOS_TOOLKIT_RUNNER"
    "${elevate[@]}" install -Dm755 "$ROOT_DIR/tools/system/check-steamos-toolkit-conflicts.py" "$SYSTEM_STEAMOS_TOOLKIT_CHECK"
    "${elevate[@]}" install -Dm644 "$ROOT_DIR/platform/provisioners/steamos/bc250_steamos_toolkit_runtime.zip" "$SYSTEM_STEAMOS_TOOLKIT_RUNTIME"
    "${elevate[@]}" install -Dm755 "$quick_access_helper_source" "$SYSTEM_QUICK_ACCESS_HELPER"
    "${elevate[@]}" install -Dm755 "$governor_helper_source" "$SYSTEM_GOVERNOR_CONFIG_HELPER"
    "${elevate[@]}" install -Dm755 "$core_unlock_boot_source" "$SYSTEM_CORE_UNLOCK_BOOT"
    "${elevate[@]}" install -Dm755 "$core_unlock_helper_source" "$SYSTEM_CORE_UNLOCK_HELPER"
    "${elevate[@]}" install -Dm755 "$cpu_smu_helper_source" "$SYSTEM_CPU_SMU_HELPER"
    "${elevate[@]}" install -Dm755 "$gddr6_temp_helper_source" "$SYSTEM_GDDR6_TEMP_HELPER"
    "${elevate[@]}" install -Dm755 "$gddr6_temp_reader_source" "$SYSTEM_GDDR6_TEMP_READER"
    "${elevate[@]}" install -Dm755 "$openrc_service_helper_source" "$SYSTEM_OPENRC_SERVICE_HELPER"
    "${elevate[@]}" install -Dm755 "$service_helper_source" "$SYSTEM_SERVICE_HELPER"
    "${elevate[@]}" install -Dm755 "$maintenance_helper_source" "$SYSTEM_MAINTENANCE_HELPER"
    cargo build --release --manifest-path "$ROOT_DIR/daemon/Cargo.toml"
    "${elevate[@]}" install -Dm755 "$ROOT_DIR/daemon/target/release/bc250d" /usr/libexec/bc250-control-center/bc250d
    "${elevate[@]}" install -Dm755 "$ROOT_DIR/daemon/target/release/bc250ctl" /usr/local/bin/bc250ctl
    "${elevate[@]}" install -Dm644 "$ROOT_DIR/platform/systemd/system/bc250d.service" /etc/systemd/system/bc250d.service
    "${elevate[@]}" install -Dm644 "$ROOT_DIR/platform/systemd/tmpfiles.d/bc250-control-center.conf" /etc/tmpfiles.d/bc250-control-center.conf
    "${elevate[@]}" install -Dm755 "$package_maintenance_source" "$package_maintenance_target"
    "${elevate[@]}" install -Dm755 "$gpu_lab_source" "$SYSTEM_GPU_LAB_SCRIPT"
    "${elevate[@]}" install -Dm755 "$steamos_amdgpu_overlay_source" "$SYSTEM_STEAMOS_AMDGPU_OVERLAY"
    "${elevate[@]}" install -Dm755 "$cyan_overlay_preflight_source" "$SYSTEM_CYAN_OVERLAY_PREFLIGHT"
    # Same file the packages ship, so the two installation paths cannot drift.
    "${elevate[@]}" install -Dm644 \
      "$ROOT_DIR/platform/systemd/system/91-bc250-control-center-overlay-preflight.conf" \
      "$SYSTEM_CYAN_OVERLAY_DROPIN"
    "${elevate[@]}" install -Dm644 "$cpu_smu_vendor_source" "$SYSTEM_CPU_SMU_VENDOR"
    # The boot OC config contains only frequency, scale and temperature.  Keep
    # it root-owned but world-readable so the unprivileged GUI can validate
    # exactly what will be applied at boot.  Older hardened builds used 0600,
    # which made a valid config look corrupt to the desktop telemetry reader.
    if "${elevate[@]}" test -e "$SYSTEM_CPU_SMU_CONFIG"; then
      config_owner="$("${elevate[@]}" stat -c '%u' "$SYSTEM_CPU_SMU_CONFIG" 2>/dev/null || true)"
      config_type="$("${elevate[@]}" stat -c '%F' "$SYSTEM_CPU_SMU_CONFIG" 2>/dev/null || true)"
      if [[ "$config_owner" == "0" && "$config_type" == "regular file" ]]; then
        "${elevate[@]}" chmod 0644 "$SYSTEM_CPU_SMU_CONFIG"
      else
        echo "Warning: existing $SYSTEM_CPU_SMU_CONFIG was not normalized because it is not a root-owned regular file." >&2
      fi
    fi
    "${elevate[@]}" install -Dm644 "$governor_toml_source" "$SYSTEM_GOVERNOR_TOML_IMPLEMENTATION"
    "${elevate[@]}" rm -f -- "$LEGACY_CORE_UNLOCK_IMPLEMENTATION"
    "${elevate[@]}" install -Dm644 "$policy_source" "$SYSTEM_POLKIT_ACTION"
    for helper_pair in \
      "$system_setup_helper_source:/usr/libexec/bc250-control-center/bc250-system-setup-helper" \
      "$cu_helper_source:$cu_helper_target" \
      "$helper_source:$SYSTEM_PRIV_HELPER" \
      "$steamos_helper_source:$SYSTEM_STEAMOS_GAME_HELPER" \
      "$ROOT_DIR/tools/system/run-steamos-real-toolkit.py:$SYSTEM_STEAMOS_TOOLKIT_RUNNER" \
      "$ROOT_DIR/tools/system/check-steamos-toolkit-conflicts.py:$SYSTEM_STEAMOS_TOOLKIT_CHECK" \
      "$governor_helper_source:$SYSTEM_GOVERNOR_CONFIG_HELPER" \
      "$core_unlock_boot_source:$SYSTEM_CORE_UNLOCK_BOOT" \
      "$core_unlock_helper_source:$SYSTEM_CORE_UNLOCK_HELPER" \
      "$cpu_smu_helper_source:$SYSTEM_CPU_SMU_HELPER" \
      "$gddr6_temp_helper_source:$SYSTEM_GDDR6_TEMP_HELPER" \
      "$gddr6_temp_reader_source:$SYSTEM_GDDR6_TEMP_READER" \
      "$openrc_service_helper_source:$SYSTEM_OPENRC_SERVICE_HELPER" \
      "$service_helper_source:$SYSTEM_SERVICE_HELPER" \
      "$maintenance_helper_source:$SYSTEM_MAINTENANCE_HELPER" \
      "$package_maintenance_source:$package_maintenance_target" \
      "$gpu_lab_source:$SYSTEM_GPU_LAB_SCRIPT" \
      "$steamos_amdgpu_overlay_source:$SYSTEM_STEAMOS_AMDGPU_OVERLAY" \
      "$cyan_overlay_preflight_source:$SYSTEM_CYAN_OVERLAY_PREFLIGHT"; do
      helper_source_path="${helper_pair%%:*}"
      helper_installed_path="${helper_pair#*:}"
      if ! cmp -s "$helper_source_path" "$helper_installed_path"; then
        echo "ERROR: installed privileged helper does not match this build: $helper_installed_path" >&2
        exit 1
      fi
      helper_metadata="$("${elevate[@]}" stat -c '%u:%a' "$helper_installed_path")"
      if [[ "$helper_metadata" != "0:755" ]]; then
        echo "ERROR: privileged helper must be root-owned mode 0755: $helper_installed_path" >&2
        exit 1
      fi
    done
    for implementation_pair in \
      "$governor_toml_source:$SYSTEM_GOVERNOR_TOML_IMPLEMENTATION" \
      "$fan_engine_source:/usr/libexec/bc250-control-center/lib/bc250_fan_engine.py" \
      "$cpu_smu_vendor_source:$SYSTEM_CPU_SMU_VENDOR" \
      "$ROOT_DIR/platform/provisioners/steamos/bc250_steamos_toolkit_runtime.zip:$SYSTEM_STEAMOS_TOOLKIT_RUNTIME"; do
      implementation_source_path="${implementation_pair%%:*}"
      implementation_installed_path="${implementation_pair#*:}"
      if ! cmp -s "$implementation_source_path" "$implementation_installed_path"; then
        echo "ERROR: installed privileged implementation does not match this build: $implementation_installed_path" >&2
        exit 1
      fi
      implementation_metadata="$("${elevate[@]}" stat -c '%u:%a' "$implementation_installed_path")"
      if [[ "$implementation_metadata" != "0:644" ]]; then
        echo "ERROR: privileged implementation must be root-owned mode 0644: $implementation_installed_path" >&2
        exit 1
      fi
    done
    for trusted_directory in /usr/libexec/bc250-control-center /usr/libexec/bc250-control-center/lib; do
      trusted_directory_metadata="$("${elevate[@]}" stat -c '%u:%a' "$trusted_directory")"
      if [[ "$trusted_directory_metadata" != "0:755" ]]; then
        echo "ERROR: privileged directory must be root-owned mode 0755: $trusted_directory" >&2
        exit 1
      fi
    done
    expected_game_helper_protocol="$(sed -n 's/^BC250_HELPER_PROTOCOL=//p' "$steamos_helper_source" | head -n1)"
    if [[ ! "$expected_game_helper_protocol" =~ ^[0-9]+$ ]] || \
       ! grep -q "^BC250_HELPER_PROTOCOL=${expected_game_helper_protocol}$" "$SYSTEM_STEAMOS_GAME_HELPER"; then
      echo "ERROR: the installed SteamOS Game Mode helper protocol marker is missing or stale." >&2
      exit 1
    fi

    # On unless this account turned it off; never a reason to fail an install.
    "${elevate[@]}" /usr/libexec/bc250-control-center/bc250-system-setup-helper quick-auth-default 2>/dev/null \
      | grep "without the password" || true

    # Normalize only unambiguous legacy frequency-range layouts. This edit is
    # idempotent, preserves user values and every unrelated TOML byte, and is
    # deliberately performed while install/update already has root authority.
    #
    # The file belongs to the governor, and other toolkits edit it too. One of
    # them leaving it unreadable (a key written twice, GitHub issue #1) used to
    # fail this step and roll back the whole installation. Identical repeats
    # are now repaired by the helper; anything else is reported and left alone.
    if [[ -f /etc/cyan-skillfish-governor-smu/config.toml ]]; then
      if ! "${elevate[@]}" "$SYSTEM_GOVERNOR_CONFIG_HELPER" migrate-legacy-frequency-range; then
        echo "WARNING: /etc/cyan-skillfish-governor-smu/config.toml could not be normalized and was left unchanged." >&2
        echo "         Fix the line reported above, then apply the GPU range again from BC250 Control Center." >&2
      fi
    fi
    if [[ -d /run/systemd/system ]] && command -v systemctl >/dev/null 2>&1; then
      "${elevate[@]}" systemctl daemon-reload
      if [[ -f /etc/systemd/system/bc250d.service ]]; then
        if ! "${elevate[@]}" systemctl enable bc250d.service; then
          echo "WARNING: bc250d could not be enabled at startup; check systemctl status bc250d.service." >&2
        fi
        if ! "${elevate[@]}" systemctl restart bc250d.service; then
          echo "WARNING: bc250d could not be started; hardware controls may use their existing fallback. Check systemctl status bc250d.service." >&2
        fi
      fi
    fi
  )
  privileged_status=$?
  set -e

  if [[ "$privileged_status" -ne 0 ]]; then
    echo "Privileged component installation failed; restoring the previous privileged state." >&2
    rollback_failed=0
    for index in "${!managed_targets[@]}"; do
      target="${managed_targets[$index]}"
      if ! "${elevate[@]}" rm -f -- "$target"; then
        rollback_failed=1
        continue
      fi
      if [[ "${target_existed[$index]}" -eq 1 ]]; then
        if ! "${elevate[@]}" mkdir -p -- "$(dirname "$target")" || \
           ! "${elevate[@]}" cp -a -- "$privileged_backup_dir/$index" "$target"; then
          rollback_failed=1
        fi
      fi
    done
    "${elevate[@]}" rm -rf -- "$privileged_backup_dir"
    if [[ "$rollback_failed" -ne 0 ]]; then
      echo "ERROR: privileged rollback was incomplete; run Health Check before using hardware controls." >&2
      return 1
    fi
    if [[ -d /run/systemd/system ]] && command -v systemctl >/dev/null 2>&1; then
      "${elevate[@]}" systemctl daemon-reload || true
    fi
    return "$privileged_status"
  fi

  "${elevate[@]}" rm -rf -- "$privileged_backup_dir"
}

install_privileged_pwm_components
if is_steamos_install_local; then
  restore_steamos_install_root 0
fi
# Replace launchers only after both the application-tree and privileged-file
# transactions succeeded. Old 1.18 launchers remain usable during rollback.
install -Dm755 "$ROOT_DIR/tools/entrypoints/bc250-control-center" "$BIN_DIR/bc250-control-center"
install -Dm755 "$ROOT_DIR/tools/entrypoints/bc250-control-center-cli" "$BIN_DIR/bc250-control-center-cli"
install -Dm755 "$ROOT_DIR/tools/entrypoints/bc250-control-center-tui" "$BIN_DIR/bc250-control-center-tui"
install -Dm755 "$ROOT_DIR/tools/entrypoints/bc250-control-centerd" "$BIN_DIR/bc250-control-centerd"
if [[ "$INSTALL_PROFILE" == "desktop" ]]; then
rm -f "$ICON_DIR/scalable/apps/bc250-control-center.svg"
# 16 and 24 matter: the window manager and the task switcher ask for them,
# and without an exact match they downscale 32 and lose the outline.
for size in 16 24 32 48 64 128 256 512 1024; do
  install -Dm644 "$ROOT_DIR/assets/icons/bc250-control-center-${size}.png" "$ICON_DIR/${size}x${size}/apps/bc250-control-center.png"
done
desktop_file="$DESKTOP_DIR/io.github.movacx.bc250-control-center.desktop"
install -Dm644 "$ROOT_DIR/platform/desktop-entry/io.github.movacx.bc250-control-center.desktop" "$desktop_file"
sed -i "s|^Exec=.*|Exec=$BIN_DIR/bc250-control-center|" "$desktop_file"
install -Dm644 "$ROOT_DIR/platform/desktop-entry/io.github.movacx.bc250-control-center.metainfo.xml" "$METAINFO_DIR/io.github.movacx.bc250-control-center.metainfo.xml"
fi

# Tell the desktop that the icon changed.
#
# The uninstaller has always refreshed these caches and the installer never
# did, which made a reinstall the one case that went wrong: uninstalling
# rebuilt the icon cache *after* deleting the icons, then installing wrote new
# ones without telling anyone. Launchers kept reading a cache that described
# the previous icon, so the files on disk were right and the desktop still
# showed the old artwork.
#
# ``-t`` because a per-user hicolor directory has no index.theme of its own;
# without it gtk-update-icon-cache refuses and the stale cache survives. Every
# one of these is optional and advisory, so none of them may fail the install.
#
# Only for a prefix a desktop actually reads, matching the uninstaller. Writing
# an icon cache into a staging root would leave a file behind that nothing
# created on purpose and nothing removes.
install_runtime_prefix=0
[[ "$INSTALL_PROFILE" == "desktop" ]] && case "$PREFIX" in
  /usr|/usr/local|"$HOME/.local") install_runtime_prefix=1 ;;
esac
if [[ "$install_runtime_prefix" -eq 1 ]]; then
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$DESKTOP_DIR" >/dev/null 2>&1 || true
fi
for icon_cache_tool in gtk-update-icon-cache gtk4-update-icon-cache; do
  if command -v "$icon_cache_tool" >/dev/null 2>&1; then
    "$icon_cache_tool" -q -f -t "$ICON_DIR" >/dev/null 2>&1 || true
  fi
done
# Plasma keeps its own icon and service caches and only notices through these.
rm -f "${XDG_CACHE_HOME:-$HOME/.cache}/icon-cache.kcache" 2>/dev/null || true
for sycoca_tool in kbuildsycoca6 kbuildsycoca5; do
  if command -v "$sycoca_tool" >/dev/null 2>&1; then
    "$sycoca_tool" --noincremental >/dev/null 2>&1 || true
    break
  fi
done
if command -v xdg-desktop-menu >/dev/null 2>&1; then
  xdg-desktop-menu forceupdate >/dev/null 2>&1 || true
fi
fi
expected_user_systemd_dir="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
daemon_reload_attempted=0
if [[ -d /run/systemd/system ]]; then
  install -Dm644 "$ROOT_DIR/platform/systemd/user/bc250-control-centerd.service" "$SYSTEMD_USER_DIR/bc250-control-centerd.service"
  sed -i "s|^ExecStart=.*|ExecStart=$BIN_DIR/bc250-control-centerd|" "$SYSTEMD_USER_DIR/bc250-control-centerd.service"
  if [[ "$SYSTEMD_USER_DIR" != "$PREFIX/lib/systemd/user" ]]; then
    rm -f "$PREFIX/lib/systemd/user/bc250-control-centerd.service"
  fi
  if [[ "${EUID:-$(id -u)}" -ne 0 && "$SYSTEMD_USER_DIR" == "$expected_user_systemd_dir" ]] \
    && command -v systemctl >/dev/null 2>&1; then
    systemctl --user daemon-reload >/dev/null 2>&1 || true
    daemon_reload_attempted=1
  fi
fi

echo "Installed in $PREFIX"
[[ "$INSTALL_PROFILE" == "tui" ]] || echo "GUI: $BIN_DIR/bc250-control-center"
echo "CLI: $BIN_DIR/bc250-control-center-cli"
echo "Terminal interface: $BIN_DIR/bc250-control-center-tui"
if [[ ! -d /run/systemd/system ]]; then
  echo "Background daemon: not installed without an active systemd user manager; Desktop Mode refresh remains available."
else
  echo "Optional daemon: systemctl --user enable --now bc250-control-centerd.service"
fi
if [[ "${BC250_SKIP_PRIVILEGED_HELPER:-0}" == "1" ]]; then
  echo "Privileged helpers: intentionally skipped for this installation."
elif [[ -x "$SYSTEM_PRIV_HELPER" ]]; then
  echo "PWM helper: $SYSTEM_PRIV_HELPER"
  if [[ -x "$SYSTEM_STEAMOS_GAME_HELPER" ]]; then
    echo "SteamOS Game Mode helper: $SYSTEM_STEAMOS_GAME_HELPER"
  fi
  if [[ -x "$SYSTEM_CORE_UNLOCK_HELPER" ]]; then
    echo "CPU core unlock helper: $SYSTEM_CORE_UNLOCK_HELPER (temporary unlock and bundled boot service)"
  else
    echo "CPU core unlock helper: not ready; rerun this installer with sudo access."
  fi
  if [[ -x "$SYSTEM_GDDR6_TEMP_HELPER" ]]; then
    echo "GDDR6 memory-temperature helper: $SYSTEM_GDDR6_TEMP_HELPER (official clone launcher ready)"
  else
    echo "GDDR6 memory-temperature helper: not ready; rerun this installer with sudo access."
  fi
else
  echo "PWM helper: not installed; use a native package or rerun with sudo access for hardened PWM control."
fi
if [[ ! -d /run/systemd/system ]]; then
  echo "Daemon reload: skipped because systemd is not the active init"
elif [[ "$daemon_reload_attempted" -eq 1 ]]; then
  echo "Daemon reload: attempted for the active user service directory"
else
  echo "Daemon reload: not needed for this installation prefix"
fi
if [[ -d /run/systemd/system ]]; then
  echo "If systemd still does not find the daemon, run: systemctl --user daemon-reload"
fi
echo "Uninstall: PREFIX=\"$PREFIX\" $APP_DIR/tools/uninstall-local.sh"
if [[ "$missing_python_deps" -eq 1 ]]; then
  echo "Important: install the Python dependencies above before opening the app."
  if [[ "$missing_python_deps_reboot_notice" -eq 1 ]]; then
    echo "Bazzite/Fedora Atomic note: reboot after rpm-ostree installs new packages, then open the app again."
  fi
fi
case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) echo "Note: $BIN_DIR is not in PATH. Use the full commands above or add it to your shell PATH." ;;
esac
