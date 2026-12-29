#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../common/common.sh"
source "$SCRIPT_DIR/../common/steamos-root.sh"
: "${BC250_NCT6687_SOURCE_DIR:=$BC250_TOOLS_DIR/nct6687d}"
: "${BC250_NCT6687_REVIEWED_COMMIT:=3e4861052c5d7931e66b6cb6a6484e733ff8a419}"

load_error=""
NCT_SOURCE_STAGE=""
temporary_headers=""
cleanup_steamos_fan() {
  local status=$?
  trap - EXIT
  [[ -z "$load_error" ]] || rm -f -- "$load_error"
  [[ -z "$NCT_SOURCE_STAGE" ]] || rm -rf -- "$NCT_SOURCE_STAGE"
  [[ -z "$temporary_headers" ]] || rm -rf -- "$temporary_headers"
  if bc250_steamos_restore_root "$status"; then exit 0; else exit $?; fi
}
trap cleanup_steamos_fan EXIT

bold "SteamOS: preparing nct6687 PWM support for the active Neptune kernel"
echo "Source: https://github.com/Fred78290/nct6687d"
bc250_steamos_unlock_root
as_root pacman-key --init
as_root pacman-key --populate holo 2>/dev/null || as_root pacman-key --populate
as_root pacman-key --populate archlinux 2>/dev/null || true
bc250_steamos_sync_databases
as_root pacman -S --needed --noconfirm lm_sensors git base-devel fakeroot debugedit gcc make pkgconf pahole dkms curl zstd tar kmod

KERNEL_RELEASE="$(bc250_running_kernel_release)"
MODULE_ROOT="/usr/lib/modules/$KERNEL_RELEASE"
[[ -d "$MODULE_ROOT" ]] || MODULE_ROOT="/lib/modules/$KERNEL_RELEASE"
info "Running SteamOS kernel: $KERNEL_RELEASE"
bc250_kernel_headers_preflight "$KERNEL_RELEASE" || true

kernel_package=""
if [[ -r "$MODULE_ROOT/pkgbase" ]]; then
  IFS= read -r kernel_package < "$MODULE_ROOT/pkgbase" || true
fi
if [[ -z "$kernel_package" && -d "$MODULE_ROOT" ]]; then
  kernel_package="$(pacman -Qoq "$MODULE_ROOT" 2>/dev/null | head -n 1 || true)"
fi
if [[ "$KERNEL_RELEASE" != *-nofrl-* && -n "$kernel_package" ]] && ! bc250_find_matching_kernel_build_dir "$KERNEL_RELEASE"; then
  info "Detected active SteamOS kernel package: $kernel_package"
  info "Trying exact headers package: ${kernel_package}-headers"
  as_root pacman -S --needed --noconfirm "${kernel_package}-headers" 2>/dev/null || true
fi
if [[ "$KERNEL_RELEASE" != *-nofrl-* ]] && ! bc250_find_matching_kernel_build_dir "$KERNEL_RELEASE"; then
  case "$KERNEL_RELEASE" in
    # SteamOS 3.9.5 runs neptune-72 (kernel 7.2): its headers are their own package.
    *neptune-72*) as_root pacman -S --needed --noconfirm linux-neptune-72-headers 2>/dev/null || true ;;
    *neptune-618*) as_root pacman -S --needed --noconfirm linux-neptune-618-headers 2>/dev/null || true ;;
    *neptune-616*) as_root pacman -S --needed --noconfirm linux-neptune-616-headers 2>/dev/null || true ;;
    *neptune-61*) as_root pacman -S --needed --noconfirm linux-neptune-61-headers 2>/dev/null || true ;;
    *neptune*) as_root pacman -S --needed --noconfirm linux-neptune-headers 2>/dev/null || true ;;
    *) as_root pacman -S --needed --noconfirm linux-headers 2>/dev/null || true ;;
  esac
fi

