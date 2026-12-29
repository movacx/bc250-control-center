#!/usr/bin/env bash
set -euo pipefail

SCRIPT_PATH="$(readlink -f "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(dirname "$SCRIPT_PATH")"
if [[ -f "$SCRIPT_DIR/../lib/user-paths.sh" ]]; then
  source "$SCRIPT_DIR/../lib/user-paths.sh"
elif [[ -f "$SCRIPT_DIR/lib/user-paths.sh" ]]; then
  # shellcheck source=lib/user-paths.sh
  source "$SCRIPT_DIR/lib/user-paths.sh"
elif [[ -f "$SCRIPT_DIR/../tools/lib/user-paths.sh" ]]; then
  # Repository invocation.
  source "$SCRIPT_DIR/../tools/lib/user-paths.sh"
else
  echo "Error: missing tools/lib/user-paths.sh; refusing an incomplete uninstall." >&2
  exit 1
fi
bc250_resolve_user_paths
if [[ -z "${PREFIX:-}" ]]; then
  if [[ "$SCRIPT_PATH" == */share/bc250-control-center/tools/install/uninstall-local.sh ]]; then
    PREFIX="${SCRIPT_PATH%/share/bc250-control-center/tools/install/uninstall-local.sh}"
  elif [[ "$SCRIPT_PATH" == */share/bc250-control-center/tools/uninstall-local.sh ]]; then
    PREFIX="${SCRIPT_PATH%/share/bc250-control-center/tools/uninstall-local.sh}"
  elif [[ "${EUID:-$(id -u)}" -ne 0 ]]; then
    PREFIX="$HOME/.local"
  else
    PREFIX="/usr/local"
  fi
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
SYSTEM_CU_HELPER="/usr/libexec/bc250-control-center/bc250-cu-helper"
SYSTEM_GOVERNOR_CONFIG_HELPER="/usr/libexec/bc250-control-center/bc250-governor-config-helper"
SYSTEM_CORE_UNLOCK_HELPER="/usr/libexec/bc250-control-center/bc250-core-unlock-helper"
SYSTEM_CORE_UNLOCK_BOOT="/usr/libexec/bc250-control-center/bc250-core-unlock"
SYSTEM_CPU_SMU_HELPER="/usr/libexec/bc250-control-center/bc250-cpu-smu-helper"
SYSTEM_GDDR6_TEMP_HELPER="/usr/libexec/bc250-control-center/bc250-gddr6-temp-helper"
SYSTEM_GDDR6_TEMP_READER="/usr/libexec/bc250-control-center/bc250-gddr6-temp-reader"
SYSTEM_OPENRC_SERVICE_HELPER="/usr/libexec/bc250-control-center/bc250-openrc-service-helper"
SYSTEM_SERVICE_HELPER="/usr/libexec/bc250-control-center/bc250-service-helper"
SYSTEM_MAINTENANCE_HELPER="/usr/libexec/bc250-control-center/bc250-maintenance-helper"
SYSTEM_QUICK_ACCESS_HELPER="/usr/libexec/bc250-control-center/bc250-quick-access-helper"
SYSTEM_DECKY_PROFILES_DIR="/etc/bc250-control-center"
SYSTEM_GPU_LAB_SCRIPT="/usr/libexec/bc250-control-center/bc250-gpu-voltage-lab.sh"
SYSTEM_STEAMOS_AMDGPU_OVERLAY="/usr/libexec/bc250-control-center/bc250-steamos-amdgpu-overlay"
SYSTEM_CYAN_OVERLAY_PREFLIGHT="/usr/libexec/bc250-control-center/bc250-cyan-overlay-preflight"
SYSTEM_CYAN_OVERLAY_DROPIN="/etc/systemd/system/cyan-skillfish-governor-smu.service.d/91-bc250-control-center-overlay-preflight.conf"
SYSTEM_STEAMOS_AMDGPU_BACKEND_DIR="/usr/libexec/bc250-control-center/steamos-amdgpu-backend"
SYSTEM_CPU_SMU_VENDOR="/usr/libexec/bc250-control-center/lib/bc250_smu_oc_vendor.zip"
SYSTEM_GOVERNOR_TOML_IMPLEMENTATION="/usr/libexec/bc250-control-center/lib/governor_toml.py"
SYSTEM_CONTRACT_IMPLEMENTATION="/usr/libexec/bc250-control-center/lib/bc250_contract.py"
SYSTEM_FAN_ENGINE_IMPLEMENTATION="/usr/libexec/bc250-control-center/lib/bc250_fan_engine.py"
LEGACY_CORE_UNLOCK_IMPLEMENTATION="/usr/libexec/bc250-control-center/lib/core_unlock.py"
SYSTEM_POLKIT_ACTION="/usr/share/polkit-1/actions/io.github.movacx.bc250-control-center.policy"

