#!/usr/bin/env bash
set -Eeuo pipefail

BC250_DRY_RUN="${BC250_DRY_RUN:-0}"
BC250_TOOLS_DIR="${BC250_TOOLS_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/bc250-control-center/ResourceTools}"

bold() { printf '\n== %s ==\n' "$*"; }
info() { printf '[INFO] %s\n' "$*"; }
warn() { printf '[WARN] %s\n' "$*" >&2; }
error() { printf '[ERROR] %s\n' "$*" >&2; }
have() { command -v "$1" >/dev/null 2>&1; }

# The package family and the active init manager are independent.  Artix and
# Devuan, for example, use Arch/Debian packages but must never take a
# systemd-only verification path merely because systemctl is installed.
bc250_openrc_active() {
  [[ -f /run/openrc/softlevel ]] \
    && have openrc-run \
    && have rc-service \
    && have rc-update
}

# Stable, machine-readable events coexist with the human log.  GUI and CLI
# clients can consume these without scraping package-manager prose.
result_event() {
  local status="$1" component="$2" code="${3:-0}" message="${4:-}"
  printf 'BC250_RESULT status=%q component=%q code=%q message=%q\n' \
    "$status" "$component" "$code" "$message"
}

run() {
  printf '[INFO]'
  printf ' %q' "$@"
  printf '\n'
  if [[ "$BC250_DRY_RUN" == "1" ]]; then
    return 0
  fi
  "$@"
}

run_optional() {
  if ! run "$@"; then
    warn "Optional command failed: $*"
    return 0
  fi
}

as_root() {
  if [[ ${EUID:-$(id -u)} -eq 0 ]]; then
    run "$@"
  elif have sudo; then
    run sudo "$@"
  else
    error "sudo is required for: $*"
    return 1
  fi
}

# Layer packages with rpm-ostree on Bazzite / Fedora Atomic. Bazzite checks for
# updates in the background ("upgrade --check"), which holds the daemon: wait
# for it instead of failing with "Transaction in progress" (R-7a8454ff,
# R-7fe1a61c). A 404 while downloading means the cached repository metadata is
# older than the mirrors (for example updates-archive after a Fedora bump):
# refresh it once and retry.
rpm_ostree_layer() {
  local attempt=0 waited=0 log status
  while (( attempt < 3 )); do
    waited=0
    while rpm-ostree status --json 2>/dev/null | python3 -c 'import json,sys; sys.exit(0 if json.load(sys.stdin).get("transaction") else 1)' 2>/dev/null; do
      (( waited == 0 )) && info "Another rpm-ostree transaction (usually an automatic update check) is running; waiting for it to finish..."
      waited=$((waited + 1))
      if (( waited >= 180 )); then
        error "rpm-ostree stayed busy for 15 minutes. Run 'rpm-ostree cancel' or wait for the update, then try again."
        return 75
      fi
      sleep 5
    done
    log="$(mktemp)"
    # Inside an if: with set -e and the ERR trap, a bare failure ended the
    # whole script here, and none of the retries below ever ran.
    if as_root rpm-ostree install --idempotent "$@" 2>&1 | tee "$log"; then
      rm -f "$log"
      return 0
    else
      status=${PIPESTATUS[0]}
    fi
    attempt=$((attempt + 1))
    if grep -q 'Transaction in progress' "$log"; then
      info "A system update started at the same moment; waiting and trying again..."
      sleep 5
    elif grep -qE 'Status code: 404|All mirrors were tried|Cannot download' "$log"; then
      info "Repository metadata is out of date; refreshing it and trying again..."
      as_root rpm-ostree refresh-md --force || true
    elif grep -q 'cannot be verified and repo' "$log" && (( attempt == 1 )); then
      # A package already in rpm-ostree's cache fails its signature when the
      # download was cut or the mirror sent a bad copy (R-a12e3e8f, Fedora's own
      # repository). Drop that copy and the cached metadata, and download again.
      local cached
      cached="$(grep -m1 -oE '/var/cache/rpm-ostree/[^ :]+\.rpm' "$log" || true)"
      info "A downloaded package failed its signature check; downloading it again..."
      [[ -n "$cached" && "$cached" != *..* ]] && as_root rm -f -- "$cached"
      as_root rpm-ostree cleanup --repomd || true
      as_root rpm-ostree refresh-md --force || true
    elif grep -q 'Packages not found:' "$log"; then
      warn "$(grep -m1 'Packages not found:' "$log"). If you layered it yourself and the repository no longer ships it for this release, remove it with: rpm-ostree uninstall <package>"
      rm -f "$log"
      return "$status"
    else
      rm -f "$log"
      return "$status"
    fi
    rm -f "$log"
  done
  return "$status"
}

