"""SteamOS can manage mitigations=off and nosmt from the application, not the CU unlock."""

from types import SimpleNamespace

import pytest
from bc250cc.infrastructure.distros.common.dependencies_repository import (
    DependenciasRepository,
)


def _repository(family: str):
    repository = DependenciasRepository.__new__(DependenciasRepository)
    repository._os_repository = lambda: SimpleNamespace(family=family)
    repository.opened = []
    repository._abrir_terminal = lambda command, title: repository.opened.append((command, title)) or "ok"
    return repository


def test_steamos_opens_the_helper_for_mitigations(tmp_path):
    repository = _repository("steamos")
    repository.gestionar_opciones_kernel(["mitigations=off", "nosmt"])
    command, _title = repository.opened[0]
    assert "kernel-options-set --kernel-options mitigations=off,nosmt" in command


def test_steamos_opens_the_helper_for_hiding_the_boot_messages():
    repository = _repository("steamos")
    repository.gestionar_opciones_kernel(["loglevel=0"])
    command, _title = repository.opened[0]
    assert "kernel-options-set --kernel-options loglevel=0" in command


@pytest.mark.parametrize("option", ["amdgpu.bc250_cc_write_mode=3"])
def test_steamos_refuses_the_cu_unlock(option):
    repository = _repository("steamos")
    with pytest.raises(RuntimeError, match="Only mitigations=off, nosmt, loglevel=0"):
        repository.gestionar_opciones_kernel(["mitigations=off", option])
    assert repository.opened == []


@pytest.mark.parametrize("option", ["modules-load=bc250_memory", "modprobe.blacklist=bc250_memory"])
def test_steamos_accepts_reviewed_gddr6_options(option, monkeypatch):
    from bc250cc.infrastructure import memory_autoload
    monkeypatch.setattr(memory_autoload, "loads_by_alias", lambda: False)
    monkeypatch.setattr(memory_autoload, "steps", lambda wanted: "")
    repository = _repository("steamos")
    repository.gestionar_opciones_kernel([option])
    assert option in repository.opened[0][0]


def test_steamos_rejects_eac_boot_setup():
    from bc250cc.infrastructure.distros.bazzite.bazzite_eac import REQUIRED_KARGS

    repository = _repository("steamos")
    with pytest.raises(RuntimeError, match="EAC Linux v2"):
        repository.gestionar_opciones_kernel(REQUIRED_KARGS)
    assert not repository.opened


def test_bazzite_keeps_its_own_card():
    with pytest.raises(RuntimeError, match="managed differently"):
        _repository("bazzite").gestionar_opciones_kernel(["mitigations=off"])


def test_steamos_acpi_runs_with_the_root_unlocked_for_boot():
    """The archive goes beside the kernel in /boot, part of the read-only root."""
    repository = _repository("steamos")
    repository.gestionar_acpi("acpi-install")
    command, _title = repository.opened[0]
    assert "with-steamos-writable-root.sh" in command and "acpi-install" in command
    other = _repository("arch")
    other.gestionar_acpi("acpi-install")
    assert "with-steamos-writable-root.sh" not in other.opened[0][0]


@pytest.mark.parametrize("mode", ["on", "off"])
def test_smt_is_switched_through_the_protected_helper_in_the_terminal(mode):
    repository = _repository("steamos")
    repository.gestionar_smt_vivo(mode)
    command, title = repository.opened[0]
    assert f"smt-live --smt {mode}" in command and "SMT" in title


def test_anything_but_on_or_off_is_refused_for_smt():
    from bc250cc.infrastructure.ipc.system_setup import command

    repository = _repository("arch")
    with pytest.raises(ValueError):
        repository.gestionar_smt_vivo("forceoff; reboot")
    with pytest.raises(ValueError):
        command("smt-live", smt="")
    assert repository.opened == []
