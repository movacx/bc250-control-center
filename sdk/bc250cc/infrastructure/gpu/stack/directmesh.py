"""DirectMesh: Mesh and Task shaders for the BC-250 through upstream's installer.

DirectMesh (lonewolf0622/Mesh-Shaders-for-Rdna-1-) is a Mesa 26.2.1 RADV with
``VK_EXT_mesh_shader`` for the BC-250 (GFX1013) and RDNA 1. Its ``install.sh``
builds only the Vulkan driver, for the current user, in
``~/.local/share/directmesh``; the system driver is never replaced. A game
uses it through a Steam launch option (``VK_DRIVER_FILES=...``) that the user
copies from the Compatibility card.

The rules this module follows:

* **Upstream's installer, unchanged.** It is the path the author tests and
  supports. The release's ``install.sh`` asset is downloaded on the user's
  PC and checked before it runs: a reviewed release against the SHA-256
  recorded here, a release found later by Check for new releases against the
  digest GitHub publishes for that asset (HelixSR's rule). It runs in the
  terminal, so its one ``sudo`` prompt (build packages) is the user's to
  answer.
* **Never the withdrawn ones.** ``directmesh-v1.4.1`` hung the GPU on a
  BC-250 and was withdrawn the same day; it is never offered even though
  GitHub still lists it as a pre-release.
* **Fedora and Nobara on the host.** The verified installer's package list
  also supplies the DNF prerequisite check.
* **Bazzite in a container.** The installer refuses immutable hosts and says
  to run it in a container of the same Fedora release. That is what is done
  here (distrobox, or toolbox), and it is marked experimental: the driver is
  built against the container's libraries, so the host is checked with
  ``ldd`` and ``vulkaninfo`` before the install counts.
* **Per game only.** ``--global`` is never passed: a GPU hang in the desktop
  compositor locks a BC-250 hard.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
import tempfile
from pathlib import Path

DIRECTMESH_REPOSITORY = "https://github.com/lonewolf0622/Mesh-Shaders-for-Rdna-1-"
DIRECTMESH_RELEASES_API = (
    "https://api.github.com/repos/lonewolf0622/Mesh-Shaders-for-Rdna-1-/releases?per_page=50"
)
DIRECTMESH_TAG = "directmesh-v1.4"
DIRECTMESH_INSTALLER = "install.sh"
#: Each release reviewed here: the SHA-256 of its ``install.sh`` asset.
#: v1.4 (commit cac0bcc5) is the first release that ships the installer.
DIRECTMESH_REVIEWED: dict[str, dict[str, str]] = {
    "directmesh-v1.4": {
        "installer_sha256": "531c4960d769f36c8b59b392fb927cbeb240baeb6f956efd400e9d19bba5b00f",
    },
}
#: Upstream withdrew these (GPU hangs on a BC-250). Never offered.
DIRECTMESH_WITHDRAWN = frozenset({"directmesh-v1.4.1"})
#: Releases before this one have no ``install.sh`` asset.
DIRECTMESH_OLDEST = (1, 4)
DIRECTMESH_CONTAINER = "bc250-directmesh"
_RELEASES_LIMIT = 4 * 1024 * 1024
_TAG = re.compile(r"directmesh-v(\d{1,4}(?:\.\d{1,4}){1,3})")
_SHA256 = re.compile(r"[0-9a-f]{64}")

_HOST_IDS = frozenset({"arch", "cachyos", "cachy", "manjaro", "endeavouros"})
_FEDORA_HOST_IDS = frozenset({"fedora", "nobara"})
_DEBIAN_HOST_IDS = frozenset({"debian", "ubuntu", "linuxmint", "pop"})
_SUSE_HOST_IDS = frozenset({"opensuse", "opensuse-leap", "opensuse-tumbleweed", "opensuse-slowroll"})
_CONTAINER_IDS = frozenset({"bazzite"})


# --- paths ----------------------------------------------------------------------------------------


def _data_home() -> Path:
    configured = os.environ.get("XDG_DATA_HOME", "").strip()
    return Path(configured) if configured else Path.home() / ".local" / "share"


def directmesh_prefix() -> Path:
    """Where upstream's installer puts the driver (its own default)."""
    return _data_home() / "directmesh"


def directmesh_icd() -> Path:
    return directmesh_prefix() / "share" / "vulkan" / "icd.d" / "radeon_icd.x86_64.json"


def directmesh_root() -> Path:
    """Control Center's own records: release list, pick, what was installed."""
    return _data_home() / "bc250-control-center" / "directmesh"


def _releases_path() -> Path:
    return directmesh_root() / "releases.json"


def _selection_path() -> Path:
    return directmesh_root() / "selection.json"


def _installed_path() -> Path:
    return directmesh_root() / "installed.json"


def _read_json(path: Path, default):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default
    return value if isinstance(value, type(default)) else default


def _write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", delete=False
    )
    try:
        with handle:
            json.dump(value, handle, indent=1, sort_keys=True)
            handle.write("\n")
        os.replace(handle.name, path)
    finally:
        Path(handle.name).unlink(missing_ok=True)


# --- releases -------------------------------------------------------------------------------------


