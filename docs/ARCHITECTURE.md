# BC250 Control Center architecture

The application separates user interfaces, use cases, hardware adapters and
privileged operations. User interfaces express intent and present results; they
are not security boundaries.

```text
Desktop / CLI / TUI / Web / Decky
              ↓
       application services
              ↓
 domain · infrastructure · distribution adapters
              ↓
 native daemon / protected helpers / D-Bus / sysfs
```

## Repository layout

- `apps/` contains the user interfaces and the Decky plugin.
- `sdk/bc250cc/application/` coordinates use cases; `domain/` holds models and
  policies; `infrastructure/` adapts persistence, hardware and external tools.
- `sdk/bc250cc/platform/` selects distribution, package and init adapters.
- `daemon/` contains the Rust system daemon and its command-line client. It
  exposes a local Unix socket and a shared-memory telemetry snapshot.
- `platform/` contains systemd and Polkit integration, desktop entries and
  privileged provisioners. Protected helpers remain available for operations
  that the daemon does not implement.
- `packaging/` builds distribution packages; `tools/install/` holds local
  installation scripts. The entry points directly under `tools/` forward to
  those scripts for compatibility with existing update workflows.

`ApplicationContainer` composes application dependencies. The desktop GPU
adapter and Decky can use a persistent connection to the daemon for supported
operations; other paths fall back to protected helpers. The socket authenticates
privileged operations against the connected process and Polkit. Shared-memory
telemetry is read using the seqlock protocol, and must remain read-only for
clients. A fallback or an unavailable daemon must never be treated as proof
that a requested hardware operation succeeded.

## Boundaries

1. A UI must not write hardware directly or accept arbitrary root commands.
2. Privileged components accept finite operations, validate their arguments and
   must not execute code replaceable by an unprivileged user.
3. `ResourceTools` is user-owned data, not a trusted source of privileged code.
4. CPU, GPU, CU, PWM, kernel, ACPI, UEFI and service changes require validation
   at the privileged boundary, in addition to any UI confirmation.
5. A telemetry read must not initiate network, Git, package-manager or systemd
   changes.

See [Third-party notices](THIRD_PARTY_NOTICES.md) for the provenance and review
boundaries of external tools.

See [SteamOS compatibility and recovery](STEAMOS_COMPATIBILITY.md) for kernel
checks and the limits of switching between SteamOS boot images.
