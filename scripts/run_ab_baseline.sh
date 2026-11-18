#!/usr/bin/env bash
# A/B baseline: no-skill arm then skill arm, sequential, one worker, health-gated.
set -euo pipefail
cd "$(dirname "$0")/.."

.venv/bin/python scripts/health_gate.py
.venv/bin/python scripts/run_eval.py --arm none --ids-from split:train:20 --out runs/ab_baseline/none -w 1
.venv/bin/python scripts/run_eval.py --arm skill --ids-from split:train:20 --out runs/ab_baseline/skill -w 1
