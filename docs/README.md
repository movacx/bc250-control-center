# Documentation

Technical reference for users and contributors of BC250 Control Center.

## For users

- [User guide](USER_GUIDE.md) — hardware prerequisites, BIOS and UMA sizing, distribution support, GPU governors, sensors and fans, native sleep (S3/S4/Quick Pause), boot parameters, Decky Quick Access, and troubleshooting.
- [SteamOS compatibility and recovery](STEAMOS_COMPATIBILITY.md) — Neptune/`nofrl` kernel header handling, Real Toolkit limits, and image slot recovery.
- [Known errors (Spanish)](errors/README.md) — searchable error codes (`BC250-AREA-NNN`) and distribution-specific fixes. Also built into the application under **Settings › About › Support › Known errors**.
- [Release notes](releases/2.0.0.md) — current release changelog and history in `releases/`.

## For developers

- [Architecture](ARCHITECTURE.md) — layer boundaries, `bc250d` daemon and shared-memory telemetry, root helpers, and distribution adapters.
- [Development guide](DEVELOPMENT.md) — test suites, privileged contract generation, Kotlin/WASM web builds, Decky bundle maintenance, and localization checks.
- [Security policy](SECURITY.md) — privilege boundaries, integrity checks, and private vulnerability reporting.
- [Third-party notices](THIRD_PARTY_NOTICES.md) — provenance, pinned revisions, licenses, and integration scope for upstream projects.

## External hardware references

BC250 Control Center focuses on software configuration and runtime management. For board pinouts, power supply wiring, 3D-printed enclosures, cooling mods, and hardware bring-up, consult the community documentation directly:

- [AMD BC-250 Documentation (elektricM)](https://elektricm.github.io/amd-bc250-docs/) — BIOS setup, IOMMU, UMA, governors, sensors, and Linux bring-up.
- [bc250.info](https://bc250.info/) — community documentation hub.
- [bc250-documentation (mothenjoyer69)](https://github.com/mothenjoyer69/bc250-documentation) — hardware notes, Mesa patches, and Linux background.
- [Unofficial BC-250 Community Guide (katzzero)](https://github.com/katzzero/bc250-unofficial-community-guide) — PSU selection, cooling, case mods, benchmarks, and troubleshooting.
