#!/bin/bash
# Hygiene check for the AlphaEvolve verification evidence bundle
# (submission-trust-checklist.md gate 3: "a naive grep by a reviewer must
# come back clean").
#
# Scans the three copied checker/converter source files (not this script,
# not the witness data, not the log/results text) for common red flags:
#   - the usual formal-proof escape hatches (sorry/admit/axiom/native_decide)
#     -- N/A to a pure-Python bundle, checked anyway for uniformity with
#     this repo's other submission bundles
#   - unsafe dynamic execution (eval/exec)
#   - network imports -- these checkers must run fully offline against the
#     local witness files, never touch the network themselves
#   - hardcoded absolute paths from the producing machine -- a real
#     reviewer-portability gap this run's own prep work flagged elsewhere
#     (notes/theorem-49-submission-note.md: "both referees' own
#     verification scripts hard-code absolute output paths")
#   - stub/placeholder markers
#
# A clean bundle prints "occurrences: 0" for every check. Exit 0 iff clean.
set -u
cd "$(dirname "$0")"

CODE_FILES="code/convert_alphaevolve.py code/verify_witness.py code/independent_checker/checker.py"
total=0

echo "=== Hygiene check: staging/alphaevolve-post ==="
echo "files scanned:"
for f in $CODE_FILES; do echo "  $f"; done
echo

echo "-- escape-hatch tokens (sorry/admit/axiom/native_decide) --"
n=$(grep -ohiE '\b(sorry|admit|axiom|native_decide)\b' $CODE_FILES | wc -l | tr -d ' ')
echo "occurrences: $n"
total=$((total + n))

echo
echo "-- unsafe dynamic execution (eval(/exec() --"
n=$(grep -ohE '\b(eval|exec)\s*\(' $CODE_FILES | wc -l | tr -d ' ')
echo "occurrences: $n"
total=$((total + n))

echo
echo "-- network imports (checkers must run fully offline on local files) --"
n=$(grep -ohE '^[[:space:]]*(import|from)[[:space:]]+(urllib|requests|socket|http\.client|httpx)\b' $CODE_FILES | wc -l | tr -d ' ')
echo "occurrences: $n"
total=$((total + n))

echo
echo "-- hardcoded absolute paths from the producing machine (/Users, /home) --"
n=$(grep -ohE '(/Users/[A-Za-z0-9_.-]+|/home/[A-Za-z0-9_.-]+)' $CODE_FILES | wc -l | tr -d ' ')
echo "occurrences: $n"
total=$((total + n))

echo
echo "-- stub/placeholder markers (TODO/FIXME/not implemented) --"
n=$(grep -ohiE '\b(TODO|FIXME|not implemented)\b' $CODE_FILES | wc -l | tr -d ' ')
echo "occurrences: $n"
total=$((total + n))

echo
if [ "$total" -eq 0 ]; then
    echo "=== HYGIENE CLEAN: 0 occurrences of the usual escape hatches across $(echo $CODE_FILES | wc -w | tr -d ' ') files ==="
    exit 0
else
    echo "=== HYGIENE FAILED: $total total occurrences found -- see above ==="
    exit 1
fi
