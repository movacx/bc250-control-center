"""Capability checks for distro-provided or independently prepared runtimes."""

from pathlib import Path
from shlex import join
from shutil import which

from bc250cc.infrastructure.persistence.config_paths import app_data_dir

HDR_PARAMETER = Path("/sys/module/amdgpu/parameters/bc250_hdr10plus_vsif")
HDR_FLAG = "GAMESCOPE_HDR10PLUS_DYNAMIC"

ROCM_PROBE = """
import sys

try:
    import torch
except ModuleNotFoundError as error:
    if error.name == "torch":
        if sys.argv[1:] == ["--status-only"]:
            print(f"NOT INSTALLED: PyTorch is missing from {sys.executable}. Use Prepare with local gfx1013 ROCm wheels and their dependencies, then run Check status.")
            sys.exit(0)
        sys.exit(f"[ERROR] PyTorch is missing from {sys.executable}. Use Prepare with local gfx1013 ROCm wheels and their dependencies, then run Check status.")
    sys.exit(f"[ERROR] PyTorch dependency missing from {sys.executable}: {error}")
except ImportError as error:
    sys.exit(f"[ERROR] PyTorch could not be loaded from {sys.executable}: {error}")
if not torch.version.hip:
    sys.exit("[ERROR] This Python has a CPU or CUDA build of PyTorch. A gfx1013 ROCm build is required.")
if not torch.cuda.is_available():
    sys.exit("[ERROR] ROCm cannot access a GPU. Check /dev/kfd, render-device permissions and kernel support.")
for index in range(torch.cuda.device_count()):
    props = torch.cuda.get_device_properties(index)
    if str(getattr(props, "gcnArchName", "")).split(":", 1)[0] == "gfx1013":
        break
else:
    sys.exit("[ERROR] ROCm did not enumerate the BC-250 gfx1013 device.")
device = torch.device("cuda", index)
matrix = torch.arange(64 * 64, device=device, dtype=torch.float32).reshape(64, 64) % 7
result = matrix @ matrix
torch.cuda.synchronize(device)
cpu = matrix.cpu()
if not torch.allclose(result.cpu(), cpu @ cpu, rtol=0, atol=0):
    sys.exit("[ERROR] The BC-250 GPU result differs from the CPU reference.")
print(f"OK: {props.name} (gfx1013), PyTorch {torch.__version__}, ROCm {torch.version.hip}.")
print("64 × 64 float32 matrix multiplication matched the CPU reference.")
"""

ROCM_PREPARE = """
import os
import shutil
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

destination, probe = Path(sys.argv[1]), sys.argv[2]
if os.path.lexists(destination):
    sys.exit(f"[ERROR] An environment already exists at {destination}. Run Check status.")
try:
    answer = input("Folder with the local gfx1013 PyTorch wheels and their dependencies: ").strip()
except EOFError:
    answer = ""
if not answer:
    sys.exit(130)
folder = Path(answer).expanduser()
if not folder.is_dir():
    sys.exit("[ERROR] The wheel directory does not exist.")
wheels = sorted(path.resolve() for path in folder.glob("*.whl") if path.is_file())
if not any(path.name.startswith("torch-") for path in wheels):
    sys.exit("[ERROR] The directory needs a native gfx1013 torch wheel.")
destination.parent.mkdir(parents=True, exist_ok=True)
stage = Path(tempfile.mkdtemp(prefix="rocm-runtime-", dir=destination.parent))
promoted = False
try:
    venv.EnvBuilder(with_pip=True).create(stage)
    python = stage / "bin/python"
    subprocess.run([str(python), "-I", "-m", "pip", "--isolated", "--disable-pip-version-check",
                    "install", "--no-index", "--no-deps", *map(str, wheels)], check=True)
    subprocess.run([str(python), "-I", "-m", "pip", "check"], check=True)
    subprocess.run([str(python), "-I", "-c", probe], check=True)
    destination.symlink_to(stage.name, target_is_directory=True)
    promoted = True
    print(f"PyTorch and ROCm verified: {destination / 'bin/python'}")
except (OSError, subprocess.CalledProcessError) as error:
    sys.exit(f"[ERROR] The isolated environment could not be prepared: {error}")
finally:
    if not promoted:
        shutil.rmtree(stage)
"""

