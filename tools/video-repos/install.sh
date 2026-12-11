#!/usr/bin/env bash
# Shallow-clone (or update) every repo listed in repos.txt into ../../repos/<name>.
# Usage: tools/video-repos/install.sh [dest_dir]
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:-$here/../../repos}"
mkdir -p "$dest"
ok=0; fail=()
while read -r name url; do
  [[ -z "${name:-}" || "$name" == \#* ]] && continue
  if [[ -d "$dest/$name/.git" ]]; then
    echo "== update $name"; git -C "$dest/$name" pull --ff-only --depth 1 -q && ok=$((ok+1)) || fail+=("$name")
  else
    echo "== clone  $name"; git clone --depth 1 -q "$url" "$dest/$name" && ok=$((ok+1)) || fail+=("$name")
  fi
done < "$here/repos.txt"
echo "done: $ok ok, ${#fail[@]} failed ${fail[*]:-}"
