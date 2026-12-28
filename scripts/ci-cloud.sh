#!/usr/bin/env bash
# Runs the checks of every cloud add-on, and of the one installed at the repository root.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
for dir in "$ROOT"/clouds/*/files "$ROOT"; do
  [ -f "$dir/scripts/cloud-checks.sh" ] || continue
  echo "== ${dir#"$ROOT"}/scripts/cloud-checks.sh"
  (cd "$dir" && bash scripts/cloud-checks.sh)
done