if [[ "${EUID:-$(id -u)}" -ne 0 && "$PREFIX" == "$HOME/.local" ]]; then
  SYSTEMD_USER_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
fi

YES=0
DRY_RUN=0
PURGE_USER_DATA=0
KEEP_PRIVILEGED=0

usage() {
  cat <<USAGE
BC250 Control Center local uninstaller

Usage:
  PREFIX="\$HOME/.local" ./tools/uninstall-local.sh [options]
  sudo ./tools/uninstall-local.sh [options]

Options:
  -y, --yes             Do not ask for confirmation.
  --dry-run             Show what would be removed, but do not delete anything.
  --purge-user-data     Also remove app config, data, state and cache from the resolved XDG paths.
  --keep-privileged     Keep global helpers, Polkit policy and managed CPU boot service.
  -h, --help            Show this help.

This removes only files installed by tools/install-local.sh.
It does not uninstall system dependencies, AUR/RPM packages, cyan-skillfish-governor,
UMR, or unrelated persistent CPU OC services. A service created by this build is disabled before its helper is removed.
The BC250 Quick Access plugin is removed when its identity can be verified; Decky Loader itself is kept.
USAGE
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -y|--yes) YES=1 ;;
    --dry-run) DRY_RUN=1 ;;
    --purge-user-data) PURGE_USER_DATA=1 ;;
    --keep-privileged) KEEP_PRIVILEGED=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 2 ;;
  esac
  shift
done


disable_managed_cpu_service() {
  local unit="/etc/systemd/system/bc250-smu-oc.service"
  local openrc_unit="/etc/init.d/bc250-smu-oc"
  local openrc=0
  [[ -f /run/openrc/softlevel ]] && command -v rc-service >/dev/null 2>&1 && openrc=1
  if [[ "$openrc" -eq 1 ]]; then
    [[ -f "$openrc_unit" ]] || return 0
  elif [[ ! -f "$unit" ]] || ! grep -Fq "$SYSTEM_CPU_SMU_HELPER apply-config" "$unit" 2>/dev/null; then
    return 0
  fi
  echo "Disabling BC250 CPU boot service because it depends on the helper being uninstalled."
  if [[ "$DRY_RUN" -eq 1 ]]; then
    return 0
  fi
  if [[ "$openrc" -eq 1 ]]; then
    # Delegate OpenRC ownership/content verification to the privileged helper.
    # It refuses to remove a user-modified script rather than deleting a
    # potentially unrelated boot action during an uninstall.
    if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
      "$SYSTEM_CPU_SMU_HELPER" disable-boot
    elif command -v sudo >/dev/null 2>&1; then
      sudo "$SYSTEM_CPU_SMU_HELPER" disable-boot
    else
      echo "Error: disable the OpenRC bc250-smu-oc service before uninstalling." >&2
      return 1
    fi
  elif [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    systemctl disable --now bc250-smu-oc.service || true
    systemctl reset-failed bc250-smu-oc.service >/dev/null 2>&1 || true
    systemctl daemon-reload || true
  elif command -v sudo >/dev/null 2>&1; then
    sudo systemctl disable --now bc250-smu-oc.service || true
    sudo systemctl reset-failed bc250-smu-oc.service >/dev/null 2>&1 || true
    sudo systemctl daemon-reload || true
  else
    echo "Error: persistent CPU service depends on the installed CPU helper; disable it before uninstalling." >&2
    return 1
  fi
}

disable_managed_fan_service() {
  # GitHub #15: the system fan control service runs the fan helper from boot.
  # Removing the helper under it would leave a unit that fails every boot, so
  # the helper itself stops the service, hands the fan back to firmware and
  # drops its policy first. It refuses to touch a unit it did not write.
  local unit="/etc/systemd/system/bc250-fan-control.service"
  local openrc_unit="/etc/init.d/bc250-fan-control"
  [[ -f "$unit" || -f "$openrc_unit" ]] || return 0
  [[ -x "$SYSTEM_PRIV_HELPER" ]] || return 0
  echo "Disabling BC250 system fan control because it depends on the helper being uninstalled."
  if [[ "$DRY_RUN" -eq 1 ]]; then
    return 0
  fi
  local -a elevate=()
  if [[ "${EUID:-$(id -u)}" -ne 0 ]]; then
    command -v sudo >/dev/null 2>&1 || {
      echo "Error: turn off control from boot in the Fans page before uninstalling." >&2
      return 1
    }
    elevate=(sudo)
  fi
  local reply
  reply="$(printf 'CONTROL DISABLE\nEXIT\n' | "${elevate[@]}" "$SYSTEM_PRIV_HELPER" | sed -n '2p')"
  case "$reply" in
    OK*) ;;
    *) echo "Warning: the fan helper reported: ${reply:-no answer}" >&2 ;;
  esac
}

