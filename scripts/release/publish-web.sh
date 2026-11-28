#!/usr/bin/env bash
# Sube a la versión «web-builds» la web que anota frontends/web/web-build.json en un tag (HEAD si no se da).
# Sin ella, quien clone el repositorio en ese tag no puede instalar la web.
# Uso: scripts/release/publish-web.sh [tag]   (necesita gh con sesión iniciada)
# Lee la anotación guardada en git, no la copia de trabajo: volver a empaquetar
# la reescribe y publicaría otro archivo sin arreglar el tag.
set -euo pipefail
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../.."
ref="${1:-HEAD}"
pin="$(git show "$ref:frontends/web/web-build.json")"
url="$(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["url"])' "$pin")"
sha="$(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["sha256"])' "$pin")"
name="${url##*/}"
file="dist/$name"
[ -f "$file" ] || { echo "Falta $file, el archivo que $ref anota. Solo lo tiene la copia donde se empaquetó." >&2; exit 1; }
[ "$(sha256sum "$file" | cut -d' ' -f1)" = "$sha" ] || { echo "$file no coincide con la huella que $ref anota." >&2; exit 1; }
if gh release view web-builds --json assets --jq '.assets[].name' 2>/dev/null | grep -qx "$name"; then
  check_dir="$(mktemp -d)"
  trap 'rm -rf -- "$check_dir"' EXIT
  gh release download web-builds --pattern "$name" --dir "$check_dir"
  echo "$sha  $check_dir/$name" | sha256sum --check --status
  echo "Ya está publicada: $name"
  exit 0
fi
gh release view web-builds >/dev/null 2>&1 || gh release create web-builds --prerelease \
  --title "Web builds" --notes "Built web interface for each version; frontends/web/web-build.json names the right one."
gh release upload web-builds "$file"
echo "Publicada: $name"