# Source builds default to one compile job: a plain "cmake --build" with the
# Makefile generator, and makepkg unless makepkg.conf sets MAKEFLAGS. Values
# the user already set (environment or makepkg.conf) win. Callers that go
# through sudo pass CMAKE_BUILD_PARALLEL_LEVEL explicitly, since sudo resets
# the environment.
export_parallel_build_env() {
  BC250_BUILD_JOBS="$(nproc 2>/dev/null || echo 2)"
  export CMAKE_BUILD_PARALLEL_LEVEL="${CMAKE_BUILD_PARALLEL_LEVEL:-$BC250_BUILD_JOBS}"
  export MAKEFLAGS="${MAKEFLAGS:--j$BC250_BUILD_JOBS}"
  info "Compiling with $CMAKE_BUILD_PARALLEL_LEVEL parallel jobs"
}

require_user_build() {
  if [[ ${EUID:-$(id -u)} -eq 0 ]]; then
    error "AUR/makepkg builds must run as a regular user, not root. Start BC250 Control Center from your desktop session."
    return 1
  fi
}

clone_or_update() {
  local url="$1"
  local destination="$2"
  mkdir -p "$(dirname "$destination")"
  if [[ -d "$destination/.git" ]]; then
    run git -C "$destination" pull --ff-only
  else
    if [[ -e "$destination" ]]; then
      local backup="${destination}.incomplete-$(date +%Y%m%d-%H%M%S)"
      warn "Preserving incomplete directory at $backup"
      mv "$destination" "$backup"
    fi
    run git clone --depth 1 "$url" "$destination"
  fi
}

clone_or_update_commit() {
  local url="$1"
  local destination="$2"
  local revision="$3"
  [[ "$revision" =~ ^[0-9a-f]{40}$ ]] || {
    error "Reviewed source revision must be a full 40-character commit"
    return 22
  }
  mkdir -p "$(dirname "$destination")"
  if [[ -d "$destination/.git" ]]; then
    run git -C "$destination" remote set-url origin "$url"
  else
    if [[ -e "$destination" ]]; then
      local backup="${destination}.incomplete-$(date +%Y%m%d-%H%M%S)"
      warn "Preserving incomplete directory at $backup"
      mv "$destination" "$backup"
    fi
    run git clone --no-checkout "$url" "$destination"
  fi
  run git -C "$destination" fetch --depth 1 origin "$revision"
  run git -C "$destination" checkout --detach FETCH_HEAD
  [[ "$(git -C "$destination" rev-parse HEAD)" == "$revision" ]] || {
    error "Reviewed source revision could not be checked out"
    return 22
  }
  printf 'BC250_UPSTREAM %s %s\n' "${url##*/}" "$revision"
}

bc250_stage_reviewed_git_tree() {
  # A checked-out repository under ResourceTools belongs to the desktop user.
  # Do not build a kernel module from that mutable worktree or reset it with a
  # detached checkout. Fetch the reviewed object directly, then build from a
  # fresh archive whose contents are exactly that commit.
  local url="$1"
  local destination="$2"
  local revision="$3"
  local output_variable="$4"
  local stage
  [[ "$revision" =~ ^[0-9a-f]{40}$ ]] || {
    error "Reviewed source revision must be a full 40-character commit"
    return 22
  }
  [[ "$output_variable" =~ ^[a-zA-Z_][a-zA-Z0-9_]*$ ]] || {
    error "Reviewed source staging needs a safe output variable name"
    return 22
  }
  mkdir -p "$(dirname "$destination")"
  if [[ ! -d "$destination/.git" ]]; then
    if [[ -e "$destination" ]]; then
      local backup="${destination}.incomplete-$(date +%Y%m%d-%H%M%S)"
      warn "Preserving non-Git source directory at $backup"
      mv "$destination" "$backup"
    fi
    run git clone --no-checkout "$url" "$destination" || return $?
  fi
  # Fetch from the declared URL without changing the user's origin or working
  # tree.  A user can retain local branches/edits for investigation.
  run git -C "$destination" fetch --no-tags --depth 1 "$url" "$revision" || return $?
  git -C "$destination" cat-file -e "${revision}^{commit}" 2>/dev/null || {
    error "Reviewed source commit is unavailable after fetch"
    return 22
  }
  stage="$(mktemp -d "${TMPDIR:-/tmp}/bc250-reviewed-source.XXXXXX")" || {
    error "Could not create a private reviewed-source staging directory"
    return 22
  }
  if ! git -C "$destination" archive --format=tar "$revision" | tar -xf - -C "$stage"; then
    rm -rf -- "$stage"
    error "Could not archive the reviewed source commit"
    return 22
  fi
  printf 'BC250_UPSTREAM %s %s\n' "${url##*/}" "$revision"
  printf -v "$output_variable" '%s' "$stage"
}

