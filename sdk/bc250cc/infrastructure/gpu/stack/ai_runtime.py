"""User-local Vulkan tools for the BC-250. Model files live outside the runtimes."""

from __future__ import annotations

import os
import platform
import re
import shlex
from dataclasses import dataclass
from pathlib import Path

from bc250cc.infrastructure.accessories._shared import (
    download_and_verify,
    shell_header,
    tool_context,
)

from . import quarkstar


@dataclass(frozen=True)
class Release:
    name: str
    url: str
    digest: str
    executable: str
    kind: str


RELEASES = {
    "llama": Release(
        "llama.cpp · Vulkan",
        "https://github.com/ggml-org/llama.cpp/releases/download/b13535/llama-b13535-bin-ubuntu-vulkan-x64.tar.gz",
        "42ff592ea305813e09489befc3a7390a4bed83bc81d3291300c44a5c3de35f8e",
        "llama-cli", "tar",
    ),
    "whisper": Release(
        "whisper.cpp · Vulkan",
        "https://codeload.github.com/ggml-org/whisper.cpp/tar.gz/refs/tags/v1.9.6",
        "7ab15dc88022d2425ad94dcffd8abbf1b6d7018089b4e48d6b40780738e0b445",
        "whisper-cli", "source",
    ),
    "diffusion": Release(
        "stable-diffusion.cpp · Vulkan",
        "https://github.com/leejet/stable-diffusion.cpp/releases/download/master-1269-91cca69/sd-master-91cca69-bin-Linux-Ubuntu-24.04-x86_64-vulkan.zip",
        "842b64c9c79bc28e41ca62da84e15a057fa70756ebfd037028d9c6d76242247f",
        "sd-cli", "zip",
    ),
}

STARTER_MODELS = {
    "llama": (
        "qwen2.5-0.5b-instruct-q4_k_m.gguf", 491400032,
        "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf",
        "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db",
    ),
    "whisper": (
        "ggml-tiny.bin", 77691713,
        "https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-tiny.bin",
        "be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21",
    ),
}

_SPIRV_SOURCE = "https://codeload.github.com/KhronosGroup/SPIRV-Headers/tar.gz/refs/tags/vulkan-sdk-1.4.341.0"
_SPIRV_DIGEST = "cab0a654c4917e16367483296b44cdb1d614e3120c721beafcd37e3a8580486c"

_PACKAGES = {
    "fedora": ("dnf", "vulkan-tools mesa-vulkan-drivers libgomp libstdc++ openssl-libs zlib-ng-compat", "unzip",
               "gcc-c++ cmake ninja-build vulkan-headers vulkan-loader-devel glslc"),
    "apt": ("apt-get", "vulkan-tools mesa-vulkan-drivers libgomp1 libstdc++6 zlib1g", "unzip",
            "build-essential cmake ninja-build libvulkan-dev glslc"),
    "arch": ("pacman", "vulkan-tools vulkan-radeon gcc-libs openssl zlib", "unzip",
             "gcc cmake ninja vulkan-headers vulkan-icd-loader shaderc"),
}

_DEVICE = r'''bc250_probe() {
    local report
    report="$(mktemp)"
    if timeout --kill-after=2s 12s "$@" 8>&- 9>&- >"$report" 2>&1; then
        cat "$report"
        rm -f -- "$report"
    else
        cat "$report" >&2
        rm -f -- "$report"
        echo "BC250_TOOL_FAILURE: BC250_TOOL_AI_VULKAN" >&2
        echo "The Vulkan diagnostic failed or exceeded its timeout." >&2
        return 69
    fi
}
bc250_select_device() {
    local list
    list="$(bc250_probe "$1" --list-devices)" || return
    printf '%s\n' "$list"
    device="$(awk '/RADV GFX1013|AMD BC-250/ && $1 ~ /^Vulkan[0-9]+:?$/ {
        sub(/:$/, "", $1); print $1; exit
    }' <<< "$list")"
    [[ -n "$device" ]] || {
        echo "BC250_TOOL_FAILURE: BC250_TOOL_AI_VULKAN" >&2
        echo "No BC-250 Vulkan device found by this runtime."
        return 69
    }
}
'''

