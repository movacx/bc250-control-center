"""Decky and Desktop adapter for Bazzite boot transactions via rpm-ostree."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import types
from pathlib import Path

from system_setup_common import Host, SetupError

_SDK = "/usr/share/bc250-control-center/sdk/bc250cc/infrastructure/distros/bazzite"
_KARGS_NAME = "bc250cc.infrastructure.distros.bazzite.bazzite_kargs"
_ARGUMENTS = ("mitigations=off", "nosmt", "loglevel=0")
_STATE_KEY = "bazzite-boot-values"
_SMT_CONTROL = "/sys/devices/system/cpu/smt/control"
_PARAM_DIR = "/sys/module/amdgpu/parameters/"
_CU_UNLOCK_PARAM = "/sys/module/amdgpu/parameters/bc250_cc_write_mode"
MASTA_VALUE_ARGUMENTS = {
    "amdgpu.bc250_cc_wgp_mask": re.compile(r"0x[01]?[0-9a-f](?:,0x[01]?[0-9a-f]){3}", re.I),
    "amdgpu.bc250_hdr10plus_vsif": re.compile(r"8b8490[0-9a-f]{48}", re.I),
}


def _load(host: Host):
    """Load only root-protected source files, without importing the SDK tree."""
    modules = {}
    required = ("bazzite_kargs", "bazzite_mitigations", "bazzite_smt", "bazzite_boot_messages")
    for key in (*required, "bazzite_extra_kargs"):
        path = host.safe(f"{_SDK}/{key}.py")
        if not path.is_file():
            if key in required:
                raise SetupError("Update Control Center to install the Bazzite boot backend")
            continue
        name = _KARGS_NAME if key == "bazzite_kargs" else f"_bc250_decky_{key}"
        module = types.ModuleType(name)
        module.__file__ = str(path)
        sys.modules[name] = module
        exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
        modules[key] = module
    return modules


def _smt_status(host: Host) -> dict:
    control = host.read(_SMT_CONTROL).strip()
    return {
        "control": control,
        "supported": control in {"on", "off"} and host.writable_parameter(_SMT_CONTROL),
    }


def _query_kargs_once() -> tuple[bool, list[str]]:
    try:
        res = subprocess.run(
            ("rpm-ostree", "kargs"),
            check=False,
            capture_output=True,
            text=True,
            timeout=20,
            env={**os.environ, "LANG": "C", "LC_ALL": "C"},
        )
        if res.returncode == 0:
            return True, (res.stdout or "").split()
    except (OSError, subprocess.SubprocessError):
        pass
    return False, []


def _cached_runner(ok: bool, tokens: list[str]):
    joined = " ".join(tokens)

    def runner(cmd, *args, **kwargs):
        if tuple(cmd[:2]) == ("rpm-ostree", "kargs"):
            return subprocess.CompletedProcess(cmd, 0 if ok else 1, joined, "")
        return subprocess.run(cmd, *args, **kwargs)

    return runner


def _call_probe(probe, runner):
    try:
        return probe(runner=runner)
    except TypeError:
        return probe()


def _value_of(tokens: list[str], name: str) -> str | None:
    found = None
    prefix = name + "="
    for token in tokens:
        if token.startswith(prefix):
            found = token.split("=", 1)[1]
    return found


def _value_items(host: Host, configured_tokens: list[str]) -> dict[str, dict]:
    saved = host.state(_STATE_KEY)
    raw_values = saved.get("values") if isinstance(saved.get("values"), dict) else {}
    raw_originals = saved.get("originals") if isinstance(saved.get("originals"), dict) else {}
    managed_values = {
        k: str(v)
        for k, v in raw_values.items()
        if k in MASTA_VALUE_ARGUMENTS and MASTA_VALUE_ARGUMENTS[k].fullmatch(str(v))
    }
    cmdline = host.read("/proc/cmdline").split()
    out: dict[str, dict] = {}
    for name in MASTA_VALUE_ARGUMENTS:
        mine = f"{name}={managed_values[name]}" if name in managed_values else ""
        replaced = str(raw_originals.get(name) or "")
        replaced_tok = f"{name}={replaced}" if replaced else ""
        ours = {mine, replaced_tok} - {""}
        foreign_cfg = [t for t in configured_tokens if t.startswith(name + "=") and t not in ours]
        foreign_act = [t for t in cmdline if t.startswith(name + "=") and t not in ours]
        configured_val = _value_of(configured_tokens, name)
        active_val = _value_of(cmdline, name)
        out[name] = {
            "managed": managed_values.get(name) if configured_val == managed_values.get(name) else None,
            "configured": configured_val,
            "active": active_val,
            "external": bool(foreign_cfg or (foreign_act and name not in managed_values)),
            "external_value": _value_of(foreign_cfg, name) or _value_of(foreign_act, name),
            "supported": host.path(_PARAM_DIR + name.split(".", 1)[1]).exists(),
        }
    return out


def status(host: Host) -> dict:
    modules = _load(host)
    kargs_ok, kargs_tokens = _query_kargs_once()
    runner = _cached_runner(kargs_ok, kargs_tokens)
    probes = (
        modules["bazzite_mitigations"].probe_bazzite_mitigations,
        modules["bazzite_smt"].probe_bazzite_smt,
        modules["bazzite_boot_messages"].probe_bazzite_boot_messages,
    )
    rows = {}
    parameters = {}
    allowed = list(_ARGUMENTS)
    for argument, probe in zip(_ARGUMENTS, probes):
        item = _call_probe(probe, runner)
        managed, configured, active = (bool(item.get(name)) for name in ("managed", "configured", "active"))
        rows[argument] = {
            "managed": managed,
            "configured": configured,
            "active": active,
            "external": configured and not managed,
        }
        if not item.get("available"):
            return {
                "available": False,
                "backend": "rpm-ostree",
                "distro": "bazzite",
                "smt": _smt_status(host),
                "allowed": [],
                "arguments": {},
                "parameters": {},
                "cu_unlock": {"supported": False, "mode": ""},
                "values": {},
            }
    if host.read(_SMT_CONTROL).strip() in {"off", "forceoff"} and "nosmt" in rows:
        rows["nosmt"]["active"] = True
    extra_mod = modules.get("bazzite_extra_kargs")
    if extra_mod is not None:
        extra_states = _call_probe(extra_mod.probe_bazzite_extra, runner)
        for spec in extra_mod.EXTRAS:
            arg = spec.spec.argument
            item = extra_states.get(spec.key) or {}
            managed, configured, active = (bool(item.get(name)) for name in ("managed", "configured", "active"))
            rows[arg] = {
                "managed": managed,
                "configured": configured,
                "active": active,
                "external": bool(item.get("external")),
            }
            if item.get("autoload_alias"):
                rows[arg]["autoload_alias"] = True
            parameters[arg] = {"supported": bool(item.get("supported"))}
            allowed.append(arg)
    values = _value_items(host, kargs_tokens) if kargs_ok else {}
    cu_supported = bool(
        parameters.get("amdgpu.bc250_cc_write_mode=3", {}).get("supported")
        or host.path(_CU_UNLOCK_PARAM).exists()
    )
    return {
        "available": host.bc250(),
        "backend": "rpm-ostree",
        "distro": "bazzite",
        "smt": _smt_status(host),
        "allowed": allowed,
        "arguments": rows,
        "parameters": parameters,
        "cu_unlock": {
            "supported": cu_supported,
            "mode": host.read(_CU_UNLOCK_PARAM).strip(),
        },
        "values": values,
        "reboot_required": any(r["configured"] != r["active"] for r in rows.values())
        or any(v["configured"] != v["active"] for v in values.values()),
    }


def toggle(host: Host, option: str, enabled: bool) -> dict:
    if not host.bc250() or not host.path("/run/ostree-booted").exists():
        raise SetupError("This Bazzite boot option is unavailable")
    current = status(host)
    if not current["available"]:
        raise SetupError("rpm-ostree boot arguments are unavailable")
    if option not in current["arguments"]:
        raise SetupError("This Bazzite boot option is unavailable")
    row = current["arguments"][option]
    if row["external"] and not row["managed"]:
        raise SetupError("This option is configured outside Control Center and was preserved")
    if not enabled and not row["managed"]:
        raise SetupError("No Control Center change is available to restore")
    modules = _load(host)
    extra_mod = modules.get("bazzite_extra_kargs")
    extra_by_arg = {spec.spec.argument: spec.key for spec in extra_mod.EXTRAS} if extra_mod is not None else {}
    if option not in _ARGUMENTS and option not in extra_by_arg:
        raise SetupError("This Bazzite boot option is unavailable")
    builders = {
        "mitigations=off": (modules["bazzite_mitigations"].build_bazzite_mitigations_command, "disable"),
        "nosmt": (modules["bazzite_smt"].build_bazzite_smt_command, "disable"),
        "loglevel=0": (modules["bazzite_boot_messages"].build_bazzite_boot_messages_command, "hide"),
    }
    if option in builders:
        build, on = builders[option]
        script = build(on if enabled else "restore")
    else:
        script = extra_mod.build_extra_command(extra_by_arg[option], "enable" if enabled else "restore")
    # The reviewed Desktop script is designed for an unprivileged terminal.
    # Here the protected helper already holds root and its setup lock.
    root_guard = "test \"$(id -u)\" -ne 0 || { echo 'ERROR: run this workflow as the Desktop Mode user, not root'; exit 60; }"
    lines = [line for line in script.splitlines() if line not in {root_guard, "sudo -v"}]
    script = "\n".join(line.replace("sudo ", "") for line in lines)
    host.run("bash", "-c", script, timeout=300)
    return status(host)


def set_value(host: Host, name: str, value: str | None) -> dict:
    if not host.bc250() or not host.path("/run/ostree-booted").exists():
        raise SetupError("This Bazzite boot option is unavailable")
    pattern = MASTA_VALUE_ARGUMENTS.get(name)
    if pattern is None:
        raise SetupError("Select a MastaG kernel option")
    if value is not None:
        if not pattern.fullmatch(value):
            raise SetupError(f"Invalid value for {name}")
        if name == "amdgpu.bc250_cc_wgp_mask" and not any(int(part, 16) for part in value.split(",")):
            raise SetupError("At least one WGP must stay enabled in amdgpu.bc250_cc_wgp_mask")
    kargs_ok, kargs_tokens = _query_kargs_once()
    if not kargs_ok:
        raise SetupError("rpm-ostree boot arguments are unavailable")
    current_items = _value_items(host, kargs_tokens)
    item = current_items[name]
    if item["external"] and not item["managed"]:
        raise SetupError(f"{name} is configured outside Control Center and was preserved")
    if value is not None and not item["supported"] and not item["managed"]:
        raise SetupError(f"The running kernel does not expose {name}")
    saved = dict(host.state(_STATE_KEY) or {})
    values = dict(saved.get("values") or {})
    originals = dict(saved.get("originals") or {})
    existing_tokens = [tok for tok in kargs_tokens if tok.startswith(name + "=")]
    karg_ops = [f"--delete-if-present={tok}" for tok in existing_tokens]
    if value is None:
        if name not in values:
            raise SetupError("No Control Center change is available to restore")
        original = originals.pop(name, None)
        values.pop(name, None)
        if original:
            karg_ops.append(f"--append-if-missing={name}={original}")
    else:
        if name not in values and name not in originals:
            prev = _value_of(existing_tokens, name)
            if prev:
                originals[name] = prev
        values[name] = value
        karg_ops.append(f"--append-if-missing={name}={value}")
    if karg_ops:
        host.run("rpm-ostree", "kargs", *karg_ops, timeout=300)
    host.save_state(_STATE_KEY, {"values": values, "originals": originals})
    return status(host)