verify_command() {
  local command_name="$1"
  if have "$command_name"; then
    info "$command_name -> $(command -v "$command_name")"
    return 0
  fi
  error "$command_name is still not available in PATH"
  return 1
}

# True when the program can start: every shared library it was linked against
# is still there. Finding the file is not that. A binary built against a
# library that has since been replaced stays on disk and fails on launch; umr
# built against LLVM 22 is what CachyOS broke by moving to LLVM 23.
binary_runs() {
  local path output
  path="$(command -v "$1" 2>/dev/null)" || return 1
  if have ldd; then
    # A static binary prints "not a dynamic executable", which is fine.
    # Read all of ldd first: under pipefail grep -q closing the pipe early
    # kills ldd, and the ! turned that into "the binary works".
    local linked
    linked="$(ldd "$path" 2>/dev/null || true)"
    ! grep -q 'not found' <<<"$linked"
    return
  fi
  output="$("$path" --help 2>&1 </dev/null || true)"
  ! grep -q 'error while loading shared libraries' <<<"$output"
}


bc250_running_kernel_release() {
  printf '%s\n' "${BC250_KERNEL_RELEASE_OVERRIDE:-$(uname -r)}"
}

# Where the module tree of a kernel release lives; overridable for tests.
bc250_kernel_module_roots() {
  if [[ -n "${BC250_MODULE_ROOTS:-}" ]]; then
    printf '%s\n' ${BC250_MODULE_ROOTS}
  else
    printf '%s\n' /usr/lib/modules /lib/modules
  fi
}

# A system update can remove the running kernel's module tree (pacman does
# this as soon as linux-* is upgraded). Nothing can be built or loaded for it
# until the machine boots the new kernel.
bc250_running_kernel_replaced() {
  local release="$1" root
  while IFS= read -r root; do
    [[ -d "$root/$release" ]] && return 1
  done < <(bc250_kernel_module_roots)
  return 0
}

