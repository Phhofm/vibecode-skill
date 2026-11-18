#!/usr/bin/env bash
# Smoke tier: skill-arm regression check on 5 frozen stratified val instances
# (django, sympy, sphinx, matplotlib, scikit-learn — first val-list hit per family).
# Read results.jsonl per-instance against the stored baseline (same instances,
# same -w): behavior/adherence signal, NOT a score. Release gates use val-20 both arms.
# Usage: SMOKE_OUT=runs/smoke5/baseline-w1 scripts/run_smoke.sh -w 1
set -euo pipefail
cd "$(dirname "$0")/.."

SMOKE_OUT="${SMOKE_OUT:-runs/smoke5/run-$(date +%Y%m%d-%H%M%S)}"

.venv/bin/python scripts/health_gate.py
exec .venv/bin/python scripts/run_eval.py --arm skill \
  --ids-from "django__django-16502,sympy__sympy-23262,sphinx-doc__sphinx-7748,matplotlib__matplotlib-24026,scikit-learn__scikit-learn-13496" \
  --out "$SMOKE_OUT" "$@"
