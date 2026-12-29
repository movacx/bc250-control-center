"""Read dynamic UMA progress for the current kernel."""

import os
from pathlib import Path


def dynamic_uma_progress(route: str) -> tuple[bool, bool, bool]:
    """Return (built, installed_or_staged, active) for the running kernel."""
    import json
    import subprocess

    kver = os.uname().release
    data_home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    out_dir = data_home / "bc250-control-center" / "dynamic-uma" / kver / "out"
    uma_active = Path("/sys/module/amdgpu/parameters/cyan_skillfish_dynamic_uma").exists()
    if route == "rpm-ostree":
        uma_built = out_dir.is_dir() and any(out_dir.glob("kmod-amdgpu-bc250-512mb-*.rpm"))
        try:
            uma_installed = subprocess.run(
                ("rpm", "-q", "kmod-amdgpu-bc250-512mb"),
                check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2,
            ).returncode == 0
        except (OSError, subprocess.SubprocessError):
            uma_installed = False
        if not uma_active and not uma_installed:
            try:
                ostree = subprocess.run(
                    ("rpm-ostree", "status", "--json"),
                    check=False, capture_output=True, text=True, timeout=3,
                    env={**os.environ, "LANG": "C", "LC_ALL": "C"},
                )
                if ostree.returncode == 0:
                    for dep in (json.loads(ostree.stdout or "")).get("deployments") or ():
                        if dep.get("booted"):
                            break
                        names = (
                            set(dep.get("requested-local-packages") or ())
                            | set(dep.get("requested-packages") or ())
                            | set(dep.get("packages") or ())
                        )
                        if any(str(n).startswith("kmod-amdgpu-bc250-512mb") for n in names):
                            uma_installed = True
                            break
            except (OSError, subprocess.SubprocessError, ValueError):
                pass
        return uma_built, uma_installed, uma_active
    if route == "dkms":
        uma_built = (out_dir / f"amdgpu-{kver}.ko").is_file()
        uma_installed = any(
            Path(candidate).exists()
            for candidate in (
                f"/var/lib/dkms/amdgpu-bc250-512mb/1.0.0/{kver}",
                f"/lib/modules/{kver}/updates/dkms/amdgpu.ko",
                f"/lib/modules/{kver}/updates/dkms/amdgpu.ko.zst",
                f"/lib/modules/{kver}/updates/dkms/amdgpu.ko.xz",
                f"/usr/lib/modules/{kver}/updates/dkms/amdgpu.ko",
                f"/usr/lib/modules/{kver}/updates/dkms/amdgpu.ko.zst",
                f"/usr/lib/modules/{kver}/updates/dkms/amdgpu.ko.xz",
            )
        )
        return uma_built, uma_installed, uma_active
    return False, False, uma_active