def _version(tag: str) -> tuple[int, ...] | None:
    """``directmesh-v1.4`` -> (1, 4); None for any other tag."""
    match = _TAG.fullmatch(str(tag or ""))
    if not match:
        return None
    return tuple(int(part) for part in match.group(1).split("."))


def _published_release(entry: object) -> dict | None:
    """One release from GitHub's list, if it can be installed here.

    It needs a ``directmesh-vX.Y`` tag no older than DIRECTMESH_OLDEST, not
    withdrawn, and exactly one ``install.sh`` asset whose SHA-256 GitHub
    published.
    """
    if not isinstance(entry, dict) or entry.get("draft"):
        return None
    tag = str(entry.get("tag_name") or "")
    version = _version(tag)
    if version is None or version < DIRECTMESH_OLDEST or tag in DIRECTMESH_WITHDRAWN:
        return None
    assets = entry.get("assets")
    if not isinstance(assets, list):
        return None
    installers = [
        asset for asset in assets
        if isinstance(asset, dict) and asset.get("name") == DIRECTMESH_INSTALLER
    ]
    if len(installers) != 1:
        return None
    digest = str(installers[0].get("digest") or "").removeprefix("sha256:").lower()
    if not _SHA256.fullmatch(digest):
        return None
    return {"tag": tag, "installer_sha256": digest, "prerelease": bool(entry.get("prerelease"))}


def directmesh_releases() -> list[dict]:
    """The releases on offer, newest first.

    The reviewed ones always; the ones Check for new releases found on GitHub
    on top. A reviewed release keeps its reviewed digest. Once a list was
    read, a release GitHub no longer lists is not offered.
    """
    releases = {
        tag: {"tag": tag, **entry, "prerelease": False, "reviewed": True}
        for tag, entry in DIRECTMESH_REVIEWED.items()
        if tag not in DIRECTMESH_WITHDRAWN
    }
    listed = _read_json(_releases_path(), {}).get("releases")
    if isinstance(listed, list):
        found: dict[str, dict] = {}
        for entry in listed[:200]:
            release = _published_release(entry)
            if release is not None:
                found.setdefault(release["tag"], release)
        for tag, release in found.items():
            if tag in releases:
                releases[tag]["prerelease"] = release["prerelease"]
            else:
                releases[tag] = {**release, "reviewed": False}
        # A list GitHub answered is the truth, even an empty one: a release it
        # no longer lists (withdrawn) is not offered.
        releases = {tag: release for tag, release in releases.items() if tag in found}
    rows = [
        {
            **release,
            "version": tag.removeprefix("directmesh-v"),
            "default": tag == DIRECTMESH_TAG,
        }
        for tag, release in releases.items()
    ]
    return sorted(rows, key=lambda release: _version(release["tag"]) or (), reverse=True)


def directmesh_release(tag: str | None = None) -> dict:
    """The release with ``tag``, by default the one the user picked."""
    wanted = tag if tag is not None else _read_json(_selection_path(), {}).get("tag")
    releases = {release["tag"]: release for release in directmesh_releases()}
    if isinstance(wanted, str) and wanted in releases:
        return releases[wanted]
    if DIRECTMESH_TAG in releases:
        return releases[DIRECTMESH_TAG]
    if releases:
        # The pick and the default are gone: the newest still on offer.
        return next(iter(releases.values()))
    return {
        "unavailable": True,
        "tag": DIRECTMESH_TAG,
        "version": DIRECTMESH_TAG.removeprefix("directmesh-v"),
        **DIRECTMESH_REVIEWED[DIRECTMESH_TAG],
        "prerelease": False,
        "reviewed": True,
        "default": True,
    }


def select_directmesh_release(tag: str) -> dict:
    """Pick the release Install/Update brings in. Nothing is downloaded here."""
    tag = str(tag or "").strip()
    if tag not in {release["tag"] for release in directmesh_releases()}:
        raise ValueError("This DirectMesh release is not on offer.")
    _write_json(_selection_path(), {"tag": tag})
    return {"ok": True, "tag": tag}


def _newer_release(installed_tag: str) -> dict | None:
    """The newest stable release, if newer than the installed one."""
    mine = _version(installed_tag) or ()
    for entry in directmesh_releases():
        if entry["prerelease"] or (_version(entry["tag"]) or ()) <= mine:
            continue
        return {key: entry[key] for key in ("tag", "version", "prerelease", "reviewed")}
    return None


# --- platform and state ---------------------------------------------------------------------------


def _is_fedora_host(family: str, distro_id: str) -> bool:
    return (family or "").strip().lower() == "fedora" or (distro_id or "").strip().lower() in _FEDORA_HOST_IDS


def _host_package_family(family: str, distro_id: str) -> str:
    family, distro_id = family.strip().lower(), distro_id.strip().lower()
    if distro_id in _DEBIAN_HOST_IDS or family in {"debian", "ubuntu"}:
        return "deb"
    if distro_id in _SUSE_HOST_IDS:
        return "suse"
    if _is_fedora_host(family, distro_id):
        return "fed"
    if family == "arch" or distro_id in _HOST_IDS:
        return "arch"
    return ""


