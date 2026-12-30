"""User-local QuarkStar builds for Fedora and the APT family."""
from __future__ import annotations

import os
import platform
import shlex
from pathlib import Path

from bc250cc.infrastructure.accessories._shared import (
    download_and_verify,
    shell_header,
    tool_context,
)

REVISION = "994b2925c09beaaa0dc485e777e58ef1cd112e66"
SOURCE = f"https://codeload.github.com/Ninnix/q36/tar.gz/{REVISION}"
SOURCE_DIGEST = "cf28ecfc349572ffc01501f72657b2858b439beb80239e8d4791c25e946b9062"
GLSLANG_SOURCE = "https://codeload.github.com/KhronosGroup/glslang/tar.gz/refs/tags/16.4.0"
GLSLANG_DIGEST = "c634d6237eb0cc04d5ddf5dc9955daa175d82b0f8797acab45b49965e9f6df13"
_PACKAGES = {
    "fedora": ("gcc make mesa-vulkan-drivers vulkan-loader-devel vulkan-tools glslc curl tar", "dnf"),
    "apt": ("build-essential libvulkan-dev mesa-vulkan-drivers vulkan-tools glslc curl tar", "apt-get"),
}


def _package_family(family: str, immutable: bool) -> str:
    if immutable or platform.machine() != "x86_64":
        return ""
    if family == "fedora":
        return family
    return "apt" if family in {"debian", "ubuntu"} else ""


def _root() -> Path:
    data_home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    return data_home / "bc250-control-center/quarkstar"


def inventory(*, family: str, immutable: bool) -> dict:
    runtime = _root() / "runtime"
    marker = runtime / ".bc250-quarkstar"
    managed = marker.is_file()
    try:
        revision = marker.read_text(encoding="ascii").strip() if managed else ""
    except (OSError, UnicodeError):
        revision = ""
    installed = managed and (runtime / "q36").is_file() and (runtime / "q36_test").is_file()
    return {
        "supported": bool(_package_family(family, immutable)),
        "managed": managed,
        "installed": installed,
        "revision": revision,
        "outdated": installed and revision != REVISION,
        "path": str(runtime),
    }


def _dependency_steps(family: str) -> str:
    packages, manager = _PACKAGES[family]
    query = (
        'rpm -q --quiet --whatprovides "$1"'
        if family == "fedora"
        else """test "$(dpkg-query -W -f='${Status}' "$1" 2>/dev/null)" = "install ok installed" """
    )
    refresh = "sudo apt-get update" if family == "apt" else ""
    return f'''bc250_has_package() {{ {query}; }}
missing=()
for package in {packages}; do
    if ! bc250_has_package "$package"; then missing+=("$package"); fi
done
if (( ${{#missing[@]}} )); then
    echo "QuarkStar requires: ${{missing[*]}}"
    command -v {manager} >/dev/null && command -v sudo >/dev/null ||
        {{ echo "The package manager and sudo are required to prepare missing dependencies."; exit 69; }}
    {refresh}
    sudo {manager} install "${{missing[@]}}"
fi
for tool in cc make glslc vulkaninfo curl tar; do
    command -v "$tool" >/dev/null || {{ echo "Missing QuarkStar dependency: $tool"; exit 69; }}
done
'''


_RUNTIME_GUARD = r'''bc250_owned_runtime() {
    [[ -d "$1" && ! -L "$1" ]] || return 1
    local file
    [[ -f "$1/.bc250-quarkstar" && ! -L "$1/.bc250-quarkstar" ]] || return 1
    grep -Eq '^[a-f0-9]{40}$' "$1/.bc250-quarkstar" || return 1
    # Preserve files (including models) that a user placed beside the binaries.
    for file in "$1"/* "$1"/.[!.]* "$1"/..?*; do
        [[ -e "$file" || -L "$file" ]] || continue
        [[ ! -L "$file" ]] || return 1
        case "${file##*/}" in
            q36|q36_test|LICENSE|.bc250-quarkstar) [[ -f "$file" ]] || return 1 ;;
            vulkan) [[ -d "$file" ]] || return 1 ;;
            *) return 1 ;;
        esac
    done
    for file in "$1"/vulkan/* "$1"/vulkan/.[!.]* "$1"/vulkan/..?*; do
        [[ -e "$file" || -L "$file" ]] || continue
        [[ -f "$file" && ! -L "$file" && "$file" == *.spv ]] || return 1
    done
}
bc250_check_owner() {
    bc250_owned_runtime "$runtime" ||
        { echo "QuarkStar's runtime contains non-managed files: $runtime"; exit 73; }
}
'''

