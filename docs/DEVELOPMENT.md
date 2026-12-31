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
- `packaging/` — Source tarball, Arch, RPM, and Debian builders, plus `VERSION` and AUR publishing helper.
- `tools/` — Installers, dev generators, QA checks, and release scripts.
- `tests/` — Unit, integration, i18n, packaging, and UI tests.

## Interfaces (`apps/`)

All interfaces present application results and dispatch user intent through `sdk/bc250cc/application/`. Hardware rules, validation and permission checks live at the service and helper boundary.

| Interface | Entry point | Implementation |
| --- | --- | --- |
| **Desktop** | `bc250-control-center` | PyQt6 pages, components, embedded console, themes and translations in `apps/desktop/` |
| **TUI** | `bc250-control-center-tui` or `bc250-control-center tui` | `curses` pages, keyboard/mouse handling and operation console in `apps/tui/` (run from checkout via `tools/entrypoints/bc250-control-center-tui`) |
| **Web** | **Remote access** in Desktop/TUI or `bc250-control-center web setup` | Python HTTPS backend (`apps/web/modules/`, deps in `apps/web/requirements-web.txt`) and Kotlin Multiplatform/WASM frontend (`apps/web/app/`) |
| **Decky** | Steam Game Mode Quick Access (`...`) | Plugin source, locales and prebuilt `dist/` bundle in `apps/decky/` (see [apps/decky/README.md](../apps/decky/README.md)) |
| **CLI** | `bc250-control-center-cli` | Command parser and non-graphical operations in `apps/cli/cli.py` |

### Running from a checkout

```bash
# Desktop (PyQt6)
bash tools/dev/run.sh

# Terminal (TUI)
tools/entrypoints/bc250-control-center-tui
tools/entrypoints/bc250-control-center-tui --page gpu --theme mono

# Headless CLI
tools/entrypoints/bc250-control-center-cli --help
```

To run the web backend locally against the checked-out code, use `tools/entrypoints/bc250-control-center web setup` (or open **Remote access** from Desktop/TUI).

## Packaging and releases

The builder scripts under `packaging/` create reviewable artifacts only; they never install packages, modify the host, publish releases, or invoke hardware helpers.

- `packaging/build-tarball.sh [output-dir]` — deterministic source archive.
- `packaging/build-local-pkg.sh [output-dir]` — Arch-compatible local package.
- `packaging/rpm/build-rpm.sh [output-dir]` — single `x86_64` RPM for Fedora, Nobara, and Bazzite/Fedora Atomic.
- `packaging/deb/build-deb.sh [output-dir]` — Ubuntu/Debian `amd64` package.
- `packaging/build-release.sh [output-dir]` — builds all four into `dist/<version>/` and writes `SHA256SUMS.txt`. Without `dpkg-deb`, it runs only that step in a local `debian:trixie` Podman image.

### Publishing a release

1. Bump `packaging/VERSION`, `apps/decky/package.json`, and add a `<release>` entry to the AppStream metainfo (the builders reject mismatches).
2. Optionally draft the GitHub release `v<version>` with its notes. Leave it as a draft until the workflow attaches the packages.
3. Push `main`, then create and push the tag: `git tag v<version> && git push origin v<version>`. `.github/workflows/release.yml` validates the tag against `VERSION`, runs `packaging/build-release.sh` in an Arch container, and attaches all packages plus `SHA256SUMS.txt`.
4. The in-app update notice reads the latest published release, so it only appears once the packages are attached.
5. Run `bash packaging/arch/aur/publish-aur.sh` to prepare the AUR update for `bc250-control-center-git` (pass `--push` to publish; requires an SSH key registered on AUR).

To build the same artifacts locally on Arch, install `rpm-tools`, `dpkg`, `zstd`, and `python`, then run `bash packaging/build-release.sh`.

## Running tests

### Python suites

Install the dev dependencies from `tools/dev/requirements-dev.txt` (or use a virtualenv with `pytest`, `pytest-qt`, `quickjs`, and `cheroot`). Pass `-o addopts=""` if `pytest-cov` is not installed:

```bash
# Targeted check while iterating
QT_QPA_PLATFORM=offscreen PYTHONPATH=sdk:. pytest -o addopts="" -p no:cacheprovider \
  tests/quick_access tests/desktop/i18n tests/packaging tests/web/test_boot_options_consistency.py

# Full suite (same entry point as CI)
QT_QPA_PLATFORM=offscreen PYTHONPATH=sdk:. python3 -m pytest -q
```

### Rust daemon

```bash
cargo test --manifest-path daemon/Cargo.toml
```

### Installation source, offline helpers, and contract validation

```bash
bash tools/qa/validate-install-source.sh
(
  set -e
  stage="$(mktemp -d)"
  trap 'rm -rf -- "$stage"' EXIT
  bash packaging/stage-package-root.sh "$stage"
  bash tools/qa/check-core-unlock-offline.sh "$stage"
)
PYTHONPATH=sdk:. python3 tools/dev/generate_contract.py --check
```

### Compile sensor modules against installed headers

Run as a regular user with Git, make, kmod, matching kernel headers and the compiler used by each kernel. The following check reads local Git objects from a directory organized as `github.com/owner/project`. It needs the reviewed commits of `Fred78290/nct6687d`, `Hexxeh/bc250-vrm-dkms` and `Hexxeh/bc250-memory-dkms`. In a shallow clone, fetch any missing revision from the corresponding upstream first. The pins are in `sdk/bc250cc/infrastructure/steam/external_tools/catalog.py`.

```bash
PYTHONPATH=sdk:. python3 tools/qa/check-sensor-builds.py "$HOME/Documentos/BC250-Upstream" /usr/lib/modules/*/build
```

The check uses temporary build directories, applies the sensor patches and checks each module's vermagic against the header release. It does not install or load modules. Validate DKMS transactions, Secure Boot, SELinux and live readings on the target system separately.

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

The Decky plugin commits `apps/decky/dist/index.js` and `apps/decky/dist/index.js.map` so installs do not require Node. When you change the panel source or regenerate `src/generated/error_catalog.json`, rebuild the bundle from `apps/decky/` with `pnpm install --frozen-lockfile` and `pnpm run build`.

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

## See also

- [ARCHITECTURE.md](ARCHITECTURE.md) — module boundaries and runtime data flow
- [SECURITY.md](SECURITY.md) — privilege separation, Polkit, and trust model
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) — upstream projects, licenses, and pinned revisions
- [USER_GUIDE.md](USER_GUIDE.md) — end-user setup and troubleshooting
