"""Read-only availability checks for the shared memory setup workflow."""
from __future__ import annotations

from collections.abc import Mapping


def memory_policy_verdict(policy: str, memory: Mapping, *, bazzite: bool = False) -> tuple[bool, bool, str]:
    """Return availability, whether ZRAM takeover needs confirmation, and its reason.

    The helper performs the authoritative check again when an action executes.
    An absent snapshot keeps older helpers usable, while a present snapshot is
    restricted to policies the helper reports and transitions it can reach.
    """
    if bazzite or not memory:
        return True, False, ""
    policies = set(memory.get("policies") or ())
    takeover = bool(memory.get("zram_takeover_available")) and policy in {"zswap-16", "zswap-32"} and policy not in policies
    reasons = memory.get("policy_reasons") or {}
    reason = str(reasons.get(policy) or "")
    if policy not in policies and not takeover:
        return False, False, reason or str(memory.get("reason") or "")
    configured = str(memory.get("configured_policy") or "preserve")
    if configured not in {"preserve", "restore"}:
        reachable = {"preserve", "restore", configured, *(memory.get("direct_switches") or ())}
        if policy not in reachable:
            return False, False, "Restore the current BC250 memory policy before choosing another"
    return True, takeover, reason