#: Files a system package owns, or that sit on a read-only /usr (Bazzite and
#: Fedora Atomic): this script cannot remove them, so it says how instead of
#: stopping half way (set -e) before the user data it was asked to purge.
PACKAGE_OWNED=()

package_owner() {
  local path="$1"
  if command -v rpm >/dev/null 2>&1 && rpm -qf --qf '%{NAME}\n' -- "$path" >/dev/null 2>&1; then
    rpm -qf --qf '%{NAME}\n' -- "$path" 2>/dev/null | head -n1
    return 0
  fi
  if command -v pacman >/dev/null 2>&1 && pacman -Qoq -- "$path" >/dev/null 2>&1; then
    pacman -Qoq -- "$path" 2>/dev/null | head -n1
    return 0
  fi
  if command -v dpkg-query >/dev/null 2>&1 && dpkg-query -S -- "$path" >/dev/null 2>&1; then
    dpkg-query -S -- "$path" 2>/dev/null | head -n1 | cut -d: -f1
    return 0
  fi
  return 1
}

read_only_location() {
  local path="$1" options
  options="$(findmnt -no OPTIONS --target "$path" 2>/dev/null || true)"
  [[ ",$options," == *",ro,"* ]]
}

remove_path() {
  local path="$1"
  if [[ -e "$path" || -L "$path" ]] && read_only_location "$path"; then
    echo "Keeping $path: it is on a read-only file system." >&2
    PACKAGE_OWNED+=("(read-only system file)")
    return 0
  fi
  if [[ -e "$path" || -L "$path" ]]; then
    echo "Removing: $path"
    if [[ "$DRY_RUN" -eq 0 ]]; then
      if ! rm -rf -- "$path"; then
        if [[ "${EUID:-$(id -u)}" -ne 0 ]] && command -v sudo >/dev/null 2>&1; then
          echo "Protected files found inside $path; requesting administrator permission..."
          sudo rm -rf -- "$path"
        else
          echo "Error: could not completely remove $path" >&2
          return 1
        fi
      fi
    fi
  fi
}

remove_managed_privileged_file() {
  local source="$1"
  local target="$2"
  [[ -e "$target" || -L "$target" ]] || return 0
  local owner
  if owner="$(package_owner "$target")"; then
    echo "Keeping $target: it belongs to the installed package '$owner'." >&2
    PACKAGE_OWNED+=("$owner")
    return 0
  fi
  if read_only_location "$target"; then
    echo "Keeping $target: it is on a read-only file system." >&2
    PACKAGE_OWNED+=("(read-only system file)")
    return 0
  fi
  # A local uninstall must not turn a stale/custom prefix into authority to
  # remove a global root file. The installed application still contains the
  # exact source that install-local.sh copied, so use it as a conservative
  # provenance check before requesting elevation for removal.
  if [[ ! -f "$source" ]] || ! cmp -s -- "$source" "$target"; then
    echo "Warning: keeping unverified privileged file: $target" >&2
    echo "         It does not match this installed Control Center build." >&2
    return 0
  fi
  remove_path "$target"
}