steam_headers_pkg_names() {
  local release="$1" sha rest flavor mid pkgrel kernel_version package_version alternate
  case "$release" in *-neptune-*-g*) ;; *) return 1 ;; esac
  sha="${release##*-g}"
  rest="${release%-g$sha}"
  flavor="${rest##*-neptune-}"
  mid="${rest%-neptune-$flavor}"
  pkgrel="${mid##*-}"
  kernel_version="${mid%-$pkgrel}"
  package_version="$(printf '%s\n' "$kernel_version" | tr '-' '.')"
  printf 'linux-neptune-%s-headers-%s-%s-x86_64.pkg.tar.zst\n' "$flavor" "$package_version" "$pkgrel"
  alternate="${kernel_version/-/.}"
  alternate="${alternate//-/}"
  if [[ "$alternate" != "$package_version" ]]; then
    printf 'linux-neptune-%s-headers-%s-%s-x86_64.pkg.tar.zst\n' "$flavor" "$alternate" "$pkgrel"
  fi
}

fetch_headers_pkg() {
  local package_name="$1" destination="$2" repository url
  local mirror="https://steamdeck-packages.steamos.cloud/archlinux-mirror"
  local repositories
  repositories="$(sed -n 's/^\[\(.*\)\]$/\1/p' /etc/pacman.conf 2>/dev/null | grep '^jupiter-' || true) jupiter-rel jupiter-main jupiter-3.8 jupiter-3.7 jupiter-3.6 jupiter-beta jupiter-beta-staging holo-main"
  for repository in $repositories; do
    info "Trying exact SteamOS headers from $repository: $package_name"
    url="$mirror/$repository/os/x86_64/$package_name"
    if curl -fsSL --connect-timeout 5 --max-time 20 -o "$destination.sig" "$url.sig" &&
       curl -fsSL --connect-timeout 5 --max-time 180 -o "$destination" "$url" &&
       as_root pacman-key --verify "$destination.sig" "$destination"; then
      info "Verified the signature of $package_name from $repository"
      return 0
    fi
    rm -f -- "$destination" "$destination.sig"
  done
  return 1
}

headers_archive_matches() {
  local archive="$1" member declared
  while IFS= read -r member; do
    case "$member" in
      */include/config/kernel.release)
        declared="$(tar --zstd -xOf "$archive" -- "$member")" || continue
        [[ "$declared" == "$KERNEL_RELEASE" ]] && return 0
        ;;
    esac
  done < <(tar --zstd -tf "$archive")
  return 1
}

if ! bc250_find_matching_kernel_build_dir "$KERNEL_RELEASE"; then
  temporary_headers="$(mktemp -d)"
  while IFS= read -r headers_package; do
    archive="$temporary_headers/$headers_package"
    if fetch_headers_pkg "$headers_package" "$archive" && headers_archive_matches "$archive"; then
      bold "Installing signed headers for $KERNEL_RELEASE"
      as_root pacman -U --noconfirm "$archive"
      break
    fi
  done < <(steam_headers_pkg_names "$KERNEL_RELEASE")
fi

if ! bc250_require_matching_kernel_headers "$KERNEL_RELEASE"; then
  error "SteamOS repair failed safely: only headers for another kernel were found or the exact Neptune headers are unavailable."
  error "Update SteamOS, reboot so uname -r changes to the installed kernel, then run Prepare PWM driver again."
  error "Diagnostic commands: uname -r; find /usr/lib/modules /lib/modules /usr/src -path '*/build/Makefile' -o -path '*/include/config/kernel.release'"
  exit 21
fi
BUILD_DIR="$BC250_KERNEL_BUILD_DIR"
info "Using verified kernel build directory: $BUILD_DIR"

bold "Preparing Fred78290/nct6687d source"
bc250_stage_reviewed_git_tree https://github.com/Fred78290/nct6687d "$BC250_NCT6687_SOURCE_DIR" "$BC250_NCT6687_REVIEWED_COMMIT" NCT_SOURCE_STAGE
info "Using reviewed nct6687d revision: $BC250_NCT6687_REVIEWED_COMMIT"
if [[ ! -f "$NCT_SOURCE_STAGE/Makefile" || ! -f "$NCT_SOURCE_STAGE/nct6687.c" ]]; then
  error "nct6687d source is incomplete"
  exit 22
