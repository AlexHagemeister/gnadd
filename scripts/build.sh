#!/usr/bin/env bash
# Copy the canonical script (bin/gnadd) into the gnadd skill as gnadd.sh, so
# an installed skill is self-contained wherever the skills CLI copies it.
# bin/gnadd is the single source of truth: never edit the copy. test/run.sh
# fails if it drifts.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

cp bin/gnadd skills/gnadd/gnadd.sh
chmod +x skills/gnadd/gnadd.sh

echo "Synced bin/gnadd into skills/gnadd/gnadd.sh"
