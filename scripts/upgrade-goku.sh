#!/usr/bin/env bash
# Pin a tested Goku commit; leave the manifest change for review.
set -euo pipefail
cd "$(dirname "$0")/.."
sha="${1:-}"
if [[ ! "$sha" =~ ^[0-9a-f]{40}$ ]]; then
  echo "Usage: bash scripts/upgrade-goku.sh <40-character Goku commit SHA>" >&2
  exit 2
fi
zig_bin="${ZIG:-zig}"
backup="$(mktemp)"
cp build.zig.zon "$backup"
ok=0
restore() {
  if [ "$ok" -ne 1 ]; then cp "$backup" build.zig.zon; fi
  rm -f "$backup"
}
trap restore EXIT
"$zig_bin" fetch --save=goku "https://github.com/protimroy/goku/archive/$sha.tar.gz"
python3 scripts/check-publishing.py --zig "$zig_bin" --expect-markdown-tables
"$zig_bin" build site
ok=1
git diff -- build.zig.zon
echo "Candidate pin validated statically. Browser-check before committing and deploying."