fi

bold "Building nct6687 for the exact SteamOS kernel"
BUILD_WORK="$NCT_SOURCE_STAGE/bc250-build-$KERNEL_RELEASE"
rm -rf "$BUILD_WORK"
mkdir -p "$BUILD_WORK"
cp "$NCT_SOURCE_STAGE/nct6687.c" "$BUILD_WORK/"
printf 'obj-m += nct6687.o\n' > "$BUILD_WORK/Makefile"
build_flags=()
if grep -qs 'CONFIG_CC_IS_CLANG=y' "$BUILD_DIR/.config" 2>/dev/null; then
  build_flags=(LLVM=1)
  info "Kernel was built with clang; building the external module with LLVM=1"
fi
if make -C "$BUILD_DIR" M="$BUILD_WORK" "${build_flags[@]}" modules; then
  MODULE_PATH="$BUILD_WORK/nct6687.ko"
else
  warn "Direct verified-tree build failed; trying the upstream Makefile for the same exact kernel release only"
  (cd "$NCT_SOURCE_STAGE" && make clean) || true
  if (cd "$NCT_SOURCE_STAGE" && make KVER="$KERNEL_RELEASE" KDIR="$BUILD_DIR" "${build_flags[@]}" modules); then
    MODULE_PATH="$NCT_SOURCE_STAGE/nct6687.ko"
  else
    error "nct6687 build failed. Compiler and exact-header diagnostics are shown above."
    exit 22
  fi
fi
[[ -f "${MODULE_PATH:-}" ]] || { error "nct6687.ko was not produced"; exit 22; }
bc250_verify_module_vermagic "$MODULE_PATH" "$KERNEL_RELEASE"

bold "Installing kernel-matched module"
as_root install -Dm644 "$MODULE_PATH" /var/lib/nct6687/nct6687.ko
as_root chmod 0644 /var/lib/nct6687/nct6687.ko
as_root chcon -t modules_object_t /var/lib/nct6687/nct6687.ko 2>/dev/null || true
as_root restorecon -v /var/lib/nct6687/nct6687.ko 2>/dev/null || true
kernel_module_root="/usr/lib/modules/$KERNEL_RELEASE"
[[ -d "$kernel_module_root" ]] || kernel_module_root="/lib/modules/$KERNEL_RELEASE"
kernel_module_path="$kernel_module_root/kernel/drivers/hwmon/nct6687.ko"
if [[ -d "$kernel_module_root" ]]; then
  as_root install -Dm644 "$MODULE_PATH" "$kernel_module_path"
  as_root chmod 0644 "$kernel_module_path"
  as_root chcon -t modules_object_t "$kernel_module_path" 2>/dev/null || true
  as_root restorecon -v "$kernel_module_path" 2>/dev/null || true
  info "nct6687 installed at $kernel_module_path"
else
  warn "Kernel module root was not found; /var/lib/nct6687 fallback will be used"
fi
as_root depmod -a "$KERNEL_RELEASE" 2>/dev/null || true

bold "Configuring module preference"
echo 'blacklist nct6683' | as_root tee /etc/modprobe.d/nct6683.conf >/dev/null
echo 'options nct6687 force=true' | as_root tee /etc/modprobe.d/nct6687.conf >/dev/null
printf 'blacklist nct6683\noptions nct6687 force=true\n' | as_root tee /etc/modprobe.d/sensors.conf >/dev/null
echo 'nct6687' | as_root tee /etc/modules-load.d/nct6687.conf >/dev/null
echo 'nct6687' | as_root tee /etc/modules-load.d/99-sensors.conf >/dev/null
as_root modprobe -r nct6683 2>/dev/null || true
as_root modprobe -r nct6687 2>/dev/null || true
load_error="$(mktemp -t bc250-nct6687-load-now.XXXXXX)"
: > "$load_error"
if as_root modprobe nct6687 force=true 2>"$load_error" || as_root modprobe nct6687 2>>"$load_error"; then
  info "nct6687 loaded with modprobe"