_RADV_CHECK = r'''bc250_find_board() {
    local adapter vendor device_id address
    for adapter in /sys/bus/pci/devices/*; do
        [[ -r "$adapter/vendor" && -r "$adapter/device" ]] || continue
        read -r vendor < "$adapter/vendor"
        read -r device_id < "$adapter/device"
        if [[ "$vendor:$device_id" == "0x1002:0x13fe" ]]; then
            board_pci="${adapter##*/}"
            address="${board_pci//[:.]/_}"
            export DRI_PRIME="pci-${address}!"
            return 0
        fi
    done
    echo "BC250_TOOL_FAILURE: BC250_TOOL_AI_VULKAN" >&2
    echo "An AMD BC-250 PCI device (1002:13fe) is required."
    return 69
}
bc250_require_responsive_smu() {
    local recent
    recent="$(timeout 2s journalctl -k -b --since '30 seconds ago' -n 1 --no-pager \
        --grep "amdgpu $board_pci: SMU: No response" 2>/dev/null)" || return 0
    if [[ -n "$recent" ]]; then
        echo "BC250_TOOL_FAILURE: BC250_TOOL_AI_SMU" >&2
        echo "The kernel reported recent AMDGPU SMU timeouts. Resolve the SMU communication problem before testing or running AI."
        return 69
    fi
}
bc250_check_radv() {
    bc250_find_board && bc250_require_responsive_smu || return
    local summary
    summary="$(bc250_probe env -u DISPLAY -u WAYLAND_DISPLAY vulkaninfo --summary)" || return
    grep -Ei "RADV GFX1013|AMD BC-250" >/dev/null <<< "$summary" ||
        { echo "BC250_TOOL_FAILURE: BC250_TOOL_AI_VULKAN" >&2
          echo "A BC-250 Vulkan device using Mesa RADV is required."; return 69; }
}
'''

_READ_FILES = r'''bc250_file() {
    local requested default="${2:-}"
    if [[ -n "$default" && -f "$default" && -r "$default" ]]; then
        printf 'Press Enter to use the downloaded starter model: %s\n' "$default"
    else
        default=""
        if [[ -n "${2:-}" ]]; then
            echo "Starter model missing. Use Download starter model from the tool menu or enter your own model path."
        fi
    fi
    while true; do
        printf '%s' "$1"
        read -e -r requested || exit 0
        requested="${requested:-$default}"
        if [[ -z "$requested" ]]; then
            echo "Cancelled. No file was selected."
            exit 0
        fi
        requested="${requested/#\~\//$HOME/}"
        if file="$(realpath -e -- "$requested" 2>/dev/null)" && [[ -f "$file" && -r "$file" ]]; then
            return 0
        fi
        echo "File not found or unreadable. Enter a full path, or press Ctrl+D to cancel." >&2
        if [[ ! -t 0 ]]; then
            echo "BC250_TOOL_FAILURE: BC250_TOOL_AI_INPUT" >&2
            return 66
        fi
        if [[ "$requested" == "$default" ]]; then default=""; fi
    done
}
'''


_MANAGED = r'''bc250_runtime_owned() {
    [[ -d "$1" && ! -L "$1" && -f "$1/.bc250-release" && ! -L "$1/.bc250-release" ]] &&
        grep -Eq '^[0-9a-f]{64}$' "$1/.bc250-release"
}
bc250_require_owned() {
    bc250_runtime_owned "$runtime" || { echo "No managed runtime at $runtime"; exit 73; }
}
bc250_protect_models() {
    if [[ -n "$(find "$runtime" -type f \( -iname '*.gguf' -o -iname '*.safetensors' -o -iname '*.ckpt' -o -iname '*.bin' \) -print -quit)" ]]; then
        echo "Move any models stored inside $runtime before replacing or removing it."
        exit 73
    fi
}
'''


def _root() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "bc250-control-center" / "ai"


def _inference_lock() -> list[str]:
    root = shlex.quote(str(_root()))
    return [
        f'mkdir -p -- {root}',
        f'exec 8>{root}/gpu.lock',
        'flock -n 8 || { echo "Another Control Center AI task is already using the GPU."; exit 75; }',
    ]


def _family(family: str, immutable: bool) -> str:
    if immutable or platform.machine() != "x86_64":
        return ""
    return "apt" if family in {"debian", "ubuntu"} else family if family in _PACKAGES else ""


