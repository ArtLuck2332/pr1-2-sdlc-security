#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -s reports/baseline-bandit.json && -s reports/baseline-zap.json ]] || { echo 'Collect baseline first'; exit 2; }
cp patches/app.fixed.py src/app.py
printf 'Applied: SHA-256, explicit validation, security headers, reduced server banner\n'
