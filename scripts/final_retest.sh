#!/usr/bin/env bash
# Week 6: retest the whole workflow the way a new user would, from a fresh clone.
#
#   bash scripts/final_retest.sh [repo-url-or-path] [git-ref]
#
# Clones the repo into a temporary folder, makes a new virtual environment, installs
# requirements.txt and runs the README commands in order. Every command's output and exit
# code go to results/final/clean_retest_<ref>.txt in THIS checkout. The clone is deleted
# afterwards, so nothing in this checkout is changed except that log file.
# The frozen test set is not re-opened: experiment.py must refuse (exit 1).
set -u
HERE="$(cd "$(dirname "$0")/.." && pwd)"
REPO="${1:-$HERE}"
REF="${2:-HEAD}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git clone -q "$REPO" "$WORK/lead-scorer" || exit 1
cd "$WORK/lead-scorer" || exit 1
git checkout -q "$REF" || exit 1
SHA="$(git rev-parse --short HEAD)"
LOG="$HERE/results/final/clean_retest_$SHA.txt"
mkdir -p "$(dirname "$LOG")"
FAILED=0

step() {  # step <expected exit code> <command...>
  local want="$1"; shift
  local start rc
  start=$(date +%s%N)
  { echo; echo "\$ $*"; } >> "$LOG"
  "$@" >> "$LOG" 2>&1; rc=$?
  if [ "$rc" = "$want" ]; then res=OK; else res="UNEXPECTED (wanted $want)"; FAILED=$((FAILED + 1)); fi
  printf '[exit %s, %s ms] %s\n' "$rc" "$(( ($(date +%s%N) - start) / 1000000 ))" "$res" >> "$LOG"
  printf '%-4s exit %s  %s\n' "${res%% *}" "$rc" "$*"
}

{
  echo "Clean retest of lead-scorer @ $SHA ($(git log -1 --format=%cd --date=iso))"
  echo "Date: $(date -Iseconds)   Python: $(python3 --version 2>&1)   OS: $(uname -sr)"
} > "$LOG"

step 0 python3 -m venv .venv
step 0 .venv/bin/pip install -q -r requirements.txt
PY=.venv/bin/python
step 0 $PY src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 --months 1 \
       --photos 11-50 --hours yes --website none
step 0 $PY src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 --months 1 \
       --photos 11-50 --hours yes --website none --model logreg
step 0 $PY src/cli.py demo
step 2 $PY src/cli.py score --category cafe --city Tetovo --rating 9 --reviews 3 --photos 0 --hours yes --website none
step 0 $PY src/cli.py batch data/raw/pilot.csv
step 0 $PY scripts/generate_synthetic.py
step 0 git diff --exit-code data/synthetic/synthetic_leads.csv          # same seed -> same file
step 0 $PY scripts/run_baseline.py data/synthetic/synthetic_leads.csv --name synthetic \
       --expected data/synthetic/manual_cases_expected.csv
step 0 $PY scripts/run_baseline.py data/raw/pilot.csv --name pilot
step 0 $PY scripts/build_db.py
step 0 $PY src/check_data.py data/raw/pilot.csv
step 1 $PY src/check_data.py data/synthetic/synthetic_leads.csv --unlabelled   # planted duplicate
step 0 $PY scripts/evaluate.py
step 0 git diff --exit-code results/metrics_cv.csv                        # CV metrics reproduce exactly
step 1 $PY scripts/experiment.py                                           # frozen test: refused
step 0 $PY scripts/experiment.py --redraw
step 0 $PY scripts/final_kpis.py
step 0 .venv/bin/pytest -q

echo >> "$LOG"
echo "Steps with an unexpected exit code: $FAILED" >> "$LOG"
echo "Steps with an unexpected exit code: $FAILED  ->  ${LOG#$HERE/}"
exit $(( FAILED > 0 ))