_VULKAN_CHECK = r'''bc250_check_vulkan() {
    command -v vulkaninfo >/dev/null || { echo "Install vulkan-tools to check RADV."; return 69; }
    local report status
    report="$(vulkaninfo --summary)" || return
    if printf '%s\n' "$report" | awk '
        function record_device() {
            if (amd && bc250 && radv && api) {
                device=1
                if (mesa) ready=1
            }
        }
        /^GPU[0-9]+:/ { record_device(); amd=bc250=radv=api=mesa=0 }
        $1 == "vendorID" && tolower($3) == "0x1002" { amd=1 }
        $1 == "deviceID" && tolower($3) == "0x13fe" { bc250=1 }
        $1 == "driverID" && $3 == "DRIVER_ID_MESA_RADV" { radv=1 }
        $1 == "apiVersion" { split($3, v, "."); api=(v[1]>1 || (v[1]==1 && v[2]>=1)) }
        $1 == "driverInfo" && $3 == "Mesa" {
            split($4, v, ".")
            mesa=(v[1]>25 || (v[1]==25 && (v[2]>1 || (v[2]==1 && v[3]+0>=3))))
        }
        END { record_device(); exit (ready ? 0 : device ? 2 : 1) }
    '; then
        return 0
    else
        status=$?
    fi
    if [[ "$status" == 2 ]]; then
        echo "QuarkStar found a BC-250 using RADV, but needs Mesa 25.1.3 or newer."
        if grep -Eq '^VERSION_CODENAME="?trixie"?$' /etc/os-release; then
            echo "On Debian 13, use mesa-vulkan-drivers from the official trixie-backports repository, then retry."
        fi
    else
        echo "QuarkStar needs a BC-250 (1002:13fe) using Mesa RADV and Vulkan 1.1 or newer."
    fi
    return 69
}
bc250_check_compute() (
    cd "$1"
    ./q36 --help >/dev/null
    Q36_TEST_REQUIRE_BACKEND=1 ./q36_test --vulkan-kernels
)
'''

_SHADER_COMPILER = r'''cat > "$bc250_stage/source/bc250-glslc" <<'BC250_GLSLC'
#!/usr/bin/env bash
# Some optimized shaders need multiple GiB. Limit this process so a failed
# optimization cannot exhaust the whole BC-250 and then retry without it.
if output=$( (ulimit -v 2097152; exec glslc "$@") 2>&1); then
    if [[ -n "$output" ]]; then printf '%s\n' "$output" >&2; fi
    exit 0
else
    status=$?
fi
if [[ "$output" == *"extension not supported: GL_EXT_integer_dot_product"* && -x ./bc250-glslang ]]; then
    arguments=(-V -Od -S comp)
    for argument in "$@"; do
        case "$argument" in
            -O|-O0) ;;
            --target-env=*) arguments+=(--target-env "${argument#*=}") ;;
            *) arguments+=("$argument") ;;
        esac
    done
    echo "Compiling this shader with QuarkStar's fallback GLSL compiler." >&2
    ulimit -v 2097152
    exec ./bc250-glslang "${arguments[@]}"
fi
# Older SPIRV-Tools may reject capability 6030; a memory-limited optimizer
# can also fail silently or report allocation failure. Do not retry other
# errors, and never treat a failed unoptimized compilation as success.
lower_output=${output,,}
if [[ "$output" != *"compilation succeeded but failed to optimize: Invalid capability operand: 6030"* &&
      -n "$output" && "$lower_output" != *"bad_alloc"* && "$lower_output" != *"out of memory"* &&
      "$lower_output" != *"cannot allocate memory"* ]]; then
    printf '%s\n' "$output" >&2
    exit "$status"
fi
arguments=()
optimized=false
for argument in "$@"; do
    if [[ "$argument" == -O ]]; then argument=-O0; optimized=true; fi
    arguments+=("$argument")
done
if [[ "$optimized" != true ]]; then
    printf '%s\n' "$output" >&2
    exit "$status"
fi
echo "Retrying this QuarkStar shader without SPIR-V optimization; inference speed may differ." >&2
ulimit -v 2097152
exec glslc "${arguments[@]}"
BC250_GLSLC
chmod 755 "$bc250_stage/source/bc250-glslc"
'''


