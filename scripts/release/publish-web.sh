#!/usr/bin/env bash
# Sube a la versión «web-builds» la web que anota frontends/web/web-build.json.
# Sin ella, quien clone el repositorio en esa versión no puede instalar la web.
# Uso: scripts/release/publish-web.sh   (necesita gh con sesión iniciada)
set -euo pipefail
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../.."
url="$(python3 -c 'import json; print(json.load(open("frontends/web/web-build.json"))["url"])')"
sha="$(python3 -c 'import json; print(json.load(open("frontends/web/web-build.json"))["sha256"])')"
name="${url##*/}"
file="dist/$name"
[ -f "$file" ] || { echo "Falta $file: compila con scripts/development/build-web.sh y empaqueta con scripts/development/empaquetar_web.py" >&2; exit 1; }
[ "$(sha256sum "$file" | cut -d' ' -f1)" = "$sha" ] || { echo "$file no coincide con la huella anotada en web-build.json." >&2; exit 1; }
if gh release view web-builds --json assets --jq '.assets[].name' 2>/dev/null | grep -qx "$name"; then
  echo "Ya está publicada: $name"
  exit 0
fi
gh release view web-builds >/dev/null 2>&1 || gh release create web-builds --prerelease \
  --title "Web builds" --notes "Built web interface for each version; frontends/web/web-build.json names the right one."
gh release upload web-builds "$file"
echo "Publicada: $name"
