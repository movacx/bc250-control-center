#!/usr/bin/env bash
# Compila la web (Kotlin Multiplataforma, WebAssembly) y la deja lista en apps/web/dist.
set -euo pipefail
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../apps/web/app"
./gradlew --no-configuration-cache :webApp:wasmJsBrowserDistribution "$@"
python3 ../../../tools/development/publicar_web.py