remove_managed_cyan_dropin() {
  local target="$SYSTEM_CYAN_OVERLAY_DROPIN"
  [[ -e "$target" || -L "$target" ]] || return 0
  local expected_preflight="ExecStartPre=$SYSTEM_CYAN_OVERLAY_PREFLIGHT"
  # The shipped drop-in wraps its marker comment over two lines, so the
  # whole-line match of the one-line form never matched it: the drop-in was
  # kept, still pointing ExecStartPre at the helper removed above, and Cyan's
  # service then failed to start. Accept both forms of the marker.
  local marker='^# Managed by BC250 Control Center: prevent a stale Cyan fix-freq hwmon bind( from racing service restart\.)?$'
  local current_preflight="ExecStartPre=/bin/sh -c 'if [ -x /usr/local/bin/bc250ctl ]; then exec /usr/local/bin/bc250ctl cyan-preflight; elif [ -x /usr/bin/bc250ctl ]; then exec /usr/bin/bc250ctl cyan-preflight; else exec /usr/libexec/bc250-control-center/bc250-cyan-overlay-preflight; fi'"
  if [[ -L "$target" ]] || ! grep -Eq "$marker" "$target" 2>/dev/null || { ! grep -Fqx "$expected_preflight" "$target" 2>/dev/null && ! grep -Fqx "$current_preflight" "$target" 2>/dev/null; }; then
    echo "Warning: keeping unverified Cyan systemd drop-in: $target" >&2
    return 0
  fi
  remove_path "$target"
  remove_empty_dir "$(dirname -- "$target")"
}

remove_empty_dir() {
  local path="$1"
  if [[ -d "$path" ]]; then
    if [[ "$DRY_RUN" -eq 0 ]]; then
      rmdir --ignore-fail-on-non-empty "$path" 2>/dev/null || true
    else
      echo "Would remove empty dir if unused: $path"
    fi
  fi
}

# "Export to Decky" writes these at run time and only the quick-access helper
# reads them. Left behind, a later install showed those old profiles in Game
# Mode; a helper kept for an installed package still reads them, so they stay.
remove_decky_profile_exports() {
  [[ -e "$SYSTEM_QUICK_ACCESS_HELPER" || -L "$SYSTEM_QUICK_ACCESS_HELPER" ]] && return 0
  local kind
  for kind in gpu cpu fan; do
    remove_path "$SYSTEM_DECKY_PROFILES_DIR/decky-$kind-profiles.json"
  done
  remove_empty_dir "$SYSTEM_DECKY_PROFILES_DIR"
}

remove_verified_decky_plugin() {
  [[ -d "$BC250_DECKY_PLUGIN_DIR" ]] || return 0
  local manifest="$BC250_DECKY_PLUGIN_DIR/plugin.json"
  if [[ ! -f "$manifest" ]] || ! grep -Eq '"name"[[:space:]]*:[[:space:]]*"BC250 Quick Access"' "$manifest"; then
    echo "Warning: keeping unverified Decky plugin directory: $BC250_DECKY_PLUGIN_DIR" >&2
    return 0
  fi
  remove_path "$BC250_DECKY_PLUGIN_DIR"
}

remove_verified_fsr4_checkout() {
  [[ -d "$BC250_FSR4_DIR" ]] || return 0
  if [[ ! -f "$BC250_FSR4_DIR/.bc250-upstream-revision" ]]; then
    echo "Warning: keeping unverified FSR4 directory: $BC250_FSR4_DIR" >&2
    return 0
  fi
  remove_path "$BC250_FSR4_DIR"
}

try_disable_user_daemon() {
  if [[ ! -d /run/systemd/system ]]; then
    return 0
  fi
  local expected_user_systemd_dir="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
  if [[ "$SYSTEMD_USER_DIR" != "$expected_user_systemd_dir" ]]; then
    return 0
  fi
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "Would try: systemctl --user disable --now bc250-control-centerd.service"
    return 0
  fi
  if [[ "${EUID:-$(id -u)}" -ne 0 ]] && command -v systemctl >/dev/null 2>&1; then
    systemctl --user disable --now bc250-control-centerd.service >/dev/null 2>&1 || true
    systemctl --user daemon-reload >/dev/null 2>&1 || true
  fi
}

reload_systemd_after_overlay_removal() {
  # Removing the Control Center-owned Cyan drop-in without a daemon reload can
  # leave systemd's in-memory service definition pointing at a helper we have
  # just removed. Never call systemctl on OpenRC merely because it is present.
  [[ -d /run/systemd/system ]] || return 0
  command -v systemctl >/dev/null 2>&1 || return 0
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "Would reload systemd after removing the BC250 Cyan overlay drop-in"
    return 0
  fi
  if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    systemctl daemon-reload
  elif command -v sudo >/dev/null 2>&1; then
    sudo systemctl daemon-reload
  else
    echo "Error: systemd must be reloaded after removing the BC250 Cyan overlay drop-in." >&2
    return 1
  fi
}