# Is a working nct6687 already there, so that nothing has to be compiled?
# True when the running kernel has the module (a distribution kernel that
# ships it, or an earlier DKMS build), or when it is loaded right now and an
# update merely removed its file. Boards set up by other toolkits used to be
# sent through a full rebuild here, and after a kernel update that rebuild
# failed on headers for a kernel that no longer existed.
# The reviewed nct6687d tree through DKMS for the running kernel. Upstream's
# "make dkms/install" calls "dkms install <path>", which DKMS 2 (Ubuntu 22.04)
# does not have; these steps work with DKMS 2 and 3. Kbuild and the module
# Makefile are copied too: since 3e48610 obj-m lives in Kbuild.
# The reviewed revision is its own DKMS version, named by its commit date so a
# later pin sorts higher. It is built before anything is replaced, and only
# this kernel's module of an older version is uninstalled: other kernels keep
# theirs, and a failed build leaves the working one in place.
: "${BC250_NCT6687_DKMS_VERSION:=20261115}"
bc250_nct6687_dkms_install() {
  local stage="$1" kernel="$2" name="nct6687d" version="$BC250_NCT6687_DKMS_VERSION" file old
  local target="/usr/src/$name-$version"
  for file in dkms.conf Kbuild Makefile nct6687.c; do
    [[ -f "$stage/$file" ]] || { error "Reviewed nct6687 source is missing $file"; return 22; }
  done
  # DKMS 3 prints "name/version, kernel, arch: state"; DKMS 2 "name, version, kernel, arch: state".
  if ! as_root dkms status "$name/$version" 2>/dev/null | grep -Eq "^$name(/|, )$version[,: ]"; then
    as_root rm -rf -- "$target" || return 22
    as_root install -d -m 0755 "$target" || return 22
    for file in Kbuild Makefile nct6687.c LICENSE; do
      if [[ -f "$stage/$file" ]]; then
        as_root install -m 0644 "$stage/$file" "$target/$file" || return 22
      fi
    done
    sed "s/^PACKAGE_VERSION=.*/PACKAGE_VERSION=\"$version\"/" "$stage/dkms.conf" | as_root tee "$target/dkms.conf" >/dev/null || return 22
    as_root dkms add "$name/$version" || return 22
  fi
  as_root dkms build "$name/$version" -k "$kernel" ||
    as_root dkms status "$name/$version" -k "$kernel" 2>/dev/null |
      grep -Eq "^$name(/|, )$version, $kernel,.*: (built|installed)" || {
    error "nct6687 $version did not build for $kernel; the module already installed was left in place."
    return 22
  }
  while read -r old; do
    [[ -n "$old" && "$old" != "$version" ]] || continue
    as_root dkms uninstall "$name/$old" -k "$kernel" || true
  done < <(as_root dkms status "$name" -k "$kernel" 2>/dev/null | sed -nE "s#^$name(/|, )([^,: ]+), $kernel,.*: installed.*#\2#p")
  as_root dkms install "$name/$version" -k "$kernel" || return $?
  local root tree other declared
  while IFS= read -r root; do
    [[ -d "$root" ]] || continue
    for tree in "$root"/*/build; do
      [[ -f "$tree/Makefile" ]] || continue
      other="$(basename "$(dirname "$tree")")"
      [[ -n "$other" && "$other" != "$kernel" ]] || continue
      declared="$(bc250_kernel_release_from_tree "$tree")"
      [[ -z "$declared" || "$declared" == "$other" ]] || continue
      as_root dkms install "$name/$version" -k "$other" >/dev/null 2>&1 || true
    done
  done < <(bc250_kernel_module_roots)
}

bc250_nct6687_already_usable() {
  local release="$1" path=""
  local proc_modules="${BC250_PROC_MODULES:-/proc/modules}"
  if have modinfo; then
    path="$(modinfo -k "$release" -n nct6687 2>/dev/null || true)"
  fi
  if [[ -n "$path" && -f "$path" ]]; then
    info "nct6687 is already installed for $release: $path"
    info "Nothing needs to be compiled; the module preference and boot loading are refreshed next."
    return 0
  fi
  if grep -q '^nct6687 ' "$proc_modules" 2>/dev/null; then
    if bc250_running_kernel_replaced "$release"; then
      info "nct6687 is loaded and working in this session; a system update replaced the running kernel ($release)."
      if have dkms && grep -q 'installed' <<<"$(dkms status nct6687d 2>/dev/null || true)"; then
        info "DKMS already builds nct6687 for the installed kernels:"
        dkms status nct6687d 2>/dev/null | sed 's/^/  /'
        info "Reboot into the updated kernel when convenient; nothing needs to be compiled now."
      else
        warn "Reboot into the updated kernel, then press Prepare PWM driver again so nct6687 is built for it."
      fi
      return 0
    fi
    info "nct6687 is loaded and working; nothing needs to be compiled."
    return 0
  fi
  if bc250_running_kernel_replaced "$release"; then
    error "A system update replaced the running kernel ($release); its modules and headers are gone."
    error "Reboot into the updated kernel, then press Prepare PWM driver again."
    exit 20
  fi
  return 1
}

bc250_kernel_build_candidates() {
  local running="${1:-$(bc250_running_kernel_release)}"
  local candidate root
  if [[ -n "${BC250_KERNEL_BUILD_CANDIDATES:-}" ]]; then
    while IFS= read -r candidate || [[ -n "$candidate" ]]; do
      [[ -n "$candidate" ]] && printf '%s\n' "$candidate"
    done < <(printf '%s' "$BC250_KERNEL_BUILD_CANDIDATES" | tr ':' '\n')
    return 0
  fi

  printf '%s\n' \
    "/usr/lib/modules/$running/build" \
    "/lib/modules/$running/build" \
    "/usr/src/kernels/$running" \
    "/usr/src/linux-headers-$running"

  # Search additional installed trees only for diagnosis or when their embedded
  # kernel.release proves that they match the running kernel. A random tree is
  # never accepted merely because it contains a Makefile.
  for root in /usr/lib/modules /lib/modules /usr/src/kernels /usr/src; do
    [[ -d "$root" ]] || continue
    if [[ "$root" == /usr/src/kernels ]]; then
      find "$root" -mindepth 1 -maxdepth 1 -type d -print 2>/dev/null || true
    elif [[ "$root" == /usr/src ]]; then
      find "$root" -mindepth 1 -maxdepth 1 -type d -name 'linux-headers-*' -print 2>/dev/null || true
    else
      find "$root" -mindepth 2 -maxdepth 2 -type d -name build -print 2>/dev/null || true
    fi
  done
}

bc250_kernel_release_from_tree() {
  local tree="$1"
  local release=""
  if [[ -r "$tree/include/config/kernel.release" ]]; then
    IFS= read -r release < "$tree/include/config/kernel.release" || true
  elif [[ -r "$tree/include/generated/utsrelease.h" ]]; then
    release="$(sed -n 's/^#define[[:space:]]\+UTS_RELEASE[[:space:]]\+"\([^"]*\)".*/\1/p;T;q' "$tree/include/generated/utsrelease.h")"
  elif [[ -r "$tree/include/linux/utsrelease.h" ]]; then
    release="$(sed -n 's/^#define[[:space:]]\+UTS_RELEASE[[:space:]]\+"\([^"]*\)".*/\1/p;T;q' "$tree/include/linux/utsrelease.h")"
  fi
  printf '%s\n' "$release"
}

bc250_kernel_tree_matches() {
  local tree="$1"
  local running="${2:-$(bc250_running_kernel_release)}"
  local declared=""
  [[ -f "$tree/Makefile" ]] || return 1
  declared="$(bc250_kernel_release_from_tree "$tree")"
  if [[ -n "$declared" ]]; then
    [[ "$declared" == "$running" ]]
    return
  fi
  case "$tree" in
    "/usr/lib/modules/$running/build"|"/lib/modules/$running/build"|"/usr/src/kernels/$running"|"/usr/src/linux-headers-$running") return 0 ;;
    *) return 1 ;;
  esac
}

