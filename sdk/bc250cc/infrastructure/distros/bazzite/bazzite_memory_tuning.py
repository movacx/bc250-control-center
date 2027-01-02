"""Reviewed, explicit Bazzite zswap and TTM boot transaction.

This module only builds the command shown in the user-visible terminal.  The
caller must obtain an explicit GUI confirmation before launching it.  In
particular, zswap is never enabled without first proving that the dedicated
disk-backed swapfile is active.
"""
from __future__ import annotations

import json

from bc250cc.infrastructure.memory.memory_runtime import TTM_GIB_PRESETS

ZSWAP_POLICIES = {"zswap-16": 16, "zswap-32": 32}
ZRAM_SWAP_POLICIES = {"zram-swap-16": 16}
TTM_DEFAULT = -1
#: The zswap boot arguments this workflow owns. Captured before the first
#: change, removed and restored as one family, so a restore puts back exactly
#: the arguments the image had — the same tuning the mutable adapter applies
#: through sysfs (see platform/provisioners/system/system_setup_memory.py).
ZSWAP_KARG_PATTERN = r"^zswap\.(enabled|compressor|max_pool_percent|shrinker_enabled|accept_threshold_percent)="
ZSWAP_KARG_VALID = (
    r"^zswap\.(enabled=(0|1|Y|N|y|n)|compressor=[a-z0-9-]+|max_pool_percent=[0-9]+"
    r"|shrinker_enabled=(0|1|Y|N|y|n)|accept_threshold_percent=[0-9]+)$"
)
ZSWAP_TUNING_KARGS = ("zswap.compressor=lz4", "zswap.max_pool_percent=25")


def deferred_restore_unit() -> str:
    """Finish a low-memory restore at boot, never deleting an active swapfile."""
    code = '''import pathlib, stat, subprocess, sys
swap = pathlib.Path('/var/swap/bc250-zswap.swap')
unit = pathlib.Path('/etc/systemd/system/var-swap-bc250\\\\x2dzswap.swap.swap')
service = pathlib.Path('/etc/systemd/system/bc250-memory-restore.service')
if swap.parent.is_symlink() or swap.is_symlink() or unit.is_symlink() or service.is_symlink():
    sys.exit(1)
if any(line.split()[0] == str(swap) for line in pathlib.Path('/proc/swaps').read_text().splitlines()[1:] if line.split()):
    sys.exit(1)
if not unit.is_file() or not service.is_file() or any(p.stat().st_uid != 0 or p.stat().st_mode & 0o022 or not p.read_text().startswith('# Managed by BC250 Control Center\\n') for p in (unit, service)):
    sys.exit(1)
if swap.exists():
    info = swap.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or stat.S_IMODE(info.st_mode) != 0o600:
        sys.exit(1)
    swap.unlink()
unit.unlink()
subprocess.run(['systemctl', 'disable', 'bc250-memory-restore.service'], check=True)
service.unlink(missing_ok=True)
subprocess.run(['systemctl', 'daemon-reload'], check=True)
'''
    return ('# Managed by BC250 Control Center\n[Unit]\n'
            'Description=Finish BC250 swap restoration\nAfter=local-fs.target swap.target\n'
            '[Service]\nType=oneshot\nExecStart=/usr/bin/python3 -I -c '
            + json.dumps(code).replace('%', '%%')
            + '\n[Install]\nWantedBy=multi-user.target\n')


