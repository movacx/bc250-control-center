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

## Privileged IPC and telemetry

- **`bc250d` (Rust daemon):** Exposes a Unix domain socket (peer credential and
  Polkit checks) with a 120 s idle timeout. Clients probe idle sockets with
  `ping` before dispatching mutations so stale connections fail cleanly before
  executing a write.
- **Shared-memory telemetry:** `bc250d` publishes validated hardware samples
  through a read-only seqlock snapshot. When `bc250_vrm` is present, CPU/GPU rail
  voltage and GPU power are sourced from it if `amdgpu` readings are invalid or
  missing. On 8-core unlocked BIOS where `pp_dpm_sclk` exceeds 2450 MHz,
  un-overlaid `hwmon/freq1_input` readings above 2000 MHz are rejected by
  comparing `st_dev` against `hwmon/name` (Cyan's `fix-freq` bind mount uses a
  separate `tmpfs`).
- **Root helpers (`python3 -I`):** Handle finite allowlisted operations for
  system setup, boot arguments, CPU SMU tuning, fan PWM, GDDR6 readings, and
  Decky Quick Access. Boot backends support `grub`, `steamos-grub`, `grubby`,
  `limine`, `refind`, and `rpm-ostree` (with single-query caching for
  `rpm-ostree kargs`).

## Related documents

- [Documentation index](README.md)
- [User guide](USER_GUIDE.md)
- [Development guide](DEVELOPMENT.md)
- [SteamOS compatibility and recovery](STEAMOS_COMPATIBILITY.md)
