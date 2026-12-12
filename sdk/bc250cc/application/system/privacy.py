"""Take the person out of a text before it leaves the machine (for the frontends)."""

from bc250cc.infrastructure.security.privacy import redact_machine

__all__ = ["redact_machine"]