def build_bazzite_memory_tuning_command(policy: str, ttm_gib: int) -> str:
    """Return an auditable Bazzite-only boot transaction.

    ``current`` restores Bazzite's ZRAM-only default, while ``preserve`` leaves
    swap/compression untouched so TTM can be applied independently.  The
    zswap policies disable Bazzite's zram only on the next boot.
    """
    policy = str(policy or "current")
    if policy not in {"current", "preserve", *ZSWAP_POLICIES, *ZRAM_SWAP_POLICIES}:
        raise ValueError("Unsupported Bazzite memory policy.")
    if type(ttm_gib) is not int or ttm_gib not in {TTM_DEFAULT, 0, *TTM_GIB_PRESETS}:
        raise ValueError("Choose a supported GPU memory limit.")
    lines = [
        "set -Eeuo pipefail",
        "test \"$(id -u)\" -ne 0 || { echo 'ERROR: run this workflow as the Desktop Mode user, not root'; exit 60; }",
        "grep -Eqi \"^ID=['\\\"]?bazzite['\\\"]?$\" /etc/os-release || { echo 'ERROR: this memory workflow is only supported on Bazzite'; exit 61; }",
        "test -e /run/ostree-booted || { echo 'ERROR: the Bazzite image deployment was not detected'; exit 61; }",
        "command -v rpm-ostree >/dev/null 2>&1 || { echo 'ERROR: rpm-ostree is required on Bazzite'; exit 62; }",
        "rpm-ostree status >/dev/null || { echo 'ERROR: Cannot read rpm-ostree deployments. Check systemctl status rpm-ostreed.service before changing memory settings.'; exit 62; }",
        "command -v systemd-escape >/dev/null 2>&1 || { echo 'ERROR: systemd-escape is required'; exit 62; }",
        "bc250_pci=0; for bc250_dev in /sys/bus/pci/devices/*; do if [ \"$(cat \"$bc250_dev/vendor\" 2>/dev/null || true)\" = 0x1002 ] && [ \"$(cat \"$bc250_dev/device\" 2>/dev/null || true)\" = 0x13fe ]; then bc250_pci=1; break; fi; done",
        "test \"$bc250_pci\" -eq 1 || { echo 'ERROR: AMD BC250 PCI hardware was not detected'; exit 62; }",
        "echo '== BC250 Bazzite memory setup =='",
        "echo 'This changes boot configuration and may create a disk swapfile.'",
        "echo 'Close games and memory-heavy workloads before continuing.'",
        "sudo -v",
        "# No backup manager is created: rpm-ostree keeps deployment history and this workflow manages only its fixed paths.",
    ]
    if ttm_gib != 0:
        lines.extend((
            "sudo test -r /sys/module/ttm/parameters/pages_limit || { echo 'ERROR: this kernel does not expose the TTM pages_limit parameter'; exit 69; }",
            "bc250_live_ttm=$(sudo cat /sys/module/ttm/parameters/pages_limit)",
            "[[ \"$bc250_live_ttm\" =~ ^[0-9]+$ ]] || { echo 'ERROR: the live TTM pages_limit value is invalid'; exit 69; }",
            "bc250_page_size=$(getconf PAGESIZE)",
            "[[ \"$bc250_page_size\" =~ ^[0-9]+$ ]] && [ \"$bc250_page_size\" -gt 0 ] || { echo 'ERROR: could not determine kernel page size'; exit 70; }",
        ))
        if ttm_gib > 0:
            lines.extend((
                f"bc250_ttm_bytes=$(({ttm_gib} * 1024 * 1024 * 1024))",
                "(( bc250_ttm_bytes % bc250_page_size == 0 )) || { echo 'ERROR: selected TTM GiB value is not representable in kernel pages'; exit 71; }",
                "bc250_ttm_pages=$((bc250_ttm_bytes / bc250_page_size))",
                "bc250_mem_bytes=$(($(awk '$1==\"MemTotal:\" {print $2}' /proc/meminfo) * 1024))",
                "test \"$bc250_mem_bytes\" -ge \"$bc250_ttm_bytes\" || { echo 'ERROR: selected TTM target exceeds visible physical RAM'; exit 71; }",
            ))
    if policy in ZSWAP_POLICIES:
        lines.extend((
            "sudo test -r /sys/module/zswap/parameters/enabled || { echo 'ERROR: this kernel does not expose zswap control'; exit 72; }",
            "bc250_live_zswap=$(sudo cat /sys/module/zswap/parameters/enabled)",
            "[[ \"$bc250_live_zswap\" =~ ^(Y|N|y|n|0|1)$ ]] || { echo 'ERROR: the live zswap state is invalid'; exit 72; }",
        ))
    if ttm_gib != 0:
        lines.extend((
            "bc250_ttm_state=/etc/bc250-control-center/ttm-kargs.original",
            "sudo install -d -m 0755 /etc/bc250-control-center",
            "if sudo test -e \"$bc250_ttm_state\"; then",
            "  sudo test ! -L \"$bc250_ttm_state\" && sudo test -f \"$bc250_ttm_state\" || { echo 'ERROR: unsafe TTM restoration state'; exit 73; }",
            "  test \"$(sudo stat -c %u \"$bc250_ttm_state\")\" -eq 0 && test \"$(sudo stat -c %a \"$bc250_ttm_state\")\" = 600 || { echo 'ERROR: unprotected TTM restoration state'; exit 73; }",
            "  sudo head -n 1 \"$bc250_ttm_state\" | grep -Fqx '# Managed by BC250 Control Center' || { echo 'ERROR: foreign TTM restoration state was preserved'; exit 73; }",
            "  mapfile -t bc250_original_ttm < <(sudo tail -n +2 \"$bc250_ttm_state\")",
            "else",
            "  bc250_original_ttm=()",
        ))
        if ttm_gib > 0:
            lines.extend((
                "  mapfile -t bc250_original_ttm < <(rpm-ostree kargs | tr ' ' '\\n' | grep -E '^ttm\\.pages_limit=' || true)",
                "  for bc250_arg in \"${bc250_original_ttm[@]}\"; do [[ \"$bc250_arg\" =~ ^ttm\\.pages_limit=[0-9]+$ ]] || { echo 'ERROR: refusing malformed pre-existing TTM arguments'; exit 73; }; done",
                "  { printf '%s\\n' '# Managed by BC250 Control Center' \"${bc250_original_ttm[@]}\"; } | sudo tee \"$bc250_ttm_state\" >/dev/null",
                "  sudo chmod 0600 \"$bc250_ttm_state\"",
            ))
        lines.extend((
            "fi",
            "for bc250_arg in \"${bc250_original_ttm[@]}\"; do [[ \"$bc250_arg\" =~ ^ttm\\.pages_limit=[0-9]+$ ]] || { echo 'ERROR: invalid saved TTM argument'; exit 73; }; done",
        ))
    if policy in {"current", *ZSWAP_POLICIES, *ZRAM_SWAP_POLICIES}:
        lines.extend((
            "bc250_zswap_state=/etc/bc250-control-center/zswap-kargs.original",
            "sudo install -d -m 0755 /etc/bc250-control-center",
            "if sudo test -e \"$bc250_zswap_state\"; then",
            "  sudo test ! -L \"$bc250_zswap_state\" && sudo test -f \"$bc250_zswap_state\" || { echo 'ERROR: unsafe zswap restoration state'; exit 74; }",
            "  test \"$(sudo stat -c %u \"$bc250_zswap_state\")\" -eq 0 && test \"$(sudo stat -c %a \"$bc250_zswap_state\")\" = 600 || { echo 'ERROR: unprotected zswap restoration state'; exit 74; }",
            "  sudo head -n 1 \"$bc250_zswap_state\" | grep -Fqx '# Managed by BC250 Control Center' || { echo 'ERROR: foreign zswap restoration state was preserved'; exit 74; }",
            "  mapfile -t bc250_original_zswap < <(sudo tail -n +2 \"$bc250_zswap_state\")",
            "else",
            "  bc250_original_zswap=()",
        ))
        if policy in {**ZSWAP_POLICIES, **ZRAM_SWAP_POLICIES}:
            lines.extend((
                "  mapfile -t bc250_original_zswap < <(rpm-ostree kargs | tr ' ' '\\n' | grep -E '" + ZSWAP_KARG_PATTERN + "' || true)",
                "  for bc250_arg in \"${bc250_original_zswap[@]}\"; do [[ \"$bc250_arg\" =~ " + ZSWAP_KARG_VALID + " ]] || { echo 'ERROR: refusing malformed pre-existing zswap arguments'; exit 74; }; done",
                "  { printf '%s\\n' '# Managed by BC250 Control Center' \"${bc250_original_zswap[@]}\"; } | sudo tee \"$bc250_zswap_state\" >/dev/null",
                "  sudo chmod 0600 \"$bc250_zswap_state\"",
            ))
        lines.extend((
            "fi",
            "for bc250_arg in \"${bc250_original_zswap[@]}\"; do [[ \"$bc250_arg\" =~ " + ZSWAP_KARG_VALID + " ]] || { echo 'ERROR: invalid saved zswap argument'; exit 74; }; done",
        ))
    if policy in {**ZSWAP_POLICIES, **ZRAM_SWAP_POLICIES}:
        size_gib = {**ZSWAP_POLICIES, **ZRAM_SWAP_POLICIES}[policy]
        lines.extend((
            # Bazzite installs on Btrfs by default, but Ext4 is a normal choice too.
            # The mutable adapter (platform/provisioners/system/system_setup_memory.py) takes the same two.
            "bc250_var_fs=$(findmnt -no FSTYPE /var)",
            "case \"$bc250_var_fs\" in btrfs|ext4) ;; *) echo \"ERROR: BC250 swap setup supports Btrfs or Ext4 /var, but /var is ${bc250_var_fs:-unknown}; no change was made\"; exit 63 ;; esac",
            "if [ \"$bc250_var_fs\" = btrfs ]; then command -v btrfs >/dev/null 2>&1 || { echo 'ERROR: btrfs-progs is required to create a safe Btrfs swapfile'; exit 64; }; fi",
            "swap_path=/var/swap/bc250-zswap.swap",
            f"swap_bytes=$(({size_gib} * 1024 * 1024 * 1024))",
            "swap_unit=$(systemd-escape --path --suffix=swap \"$swap_path\")",
            "swap_unit_path=\"/etc/systemd/system/$swap_unit\"",
            "available_bytes=$(df -B1 --output=avail /var | tail -n 1 | tr -d ' ')",
            "filesystem_bytes=$(df -B1 --output=size /var | tail -n 1 | tr -d ' ')",
            # 2 GiB, or 5 % of the filesystem when that is more — the reserve
            # the mutable adapter keeps too, so a large disk is never filled
            # to the edge by a swapfile.
            "reserve_bytes=$((filesystem_bytes / 20)); [ \"$reserve_bytes\" -ge 2147483648 ] || reserve_bytes=2147483648",
            "required_bytes=$((swap_bytes + reserve_bytes))",
            # The file being replaced gives its own space back.
            "existing_bytes=$(sudo stat -c %s \"$swap_path\" 2>/dev/null || echo 0)",
            "available_bytes=$((available_bytes + existing_bytes))",
            # Say what is needed and what there is: "11 GiB must remain free" alone
            # left a user with a full disk guessing how much to delete.
            f"test \"$available_bytes\" -ge \"$required_bytes\" || {{ echo \"ERROR: not enough free space on /var: the {size_gib} GiB swapfile needs $(((reserve_bytes + 1073741823) / 1073741824)) GiB kept free after it, $(((required_bytes + 1073741823) / 1073741824)) GiB in all, and /var has $((available_bytes / 1073741824)) GiB\"; exit 73; }}",
            "if sudo test -e /var/swap; then",
            "  sudo test ! -L /var/swap && sudo test -d /var/swap || { echo 'ERROR: /var/swap is not a safe directory'; exit 65; }",
            "  test \"$(sudo stat -c %u /var/swap)\" -eq 0 || { echo 'ERROR: /var/swap is not root-owned'; exit 65; }",
            "  test -z \"$(sudo find /var/swap -maxdepth 0 -perm /022 -print)\" || { echo 'ERROR: /var/swap is writable by non-root users'; exit 65; }",
            "else",
            "  sudo install -d -m 0700 /var/swap",
            "fi",
            # /var/swap is mode 0700. A Desktop Mode user cannot traverse it,
            # so an unprivileged test falsely reports an existing file as
            # missing and btrfs then fails with the misleading "File exists".
            "if sudo test -e \"$swap_path\" || sudo test -L \"$swap_path\"; then",
            "  sudo test ! -L \"$swap_path\" && sudo test -f \"$swap_path\" || { echo 'ERROR: refusing a symlink or non-regular swapfile'; exit 66; }",
            "  test \"$(sudo stat -c %u \"$swap_path\")\" -eq 0 || { echo 'ERROR: the existing swapfile is not root-owned'; exit 66; }",
            "  test \"$(sudo stat -c %a \"$swap_path\")\" = 600 || { echo 'ERROR: the existing swapfile permissions are not 0600'; exit 66; }",
            "  bc250_swap_owned=0; bc250_swap_legacy=0",
            "  if sudo test ! -L \"$swap_unit_path\" && sudo test -f \"$swap_unit_path\" && test \"$(sudo stat -c %u \"$swap_unit_path\")\" -eq 0 && test -z \"$(sudo find \"$swap_unit_path\" -maxdepth 0 -perm /022 -print)\" && sudo grep -Fqx '# Managed by BC250 Control Center' \"$swap_unit_path\"; then bc250_swap_owned=1; fi",
            # The original unit had an invalid name.  Only recognize the exact
            # root-protected BC250 unit and its What= target, never just a name.
            "  legacy_swap_unit=/etc/systemd/system/bc250-swapfile.swap",
            "  if [ \"$bc250_swap_owned\" -eq 0 ] && ! sudo test -e \"$swap_unit_path\" && ! sudo test -L \"$swap_unit_path\" && sudo test ! -L \"$legacy_swap_unit\" && sudo test -f \"$legacy_swap_unit\" && test \"$(sudo stat -c %u \"$legacy_swap_unit\")\" -eq 0 && test -z \"$(sudo find \"$legacy_swap_unit\" -maxdepth 0 -perm /022 -print)\" && sudo grep -Fqx '# Managed by BC250 Control Center' \"$legacy_swap_unit\" && sudo grep -Fqx 'What=/var/swap/bc250-zswap.swap' \"$legacy_swap_unit\"; then bc250_swap_owned=1; bc250_swap_legacy=1; fi",
            "  if [ \"$bc250_swap_owned\" -eq 0 ] && ! sudo test -e \"$swap_unit_path\" && ! sudo test -L \"$swap_unit_path\" && ! sudo test -e \"$legacy_swap_unit\" && ! sudo grep -Rsl --include='*.swap' -Fx \"What=$swap_path\" /etc/systemd/system >/dev/null 2>&1 && test \"$existing_bytes\" -eq \"$swap_bytes\" && sudo blkid -p -s TYPE -o value \"$swap_path\" 2>/dev/null | grep -qx swap; then echo '[INFO] Adopting interrupted BC250 swapfile at /var/swap/bc250-zswap.swap'; bc250_swap_owned=1; fi",
            "  if [ \"$bc250_swap_owned\" -ne 1 ]; then echo 'ERROR: an unclaimed swapfile exists at the BC250 path (/var/swap/bc250-zswap.swap) and was preserved. Check its owner and swap unit; use the preserve-swap policy to change only TTM.'; exit 66; fi",
            "  if [ \"$bc250_swap_legacy\" -eq 1 ]; then sudo blkid -p -s TYPE -o value \"$swap_path\" | grep -qx swap || { echo 'ERROR: the legacy file is not a recognizable swapfile; it was preserved'; exit 66; }; test \"$existing_bytes\" -eq \"$swap_bytes\" || { echo 'ERROR: legacy BC250 swapfile has a different size; select its existing size to recover it without deleting it'; exit 66; }; echo '[INFO] Recognized an earlier BC250 swap unit; the existing swapfile will be preserved and its unit migrated.'; fi",
            # Another size only means another policy was chosen before. The file
            # is ours (checked above) and holds nothing that must survive.
            "  if test \"$existing_bytes\" -eq \"$swap_bytes\"; then",
            f"    echo '[INFO] Reusing the existing verified {size_gib} GiB BC250 swapfile'",
            "  else",
            f"    echo '[INFO] Resizing the existing BC250 swapfile to {size_gib} GiB'",
            "    if swapon --show --noheadings --output NAME | awk '{print $1}' | grep -Fx \"$swap_path\" >/dev/null; then",
            "      sudo swapoff \"$swap_path\" || { echo 'ERROR: the BC250 swapfile is in use and could not be released; close memory-heavy programs and retry'; exit 66; }",
            "    fi",
            "    sudo rm -f \"$swap_path\"",
            "  fi",
            "fi",
            "if ! sudo test -e \"$swap_path\"; then",
            f"  echo \"[INFO] Creating {size_gib} GiB backing swapfile on $bc250_var_fs\"",
            "  if [ \"$bc250_var_fs\" = btrfs ]; then",
            "    sudo btrfs filesystem mkswapfile --size \"${swap_bytes}\" \"$swap_path\"",
            "  else",
            # Every block is allocated up front (a sparse swapfile is refused by
            # swapon), and a half-made file is removed so the next run starts clean.
            "    sudo install -m 0600 /dev/null \"$swap_path\"",
            "    if ! { sudo fallocate -l \"${swap_bytes}\" \"$swap_path\" && sudo mkswap \"$swap_path\" >/dev/null; }; then sudo rm -f \"$swap_path\"; echo 'ERROR: the swapfile could not be allocated; nothing was left behind'; exit 66; fi",
            "  fi",
            "fi",
            # A .swap unit name is not arbitrary: systemd requires the escaped
            # path of What=.  The original bc250-swapfile.swap name therefore
            # made systemd reject the unit as malformed.
            "legacy_swap_unit=/etc/systemd/system/bc250-swapfile.swap",
            "if sudo test -e \"$legacy_swap_unit\"; then",
            "  sudo test ! -L \"$legacy_swap_unit\" && sudo test -f \"$legacy_swap_unit\" && test \"$(sudo stat -c %u \"$legacy_swap_unit\")\" -eq 0 && test -z \"$(sudo find \"$legacy_swap_unit\" -maxdepth 0 -perm /022 -print)\" && sudo grep -Fqx '# Managed by BC250 Control Center' \"$legacy_swap_unit\" && sudo grep -Fqx 'What=/var/swap/bc250-zswap.swap' \"$legacy_swap_unit\" || { echo 'ERROR: existing legacy swap unit is not a verified BC250 unit; it was preserved'; exit 67; }",
            "  echo '[INFO] The earlier BC250 unit will be retired after the path-based unit is active.'",
            "fi",
            "if sudo test -e \"$swap_unit_path\" || sudo test -L \"$swap_unit_path\"; then sudo test ! -L \"$swap_unit_path\" && sudo test -f \"$swap_unit_path\" && test \"$(sudo stat -c %u \"$swap_unit_path\")\" -eq 0 && test -z \"$(sudo find \"$swap_unit_path\" -maxdepth 0 -perm /022 -print)\" && sudo grep -Fqx '# Managed by BC250 Control Center' \"$swap_unit_path\" || { echo 'ERROR: existing path-based swap unit is not a verified BC250 unit; it was preserved'; exit 67; }; fi",
            "sudo tee \"$swap_unit_path\" >/dev/null <<'BC250_SWAP_UNIT'",
            "# Managed by BC250 Control Center",
            "[Unit]",
            "Description=BC250 Control Center disk swap fallback",
            "Before=swap.target",
            "",
            "[Swap]",
            "What=/var/swap/bc250-zswap.swap",
            "Options=pri=-2",
            "",
            "[Install]",
            "WantedBy=swap.target",
            "BC250_SWAP_UNIT",
            "sudo systemctl daemon-reload",
            "sudo systemctl enable --now \"$swap_unit\"",
            "swapon --show --noheadings --output NAME | awk '{print $1}' | grep -Fx \"$swap_path\" >/dev/null || { echo 'ERROR: backing swapfile did not activate; zram and kernel arguments were left unchanged'; exit 67; }",
            "if sudo test -f \"$legacy_swap_unit\" && sudo test ! -L \"$legacy_swap_unit\"; then sudo systemctl disable bc250-swapfile.swap >/dev/null 2>&1 || true; sudo rm -f \"$legacy_swap_unit\"; fi",
        ))
        if policy in ZSWAP_POLICIES:
            lines.extend((
                "if test -e /etc/systemd/system/systemd-zram-setup@zram0.service.d/90-bc250-zswap.conf && ! sudo grep -Fqx '# Managed by BC250 Control Center' /etc/systemd/system/systemd-zram-setup@zram0.service.d/90-bc250-zswap.conf; then echo 'ERROR: existing zram drop-in is not managed by BC250; it was preserved'; exit 68; fi",
                "sudo install -d -m 0755 /etc/systemd/system/systemd-zram-setup@zram0.service.d /etc/bc250-control-center",
                "if sudo test -e /etc/bc250-control-center/zram-disabled && ! sudo grep -Fqx '# Managed by BC250 Control Center' /etc/bc250-control-center/zram-disabled; then echo 'ERROR: existing zram marker is not managed by BC250; it was preserved'; exit 68; fi",
                "sudo tee /etc/systemd/system/systemd-zram-setup@zram0.service.d/90-bc250-zswap.conf >/dev/null <<'BC250_ZRAM_DROPIN'",
                "# Managed by BC250 Control Center",
                "[Unit]",
                "ConditionPathExists=!/etc/bc250-control-center/zram-disabled",
                "BC250_ZRAM_DROPIN",
                "printf '%s\\n' '# Managed by BC250 Control Center' | sudo tee /etc/bc250-control-center/zram-disabled >/dev/null",
                "echo '[INFO] zram remains active for this session and will be disabled only after reboot.'",
            ))
        else:
            lines.extend((
                "if sudo test -e /etc/bc250-control-center/zram-disabled; then sudo grep -Fqx '# Managed by BC250 Control Center' /etc/bc250-control-center/zram-disabled || { echo 'ERROR: foreign zram marker was preserved'; exit 68; }; sudo rm -f /etc/bc250-control-center/zram-disabled; fi",
                "if sudo grep -Fqx '# Managed by BC250 Control Center' /etc/systemd/system/systemd-zram-setup@zram0.service.d/90-bc250-zswap.conf 2>/dev/null; then sudo rm -f /etc/systemd/system/systemd-zram-setup@zram0.service.d/90-bc250-zswap.conf; fi",
                "echo '[INFO] ZRAM is preserved as the fast primary swap; the disk swapfile has lower priority.'",
            ))
    elif policy == "current":
        lines.extend((
            "bc250_defer_restore=0",
            "swap_path=/var/swap/bc250-zswap.swap",
            "swap_unit=$(systemd-escape --path --suffix=swap \"$swap_path\")",
            "swap_unit_path=\"/etc/systemd/system/$swap_unit\"",
            "if sudo test -f \"$swap_unit_path\" && sudo grep -Fqx '# Managed by BC250 Control Center' \"$swap_unit_path\"; then",
            "  sudo test ! -L /var/swap && sudo test -d /var/swap || { echo 'ERROR: unsafe /var/swap directory; managed data was preserved'; exit 68; }",
            "  if sudo test -e \"$swap_path\"; then sudo test ! -L \"$swap_path\" && sudo test -f \"$swap_path\" && test \"$(sudo stat -c %u \"$swap_path\")\" -eq 0 && test \"$(sudo stat -c %a \"$swap_path\")\" = 600 || { echo 'ERROR: unsafe swapfile; managed data was preserved'; exit 68; }; fi",
            "  sudo systemctl disable \"$swap_unit\"",
            "  if awk -v path=\"$swap_path\" 'NR>1 && $1==path {found=1} END {exit !found}' /proc/swaps; then",
            "    bc250_swap_used=$(awk -v path=\"$swap_path\" 'NR>1 && $1==path {print $4}' /proc/swaps)",
            "    bc250_mem_available=$(awk '$1==\"MemAvailable:\" {print $2}' /proc/meminfo)",
            "    if [ \"${bc250_mem_available:-0}\" -le \"$((${bc250_swap_used:-0} + 1048576))\" ]; then bc250_defer_restore=1; elif ! sudo swapoff \"$swap_path\"; then bc250_defer_restore=1; fi",
            "  fi",
            "  if [ \"$bc250_defer_restore\" -eq 0 ]; then",
            "    if awk -v path=\"$swap_path\" 'NR>1 && $1==path {found=1} END {exit !found}' /proc/swaps; then echo 'ERROR: active swapfile preserved'; exit 68; fi",
            "    sudo rm -f \"$swap_unit_path\" \"$swap_path\"",
            "    echo '[INFO] Removed the BC250-managed disk swapfile and restored Bazzite ZRAM.'",
            "  fi",
            "else",
            "  echo '[INFO] No BC250-managed disk swapfile was found; existing swap configuration was preserved.'",
            "fi",
            "if sudo test -f /etc/systemd/system/systemd-zram-setup@zram0.service.d/90-bc250-zswap.conf && sudo grep -Fqx '# Managed by BC250 Control Center' /etc/systemd/system/systemd-zram-setup@zram0.service.d/90-bc250-zswap.conf; then sudo rm -f /etc/systemd/system/systemd-zram-setup@zram0.service.d/90-bc250-zswap.conf; fi",
            "if sudo test -e /etc/bc250-control-center/zram-disabled; then sudo grep -Fqx '# Managed by BC250 Control Center' /etc/bc250-control-center/zram-disabled || { echo 'ERROR: foreign zram marker was preserved'; exit 68; }; sudo rm -f /etc/bc250-control-center/zram-disabled; fi",
        ))

    lines.extend((
        "bc250_karg_args=()",
        "bc250_remove_ttm_state=0",
        "bc250_remove_zswap_state=0",
    ))
    if ttm_gib > 0:
        lines.extend((
            "mapfile -t bc250_old_kargs < <(rpm-ostree kargs | tr ' ' '\\n' | grep -E '^ttm\\.pages_limit=' || true)",
            "for bc250_arg in \"${bc250_old_kargs[@]}\"; do [[ \"$bc250_arg\" =~ ^ttm\\.pages_limit=[0-9]+$ ]] || { echo 'ERROR: refusing malformed current TTM arguments'; exit 75; }; bc250_karg_args+=(\"--delete-if-present=$bc250_arg\"); done",
        ))
    elif ttm_gib == TTM_DEFAULT:
        lines.extend((
            "if sudo test -f \"$bc250_ttm_state\"; then",
            "  mapfile -t bc250_old_kargs < <(rpm-ostree kargs | tr ' ' '\\n' | grep -E '^ttm\\.pages_limit=' || true)",
            "  for bc250_arg in \"${bc250_old_kargs[@]}\"; do [[ \"$bc250_arg\" =~ ^ttm\\.pages_limit=[0-9]+$ ]] || { echo 'ERROR: refusing malformed current TTM arguments'; exit 75; }; bc250_karg_args+=(\"--delete-if-present=$bc250_arg\"); done",
            "fi",
        ))
    if policy in ZSWAP_POLICIES:
        lines.extend((
            "mapfile -t bc250_old_zswap < <(rpm-ostree kargs | tr ' ' '\\n' | grep -E '" + ZSWAP_KARG_PATTERN + "' || true)",
            "for bc250_arg in \"${bc250_old_zswap[@]}\"; do [[ \"$bc250_arg\" =~ " + ZSWAP_KARG_VALID + " ]] || { echo 'ERROR: refusing malformed current zswap arguments'; exit 75; }; bc250_karg_args+=(\"--delete-if-present=$bc250_arg\"); done",
        ))
        lines.append("bc250_karg_args+=(--append-if-missing=zswap.enabled=1)")
        # The same pool the mutable adapter tunes through sysfs: lz4 and a
        # quarter of RAM. A kernel without lz4 built in keeps its default.
        # Reapplying a profile must retain its active overrides. A first
        # installation still saves and replaces the original deployment args.
        lines.extend((
            "bc250_tuned=0",
            "if sudo test -f /var/lib/bc250-control-center/system-setup/memory.json && "
            "sudo grep -Fq 'bazzite_tuning' /var/lib/bc250-control-center/system-setup/memory.json; then bc250_tuned=1; fi",
            "if [ \"$bc250_tuned\" = 1 ]; then",
            "  for bc250_arg in \"${bc250_old_zswap[@]}\"; do",
            "    case \"$bc250_arg\" in zswap.enabled=*) ;; *) bc250_karg_args+=(\"--append-if-missing=$bc250_arg\");; esac",
            "  done",
            "else",
        ))
        lines.extend(f"  bc250_karg_args+=(--append-if-missing={karg})" for karg in ZSWAP_TUNING_KARGS)
        lines.append("fi")
    elif policy in ZRAM_SWAP_POLICIES:
        lines.extend((
            "mapfile -t bc250_old_zswap < <(rpm-ostree kargs | tr ' ' '\\n' | grep -E '" + ZSWAP_KARG_PATTERN + "' || true)",
            "for bc250_arg in \"${bc250_old_zswap[@]}\"; do [[ \"$bc250_arg\" =~ " + ZSWAP_KARG_VALID + " ]] || { echo 'ERROR: refusing malformed current zswap arguments'; exit 75; }; bc250_karg_args+=(\"--delete-if-present=$bc250_arg\"); done",
            "bc250_karg_args+=(--append-if-missing=zswap.enabled=0)",
        ))
    elif policy == "current":
        lines.extend((
            "if sudo test -f \"$bc250_zswap_state\"; then",
            "  mapfile -t bc250_old_zswap < <(rpm-ostree kargs | tr ' ' '\\n' | grep -E '" + ZSWAP_KARG_PATTERN + "' || true)",
            "  for bc250_arg in \"${bc250_old_zswap[@]}\"; do [[ \"$bc250_arg\" =~ " + ZSWAP_KARG_VALID + " ]] || { echo 'ERROR: refusing malformed current zswap arguments'; exit 75; }; bc250_karg_args+=(\"--delete-if-present=$bc250_arg\"); done",
            "  for bc250_arg in \"${bc250_original_zswap[@]}\"; do bc250_karg_args+=(\"--append-if-missing=$bc250_arg\"); done",
            "  bc250_remove_zswap_state=1",
            "else",
            "  echo '[INFO] No BC250-owned zswap kernel argument exists; pre-existing arguments were preserved.'",
            "fi",
        ))
    if ttm_gib == TTM_DEFAULT:
        lines.extend((
            "if sudo test -f \"$bc250_ttm_state\"; then",
            "  for bc250_arg in \"${bc250_original_ttm[@]}\"; do bc250_karg_args+=(\"--append-if-missing=$bc250_arg\"); done",
            "  bc250_remove_ttm_state=1",
            "  echo '[INFO] Restoring the exact TTM kernel argument captured before BC250 tuning.'",
            "else",
            "  echo '[INFO] No BC250-owned TTM argument exists; pre-existing TTM arguments were preserved.'",
            "fi",
        ))
    elif ttm_gib:
        lines.extend((
            f'echo "[INFO] Setting Dynamic GPU Memory Limit (TTM) to {ttm_gib} GiB using page size $bc250_page_size ($bc250_ttm_pages pages)"',
            "bc250_karg_args+=(\"--append-if-missing=ttm.pages_limit=$bc250_ttm_pages\")",
        ))
    lines.extend((
        "if ((${#bc250_karg_args[@]})); then sudo rpm-ostree kargs \"${bc250_karg_args[@]}\"; fi",
        "if [ \"$bc250_remove_ttm_state\" -eq 1 ]; then sudo rm -f \"$bc250_ttm_state\"; fi",
        "if [ \"$bc250_remove_zswap_state\" -eq 1 ]; then sudo rm -f \"$bc250_zswap_state\"; fi",
    ))
    if policy in {"current", *ZRAM_SWAP_POLICIES}:
        lines.extend((
            "if sudo test -f /var/lib/bc250-control-center/system-setup/memory.json && "
            "sudo grep -Fq 'bazzite_tuning' /var/lib/bc250-control-center/system-setup/memory.json; then",
            "  sudo /usr/libexec/bc250-control-center/bc250-system-setup-helper bazzite-tuning-restore",
            "fi",
        ))
    if policy == 'current':
        lines.extend((
            'if [ "$bc250_defer_restore" -eq 1 ]; then',
            "  if sudo test -e /etc/systemd/system/bc250-memory-restore.service || sudo test -L /etc/systemd/system/bc250-memory-restore.service; then sudo test ! -L /etc/systemd/system/bc250-memory-restore.service && sudo grep -Fqx '# Managed by BC250 Control Center' /etc/systemd/system/bc250-memory-restore.service || exit 68; fi",
            "  sudo tee /etc/systemd/system/bc250-memory-restore.service >/dev/null <<'BC250_RESTORE_UNIT'",
            deferred_restore_unit().rstrip(),
            'BC250_RESTORE_UNIT',
            '  sudo systemctl daemon-reload',
            '  sudo systemctl enable bc250-memory-restore.service',
            "  echo 'BC250_MEMORY_RESTORE_PENDING=1'",
            'fi',
        ))
    if policy in {'current', *ZSWAP_POLICIES, *ZRAM_SWAP_POLICIES}:
        if policy == 'current':
            lines.append('if [ "$bc250_defer_restore" -eq 0 ]; then')
        lines.extend((
            "if sudo test -f /etc/systemd/system/bc250-memory-restore.service && sudo test ! -L /etc/systemd/system/bc250-memory-restore.service && sudo grep -Fqx '# Managed by BC250 Control Center' /etc/systemd/system/bc250-memory-restore.service; then",
            '  sudo systemctl disable bc250-memory-restore.service',
            '  sudo rm -f /etc/systemd/system/bc250-memory-restore.service',
            '  sudo systemctl daemon-reload',
            'fi',
        ))
        if policy == 'current':
            lines.append('fi')
    lines.extend((
        "sudo restorecon -RF /etc/systemd/system /etc/bc250-control-center /var/swap 2>/dev/null || true",
        # restorecon leaves the swapfile var_t, which systemd-logind may not
        # read when it checks swap for hibernation: an AVC alert every boot.
        "if command -v chcon >/dev/null 2>&1 && sudo test -f /var/swap/bc250-zswap.swap; then sudo chcon -t swapfile_t /var/swap/bc250-zswap.swap 2>/dev/null || true; fi",
        "echo 'BC250_RESULT status=ok component=memory_tuning code=0 message=boot\\ configuration\\ prepared'",
        "echo 'BC250_REBOOT_REQUIRED=1'",
        "echo '== Finished: reboot required =='",
        "echo 'Reboot once, then open Additional settings > Memory and swap > View detailed status to verify the active zswap, swapfile and TTM state.'",
    ))
    return "\n".join(lines)
