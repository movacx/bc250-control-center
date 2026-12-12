"""The local web interface (its settings, key and user service) for the frontends."""

from bc250cc.infrastructure.web.web_control import (
    DEFAULT_PORT,
    access_key,
    configure,
    options,
    pairing_link,
    pairing_matrix,
    pairing_svg,
    read_settings,
    repair_firewall,
    repair_local_name,
    save_settings,
    set_autostart,
    start,
    status,
    stop,
    tls_certificate,
    write_pid,
)
from bc250cc.infrastructure.web.web_control import (
    _command as launch_command,
)
from bc250cc.infrastructure.web.web_devices import (
    approve,
    deadline,
    devices,
    is_permanent,
    revoke,
    revoke_all,
    set_control,
    set_lifetime,
)
from bc250cc.infrastructure.web.web_runtime import require_supported_version
from bc250cc.infrastructure.web.web_tls import trust_certificate

__all__ = ["repair_firewall", "repair_local_name", "launch_command", "require_supported_version", "DEFAULT_PORT", "access_key", "options", "read_settings", "save_settings", "set_autostart", "start", "status",
           "stop", "write_pid", "pairing_link", "pairing_matrix", "pairing_svg", "tls_certificate", "configure", "devices", "revoke", "revoke_all", "set_control", "set_lifetime", "deadline", "trust_certificate", "approve", "is_permanent"]