else
  warn "modprobe failed; trying the verified /var/lib module fallback"
  cat "$load_error" || true
  as_root insmod /var/lib/nct6687/nct6687.ko force=1 2>>"$load_error" || as_root insmod /var/lib/nct6687/nct6687.ko 2>>"$load_error" || true
fi
if have udevadm; then
  as_root udevadm trigger --subsystem-match=hwmon 2>/dev/null || true
  as_root udevadm settle --timeout=15 2>/dev/null || true
fi
bc250_nct6687_ready() {
  local node name directory
  for node in /sys/class/hwmon/hwmon*/name; do
    [[ -r "$node" ]] || continue
    name="$(cat "$node" 2>/dev/null || true)"
    case "$name" in
      nct668*|nct67*|nct*)
        directory="${node%/name}"
        ls "$directory"/fan*_input "$directory"/pwm* >/dev/null 2>&1 && return 0
        ;;
    esac
  done
  # awk reads all of sensors' output, so this pipe cannot hit SIGPIPE.
  sensors 2>/dev/null | awk '/nct668[67]-isa/{seen=1} seen && /(Fan|fan|pwm)[ #0-9]*:/ {ok=1} END{exit ok?0:1}'
}
bc250_wait_for_nct6687_ready() {
  local attempt
  # /proc/modules, not lsmod piped into grep -q: under pipefail grep stops at the
  # first match and lsmod dies of SIGPIPE, so a freshly loaded nct6687 (listed
  # first) read as not loaded and a working fan driver was reported as failed.
  # The hwmon device can also take several seconds to register.
  for attempt in {1..15}; do
    if grep -q '^nct6687 ' /proc/modules 2>/dev/null && bc250_nct6687_ready; then
      return 0
    fi
    sleep 1
  done
  return 1
}
info "Waiting for the NCT fan/PWM hwmon to become ready"
if ! bc250_wait_for_nct6687_ready; then
  # On the physical BC-250, modprobe can return success and leave nct6687 in
  # lsmod without registering the Super-I/O platform device.  The persistent
  # loader's verified fallback uses the numeric force parameter directly and
  # does expose nct6686. Mirror that recovery here instead of printing a false
  # terminal error and relying on the later systemd service to repair it.
  warn "modprobe loaded nct6687 without exposing hwmon; retrying the verified force=1 module path"
  as_root modprobe -r nct6687 2>/dev/null || true
  if ! as_root insmod /var/lib/nct6687/nct6687.ko force=1 2>>"$load_error"; then
    as_root insmod /var/lib/nct6687/nct6687.ko force=true 2>>"$load_error" ||
      as_root insmod /var/lib/nct6687/nct6687.ko 2>>"$load_error" || true
  fi
  if have udevadm; then
    as_root udevadm trigger --subsystem-match=hwmon 2>/dev/null || true
    as_root udevadm settle --timeout=15 2>/dev/null || true
  fi
fi
if ! bc250_wait_for_nct6687_ready; then
  error "nct6687 load verification failed or the fan/PWM hwmon is not ready"
  cat "$load_error" || true
  # The load service only exists after a reboot, so its journal is usually
  # empty here; show what the kernel and hwmon actually report instead.
  info "Diagnostics: kernel $(uname -r)"
  grep -E '^nct66' /proc/modules || info "No nct66xx module is loaded"
  for node in /sys/class/hwmon/hwmon*/name; do
    [[ -r "$node" ]] && printf '  %s: %s\n' "${node%/name}" "$(cat "$node" 2>/dev/null)"
  done
  as_root dmesg 2>/dev/null | grep -iE 'nct66|super.?i/?o' | tail -20 || true
  journalctl -u nct6687-load.service -b --no-pager 2>/dev/null | tail -40 || true
  exit 22
fi
sensors | sed -n '/nct668[67]/,+45p' || true
info "SteamOS nct6687 PWM module is ready and the NCT fan/PWM hwmon is visible"
