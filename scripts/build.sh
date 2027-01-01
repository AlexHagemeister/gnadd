#!/usr/bin/env bash
# Copy the canonical script (bin/gnadd, as gnadd.sh) and the guide (GNADD.md)
# into the gnadd skill, so an installed skill is self-contained wherever the
# skills CLI copies it, and no step has to fetch anything. The originals are
# the single source of truth: never edit the copies. test/run.sh fails if
# they drift.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

cp bin/gnadd skills/gnadd/gnadd.sh
chmod +x skills/gnadd/gnadd.sh
cp GNADD.md skills/gnadd/GNADD.md

echo "Synced bin/gnadd and GNADD.md into skills/gnadd/"
