#!/usr/bin/env bash
# Checks for the AWS add-on. Run by scripts/ci-cloud.sh in CI.
set -euo pipefail
pip install --quiet pytest cfn-lint
pytest -q -p no:cacheprovider ops/feedback
find infra -name '*.yaml' -print0 | xargs -0 cfn-lint
if [ -f infra/app/template.yaml ]; then
  command -v sam >/dev/null || pip install --quiet aws-sam-cli
  sam build --template-file infra/app/template.yaml
fi