def _prepare_glslang(family: str) -> str:
    manager = _PACKAGES[family][1]
    cxx = "gcc-c++" if family == "fedora" else "g++"
    refresh = "sudo apt-get update" if family == "apt" else ""
    return r'''cat > "$bc250_stage/probe.comp" <<'BC250_GLSL_PROBE'
#version 460
#extension GL_EXT_integer_dot_product : require
layout(local_size_x = 1) in;
void main() {}
BC250_GLSL_PROBE
if result=$(glslc -O0 --target-env=vulkan1.1 -o "$bc250_stage/probe.spv" "$bc250_stage/probe.comp" 2>&1); then
    :
elif [[ "$result" == *"extension not supported: GL_EXT_integer_dot_product"* ]]; then
    echo "The system shader compiler lacks integer dot products. Building glslang 16.4.0 for QuarkStar."
''' + f'''    if ! command -v cmake >/dev/null || ! command -v c++ >/dev/null; then
        command -v sudo >/dev/null && command -v {manager} >/dev/null ||
            {{ echo "Install cmake and {cxx} to build the fallback shader compiler."; exit 69; }}
        {refresh}
        sudo {manager} install cmake {cxx}
    fi
    curl --fail --location --proto "=https" --retry 2 --output "$bc250_stage/glslang.tar.gz" {GLSLANG_SOURCE}
    printf '%s  %s\\n' {GLSLANG_DIGEST} "$bc250_stage/glslang.tar.gz" | sha256sum --check --status ||
        {{ echo "ERROR: glslang archive checksum mismatch."; exit 29; }}
''' + r'''    mkdir -- "$bc250_stage/glslang"
    tar -xzf "$bc250_stage/glslang.tar.gz" --strip-components=1 -C "$bc250_stage/glslang"
    cmake -S "$bc250_stage/glslang" -B "$bc250_stage/glslang-build" -DCMAKE_BUILD_TYPE=Release \
        -DENABLE_OPT=OFF -DGLSLANG_TESTS=OFF -DGLSLANG_ENABLE_INSTALL=OFF
    cmake --build "$bc250_stage/glslang-build" --target glslang-standalone -j "$jobs"
    install -m755 "$bc250_stage/glslang-build/StandAlone/glslang" "$bc250_stage/source/bc250-glslang"
else
    printf '%s\n' "$result" >&2
    exit 69
fi
'''


