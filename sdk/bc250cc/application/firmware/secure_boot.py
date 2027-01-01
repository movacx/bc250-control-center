"""Compatibility import for the firmware hardware implementation."""

import sys

from bc250cc.infrastructure.firmware import secure_boot

sys.modules[__name__] = secure_boot
