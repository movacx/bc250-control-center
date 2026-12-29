# Development guide

This guide covers building, testing, and maintaining BC250 Control Center.

## Repository layout

- `daemon/` — Rust hardware broker (`bc250d`) and CLI (`bc250ctl`), licensed GPL-2.0-only.
- `sdk/bc250cc/` — Python application services, domain policies, hardware adapters, and distro backends.
- `sdk/contract/` — Generated, committed copy of the shared privileged contract (`bc250_contract.py`).
- `apps/desktop/` — PyQt6 desktop application and 30 locale JSON catalogs.
- `apps/tui/` — Terminal UI sharing catalog definitions with Desktop/Web.
- `apps/web/` — Python WSGI backend (`apps/web/modules/`) and Kotlin Multiplatform/WASM frontend (`apps/web/app/`).
- `apps/decky/` — Decky Loader Quick Access plugin (`src/`, `locales/`, committed `dist/index.js` and `dist/index.js.map`).
- `platform/` — systemd units, Polkit policies, `python3 -I` root helpers, distro scripts, and kernel patches.
- `tools/` — Installers, dev generators, QA checks, and release scripts.
- `tests/` — Unit, integration, i18n, packaging, and UI tests.

## Running tests

### Python suites

Use a virtualenv with `pytest`, `pytest-qt`, `quickjs`, and `cheroot`. Pass `-o addopts=""` if `pytest-cov` is not installed:

```bash
QT_QPA_PLATFORM=offscreen PYTHONPATH=sdk:. pytest -o addopts="" -p no:cacheprovider \
  tests/quick_access tests/desktop/i18n tests/web/test_boot_options_consistency.py
```

### Rust daemon

```bash
cargo test --manifest-path daemon/Cargo.toml
```

### Installation source and contract validation

```bash
bash tools/qa/validate-install-source.sh
PYTHONPATH=sdk:. python3 tools/dev/generate_contract.py --check
```

## Shared privileged contract

`sdk/bc250cc/shared/contract.py` is the source of truth. Because root helpers run under `python3 -I` and Decky stages a subset of files, generated copies are committed:

- `sdk/contract/bc250_contract.py`
- `apps/decky/src/generated/error_catalog.json`

After modifying the contract, regenerate and verify:

```bash
python3 tools/dev/generate_contract.py
python3 tools/dev/generate_contract.py --check
```

## Web interface (Kotlin/WASM)

Building the frontend requires **OpenJDK 17**. The Gradle wrapper downloads Gradle and Node tooling automatically:

```bash
./tools/dev/build-web.sh
python3 tools/dev/package_web.py
```

This writes `dist/bc250-web-<hash>.tar.gz` and updates `apps/web/web-build.json`. Commit `apps/web/web-build.json` first, then publish the tarball to the `web-builds` GitHub release (requires `gh auth`):

```bash
./tools/release/publish-web.sh HEAD
```

`.github/workflows/release.yml` also builds the web frontend on `v*` tags and verifies byte-identity against `apps/web/web-build.json`.

## Decky Quick Access plugin

The Decky plugin commits `apps/decky/dist/index.js` and `apps/decky/dist/index.js.map` so installs do not require Node. If you patch `src/index.tsx`, `src/i18n.ts`, or `src/boot_parameters.tsx`:

1. Keep `dist/index.js` and `dist/index.js.map` (`sourcesContent`) in sync.
2. Run `tests/quick_access/` — `test_decky_bundle_js.py` parses and executes core logic inside `quickjs`, and `test_quick_access_policy.py` verifies source-map parity and helper boundaries.

## Localization

- **Desktop / Web:** 30 complete catalogs in `apps/desktop/i18n/locales/*.json`. Every catalog must share the exact same key set, keep placeholders and protected technical names intact, preserve copyable shell commands, keep capitalized labels capitalized in cased languages, and avoid political-governor mistranslations. Verify with:
  ```bash
  QT_QPA_PLATFORM=offscreen PYTHONPATH=sdk:. pytest -o addopts="" tests/desktop/i18n
  ```
- **Decky Quick Access:** 8 catalogs in `apps/decky/locales/*.json` (`en`, `es`, `es-419`, `pt`, `ru`, `pl`, `de`, `uk`). Verify with `tests/quick_access/test_quick_access_i18n.py`.
- Note: Web runtime translations for server-emitted strings (such as `"Graphics"` and `"Option"`) come directly from `apps/desktop/i18n/locales/*.json`.

## Pinned upstream integrations

External repositories fetched at runtime are pinned to reviewed commits/releases and SHA-256 digests where fixed artifacts exist. When updating a pinned upstream (for example, `bc250-native-sleep` in `sdk/bc250cc/infrastructure/accessories/real_sleep.py`), update its entry in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and run the matching tests under `tests/infrastructure/`.