cat <<INFO
== BC250 Control Center local uninstall ==
Prefix: $PREFIX

Files installed by install-local.sh will be removed from:
- $APP_DIR
- $BIN_DIR/bc250-control-center
- $BIN_DIR/bc250-control-center-cli
- $BIN_DIR/bc250-control-center-tui
- $BIN_DIR/bc250-control-centerd
- $DESKTOP_DIR/io.github.movacx.bc250-control-center.desktop
- $METAINFO_DIR/io.github.movacx.bc250-control-center.metainfo.xml
- $SYSTEMD_USER_DIR/bc250-control-centerd.service
- $ICON_DIR/*/apps/bc250-control-center.png
- $DOC_DIR
INFO

if [[ "$PURGE_USER_DATA" -eq 1 ]]; then
  cat <<INFO

User data purge enabled. It will also remove:
- $BC250_USER_CONFIG_DIR
- $BC250_USER_DATA_DIR
- $BC250_USER_STATE_DIR
- $BC250_USER_CACHE_DIR
- verified legacy data and the app-managed FSR4 checkout
INFO
fi

if [[ "$YES" -ne 1 ]]; then
  read -r -p "Continue? Type YES to uninstall: " confirm
  if [[ "$confirm" != "YES" ]]; then
    echo "Cancelled."
    exit 0
  fi
fi

try_disable_user_daemon

# SteamOS keeps /usr read-only. install-local.sh opens it for the privileged
# helpers and closes it again; removing them needs the same window, or every
# helper was "kept: read-only file system" (and, after a disable/enable in the
# same session, rm failed outright). Open it only when there is something of
# ours to remove, and give the state back on any exit.
STEAMOS_ROOT_HELPER="$APP_DIR/platform/distros/common/steamos-root.sh"
if [[ ! -f "$STEAMOS_ROOT_HELPER" ]]; then
  STEAMOS_ROOT_HELPER="$SCRIPT_DIR/../../platform/distros/common/steamos-root.sh"
fi
steamos_uninstall_restore() {
  local status=$?
  trap - EXIT
  if bc250_steamos_restore_root "$status"; then exit 0; else exit $?; fi
}
if [[ "$KEEP_PRIVILEGED" -eq 0 && "$DRY_RUN" -eq 0 ]] && command -v steamos-readonly >/dev/null 2>&1 \
   && [[ -d /usr/libexec/bc250-control-center ]] && ! package_owner "$SYSTEM_PRIV_HELPER" >/dev/null 2>&1; then
  if [[ -f "$STEAMOS_ROOT_HELPER" ]]; then
    # shellcheck source=system/steamos-root.sh
    source "$STEAMOS_ROOT_HELPER"
    trap steamos_uninstall_restore EXIT
    echo "SteamOS: temporarily opening the root filesystem to remove Control Center's privileged helpers..."
    if ! bc250_steamos_unlock_root; then
      echo "Warning: the SteamOS root could not be opened; the privileged helpers in /usr/libexec are kept." >&2
    fi
  else
    echo "Warning: $STEAMOS_ROOT_HELPER is missing; privileged helpers on the read-only SteamOS root are kept." >&2
  fi
fi

if [[ "$KEEP_PRIVILEGED" -eq 0 && "$DRY_RUN" -eq 0 && -e /var/lib/bc250-control-center/system-setup/quick-auth.json ]] \
   && ! package_owner "$SYSTEM_PRIV_HELPER" >/dev/null 2>&1; then
  sudo /usr/libexec/bc250-control-center/bc250-system-setup-helper quick-auth-disable >/dev/null || true
fi
if [[ "$KEEP_PRIVILEGED" -eq 0 ]]; then
  disable_managed_cpu_service
  disable_managed_fan_service
fi

remove_path "$BIN_DIR/bc250-control-center"
remove_path "$BIN_DIR/bc250-control-center-cli"
remove_path "$BIN_DIR/bc250-control-center-tui"
remove_path "$BIN_DIR/bc250-control-centerd"
remove_path "$DESKTOP_DIR/io.github.movacx.bc250-control-center.desktop"
remove_path "$METAINFO_DIR/io.github.movacx.bc250-control-center.metainfo.xml"
remove_path "$SYSTEMD_USER_DIR/bc250-control-centerd.service"
if [[ "$DRY_RUN" -eq 0 &&
      "$SYSTEMD_USER_DIR" == "${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user" &&
      -f "$SYSTEMD_USER_DIR/bc250-web.service" ]]; then
  systemctl --user disable --now bc250-web.service >/dev/null 2>&1 || true
fi
remove_path "$SYSTEMD_USER_DIR/bc250-web.service"
if [[ "$KEEP_PRIVILEGED" -eq 0 ]]; then
if [[ -e /var/lib/bc250-control-center/system-setup/acpi.json || -e /var/lib/bc250-control-center/system-setup/telemetry.json || -e /etc/bc250-control-center/ttm-kargs.original || -e /etc/systemd/system/bc250-memory-setup.service || -e /var/lib/bc250-control-center-swap/swapfile || -e /etc/systemd/zram-generator.conf.d/90-bc250.conf || -e /etc/sysctl.d/90-bc250-memory.conf ]] \
   || grep -Eqs '"(arguments|values)": [[{]$' /var/lib/bc250-control-center/system-setup/kernel-options.json; then
  echo "Keeping the optional memory/ACPI helper for restoration. Restore these settings in Control Center before removing that helper."
else
  remove_managed_privileged_file "$APP_DIR/platform/provisioners/system/bc250-system-setup-helper" "/usr/libexec/bc250-control-center/bc250-system-setup-helper"
  for setup_module in system_setup_web_firewall.py system_setup_quick_auth.py system_setup_mdns.py system_setup_common.py system_setup_memory.py system_setup_acpi.py system_setup_telemetry.py system_setup_kernel_args.py system_setup_bazzite_boot.py system_setup_ttm.py system_setup_vram.py acpi_payload.py; do
    remove_managed_privileged_file "$APP_DIR/platform/provisioners/system/$setup_module" "/usr/libexec/bc250-control-center/lib/$setup_module"
  done
fi
remove_managed_privileged_file "$APP_DIR/platform/provisioners/legacy/bc250-fan-pwm-helper" "$SYSTEM_PRIV_HELPER"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/steamos/bc250-steamos-game-helper" "$SYSTEM_STEAMOS_GAME_HELPER"
remove_managed_privileged_file "$APP_DIR/tools/system/run-steamos-real-toolkit.py" "/usr/libexec/bc250-control-center/bc250-steamos-toolkit"
remove_managed_privileged_file "$APP_DIR/tools/system/check-steamos-toolkit-conflicts.py" "/usr/libexec/bc250-control-center/bc250-steamos-toolkit-check"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/steamos/bc250_steamos_toolkit_runtime.zip" "/usr/libexec/bc250-control-center/lib/bc250_steamos_toolkit_runtime.zip"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/legacy/bc250-cu-helper" "$SYSTEM_CU_HELPER"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/governor-config/bc250-governor-config-helper" "$SYSTEM_GOVERNOR_CONFIG_HELPER"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/core-unlock/bc250-core-unlock" "$SYSTEM_CORE_UNLOCK_BOOT"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/core-unlock/bc250-core-unlock-helper" "$SYSTEM_CORE_UNLOCK_HELPER"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/cpu-oc/bc250-cpu-smu-helper" "$SYSTEM_CPU_SMU_HELPER"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/legacy/bc250-gddr6-temp-helper" "$SYSTEM_GDDR6_TEMP_HELPER"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/legacy/bc250-gddr6-temp-reader" "$SYSTEM_GDDR6_TEMP_READER"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/openrc/bc250-openrc-service-helper" "$SYSTEM_OPENRC_SERVICE_HELPER"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/legacy/bc250-service-helper" "$SYSTEM_SERVICE_HELPER"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/legacy/bc250-maintenance-helper" "$SYSTEM_MAINTENANCE_HELPER"
remove_managed_privileged_file "$APP_DIR/packaging/bc250-package-maintenance" "/usr/libexec/bc250-control-center/bc250-package-maintenance"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/legacy/bc250-quick-access-helper" "$SYSTEM_QUICK_ACCESS_HELPER"
local_daemon_unit="/etc/systemd/system/bc250d.service"
local_daemon_source="$APP_DIR/platform/systemd/system/bc250d.service"
if [[ -f "$local_daemon_source" && -f "$local_daemon_unit" && ! -L "$local_daemon_unit" ]] &&
   ! package_owner "$local_daemon_unit" >/dev/null 2>&1 &&
   cmp -s "$local_daemon_source" "$local_daemon_unit"; then
  if [[ "$DRY_RUN" -eq 0 && -d /run/systemd/system ]]; then
    if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
      systemctl disable --now bc250d.service
    else
      sudo systemctl disable --now bc250d.service
    fi
  fi
  remove_managed_privileged_file "$local_daemon_source" "$local_daemon_unit"
  for native_file in /usr/libexec/bc250-control-center/bc250d /usr/local/bin/bc250ctl; do
    if ! package_owner "$native_file" >/dev/null 2>&1; then
      remove_path "$native_file"
    fi
  done
fi
remove_managed_privileged_file "$APP_DIR/platform/systemd/tmpfiles.d/bc250-control-center.conf" "/etc/tmpfiles.d/bc250-control-center.conf"
remove_decky_profile_exports
gpu_lab_source="$APP_DIR/tools/system/bc250-gpu-voltage-lab.sh"
telemetry_overlay_source="$APP_DIR/tools/system/prepare-steamos-telemetry-oc-overlay.py"
# Accept the pre-reorganization 1.19 payload as an uninstall provenance source.
[[ -f "$gpu_lab_source" ]] || gpu_lab_source="$APP_DIR/tools/bc250-gpu-voltage-lab.sh"
[[ -f "$telemetry_overlay_source" ]] || telemetry_overlay_source="$APP_DIR/tools/prepare-steamos-telemetry-oc-overlay.py"
remove_managed_privileged_file "$gpu_lab_source" "$SYSTEM_GPU_LAB_SCRIPT"
remove_managed_privileged_file "$telemetry_overlay_source" "$SYSTEM_STEAMOS_AMDGPU_OVERLAY"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/legacy/bc250-cyan-overlay-preflight" "$SYSTEM_CYAN_OVERLAY_PREFLIGHT"
remove_managed_cyan_dropin
# This directory is generated only from the pinned SteamOS toolkit by this
# build. It remains protected unless --keep-privileged was requested.
if [[ -e "$SYSTEM_STEAMOS_AMDGPU_BACKEND_DIR" || -L "$SYSTEM_STEAMOS_AMDGPU_BACKEND_DIR" ]]; then
  remove_path "$SYSTEM_STEAMOS_AMDGPU_BACKEND_DIR"
fi
remove_managed_privileged_file "$APP_DIR/platform/provisioners/cpu-oc/bc250_smu_oc_vendor.zip" "$SYSTEM_CPU_SMU_VENDOR"
remove_managed_privileged_file "$APP_DIR/platform/provisioners/governor-config/governor_toml.py" "$SYSTEM_GOVERNOR_TOML_IMPLEMENTATION"
# Shared by the system-setup and quick-access helpers, so it is removed here
# rather than with the system-setup modules above: that block is skipped
# whenever the memory/ACPI helper has to be kept, which left this file behind
# with no package owning it. Every later package install then refused with a
# file conflict.
remove_managed_privileged_file "$APP_DIR/sdk/contract/bc250_contract.py" "$SYSTEM_CONTRACT_IMPLEMENTATION"
# The fan-control engine the root fan service loads (docs/FAN_CONTROL_V2.md).
remove_managed_privileged_file "$APP_DIR/platform/provisioners/legacy/bc250_fan_engine.py" "$SYSTEM_FAN_ENGINE_IMPLEMENTATION"
remove_managed_privileged_file "$APP_DIR/platform/polkit/io.github.movacx.bc250-control-center.policy" "$SYSTEM_POLKIT_ACTION"
# Root runs these helpers, so Python leaves bytecode beside their modules and
# the directory outlived the uninstall. Only once no module is left: a kept
# memory/ACPI helper keeps its cache too.
if ! compgen -G "/usr/libexec/bc250-control-center/lib/*.py" >/dev/null; then
  remove_path "/usr/libexec/bc250-control-center/lib/__pycache__"
fi
remove_empty_dir "/usr/libexec/bc250-control-center/lib"
remove_empty_dir "/usr/libexec/bc250-control-center"
reload_systemd_after_overlay_removal
fi
if [[ "$PREFIX" == "$HOME/.local" || "$PURGE_USER_DATA" -eq 1 ]]; then
  remove_verified_decky_plugin
fi
if [[ "$SYSTEMD_USER_DIR" != "$PREFIX/lib/systemd/user" ]]; then
  remove_path "$PREFIX/lib/systemd/user/bc250-control-centerd.service"
fi
remove_path "$DOC_DIR"
# With the default per-user prefix, APP_DIR and the XDG data directory are the
# same path. Remove installed program components individually so a normal
# uninstall preserves Data/, ResourceTools/ and other user-created state.
if [[ "$APP_DIR" == "$BC250_USER_DATA_DIR" && "$PURGE_USER_DATA" -eq 0 ]]; then
  for component in sdk apps platform daemon tools src frontends privileged packaging assets integrations scripts mvc VERSION BUILD_REVISION BUILD_TYPE requirements-web.txt; do
    remove_path "$APP_DIR/$component"
  done
  remove_empty_dir "$APP_DIR"
else
  remove_path "$APP_DIR"
fi

for size in 16 24 32 48 64 128 256 512 1024; do
  remove_path "$ICON_DIR/${size}x${size}/apps/bc250-control-center.png"
  remove_empty_dir "$ICON_DIR/${size}x${size}/apps"
  remove_empty_dir "$ICON_DIR/${size}x${size}"
done
remove_path "$ICON_DIR/scalable/apps/bc250-control-center.svg"
remove_empty_dir "$ICON_DIR/scalable/apps"
remove_empty_dir "$ICON_DIR/scalable"

if [[ "$PURGE_USER_DATA" -eq 1 ]]; then
  remove_path "$BC250_USER_CONFIG_DIR"
  remove_path "$BC250_USER_DATA_DIR"
  remove_path "$BC250_USER_STATE_DIR"
  remove_path "$BC250_USER_CACHE_DIR"
  remove_path "$BC250_LEGACY_CONFIG_DIR"
  remove_path "$BC250_LEGACY_DATA_DIR"
  remove_path "$BC250_LEGACY_CACHE_DIR"
  remove_path "$BC250_LEGACY_QT_CONFIG_DIR"
  remove_verified_fsr4_checkout
fi

runtime_prefix=0
case "$PREFIX" in
  /usr|/usr/local|"$HOME/.local") runtime_prefix=1 ;;
esac
if [[ "$DRY_RUN" -eq 0 && "$runtime_prefix" -eq 1 ]]; then
  if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$DESKTOP_DIR" >/dev/null 2>&1 || true
  fi
  if command -v gtk-update-icon-cache >/dev/null 2>&1 && [[ -d "$ICON_DIR" ]]; then
    gtk-update-icon-cache -q -t "$ICON_DIR" >/dev/null 2>&1 || true
  fi
fi

cat <<INFO

Uninstall complete.
INFO

kept_read_only=0
kept_by_package=0
for kept in "${PACKAGE_OWNED[@]}"; do
  if [[ "$kept" == "(read-only system file)" ]]; then kept_read_only=1; else kept_by_package=1; fi
done
if [[ "$kept_read_only" -eq 1 ]]; then
  echo
  echo "Some files were kept because they are on a read-only system file system."
  if command -v steamos-readonly >/dev/null 2>&1; then
    echo "On SteamOS, run this uninstaller again from Konsole after setting a password with passwd,"
    echo "or remove them after: sudo steamos-readonly disable   (then: sudo steamos-readonly enable)"
  fi
fi
if [[ "$kept_by_package" -eq 1 ]]; then
  echo
  echo "Some files were kept because they belong to a system package, not to this local install."
  echo "Control Center is also installed as a package. Remove it with your package manager:"
  if [[ -e /run/ostree-booted ]]; then
    echo "  rpm-ostree uninstall bc250-control-center    # then reboot"
  elif command -v pacman >/dev/null 2>&1; then
    echo "  sudo pacman -Rns bc250-control-center        # or bc250-control-center-git (AUR)"
  elif command -v dnf >/dev/null 2>&1; then
    echo "  sudo dnf remove bc250-control-center"
  elif command -v apt-get >/dev/null 2>&1; then
    echo "  sudo apt remove bc250-control-center"
  fi
fi

if [[ -d /run/systemd/system ]]; then
  cat <<INFO

If you enabled the optional daemon from another user session, you can also run:
  systemctl --user disable --now bc250-control-centerd.service

If an older/manual bc250-smu-oc.service still exists and does not use this build's managed helper,
disable it separately when appropriate:
  sudo systemctl disable --now bc250-smu-oc.service
INFO
else
  cat <<INFO

OpenRC note: Control Center does not install a user daemon on this init system.
INFO
fi
