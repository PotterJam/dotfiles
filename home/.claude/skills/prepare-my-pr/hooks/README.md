# Hook setup

Copy `require-pr-review.sh` to `.claude/hooks/` in the repo (or `~/.claude/hooks/` for every repo), then add this to `.claude/settings.json` (or `~/.claude/settings.json`):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/require-pr-review.sh" }
        ]
      }
    ]
  }
}
```

Use `~/.claude/hooks/require-pr-review.sh` as the command if you put it in your home directory.

How it works: when Claude runs `gh pr create`, the hook checks for `.git/pr-review/<HEAD sha>`. If it's missing, the command is blocked and Claude is told to run the review loop. The skill writes that file when the loop finishes. New commits change HEAD, so they need another review.

Needs `jq` or `python3`. To skip it once, start Claude Code with `PR_REVIEW_SKIP=1`.

It only catches PRs Claude opens. PRs you open yourself from the terminal or GitHub aren't affected.
