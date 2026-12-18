#!/bin/sh
# Backward-compatible entry point for existing source and installed paths.
if LC_ALL=C grep -q "$(printf '\r')" "$0"; then echo "Error: CRLF checkout detected. Convert shell scripts to LF and rerun with bash." >&2; exit 65; fi
command -v bash >/dev/null 2>&1 || { echo "Error: install bash, then run: bash $0" >&2; exit 69; }
script_path="$(readlink -f "$0")" || exit 1
exec bash "$(dirname "$script_path")/install/install-decky-quick-access.sh" "$@"