_HOST_SCOPES = {
    "deb": "Debian / Ubuntu / Mint / Pop!_OS", "suse": "openSUSE",
    "fed": "Fedora / Nobara", "arch": "Arch family",
}


def directmesh_platform(
    *, family: str, distro_id: str, version_id: str = "", immutable: bool = False
) -> tuple[str, str]:
    """``(platform, reason)``: "host", "container" or "" with why not."""
    family = str(family or "").strip().lower()
    distro_id = str(distro_id or "").strip().lower()
    if distro_id in _CONTAINER_IDS or family == "bazzite":
        if not str(version_id or "").strip().isdigit():
            return "", "The Fedora release of this Bazzite could not be read."
        return "container", ""
    if family == "steamos" or distro_id == "steamos":
        return "", "DirectMesh's installer does not support SteamOS."
    if not immutable and _host_package_family(family, distro_id):
        return "host", ""
    return "", "Unsupported"


def _i686_icd() -> str:
    """The system's 32-bit RADV manifest, which 32-bit games keep using."""
    for candidate in (
        "/usr/share/vulkan/icd.d/radeon_icd.i686.json",
        "/usr/share/vulkan/icd.d/radeon_icd.x86.json",
    ):
        if Path(candidate).is_file():
            return candidate
    return ""


def directmesh_launch_option() -> str:
    """The Steam launch option for an installed DirectMesh, or ""."""
    if not _icd_valid():
        return ""
    files = str(directmesh_icd())
    i686 = _i686_icd()
    if i686:
        files = f"{files}:{i686}"
    return f"VK_DRIVER_FILES={shlex.quote(files)} %command%"


