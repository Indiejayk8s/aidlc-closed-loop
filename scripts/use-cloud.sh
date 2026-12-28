#!/usr/bin/env bash
# Installs a cloud add-on: copies clouds/<name>/files over the repository, then syncs the
# shared context. It replaces context/technical-environment.md and context/operations.md, so
# run it before editing them. Review the changes and commit them.
# Usage: scripts/use-cloud.sh <name>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
available() { ls "$ROOT/clouds" | grep -v '\.md$' | tr '\n' ' '; }
NAME="${1:?cloud name. Available: $(available)}"
SOURCE="$ROOT/clouds/$NAME/files"
[[ "$NAME" =~ ^[a-z0-9-]+$ ]] && [ -d "$SOURCE" ] || { echo "No cloud add-on '$NAME'. Available: $(available)" >&2; exit 1; }
cp -R "$SOURCE/." "$ROOT/"
python3 "$ROOT/scripts/context_sync.py"
echo "Installed the $NAME add-on. Next: docs/cloud-runbook.md. Review with git status, then commit."