def command(*, family: str, immutable: bool, action: str) -> str:
    package_family = _package_family(family, immutable)
    state = inventory(family=family, immutable=immutable)
    if action not in {"install", "check", "remove"} or not (package_family or state["managed"]):
        raise ValueError("QuarkStar's user-local build is available on Fedora, Debian and Ubuntu.")
    if action == "install" and not package_family:
        raise ValueError("QuarkStar cannot be built on this distribution.")
    root = shlex.quote(str(_root()))
    common = [*shell_header("QuarkStar · Vulkan"), tool_context("BC250_TOOL_AI_RUNTIME"),
              f"root={root}", 'runtime="$root/runtime"',
              'if [[ "$(id -u)" == 0 ]]; then echo "Run QuarkStar as your normal user."; exit 69; fi',
              'mkdir -p -- "$root"', 'exec 9>"$root/.lock"', 'flock -x 9', _RUNTIME_GUARD]
    if action == "remove":
        return "\n".join([*common, 'bc250_check_owner', 'rm -rf -- "$runtime"',
                          'echo "QuarkStar runtime removed. Models outside the runtime remain available."'])
    if action == "check":
        return "\n".join([*common, 'bc250_check_owner', _VULKAN_CHECK, tool_context("BC250_TOOL_AI_VULKAN"),
                          'bc250_check_vulkan', 'bc250_check_compute "$runtime"',
                          '''printf 'Launch with: cd %q && ./q36 -m /path/to/model.gguf\n' "$runtime"'''])
    return "\n".join([
        *common,
        '[[ ! -e /run/ostree-booted ]] || { echo "This build requires a mutable system."; exit 69; }',
        'if [[ -e "$runtime" || -L "$runtime" ]]; then bc250_check_owner; fi',
        _dependency_steps(package_family),
        _VULKAN_CHECK,
        tool_context("BC250_TOOL_AI_VULKAN"),
        'bc250_check_vulkan',
        tool_context("BC250_TOOL_AI_DOWNLOAD"),
        *download_and_verify(SOURCE, "quarkstar.tar.gz", SOURCE_DIGEST),
        'mkdir -- "$bc250_stage/source"',
        'tar -xzf "$bc250_stage/quarkstar.tar.gz" --strip-components=1 -C "$bc250_stage/source"',
        _SHADER_COMPILER,
        'ulimit -c 0',
        # One optimized shader can use several GiB on its own.  Two parallel
        # compilers can exhaust a 16 GiB BC-250 even with 8 GiB initially free.
        '''jobs=1
echo "Compiling QuarkStar and its Vulkan shaders ($jobs job to limit memory use). Shader optimization can take several minutes."''',
        tool_context("BC250_TOOL_AI_BUILD"),
        _prepare_glslang(package_family),
        'make -C "$bc250_stage/source" -j "$jobs" GLSLC=./bc250-glslc VULKAN_CFLAGS=-DQ36_VULKAN_REQUIRE_BC250 q36 q36_test',
        'new_runtime=$(mktemp -d "$root/.stage.XXXXXX")',
        '''bc250_cleanup() {
    local status=$?
    if [[ -d "$new_runtime/previous" && ! -e "$runtime" ]]; then
        mv -T -- "$new_runtime/previous" "$runtime" ||
            { echo "Previous runtime retained at $new_runtime/previous"; exit 1; }
    fi
    rm -rf -- "$new_runtime" "$bc250_stage"
    exit "$status"
}
trap bc250_cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
install -d "$new_runtime/next/vulkan"
install -m755 "$bc250_stage/source/q36" "$bc250_stage/source/q36_test" "$new_runtime/next/"
install -m644 "$bc250_stage/source/LICENSE" "$new_runtime/next/"
install -m644 "$bc250_stage/source"/vulkan/*.spv "$new_runtime/next/vulkan/"
''',
        f'printf "%s\\n" {REVISION} > "$new_runtime/next/.bc250-quarkstar"',
        tool_context("BC250_TOOL_AI_VULKAN"),
        'bc250_check_compute "$new_runtime/next"',
        tool_context("BC250_TOOL_AI_RUNTIME"),
        'if [[ -e "$runtime" ]]; then mv -T -- "$runtime" "$new_runtime/previous"; fi',
        'mv -T -- "$new_runtime/next" "$runtime"',
        'echo "QuarkStar runtime installed. Supply your own GGUF model to run inference."',
        '''printf 'Launch with: cd %q && ./q36 -m /path/to/model.gguf\n' "$runtime"''',
    ])
