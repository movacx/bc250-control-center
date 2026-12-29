# Security policy

BC250 Control Center invokes privileged operations and can modify hardware frequency, voltage, compute-unit routing, fan PWM, kernel boot arguments, and system services. Security reports involving privilege boundaries, package/update provenance, or unintended hardware writes are treated as release-blocking until triaged.

## Privilege model

- **UI isolation:** Desktop, CLI, TUI, Web, and Decky never write hardware directly and never pass arbitrary shell strings to root processes.
- **Root helpers:** Packaged helpers run under `python3 -I` (isolated mode), accept only finite allowlisted actions, validate arguments against the shared contract (`sdk/bc250cc/shared/contract.py`), and reject files writable by group or others.
- **Native daemon (`bc250d`):** Authenticates requests on its local Unix socket using peer credentials and Polkit. Shared-memory telemetry is strictly read-only for clients.
- **Untrusted user data:** `ResourceTools` checkouts and user-editable configs are treated as untrusted input, never as privileged code sources.
- **Externally managed settings:** Boot options configured outside Control Center (for example `nosmt`, `mitigations=off`, `loglevel=0`, or MastaG parameters) are flagged and preserved rather than overwritten.
- **Pinned provenance:** Runtime-fetched upstream tools, BIOS images, and binary releases are pinned to reviewed commits or releases and verified by SHA-256 where fixed artifacts exist.

## Reporting

Report suspected vulnerabilities privately to the project maintainer before publishing exploit details. Include:

- Affected commit or version
- Distribution and kernel release
- Exact action and expected vs. actual privilege boundary
- Minimal reproduction that avoids unnecessary hardware risk

Do not attach credentials, private diagnostic files, or unrelated personal data. Built-in diagnostic reports strip private kernel parameters (`root=`, `resume=`, `cryptdevice=`, `luks.*`) and replace home directory paths with `~`; review the contents before sharing.
