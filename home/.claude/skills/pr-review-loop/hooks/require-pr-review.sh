#!/usr/bin/env bash
# Claude Code PreToolUse hook (matcher: Bash).
# Blocks `gh pr create` until the pr-review-loop skill has run for the current HEAD.
# Escape hatch: PR_REVIEW_SKIP=1 in the environment Claude Code was started from.

set -euo pipefail

input="$(cat)"
if command -v jq >/dev/null; then
  cmd="$(printf '%s' "$input" | jq -r '.tool_input.command // empty')"
elif command -v python3 >/dev/null; then
  cmd="$(printf '%s' "$input" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))')"
else
  echo "require-pr-review: needs jq or python3, skipping check" >&2
  exit 0
fi

# Only care about opening a PR.
if ! printf '%s' "$cmd" | grep -qE '(^|[;&|[:space:]])gh[[:space:]]+pr[[:space:]]+create\b'; then
  exit 0
fi

if [[ "${PR_REVIEW_SKIP:-}" == "1" ]]; then
  exit 0
fi

git_dir="$(git rev-parse --git-dir 2>/dev/null)" || exit 0
head="$(git rev-parse HEAD 2>/dev/null)" || exit 0

if [[ -f "$git_dir/pr-review/$head" ]]; then
  exit 0
fi

cat >&2 << MSG
PR review required: the pr-review-loop skill hasn't run for this commit ($head).
Run the pr-review-loop skill on this branch first, then try opening the PR again.
MSG
exit 2