def _icd_valid() -> bool:
    try:
        manifest = json.loads(directmesh_icd().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    icd = manifest.get("ICD") if isinstance(manifest, dict) else None
    library = icd.get("library_path") if isinstance(icd, dict) else None
    if not isinstance(library, str) or not library.strip():
        return False
    path = Path(library)
    if not path.is_absolute():
        path = directmesh_icd().parent / path
    return path.is_file()


def directmesh_state(
    *, family: str, distro_id: str, version_id: str = "", immutable: bool = False
) -> dict:
    """Everything the Compatibility card shows. Reads files only."""
    platform, reason = directmesh_platform(
        family=family, distro_id=distro_id, version_id=version_id, immutable=immutable
    )
    installed = _icd_valid()
    record = _read_json(_installed_path(), {}) if installed else {}
    installed_tag = str(record.get("tag") or "")
    if _version(installed_tag) is None:
        installed_tag = ""
    selected = directmesh_release()
    releases = [
        {key: release[key] for key in ("tag", "version", "prerelease", "reviewed", "default")}
        for release in directmesh_releases()
    ]
    return {
        "supported": bool(platform),
        "platform": platform,
        "host_scope": _HOST_SCOPES.get(_host_package_family(family, distro_id), ""),
        "experimental": platform == "container",
        "reason": reason,
        "installed": installed,
        "installed_tag": installed_tag,
        "installed_version": installed_tag.removeprefix("directmesh-v"),
        "icd": str(directmesh_icd()),
        "launch_option": directmesh_launch_option() if installed else "",
        "releases": releases,
        "selected_tag": selected["tag"],
        "releases_checked": bool(_read_json(_releases_path(), {}).get("releases")),
        "newer": _newer_release(installed_tag) if installed and installed_tag else None,
    }


# --- terminal commands ----------------------------------------------------------------------------


def _fetch_check() -> str:
    return '''for bc250_command in sha256sum mktemp; do
  command -v "$bc250_command" >/dev/null 2>&1 || { echo "ERROR: $bc250_command is required."; exit 69; }
done
if command -v curl >/dev/null 2>&1; then
  bc250_fetch() { curl -fL --retry 3 --connect-timeout 20 --progress-bar -o "$1" "$2"; }
elif command -v wget >/dev/null 2>&1; then
  bc250_fetch() { wget -q -O "$1" "$2"; }
else
  echo "ERROR: curl or wget is required to download DirectMesh's installer."; exit 69
fi'''


def _installer_url(tag: str) -> str:
    return f"{DIRECTMESH_REPOSITORY}/releases/download/{tag}/{DIRECTMESH_INSTALLER}"


# Upstream's installer wraps its package lists over two lines inside one pair of
# quotes and then runs them with ``eval "$cmd"``. The newline ends the command,
# so the package manager installs only the first line and the second line runs
# as a program: "install.sh: line 96: libxshmfence-devel: command not found"
# on Bazzite, "systemd-libs: command not found" on CachyOS (R-006daa34,
# R-a51b4e18). The installer must stay unchanged, so Control Center installs
# the packages itself, from the list in the installer it just verified. With
# nothing left to install, the installer never reaches that line.
_PACKAGE_LIST = r"""bc250_packages() {
  python3 -I - "$bc250_installer" "$1" <<'BC250_PACKAGES'
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
found = re.search(r'^' + re.escape(sys.argv[2]) + r'="([^"]*)"', text, re.M)
names = found.group(1).split() if found else []
if not names or not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9+._-]*", name) for name in names):
    sys.exit(1)
print(" ".join(names))
BC250_PACKAGES
}"""

_HOST_PACKAGES = _PACKAGE_LIST + r"""
bc250_wanted="$(bc250_packages PKG_ARCH)" || bc250_wanted=""
if test -n "$bc250_wanted"; then
  bc250_absent="$(pacman -T $bc250_wanted || true)"
  if test -n "$bc250_absent"; then
    echo "Installing DirectMesh's build packages first: $bc250_absent"
    sudo pacman -S --needed $bc250_absent
  fi
fi"""

_FEDORA_PACKAGES = _PACKAGE_LIST + r"""
command -v rpm >/dev/null || { echo "ERROR: rpm is required to check DirectMesh's build packages."; exit 69; }
bc250_wanted="$(bc250_packages PKG_FED)" ||
  { echo "ERROR: Could not read the Fedora requirements from this DirectMesh installer."; exit 69; }
read -r -a bc250_required <<< "$bc250_wanted"
if ! command -v vulkaninfo >/dev/null; then bc250_required+=(vulkan-tools); fi
bc250_missing=()
for bc250_package in "${bc250_required[@]}"; do
  if ! rpm -q --quiet --whatprovides "$bc250_package"; then bc250_missing+=("$bc250_package"); fi
done
if (( ${#bc250_missing[@]} )); then
  printf "DirectMesh needs these build or verification packages: %s\n" "${bc250_missing[*]}"
  command -v dnf >/dev/null && command -v sudo >/dev/null ||
    { echo "ERROR: dnf and sudo are required to install the missing packages."; exit 69; }
  sudo dnf install "${bc250_missing[@]}"
else
  echo "DirectMesh's Fedora build and verification packages are present."
fi"""

_NATIVE_PACKAGE_CHECK = r"""
bc250_wanted="$(bc250_packages PACKAGE_LIST)" ||
  { echo "ERROR: Could not read the build requirements from this DirectMesh installer."; exit 69; }
read -r -a bc250_required <<< "$bc250_wanted"
if ! command -v vulkaninfo >/dev/null; then bc250_required+=(vulkan-tools); fi
if ! command -v awk >/dev/null; then bc250_required+=(gawk); fi
bc250_missing=()
for bc250_package in "${bc250_required[@]}"; do
  if ! bc250_has_package "$bc250_package"; then bc250_missing+=("$bc250_package"); fi
done
if (( ${#bc250_missing[@]} )); then
  printf 'DirectMesh needs these build or verification packages: %s\n' "${bc250_missing[*]}"
  bc250_install_packages "${bc250_missing[@]}"
fi
# Check what the verified installer needs before handing it control. Its older
# releases cannot run multiline dependency lists through their own fallback.
for bc250_tool in awk cc c++ cmake pkg-config python3 curl tar glslangValidator wayland-scanner vulkaninfo; do
  command -v "$bc250_tool" >/dev/null ||
    { echo "ERROR: Missing DirectMesh build tool: $bc250_tool"; exit 69; }
done
python3 -c 'import venv, ensurepip' ||
  { echo "ERROR: DirectMesh requires Python's venv and ensurepip modules."; exit 69; }
for bc250_lib in x11 x11-xcb xcb xcb-dri3 xcb-present xcb-xfixes xcb-sync xcb-randr xcb-shm xcb-keysyms xshmfence wayland-client libudev expat zlib libzstd; do
  pkg-config --exists "$bc250_lib" ||
    { echo "ERROR: Missing DirectMesh development library: $bc250_lib"; exit 69; }
done
"""
_DEBIAN_PACKAGES = _PACKAGE_LIST + r"""
command -v dpkg-query >/dev/null
bc250_has_package() {
  test "$(dpkg-query -W -f='${Status}' "$1" 2>/dev/null)" = "install ok installed"
}
bc250_install_packages() {
  command -v apt-get >/dev/null && command -v sudo >/dev/null ||
    { echo "ERROR: apt-get and sudo are required to install the missing packages."; exit 69; }
  sudo apt-get update
  sudo apt-get install "$@"
}
""" + _NATIVE_PACKAGE_CHECK.replace("PACKAGE_LIST", "PKG_DEB")

_SUSE_PACKAGES = _PACKAGE_LIST + r"""
command -v rpm >/dev/null
bc250_has_package() { rpm -q --quiet --whatprovides "$1"; }
bc250_install_packages() {
  command -v zypper >/dev/null && command -v sudo >/dev/null ||
    { echo "ERROR: zypper and sudo are required to install the missing packages."; exit 69; }
  sudo zypper install "$@"
}
""" + _NATIVE_PACKAGE_CHECK.replace("PACKAGE_LIST", "PKG_SUSE")


_CONTAINER_PACKAGES = _PACKAGE_LIST + r"""
bc250_wanted="$(bc250_packages PKG_FED)" || bc250_wanted=""
if test -n "$bc250_wanted"; then
  bc250_absent="$(bc250_in_container sh -c 'for name in "$@"; do rpm -q --quiet "$name" || echo "$name"; done' sh $bc250_wanted || true)"
  if test -n "$bc250_absent"; then
    echo "Installing DirectMesh's build packages in the container first: $bc250_absent"
    bc250_in_container sudo dnf install $bc250_absent
  fi
fi"""


def _container_lines(release_id: str, environment: str) -> str:
    """Run the verified installer inside a Fedora container (Bazzite)."""
    name = shlex.quote(DIRECTMESH_CONTAINER)
    image = shlex.quote(f"registry.fedoraproject.org/fedora-toolbox:{release_id}")
    return f'''echo "Bazzite: building in the container {DIRECTMESH_CONTAINER} (Fedora {release_id}), as DirectMesh's installer asks."
if command -v distrobox >/dev/null 2>&1; then
  if ! distrobox list --no-color 2>/dev/null | awk -F'|' '{{gsub(/ /, "", $2); print $2}}' | grep -qx {name}; then
    distrobox create --yes --name {name} --image {image}
  fi
  bc250_in_container() {{ distrobox enter {name} -- "$@"; }}
elif command -v toolbox >/dev/null 2>&1; then
  if ! toolbox list --containers 2>/dev/null | awk 'NR > 1 {{print $2}}' | grep -qx {name}; then
    toolbox create --assumeyes --container {name} --release {shlex.quote(release_id)}
  fi
  bc250_in_container() {{ toolbox run --container {name} "$@"; }}
else
  echo "ERROR: distrobox or toolbox is required to build DirectMesh on Bazzite."; exit 69
fi
bc250_container_release="$(bc250_in_container sh -c '. /etc/os-release && printf "%s" "$VERSION_ID"')"
if test "$bc250_container_release" != {shlex.quote(release_id)}; then
  echo "ERROR: container {DIRECTMESH_CONTAINER} uses Fedora $bc250_container_release; Fedora {release_id} is required. Recreate the build container before retrying."
  exit 69
fi
if bc250_in_container test -e /run/ostree-booted; then
  echo "ERROR: the container looks like the immutable host to DirectMesh's installer; it would refuse to run."; exit 69
fi
{_CONTAINER_PACKAGES}
  bc250_run_with_build_progress bc250_in_container env {environment} bash "$bc250_installer"'''


def _damaged_source_check(tag: str) -> str:
    """Remove a damaged copy of the source the installer would reuse.

    The installer downloads the source only when meson.build is missing, so a
    copy left damaged by an earlier run (a .wrap file that is gone, unreadable
    or empty) made every later install fail at once with Meson's "Missing
    sections in ... .wrap" (R-576f65ba). The copy is checked first and, when
    damaged, removed so the installer downloads it again; a failure that still
    names a damaged .wrap removes it too, so the next try starts clean.
    """
    source = f'"${{XDG_CACHE_HOME:-$HOME/.cache}}/directmesh-build/src-"{shlex.quote(tag)}'
    return f'''bc250_source={source}
bc250_source_damaged() {{
  [[ -d "$bc250_source" ]] || return 1
  [[ -r "$bc250_source/meson.build" ]] || return 0
  [[ -d "$bc250_source/subprojects" ]] || return 0
  local wrap
  for wrap in "$bc250_source"/subprojects/*.wrap; do
    [[ -e "$wrap" || -L "$wrap" ]] || continue
    [[ -f "$wrap" && -r "$wrap" ]] || return 0
    grep -Eq '^[[:space:]]*\\[[^]]+\\]' "$wrap" || return 0
  done
  return 1
}}
if bc250_source_damaged; then
  echo "The DirectMesh source downloaded earlier is damaged; removing it so it is downloaded again."
  rm -rf -- "$bc250_source"
fi
bc250_forget_damaged_source() {{
  local log="${{XDG_CACHE_HOME:-$HOME/.cache}}/directmesh-build/setup.log"
  if [[ -f "$log" ]] && grep -q 'Missing sections in' "$log"; then
    rm -rf -- "$bc250_source"
    echo "The downloaded DirectMesh source was damaged and has been removed. Press Install again to download it fresh."
  fi
  # R-577961ce: the compiler itself was killed by a segmentation fault; its own
  # last words are "not reproducible, so it is likely a hardware or OS problem".
  log="${{XDG_CACHE_HOME:-$HOME/.cache}}/directmesh-build/build.log"
  if [[ -f "$log" ]] && grep -Eq 'internal compiler error: (Segmentation fault|Bus error|Illegal instruction)' "$log"; then
    echo "The compiler itself crashed, not DirectMesh's code. An unstable CPU or memory does that under full load:"
    echo "return the CPU and GPU to their stock settings (including a core unlock), restart, and press Install again."
  fi
}}'''


def _build_progress_runner() -> str:
    """Mirror DirectMesh's build log while upstream compiles Mesa.

    Upstream uses a compact spinner for the long Meson/Ninja phase.  That is
    fine in a full terminal, but leaves the embedded terminal looking stuck.
    Its build log has the actual compiler progress, so expose new lines while
    preserving the upstream installer and its exit status unchanged.
    """
    return r'''bc250_run_with_build_progress() {
  local bc250_log="${XDG_CACHE_HOME:-$HOME/.cache}/directmesh-build/build.log"
  local bc250_seen=0 bc250_started=$SECONDS bc250_last_notice=-15 bc250_lines bc250_stamp=""
  # Do not replay a prior installation's log into this terminal. If the
  # upstream installer truncates it for this build, the watcher below resets
  # the cursor and follows the new file from its first line.
  if [[ -r "$bc250_log" ]]; then
    bc250_seen="$(wc -l < "$bc250_log")"
    bc250_stamp="$(stat -c '%i:%s:%y' "$bc250_log")"
  fi
  echo "DirectMesh is compiling. New build-log lines will appear here; this usually takes 5–20 minutes."
  bc250_follow_build_progress() {
    while :; do
      if [[ -r "$bc250_log" ]]; then
        bc250_lines="$(wc -l < "$bc250_log")"
        bc250_current_stamp="$(stat -c '%i:%s:%y' "$bc250_log")"
        # A new/truncated log can have the old line count by the next poll.
        # Its inode, size or nanosecond mtime still tells us to start at line 1.
        if [[ "$bc250_current_stamp" != "$bc250_stamp" && "$bc250_lines" -le "$bc250_seen" ]]; then
          bc250_seen=0
        fi
        if (( bc250_lines > bc250_seen )); then
          sed -n "$((bc250_seen + 1)),$bc250_lines p" "$bc250_log"
          bc250_seen=$bc250_lines
        fi
        bc250_stamp="$bc250_current_stamp"
      fi
      if (( SECONDS - bc250_last_notice >= 15 )); then
        printf '[INFO] DirectMesh compilation is still running (%ss elapsed).\n' "$((SECONDS - bc250_started))"
        bc250_last_notice=$SECONDS
      fi
      sleep 2
    done
  }
  bc250_follow_build_progress &
  local bc250_watcher=$! bc250_status=0
  if "$@"; then bc250_status=0; else bc250_status=$?; fi
  # Give the watcher one final interval to flush lines written just before
  # the installer exited.  It owns its counter in a child shell, so reading
  # the file again here would duplicate the entire build transcript.
  sleep 2
  kill "$bc250_watcher" 2>/dev/null || true
  wait "$bc250_watcher" 2>/dev/null || true
  return "$bc250_status"
}'''


def build_directmesh_install_command(
    *, family: str, distro_id: str, version_id: str = "", immutable: bool = False
) -> str:
    """Download and verify the picked release's installer, then run it."""
    platform, reason = directmesh_platform(
        family=family, distro_id=distro_id, version_id=version_id, immutable=immutable
    )
    if not platform:
        raise RuntimeError(reason)
    release = directmesh_release()
    if release.get("unavailable"):
        raise RuntimeError("No DirectMesh release can be installed: GitHub no longer lists one with an installer.")
    tag = release["tag"]
    digest = str(release.get("installer_sha256") or "")
    if _version(tag) is None or tag in DIRECTMESH_WITHDRAWN or not _SHA256.fullmatch(digest):
        raise RuntimeError("This DirectMesh release cannot be verified.")
    prefix = str(directmesh_prefix())
    root = shlex.quote(str(directmesh_root()))
    icd = shlex.quote(str(directmesh_icd()))
    environment = " ".join((
        f"DIRECTMESH_VERSION={shlex.quote(tag)}",
        f"DIRECTMESH_PREFIX={shlex.quote(prefix)}",
    ))
    if platform == "container":
        host_probe = '''command -v vulkaninfo >/dev/null || { echo "ERROR: vulkaninfo is required on the Bazzite host."; exit 69; }'''
        run = _container_lines(str(version_id).strip(), environment)
    else:
        host_probe = '''if [[ -e /run/ostree-booted ]]; then
  echo "ERROR: The native DirectMesh installer requires a writable Linux installation."; exit 69
fi
if [[ "$(id -u)" == 0 ]]; then
  echo "ERROR: Run DirectMesh as your normal user. Only package installation uses sudo."; exit 69
fi'''
        packages = {
            "deb": _DEBIAN_PACKAGES, "suse": _SUSE_PACKAGES,
            "fed": _FEDORA_PACKAGES, "arch": _HOST_PACKAGES,
        }[_host_package_family(family, distro_id)]
        run = f'''{packages}
command -v vulkaninfo >/dev/null || {{ echo "ERROR: Install vulkan-tools to verify DirectMesh."; exit 69; }}
bc250_run_with_build_progress env {environment} bash "$bc250_installer"'''
    source = "reviewed by Control Center" if release.get("reviewed") else "published by GitHub"
    return f'''set -Eeuo pipefail
echo "== DirectMesh {tag} =="
echo "Source: {DIRECTMESH_REPOSITORY} (upstream installer, unchanged)"
test "$(uname -m)" = x86_64 || {{ echo "ERROR: DirectMesh needs an x86_64 system."; exit 64; }}
{_fetch_check()}
for required in flock ldd python3; do
  command -v "$required" >/dev/null || {{ echo "ERROR: $required is required to install and verify DirectMesh."; exit 69; }}
done
{host_probe}
mkdir -p "$HOME/.cache"
bc250_work="$(mktemp -d "$HOME/.cache/bc250-directmesh.XXXXXX")"
trap 'rm -rf -- "$bc250_work"' EXIT
bc250_installer="$bc250_work/install.sh"
bc250_fetch "$bc250_installer" {shlex.quote(_installer_url(tag))}
bc250_actual="$(sha256sum "$bc250_installer" | cut -d ' ' -f 1)"
if test "$bc250_actual" != {digest}; then
  echo "ERROR: the installer's SHA-256 is $bc250_actual, not the one {source} ({digest})."
  echo "Nothing was run. Check for new releases, or report it upstream."
  exit 29
fi
echo "Installer verified ({source})."
echo "BC250_UPSTREAM DirectMesh {tag}@{digest}"
mkdir -p {root}
exec 9>{root}/install.lock
# R-f073fc37: a second click, or a run still open in another window, failed
# at once. Wait for it instead; only a change stuck for a quarter hour fails.
if ! flock -n 9; then
  echo "Another DirectMesh change is running; waiting for it to finish..."
  flock -w 900 9 || {{ echo "ERROR: Another DirectMesh change is still running after 15 minutes. Close it, then try again."; exit 1; }}
fi
bc250_prefix={shlex.quote(prefix)}
bc250_paths=("$bc250_prefix" "${{DIRECTMESH_BIN:-$HOME/.local/bin}}/directmesh-run" {root}/install.sh {root}/installed.json)
for index in "${{!bc250_paths[@]}}"; do
  path="${{bc250_paths[index]}}"
  if [[ -e "$path" || -L "$path" ]]; then cp -a --reflink=auto -- "$path" "$bc250_work/old-$index"; fi
done
bc250_finish() {{
  local status=$?
  trap - EXIT
  if (( status != 0 )); then
    declare -F bc250_forget_damaged_source >/dev/null && bc250_forget_damaged_source
    for index in "${{!bc250_paths[@]}}"; do
      path="${{bc250_paths[index]}}"
      rm -rf -- "$path"
      if [[ -e "$bc250_work/old-$index" || -L "$bc250_work/old-$index" ]]; then
        mv -- "$bc250_work/old-$index" "$path" || {{ echo "ERROR: Backup retained in $bc250_work"; exit 1; }}
      fi
    done
  fi
  rm -rf -- "$bc250_work"
  exit "$status"
}}
trap bc250_finish EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
{_damaged_source_check(tag)}
{_build_progress_runner()}
{run}
bc250_icd={icd}
test -f "$bc250_icd" || {{ printf 'ERROR: the installer finished but %s is missing.\n' "$bc250_icd"; exit 29; }}
bc250_library="$(dirname "$bc250_icd")/../../../lib/libvulkan_radeon.so"
test -f "$bc250_library" || {{ echo "ERROR: DirectMesh driver library is missing."; exit 29; }}
ldd "$bc250_library" > "$bc250_work/ldd.log" 2>&1
if grep -F 'not found' "$bc250_work/ldd.log"; then exit 29; fi
VK_DRIVER_FILES="$bc250_icd" vulkaninfo > "$bc250_work/vulkan.log"
grep -Eq 'meshShader *= *true' "$bc250_work/vulkan.log" || {{ echo "ERROR: Mesh shaders are unavailable."; exit 29; }}
mkdir -p {root}
install -m 0644 "$bc250_installer" {root}/install.sh
printf '{{"tag": "%s", "installer_sha256": "%s", "platform": "%s"}}\\n' {shlex.quote(tag)} {digest} {platform} > {root}/installed.json
echo
echo "OK: DirectMesh {tag} is installed. Copy the launch option from the Compatibility card into"
echo "Steam > right-click the game > Properties > Launch options."
'''


def build_directmesh_check_command() -> str:
    """Ask Vulkan, through DirectMesh's driver, whether Mesh shaders are on."""
    option = directmesh_launch_option()
    if not option:
        raise RuntimeError("Install DirectMesh first.")
    files = option.removeprefix("VK_DRIVER_FILES=").removesuffix(" %command%")
    return f'''set -Euo pipefail
echo "== DirectMesh · check =="
command -v vulkaninfo >/dev/null 2>&1 || {{ echo "ERROR: vulkaninfo is not installed (package vulkan-tools)."; exit 69; }}
VK_DRIVER_FILES={files} vulkaninfo --summary 2>/dev/null | grep -E 'deviceName|driverInfo' | sed 's/^[[:space:]]*/   /' || true
if VK_DRIVER_FILES={files} vulkaninfo 2>/dev/null | grep -E 'meshShader *= *true' >/dev/null; then
  echo "OK: Mesh shaders: yes"
else
  echo "Mesh shaders: no (DirectMesh did not load, this GPU is not a BC-250 or Navi 10/12, or RADV_DIRECTMESH=0 is set)."
  exit 1
fi
'''


def build_directmesh_uninstall_command(*, family: str = "", distro_id: str = "") -> str:
    """Upstream's own --uninstall, then Control Center's records and container."""
    root = shlex.quote(str(directmesh_root()))
    prefix = shlex.quote(str(directmesh_prefix()))
    record = _read_json(_installed_path(), {})
    digest = str(record.get("installer_sha256") or "")
    if not _SHA256.fullmatch(digest):
        digest = "-"
    container = ""
    if str(family).lower() == "bazzite" or str(distro_id).lower() in _CONTAINER_IDS:
        name = shlex.quote(DIRECTMESH_CONTAINER)
        container = f'''if command -v distrobox >/dev/null 2>&1 && distrobox list --no-color 2>/dev/null | grep -qw {name}; then
  distrobox rm --force {name} || echo "Note: the container {DIRECTMESH_CONTAINER} could not be removed."
elif command -v toolbox >/dev/null 2>&1 && toolbox list --containers 2>/dev/null | grep -qw {name}; then
  toolbox rm --force {name} || echo "Note: the container {DIRECTMESH_CONTAINER} could not be removed."
fi'''
    return f'''set -Eeuo pipefail
echo "== DirectMesh · remove =="
mkdir -p {root}
exec 9>{root}/install.lock
# An install/update and removal both change the same prefix.  A silent
# non-blocking flock used to turn a click made while compilation was ending
# into an unexplained exit 1.  Serialize it exactly as installation does.
if ! flock -n 9; then
  echo "Another DirectMesh change is running; waiting for it to finish..."
  flock -w 900 9 || {{ echo "ERROR: DirectMesh operation is still running after 15 minutes. Close it, then try again."; exit 1; }}
fi
bc250_saved={root}/install.sh
if test -f "$bc250_saved" && test "$(sha256sum "$bc250_saved" | cut -d ' ' -f 1)" = {shlex.quote(digest)}; then
  # Control Center installs per game. Do not let the upstream remover
  # delete the user's independent global environment configuration.
  bc250_config="$(mktemp -d)"
  trap 'rmdir -- "$bc250_config"' EXIT
  XDG_CONFIG_HOME="$bc250_config" DIRECTMESH_PREFIX={prefix} bash "$bc250_saved" --uninstall
else
  echo "Removing the files DirectMesh's installer puts in place."
  rm -rf -- {prefix} "${{XDG_CACHE_HOME:-$HOME/.cache}}/directmesh-build" "${{DIRECTMESH_BIN:-$HOME/.local/bin}}/directmesh-run"
fi
{container}
rm -f -- {root}/install.sh {root}/installed.json
echo "OK: DirectMesh was removed. Take VK_DRIVER_FILES=... out of the launch options of the games you added it to."
'''


def build_directmesh_releases_command() -> str:
    """Save GitHub's list of DirectMesh releases, for the version picker."""
    root = shlex.quote(str(directmesh_root()))
    python = shlex.quote(sys.executable or "python3")
    withdrawn = " ".join(sorted(DIRECTMESH_WITHDRAWN))
    return f'''set -Eeuo pipefail
echo "== DirectMesh · releases =="
echo "Source: {DIRECTMESH_REPOSITORY}/releases"
{_fetch_check()}
bc250_python="$(command -v python3 || echo {python})"
bc250_work="$(mktemp -d "${{TMPDIR:-/tmp}}/bc250-directmesh-releases.XXXXXX")"
trap 'rm -rf -- "$bc250_work"' EXIT
bc250_fetch "$bc250_work/releases.json" {shlex.quote(DIRECTMESH_RELEASES_API)}
mkdir -p {root}
"$bc250_python" -I - "$bc250_work/releases.json" {root}/releases.json {_RELEASES_LIMIT} {shlex.quote(withdrawn)} <<'BC250_RELEASES'
import json, os, sys, tempfile, time
source, destination, limit = sys.argv[1], sys.argv[2], int(sys.argv[3])
withdrawn = set(sys.argv[4].split())
if os.path.getsize(source) > limit:
    sys.exit("ERROR: GitHub's answer is larger than expected.")
listed = json.load(open(source, encoding="utf-8"))
if not isinstance(listed, list):
    sys.exit("ERROR: GitHub did not answer with a list of releases.")
kept = []
for entry in listed[:200]:
    if not isinstance(entry, dict):
        continue
    assets = entry.get("assets")
    if not isinstance(assets, list):
        continue
    kept.append({{
        "tag_name": str(entry.get("tag_name") or ""),
        "draft": bool(entry.get("draft")),
        "prerelease": bool(entry.get("prerelease")),
        "assets": [
            {{"name": str(a.get("name") or ""), "size": a.get("size"), "digest": str(a.get("digest") or "")}}
            for a in assets if isinstance(a, dict)
        ],
    }})
handle = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=os.path.dirname(destination), delete=False)
try:
    with handle:
        json.dump({{"time": int(time.time()), "releases": kept}}, handle, indent=1)
    os.replace(handle.name, destination)
finally:
    if os.path.exists(handle.name):
        os.unlink(handle.name)
for entry in kept:
    if entry["draft"]:
        continue
    has_installer = sum(1 for a in entry["assets"] if a["name"] == "install.sh") == 1
    note = ""
    if entry["tag_name"] in withdrawn:
        note = "  (withdrawn upstream: not offered)"
    elif not has_installer:
        note = "  (no install.sh: not offered)"
    print("  " + entry["tag_name"] + ("  (pre-release)" if entry["prerelease"] else "") + note)
BC250_RELEASES
echo "OK: the version list is up to date. Pick a version on the DirectMesh card, then Install or Update."
'''
