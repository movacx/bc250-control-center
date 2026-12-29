#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../common/common.sh"
SOURCE_DIR="${BC250_NCT6687_SOURCE_DIR:-$BC250_TOOLS_DIR/nct6687d}"
: "${BC250_NCT6687_REVIEWED_COMMIT:=3e4861052c5d7931e66b6cb6a6484e733ff8a419}"
KERNEL_RELEASE="$(bc250_running_kernel_release)"
STATE_DIR="/var/lib/bc250-control-center"
MODULE_DIR="$STATE_DIR/kernel-modules/$KERNEL_RELEASE"
MODULE_DEST="$MODULE_DIR/nct6687.ko"
NCT_SOURCE_STAGE=""

cleanup_nct_source_stage() {
  local status=$?
  trap - EXIT
  [[ -z "$NCT_SOURCE_STAGE" ]] || rm -rf -- "$NCT_SOURCE_STAGE"
  exit "$status"
}
trap cleanup_nct_source_stage EXIT

package_is_active() {
  rpm -q "$1" >/dev/null 2>&1
}

ensure_build_dependencies() {
  local required=(lm_sensors git make gcc elfutils-libelf-devel kernel-devel kmod)
  local missing=()
  local package
  for package in "${required[@]}"; do
    package_is_active "$package" || missing+=("$package")
  done
  if [[ ${#missing[@]} -eq 0 ]]; then
    return 0
  fi
  bold "Layering missing Bazzite fan build dependencies"
  rpm_ostree_layer "${missing[@]}"
  warn "The required packages were added to a pending deployment. Reboot, then press Prepare fan PWM once."
  echo "BC250_REBOOT_REQUIRED=1"
  exit 20
}

bold "${BC250_OS_LABEL:-Bazzite}: preparing nct6687 PWM support"
if as_root modprobe nct6687 force=true 2>/dev/null; then
  info "A packaged nct6687 module is already available for $KERNEL_RELEASE"
  exit 0
fi

bc250_kernel_headers_preflight "$KERNEL_RELEASE" || true
ensure_build_dependencies
if ! bc250_require_matching_kernel_headers "$KERNEL_RELEASE"; then
  error "Bazzite has kernel-devel installed, but it does not match the active immutable kernel."
  error "Running kernel: $KERNEL_RELEASE"
  # R-d558880f: a custom kernel (no pending deployment) was told to reboot.
  if rpm-ostree status 2>/dev/null | grep -qiE '^ *(Staged:|● .*pending)|Staged: yes'; then
    error "A system update is staged: reboot into it, then run Prepare PWM driver again."
  else
    error "No update is pending, so a reboot will not help: this kernel has no matching kernel-devel."
    error "Boot a Bazzite kernel that has its kernel-devel (or install headers built for this kernel), then run Prepare PWM driver again."
  fi
  error "Do not copy a kernel-devel tree from another deployment."
  exit 21
fi
BUILD_DIR="$BC250_KERNEL_BUILD_DIR"

bc250_stage_reviewed_git_tree https://github.com/Fred78290/nct6687d "$SOURCE_DIR" "$BC250_NCT6687_REVIEWED_COMMIT" NCT_SOURCE_STAGE
[[ -f "$NCT_SOURCE_STAGE/nct6687.c" ]] || { error "Reviewed nct6687 source is incomplete"; exit 22; }
# A one-line Makefile beside a copy of the source, built against the verified
# tree: upstream's own Makefile changed its targets and variables in 3e48610.
BUILD_WORK="$NCT_SOURCE_STAGE/bc250-build-$KERNEL_RELEASE"
rm -rf -- "$BUILD_WORK"
mkdir -p "$BUILD_WORK"
cp "$NCT_SOURCE_STAGE/nct6687.c" "$BUILD_WORK/"
printf 'obj-m += nct6687.o\n' > "$BUILD_WORK/Makefile"
build_flags=()
grep -qs 'CONFIG_CC_IS_CLANG=y' "$BUILD_DIR/.config" && build_flags=(LLVM=1)
run make -C "$BUILD_DIR" M="$BUILD_WORK" "${build_flags[@]}" modules
MODULE_PATH="$(find "$BUILD_WORK" -maxdepth 1 -type f -name nct6687.ko -print -quit)"
[[ -n "$MODULE_PATH" ]] || { error "nct6687.ko was not produced for $KERNEL_RELEASE"; exit 22; }
bc250_verify_module_vermagic "$MODULE_PATH" "$KERNEL_RELEASE"

as_root install -d -m 0755 "$MODULE_DIR"
as_root install -m 0644 "$MODULE_PATH" "$MODULE_DEST"
if have chcon; then
  as_root chcon -t modules_object_t "$MODULE_DEST" || warn "Could not apply SELinux modules_object_t label"
fi

# Do not run depmod here: /usr/lib/modules is immutable on rpm-ostree. The
# Bazzite persistence service loads this exact per-kernel file with insmod and
# owns live verification, so the service is installed even when the first load
# needs additional diagnostics (SELinux, Secure Boot or hardware probing).
info "Prepared kernel-specific nct6687 module at $MODULE_DEST"
info "Continuing with persistent service installation"
