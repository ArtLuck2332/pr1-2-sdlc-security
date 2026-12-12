#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
phase=${1:-}
case "$phase" in baseline|fixed) ;; *) echo 'Usage: bash scripts/run_phase.sh baseline|fixed'; exit 2;; esac
if [[ "$phase" == fixed ]]; then
  cmp -s src/app.py patches/app.fixed.py || { echo 'Apply fixes first'; exit 2; }
else
  if cmp -s src/app.py patches/app.fixed.py; then echo 'Already fixed; baseline must be collected before applying fixes'; exit 2; fi
fi
mkdir -p reports
if [[ ! -x .venv/bin/python ]]; then python3 -m venv .venv; fi
.venv/bin/python -m pip install -q -r requirements-dev.txt
.venv/bin/python -m bandit --version
LAB_PHASE="$phase" .venv/bin/python -m unittest discover -s tests -v 2>&1 | tee "reports/$phase-tests.txt"
set +e
.venv/bin/python -m bandit -r src -f json -o "reports/$phase-bandit.json"
code=$?
set -e
[[ $code == 0 || $code == 1 ]] || exit "$code"
.venv/bin/python -c 'import json,sys; d=json.load(open(sys.argv[1])); assert not d["errors"]' "reports/$phase-bandit.json"
if [[ "$phase" == fixed && $code != 0 ]]; then echo 'Fixed SAST found issues'; exit 1; fi
# Dedicated ephemeral local service. Fail rather than scan an unrelated listener.
if ! .venv/bin/python -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",8092)); s.close()'; then echo 'Port 8092 busy; stop the conflicting service'; exit 1; fi
.venv/bin/python -m src.app --port 8092 > "reports/$phase-server.log" 2>&1 &
pid=$!
tmp=$(mktemp -d)
trap 'kill "$pid" 2>/dev/null || true; rm -rf "$tmp"' EXIT
chmod 777 "$tmp"
for i in {1..20}; do kill -0 "$pid" || exit 1; if curl -fsS http://127.0.0.1:8092/health >/dev/null; then break; fi; sleep 1; done
curl -fsS http://127.0.0.1:8092/health
printf '\n'
set +e
sudo docker run --rm --network host -v "$tmp:/zap/wrk:rw" ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://127.0.0.1:8092 -m 1 -J zap.json -r zap.html 2>&1 | tee "reports/$phase-zap-console.txt"
code=${PIPESTATUS[0]}
set -e
if [[ $code -gt 2 || ! -s "$tmp/zap.json" ]]; then echo "ZAP failed: exit $code"; exit 1; fi
cp "$tmp/zap.json" "reports/$phase-zap.json"
if [[ -s "$tmp/zap.html" ]]; then cp "$tmp/zap.html" "reports/$phase-zap.html"; fi
.venv/bin/python -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d.get("site"), "Empty ZAP site list"' "reports/$phase-zap.json"
printf 'ZAP exit=%s\n' "$code" | tee "reports/$phase-zap-status.txt"
.venv/bin/python scripts/summary.py "$phase" | tee "reports/$phase-summary.txt"
