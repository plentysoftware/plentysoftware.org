#!/usr/bin/env bash
# Builds the whole site into public/ and checks it. Used by the Deploy and Preview workflows, and by hand:
#   tools/build.sh ../plenty-fdroid ../plenty-core
# Each app's newest version comes from the F-Droid repos' indexes, fetched here, so a release updates the site by itself.
set -euo pipefail
cd "$(dirname "$0")/.."
FDROID="${1:-plenty-fdroid}"; CORE="${2:-plenty-core}"
IDX="$(mktemp -d)"
# Plenty Apps must answer (every app page's version comes from it); the three single-app repos fall back to the
# version written in tools/content.py if their index can't be fetched this time.
curl -fsSL --retry 3 https://apps.plentysoftware.org/repo/index-v1.json -o "$IDX/idx-apps.json"
for r in restock littlejoey refuel; do
  curl -fsSL --retry 3 "https://$r.plentysoftware.org/repo/index-v1.json" -o "$IDX/idx-$r.json" || { rm -f "$IDX/idx-$r.json"; echo "::warning::No index from $r.plentysoftware.org this time"; }
done
python3 tools/build_site.py --fdroid "$FDROID" --core "$CORE" --index-dir "$IDX"
python3 tools/check_site.py public
