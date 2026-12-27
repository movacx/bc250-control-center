"""Decky adapter for the same Bazzite boot transactions used by Desktop."""
from __future__ import annotations

import os
import sys
import types
from pathlib import Path

from system_setup_common import Host, SetupError

_SDK = "/usr/share/bc250-control-center/sdk/bc250cc/infrastructure/distros/bazzite"
_KARGS_NAME = "bc250cc.infrastructure.distros.bazzite.bazzite_kargs"
_ARGUMENTS = ("mitigations=off", "nosmt", "loglevel=0")


def _load(host: Host):
    """Load only root-protected source files, without importing the SDK tree."""
    modules = {}
    for key in ("bazzite_kargs", "bazzite_mitigations", "bazzite_smt", "bazzite_boot_messages"):
        path = host.safe(f"{_SDK}/{key}.py")
        if not path.is_file():
            raise SetupError("Update Control Center to install the Bazzite boot backend")
        name = _KARGS_NAME if key == "bazzite_kargs" else f"_bc250_decky_{key}"
        module = types.ModuleType(name)
        module.__file__ = str(path)
        sys.modules[name] = module
        exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
        modules[key] = module
    return modules


def status(host: Host) -> dict:
    modules = _load(host)
    probes = (
        modules["bazzite_mitigations"].probe_bazzite_mitigations,
        modules["bazzite_smt"].probe_bazzite_smt,
        modules["bazzite_boot_messages"].probe_bazzite_boot_messages,
    )
    rows = {}
    for argument, probe in zip(_ARGUMENTS, probes):
        item = probe()
        managed, configured, active = (bool(item.get(name)) for name in ("managed", "configured", "active"))
        rows[argument] = {"managed": managed, "configured": configured, "active": active,
                          "external": configured and not managed}
        if not item.get("available"):
            return {"available": False, "backend": "rpm-ostree", "distro": "bazzite", "allowed": [],
                    "arguments": {}, "parameters": {}, "values": {}}
    return {"available": host.bc250(), "backend": "rpm-ostree", "distro": "bazzite",
            "allowed": list(_ARGUMENTS), "arguments": rows, "parameters": {}, "values": {}}


def toggle(host: Host, option: str, enabled: bool) -> dict:
    if option not in _ARGUMENTS or not host.bc250() or not host.path("/run/ostree-booted").exists():
        raise SetupError("This Bazzite boot option is unavailable")
    current = status(host)
    if not current["available"]:
        raise SetupError("rpm-ostree boot arguments are unavailable")
    row = current["arguments"][option]
    if row["external"] and not row["managed"]:
        raise SetupError("This option is configured outside Control Center and was preserved")
    if not enabled and not row["managed"]:
        raise SetupError("No Control Center change is available to restore")
    modules = _load(host)
    builders = {
        "mitigations=off": (modules["bazzite_mitigations"].build_bazzite_mitigations_command, "disable"),
        "nosmt": (modules["bazzite_smt"].build_bazzite_smt_command, "disable"),
        "loglevel=0": (modules["bazzite_boot_messages"].build_bazzite_boot_messages_command, "hide"),
    }
    build, on = builders[option]
    script = build(on if enabled else "restore")
    # The reviewed Desktop script is designed for an unprivileged terminal.
    # Here the protected helper already holds root and its setup lock.
    root_guard = "test \"$(id -u)\" -ne 0 || { echo 'ERROR: run this workflow as the Desktop Mode user, not root'; exit 60; }"
    lines = [line for line in script.splitlines() if line not in {root_guard, "sudo -v"}]
    script = "\n".join(line.replace("sudo ", "") for line in lines)
    host.run("bash", "-c", script, timeout=300)
    return status(host)