def inventory(*, family: str, immutable: bool) -> dict:
    supported = bool(_family(family, immutable))
    libc, version = platform.libc_ver()
    recent_glibc = libc == "glibc" and tuple(
        int(piece) for piece in version.split(".")[:2] if piece.isdigit()
    ) >= (2, 38)
    result = {}
    root = _root()
    for key, release in RELEASES.items():
        runtime = root / key / "runtime"
        marker = runtime / ".bc250-release"
        try:
            digest = marker.read_text(encoding="ascii").strip() if (
                not runtime.is_symlink() and not marker.is_symlink() and marker.is_file()
            ) else ""
        except (OSError, UnicodeError):
            digest = ""
        managed = bool(re.fullmatch(r"[0-9a-f]{64}", digest))
        executable = runtime / release.executable
        installed = managed and executable.is_file() and os.access(executable, os.X_OK)
        result[key] = {
            "supported": supported and (release.kind == "source" or recent_glibc),
            "managed": managed,
            "installed": installed,
            "outdated": installed and digest != release.digest,
        }
        if key in STARTER_MODELS:
            filename, size, *_ = STARTER_MODELS[key]
            model = root / "models" / filename
            try:
                result[key]["starter_ready"] = model.is_file() and model.stat().st_size == size and os.access(model, os.R_OK)
            except OSError:
                result[key]["starter_ready"] = False
    return result


def _dependencies(family: str, kind: str) -> str:
    manager, runtime, zip_tools, build = _PACKAGES[family]
    packages = f"curl {runtime} " + (build + " tar" if kind == "source" else zip_tools if kind == "zip" else "tar")
    if family == "apt":
        query = '''test "$(dpkg-query -W -f='${Status}' "$1" 2>/dev/null)" = "install ok installed"'''
        install = 'sudo apt-get update\n    sudo apt-get install "${missing[@]}"'
    elif family == "arch":
        query = 'pacman -Q "$1" >/dev/null 2>&1'
        install = 'sudo pacman -S --needed "${missing[@]}"'
    else:
        query = 'rpm -q --quiet --whatprovides "$1"'
        install = 'sudo dnf install "${missing[@]}"'
    return f'''bc250_have_package() {{ {query}; }}
missing=()
for package in {packages}; do
    if ! bc250_have_package "$package"; then missing+=("$package"); fi
done
if (( ${{#missing[@]}} )); then
    echo "Installing prerequisites: ${{missing[*]}}"
    command -v {manager} >/dev/null && command -v sudo >/dev/null
    {install}
fi'''


def _probe(key: str, executable: str) -> str:
    if key == "whisper":
        return f'bc250_check_radv\n{executable} --help >/dev/null 2>&1'
    devices = f'bc250_find_board\nbc250_require_responsive_smu\nbc250_select_device {executable}'
    if key == "llama":
        return f'{devices}\nbc250_probe ./llama-server --version\nbc250_probe ./llama-bench --list-devices >/dev/null'
    return devices


def _launch(key: str, action: str) -> str:
    if key == "llama":
        command = {
            "launch": './llama-cli --device "$device" -ngl 99 -c 2048 -m "$file"',
            "bench": './llama-bench --device "$device" -ngl 99 -p 128 -n 16 -r 1 -m "$file"',
            "serve": './llama-server --device "$device" -ngl 99 -c 2048 --parallel 1 --host 127.0.0.1 --port 8080 -m "$file"',
        }[action]
        return f'''bc250_select_device ./llama-cli
bc250_file "GGUF model path: " "$starter"
{command}'''
    if key == "whisper":
        return '''bc250_check_radv
bc250_file "Whisper model path (ggml .bin): " "$starter"
model="$file"
bc250_file "Audio file path (WAV): "
read -r -p "Language (auto, es, en, …) [auto]: " language
output=$(mktemp -d "$output_root/transcription.XXXXXX")
./whisper-cli -m "$model" -f "$file" -l "${language:-auto}" -otxt -osrt -of "$output/transcript"
echo "Results: $output"'''
    return '''bc250_select_device ./sd-cli
bc250_file "Complete Stable Diffusion checkpoint path: "
read -r -p "Image prompt: " prompt
[[ -n "$prompt" ]] || { echo "Enter a prompt."; exit 64; }
output=$(mktemp -d "$output_root/image.XXXXXX")
./sd-cli --backend "${device,,}" -m "$file" -p "$prompt" --width 512 --height 512 --steps 20 -o "$output/image.png"
test -s "$output/image.png"
echo "Image: $output/image.png"'''