bc250_find_matching_kernel_build_dir() {
  local running="${1:-$(bc250_running_kernel_release)}"
  local candidate canonical
  declare -A seen=()
  BC250_KERNEL_BUILD_DIR=""
  BC250_KERNEL_HEADER_RELEASE=""
  while IFS= read -r candidate; do
    [[ -n "$candidate" ]] || continue
    canonical="$(readlink -f "$candidate" 2>/dev/null || printf '%s' "$candidate")"
    [[ -n "${seen[$canonical]:-}" ]] && continue
    seen[$canonical]=1
    if bc250_kernel_tree_matches "$candidate" "$running"; then
      BC250_KERNEL_BUILD_DIR="$candidate"
      BC250_KERNEL_HEADER_RELEASE="$(bc250_kernel_release_from_tree "$candidate")"
      [[ -n "$BC250_KERNEL_HEADER_RELEASE" ]] || BC250_KERNEL_HEADER_RELEASE="$running"
      return 0
    fi
  done < <(bc250_kernel_build_candidates "$running")
  return 1
}

bc250_kernel_headers_preflight() {
  local running="${1:-$(bc250_running_kernel_release)}"
  local candidate canonical declared shown=0
  declare -A seen=()
  bold "Kernel/header compatibility check"
  info "Running kernel: $running"
  if bc250_find_matching_kernel_build_dir "$running"; then
    info "Matching headers: $BC250_KERNEL_BUILD_DIR"
    info "Header kernel release: $BC250_KERNEL_HEADER_RELEASE"
    return 0
  fi

  warn "No kernel build tree matching the running kernel was found."
  warn "Headers for another installed kernel cannot safely build the PWM module for $running."
  while IFS= read -r candidate; do
    [[ -f "$candidate/Makefile" ]] || continue
    canonical="$(readlink -f "$candidate" 2>/dev/null || printf '%s' "$candidate")"
    [[ -n "${seen[$canonical]:-}" ]] && continue
    seen[$canonical]=1
    declared="$(bc250_kernel_release_from_tree "$candidate")"
    [[ -n "$declared" ]] || declared="unknown"
    warn "Found header tree: $candidate (kernel release: $declared)"
    shown=$((shown + 1))
    [[ $shown -ge 12 ]] && break
  done < <(bc250_kernel_build_candidates "$running")
  if [[ $shown -eq 0 ]]; then
    warn "No usable kernel header trees were found on this system."
  fi
  return 1
}

