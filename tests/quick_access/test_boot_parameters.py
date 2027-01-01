import json
import subprocess

import pytest

from tests.quick_access.test_quick_access_helper import helper_module  # noqa: F401, F811


@pytest.mark.parametrize(("operation", "expected"), [
    (["boot-status"], ["kernel-options-status"]),
    (["boot-option", "iommu.passthrough=0", "on"],
     ["kernel-option-toggle", "--kernel-option=iommu.passthrough=0", "--kernel-option-state=on"]),
    (["boot-option", "lsm=landlock,lockdown,yama,integrity,apparmor,bpf", "off"],
     ["kernel-option-toggle", "--kernel-option=lsm=landlock,lockdown,yama,integrity,apparmor,bpf",
      "--kernel-option-state=off"]),
    (["boot-option", "nosmt", "on"],
     ["kernel-option-toggle", "--kernel-option=nosmt", "--kernel-option-state=on"]),
    (["boot-value", "amdgpu.bc250_cc_wgp_mask", ""],
     ["kernel-mastag-value", "--mastag-option=amdgpu.bc250_cc_wgp_mask", "--mastag-value="]),
])
def test_decky_delegates_to_the_desktop_setup_helper(helper_module, monkeypatch, capsys, operation, expected):  # noqa: F811
    state = {"available": True, "backend": "grub", "distro": "cachyos", "reboot_required": True}
    monkeypatch.setattr(helper_module, "require_runtime", lambda: "")
    monkeypatch.setattr(helper_module, "load_contract", lambda: None)
    monkeypatch.setattr(helper_module, "trusted_file", lambda path, executable=False: True)

    def run(argv, *, timeout, keep_running):
        assert argv == [str(helper_module.SYSTEM_SETUP_HELPER), *expected]
        assert keep_running == (operation[0] != "boot-status")
        return subprocess.CompletedProcess(argv, 0, json.dumps(state) + "\n", "")

    monkeypatch.setattr(helper_module, "run", run)
    assert helper_module.main(["helper", *operation]) == 0
    assert json.loads(capsys.readouterr().out) == {"ok": True, "boot": state}