def quarkstar_launch(*, package: bool) -> str:
    native = Path(quarkstar.inventory(family="", immutable=False)["path"])
    return "\n".join([
        *shell_header("QuarkStar · Vulkan"), tool_context("BC250_TOOL_AI_RUNTIME"),
        "umask 077", _READ_FILES, _RADV_CHECK, *_inference_lock(),
        "bc250_find_board", "bc250_require_responsive_smu",
        'echo "The integrated terminal keeps a local log of this session."',
        'bc250_file "QuarkStar-compatible GGUF model path: "',
        tool_context("BC250_TOOL_AI_RUN"),
        f'if [[ -x {shlex.quote(str(native / "q36"))} ]]; then',
        f'    cd {shlex.quote(str(native))}',
        '    exec ./q36 --vulkan -c 2048 -m "$file"',
        'fi',
        'exec /usr/bin/q36 -m "$file"' if package else 'echo "Install the QuarkStar runtime first."; exit 69',
    ])


def command(key: str, action: str, *, family: str, immutable: bool) -> str:
    release = RELEASES.get(key)
    options = {"install", "remove", "check", "launch"} | ({"bench", "serve"} if key == "llama" else set())
    if key in STARTER_MODELS:
        options.add("model")
    if release is None or action not in options:
        raise ValueError("Unsupported local AI operation.")
    supported = _family(family, immutable)
    state = inventory(family=family, immutable=immutable)[key]
    if (action == "install" and not state["supported"]) or (action != "install" and not state["managed"]):
        raise ValueError("Local AI runtime is unavailable on this system.")
    root = _root()
    common = [
        *shell_header(release.name), tool_context("BC250_TOOL_AI_RUNTIME"),
        '[[ "$(id -u)" != 0 ]] || { echo "Run as your normal user."; exit 69; }',
        f'root={shlex.quote(str(root / key))}', 'runtime="$root/runtime"',
        f'output_root={shlex.quote(str(root / "results"))}',
        f'model_root={shlex.quote(str(root / "models"))}',
        'umask 077', 'mkdir -p -- "$root"', 'exec 9>"$root/.lock"',
        'flock -n 9 || { echo "Another workflow is already using this runtime."; exit 75; }',
        _MANAGED, _DEVICE, _RADV_CHECK,
    ]
    starter = STARTER_MODELS.get(key)
    if action == "model":
        filename, size, url, digest = starter
        return "\n".join([
            *common, tool_context("BC250_TOOL_AI_DOWNLOAD"), 'mkdir -p -- "$model_root"',
            f'target="$model_root/{filename}"',
            f'''if [[ -e "$target" || -L "$target" ]]; then
    if [[ -f "$target" ]] && printf '%s  %s\\n' {digest} "$target" | sha256sum --check --status; then
        printf 'Model ready: %s\\n' "$target"
        exit 0
    fi
    echo "Existing file could not be verified. Move it out of the models folder before downloading again."
    exit 66
fi''',
            f'printf "%s\\n" {shlex.quote(f"Downloading {filename} ({size / 1e6:.0f} MB)")}',
            *download_and_verify(url, filename, digest),
            'staged=$(mktemp "$model_root/.download.XXXXXX")',
            """trap 'rm -f -- "$staged"; rm -rf -- "$bc250_stage"' EXIT""",
            f'install -m644 "$bc250_stage/{filename}" "$staged"',
            'mv -nT -- "$staged" "$target"',
            'printf "Model ready: %s\\n" "$target"',
        ])
    if action == "remove":
        return "\n".join([*common, 'bc250_require_owned', 'bc250_protect_models', 'rm -rf -- "$runtime"'])
    if action != "install":
        steps = [
            *common, 'bc250_require_owned', 'cd "$runtime"',
            'export LD_LIBRARY_PATH="$PWD${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"',
        ]
        if action == "check":
            return "\n".join([*steps, _probe(key, "./" + release.executable), 'echo "Runtime check completed."'])
        return "\n".join([
            *steps, _READ_FILES, *_inference_lock(), "bc250_find_board", "bc250_require_responsive_smu",
            'mkdir -p -- "$output_root"',
            f'starter="$model_root/{starter[0]}"' if starter else 'starter=""',
            f'[[ ! -f "$starter" || "$(stat -Lc %s -- "$starter")" == {starter[1]} ]] || starter=""' if starter else '',
            'echo "The integrated terminal keeps a local log of this session."',
            tool_context("BC250_TOOL_AI_RUN"), _launch(key, action),
        ])
    extract = {
        "tar": 'tar -xzf "$bc250_stage/release" --no-same-owner --strip-components=1 -C "$next"',
        "zip": 'unzip -q "$bc250_stage/release" -d "$next"',
        "source": f'''mkdir "$bc250_stage/source" "$bc250_stage/spirv"
curl --fail --location --proto "=https" --retry 2 --output "$bc250_stage/spirv.tar.gz" {shlex.quote(_SPIRV_SOURCE)}
printf '%s  %s\\n' {_SPIRV_DIGEST} "$bc250_stage/spirv.tar.gz" | sha256sum --check --status
tar -xzf "$bc250_stage/spirv.tar.gz" --no-same-owner --strip-components=1 -C "$bc250_stage/spirv"
cmake -S "$bc250_stage/spirv" -B "$bc250_stage/spirv-build" -DCMAKE_INSTALL_PREFIX="$bc250_stage/spirv-prefix"
cmake --install "$bc250_stage/spirv-build"
tar -xzf "$bc250_stage/release" --no-same-owner --strip-components=1 -C "$bc250_stage/source"
cmake -S "$bc250_stage/source" -B "$bc250_stage/build" -G Ninja \
  -DCMAKE_PREFIX_PATH="$bc250_stage/spirv-prefix" -DCMAKE_CXX_FLAGS="-isystem $bc250_stage/spirv-prefix/include" \
  -DCMAKE_BUILD_TYPE=Release -DGGML_VULKAN=ON -DBUILD_SHARED_LIBS=OFF \
  -DWHISPER_BUILD_TESTS=OFF -DWHISPER_BUILD_SERVER=OFF
cmake --build "$bc250_stage/build" --target whisper-cli --parallel 2
install -m755 "$bc250_stage/build/bin/whisper-cli" "$next/"
install -m644 "$bc250_stage/source/LICENSE" "$next/"''',
    }[release.kind]
    return "\n".join([
        *common, 'if [[ -e "$runtime" || -L "$runtime" ]]; then bc250_require_owned; bc250_protect_models; fi',
        "bc250_find_board",
        _dependencies(supported, release.kind),
        tool_context("BC250_TOOL_AI_DOWNLOAD"),
        *download_and_verify(release.url, "release", release.digest),
        'swap=$(mktemp -d "$root/.stage.XXXXXX")', 'next="$swap/next"',
        '''bc250_cleanup() {
    local status=$?
    if [[ -d "$swap/previous" && ! -e "$runtime" ]]; then
        mv -T -- "$swap/previous" "$runtime" || { echo "Previous runtime retained at $swap/previous"; return 1; }
    fi
    rm -rf -- "$swap" "$bc250_stage"
    return "$status"
}
trap bc250_cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir "$next"''',
        tool_context("BC250_TOOL_AI_BUILD" if release.kind == "source" else "BC250_TOOL_AI_DOWNLOAD"),
        extract,
        tool_context("BC250_TOOL_AI_RUNTIME"),
        f'bc250_executables=({release.executable}{" llama-server llama-bench" if key == "llama" else ""})',
        '''(
    cd "$next"
    export LD_LIBRARY_PATH="$PWD${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    for executable in "${bc250_executables[@]}"; do
        [[ -x "$executable" ]]
        libraries="$(ldd "./$executable")"
        if [[ "$libraries" == *"not found"* ]]; then
            printf '%s\\n' "$libraries" >&2
            echo "Missing shared libraries for $executable."
            exit 69
        fi
    done
)''',
        f'printf "%s\\n" {release.digest} > "$next/.bc250-release"',
        'if [[ -d "$runtime" ]]; then mv -T -- "$runtime" "$swap/previous"; fi',
        'mv -T -- "$next" "$runtime"',
        'echo "Runtime installed. Supply a compatible model to use it."',
    ])