bc250_require_matching_kernel_headers() {
  local running="${1:-$(bc250_running_kernel_release)}"
  if bc250_find_matching_kernel_build_dir "$running"; then
    info "Verified matching kernel headers: $BC250_KERNEL_BUILD_DIR"
    return 0
  fi
  bc250_kernel_headers_preflight "$running" || true
  error "PWM installation stopped before compilation because kernel and headers do not match."
  error "Install headers for exactly: $running"
  error "If package repositories only provide headers for a newer kernel, update the system, reboot into that kernel, and run Prepare PWM driver again."
  return 21
}

bc250_verify_module_vermagic() {
  local module_path="$1"
  local running="${2:-$(bc250_running_kernel_release)}"
  local vermagic module_release
  if [[ "$BC250_DRY_RUN" == "1" ]]; then
    info "Dry-run: skipping module vermagic verification for $module_path"
    return 0
  fi
  [[ -f "$module_path" ]] || { error "Module file is missing: $module_path"; return 22; }
  have modinfo || { warn "modinfo is unavailable; module vermagic could not be checked"; return 0; }
  vermagic="$(modinfo -F vermagic "$module_path" 2>/dev/null || true)"
  module_release="${vermagic%% *}"
  if [[ -z "$module_release" ]]; then
    error "Could not read vermagic from $module_path"
    return 22
  fi
  if [[ "$module_release" != "$running" ]]; then
    error "Module/kernel mismatch: nct6687 was built for $module_release but the running kernel is $running"
    error "The incompatible module will not be installed or loaded."
    return 22
  fi
  info "Verified module vermagic: $module_release"
}

parse_component() {
  BC250_COMPONENT="all"
  BC250_MODE="apply"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --component)
        [[ $# -ge 2 ]] || { error "--component requires a value"; return 2; }
        BC250_COMPONENT="$2"
        shift 2
        ;;
      --runtime)
        shift
        ;;
      --mode)
        [[ $# -ge 2 ]] || { error "--mode requires a value"; return 2; }
        case "$2" in
          apply|check|plan) BC250_MODE="$2" ;;
          *) error "Unsupported operation mode: $2"; return 2 ;;
        esac
        shift 2
        ;;
      *)
        error "Unknown argument: $1"
        return 2
        ;;
    esac
  done
  case "$BC250_COMPONENT" in
    all|runtime|governor|stress|sensors|umr) ;;
    *) error "Unsupported component: $BC250_COMPONENT"; return 2 ;;
  esac
}

working_component_tool() {
  case "$1" in
    stress) stress --version >/dev/null 2>&1 ;;
    sensors) sensors -v >/dev/null 2>&1 ;;
    *) return 1 ;;
  esac
}

component_action() {
  local component="$1" apply_function="$2" check_function="$3" plan_function="$4"
  component_is "$component" || return 0
  BC250_ACTIVE_COMPONENT="$component"
  case "$BC250_MODE" in
    apply)
      if working_component_tool "$component"; then
        info "$component already works"
      else
        "$apply_function"
      fi
      ;;
    check) "$check_function" ;;
    plan) "$plan_function" ;;
  esac
  result_event "ok" "$component" 0 "$BC250_MODE completed"
  BC250_ACTIVE_COMPONENT=""
}

plan_packages() {
  local component="$1" manager="$2"
  shift 2
  printf 'PLAN component=%s manager=%s packages=' "$component" "$manager"
  printf '%q ' "$@"
  printf '\n'
}

finish_operation() {
  local label="$1"
  case "$BC250_MODE" in
    plan) bold "$label dependency plan completed (no changes made)" ;;
    check) bold "$label dependency verification completed (no changes made)" ;;
    apply) bold "$label dependency preparation completed" ;;
  esac
}

