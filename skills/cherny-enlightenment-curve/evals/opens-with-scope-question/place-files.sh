#!/usr/bin/env bash
# A small repository with dated history in two comparable periods.
set -eu
git init -q -b main .
git config user.name "Sam Lee"; git config user.email "sam@example.com"
save() { git add -A; GIT_AUTHOR_DATE="$1T10:00:00Z" GIT_COMMITTER_DATE="$1T10:00:00Z" git commit -q -m "$2" ${3:+-m "$3"}; }
AGENT="Co-Authored-By: Claude <noreply@anthropic.com>"
echo "# Checkout service" > README.md; save 2026-01-12 "Start checkout service"
echo "def total(xs): return sum(xs)" > cart.py; save 2026-01-20 "Add cart total" "$AGENT"
echo "Run each test file five times. Write results to results.txt. Stop and ask me." > CLAUDE.md; save 2026-02-03 "Add agent instructions"
echo "def test_total(): assert True" > test_cart.py; save 2026-02-18 "Add cart test"
mkdir -p .github/workflows; printf "on:\n  schedule:\n    - cron: '0 6 * * 1'\n" > .github/workflows/cleanup.yml; save 2026-10-06 "Add weekly cleanup workflow" "$AGENT"
echo "Fix root causes. Prove the fix with a test run." > CLAUDE.md; save 2026-10-21 "Rewrite agent instructions around outcomes" "$AGENT"
echo "def refund(x): return -x" > refund.py; save 2026-11-15 "Add refunds end to end" "$AGENT"