HDR_PROBE = r"""
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

args = sys.argv[1:]
status_only = bool(args and args[0] == "--status-only")
if status_only:
    args = args[1:]
binary, parameter, flag, *roots = args
issues = []
if not Path(parameter).is_file():
    issues.append("The running AMDGPU driver has no BC-250 HDR10+ connector support.")
if not binary:
    issues.append("Gamescope is missing. Install a build that includes the BC-250 HDR10+ compositor patch.")
else:
    try:
        with open(binary, "rb") as executable:
            import mmap
            with mmap.mmap(executable.fileno(), 0, access=mmap.ACCESS_READ) as data:
                if data.find(flag.encode()) < 0:
                    issues.append("This Gamescope build does not expose the experimental BC-250 HDR10+ switch.")
    except (OSError, ValueError) as error:
        issues.append(f"Could not inspect the Gamescope executable: {error}")
decoder = shutil.which("edid-decode")
if decoder:
    for connector in sorted(Path(roots[0] if roots else "/sys/class/drm").glob("card*-*")):
        try:
            if (connector / "status").read_text().strip() != "connected":
                continue
            edid = (connector / "edid").read_bytes()
            if not edid:
                continue
            answer = subprocess.run([decoder], input=edid, capture_output=True, timeout=2)
            if answer.returncode:
                continue
        except (OSError, subprocess.TimeoutExpired):
            continue
        match = re.search(rb"Display Product Name: ['\"]?([^\r\n'\"]+)", answer.stdout)
        name = match[1].decode(errors="replace") if match else "display"
        support = "advertises HDR10+" if b"HDR10+" in answer.stdout else "does not advertise HDR10+"
        print(f"{connector.name}: {name} ({support} in EDID).")
if issues:
    if status_only:
        for issue in issues:
            print("[INFO]", issue)
        sys.exit(0)
    for issue in issues:
        print("[ERROR]", issue, file=sys.stderr)
    sys.exit(1)
print("OK: AMDGPU and Gamescope expose the experimental HDR10+ switches.")
if os.environ.get("GAMESCOPE_WAYLAND_DISPLAY") or os.environ.get("SteamGamepadUI", "").lower() in {"1", "true"}:
    print("Game Mode: set the switch on the outer Gamescope session before it starts.")
    print("A per-game setting cannot change the compositor that is already running.")
else:
    print("Steam launch option for a game in a desktop session:")
    print(shlex.join([flag + "=1", binary, "--hdr-enabled", "--"]) + " %command%")
print("Enable HDR in the game and confirm HDR10+ on the TV. This check cannot verify the adapter or the TV.")
"""


def rocm_command(action: str = "check") -> str:
    folder = app_data_dir() / "ai/rocm"
    if action == "prepare":
        return join(["/usr/bin/python3", "-I", "-c", ROCM_PREPARE, str(folder), ROCM_PROBE])
    if action != "check":
        raise ValueError("Unsupported local ROCm action.")
    python = folder / "bin/python"
    if python.is_file():
        return join([str(python), "-I", "-c", ROCM_PROBE])
    return join(["/usr/bin/python3", "-I", "-c", ROCM_PROBE, "--status-only"])


def rocm_prepared() -> bool:
    return (app_data_dir() / "ai/rocm/bin/python").is_file()


def hdr_command() -> str:
    gamescope = which("gamescope-hdr10plus") or which("gamescope") or ""
    return join(["/usr/bin/python3", "-I", "-c", HDR_PROBE, "--status-only", gamescope, str(HDR_PARAMETER), HDR_FLAG])


def hdr_present() -> bool:
    return HDR_PARAMETER.is_file()