component_is() {
  [[ "$BC250_COMPONENT" == "all" || "$BC250_COMPONENT" == "$1" ]]
}

print_credits() {
  # One preparation runs this script once per component: the credits are
  # shown once per run, not once per component (they filled the log).
  if [[ -n "${BC250_CREDITS_MARK:-}" ]]; then
    [[ -e "$BC250_CREDITS_MARK" ]] && return 0
    : >"$BC250_CREDITS_MARK" 2>/dev/null || true
  fi
  bold "Third-party credits"
  echo "Explicit workflows and credited references use their official upstream projects. Availability depends on the distribution and the workflow's safety checks."
  echo "- cyan-skillfish-governor (SMU): https://github.com/filippor/cyan-skillfish-governor/tree/smu"
  echo "- Oberon Governor (supported alternative): https://gitlab.com/mothenjoyer69/oberon-governor"
  echo "- bc250_smu_oc: https://github.com/bc250-collective/bc250_smu_oc"
  echo "- bc250-cu-live-manager (explicit CU workflow; upstream license under review): https://github.com/WinnieLV/bc250-cu-live-manager"
  echo "- SteamOS CU backend (explicit workflow; upstream license under review): https://github.com/F5GO/bc250-cu-live-manager-SteamOS"
  echo "- bc250-core-unlock (official repository cloned and launched by the GUI): https://github.com/rw-r-r-0644/bc250-core-unlock"
  echo "- GFX1013 kernel/Mesa stack (official upstream workflow): https://github.com/DryhoppedIPA/bc250-gfx1013-fix"
  echo "- GFX1013 async compute for Bazzite: https://github.com/tri3gubki-ops/bc250-async-compute-bazzite"
  echo "- BC250 FSR4 V3 (per-user/per-game Arch/CachyOS workflow): https://github.com/dmorazasanchez/bc250-fsr4"
  echo "- SteamOS AMDGPU/RADV workflow: https://github.com/keyboardspecialist/bc250-steamos"
  echo "- BC250 ACPI compatibility workflow: https://github.com/e-tho/bc250-acpi-fix"
  echo "- SteamOS ASIC fallback reference: https://github.com/rpf16rj/bc250-steamos-real-toolkit"
  echo "- Bazzite BC-250 patched image reference: https://github.com/62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images"
  echo "- CachyOS BC-250 kernel, Mesa and Proton builds (explicit opt-in repository): https://github.com/MastaG/linux-cachyos-bc250"
  echo "- BC-250 toolkit (reference for the Proton BC-250 packages): https://github.com/redbeard1083/bc250-toolkit"
  echo "- nct6687d (kernel-module workflow): https://github.com/Fred78290/nct6687d"
}

on_error() {
  local status=$?
  trap - ERR
  result_event "error" "${BC250_ACTIVE_COMPONENT:-system}" "$status" "${BC250_MODE:-operation} failed"
  error "Operation failed at line ${BASH_LINENO[0]} with exit code $status"
  exit "$status"
}
trap on_error ERR

# The terminal interface authorizes with sudo and draws no window: there a
# system needs neither polkit nor Qt, and may have no desktop to use them.
bc250_terminal_only() { [[ "${BC250_TERMINAL_AUTH:-0}" == "1" ]]; }

verify_authorization() {
  if bc250_terminal_only; then verify_command sudo; else verify_command pkexec; fi
}

verify_python_runtime() {
  if bc250_terminal_only; then
    python3 -c 'import curses, psutil'
  else
    python3 -c 'from PyQt6.QtSvg import QSvgRenderer; from PyQt6.QtWidgets import QApplication; import psutil, pip, venv, ssl'
  fi
}

# Take the desktop-only packages out of the named array for the terminal interface.
bc250_fit_packages_to_interface() {
  bc250_terminal_only || return 0
  local -n bc250_packages="$1"
  local bc250_package bc250_kept=()
  for bc250_package in "${bc250_packages[@]}"; do
    case "$bc250_package" in
      *pyqt6*|*qt6-svg*|*qt6-qtsvg*|*qt6-qtbase*|py3-qt6|libqt6svg6|dev-qt/*|polkit|sys-auth/polkit) ;;
      *) bc250_kept+=("$bc250_package") ;;
    esac
  done
  bc250_packages=("${bc250_kept[@]}")
}
