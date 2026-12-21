---
name: review-teammate-pr
description: "Reviews a GitHub PR read-only and explains what to approve, question or change. Use for 'review PR 123', 'should I approve this?', a teammate's PR, or a second opinion without edits. Use prepare-my-pr for author-side fixes or preparing a PR."
---

# Review a teammate's PR

Review without changing the branch, worktree or GitHub. This also applies to the user's own PR when they ask only for a review. Never run the author loop, mark the commit reviewed for its hook, or execute code from the PR.

Read `../prepare-my-pr/references/review-preferences.md` relative to this skill. Use it for intent, engineering judgement, evidence and the private briefing.
If the host versions skill directories, resolve all these references from the active `prepare-my-pr` directory (for example, `../prepare-my-pr@<revision>/`). Read the files directly without running the author workflow.

1. Confirm the repository, PR number, author, actual base and head SHA. Read the description, changed files, diff, checks and existing discussion. Use `gh pr view` and `gh pr diff` with the target repository. Read surrounding code at the reviewed revision, including fork heads, rather than assuming the checkout matches. If a diff is incomplete, inspect the missing files separately or state the coverage gap.
2. Compare the change to the agreed intent. For larger changes use `../prepare-my-pr/references/scout-patterns.md` and `../prepare-my-pr/references/scout-duplication.md` as search guides. Check the evidence yourself. Avoid repeating resolved comments or imposing the user's commit and description conventions on a teammate.
3. Lead with your recommendation and the reason. Give the private briefing, numbered findings and any important verification gaps. Distinguish CI results from the author's claims. If missing evidence prevents a verdict, say what would settle it. Leave the GitHub decision to the user.

## Only when asked to draft or submit

Draft only the points the user chooses. Use the user’s writing style skill for GitHub comments when available. Keep private research notes out of the draft. Use a GitHub suggestion for a self-contained replacement on a commentable line. Show the exact wording and locations privately before creating anything on GitHub.

Submit only after the user explicitly approves the wording and chooses Comment, Approve or Request changes. For a review without comments, confirm the action alone. Recheck the target and head SHA first. If the head changed, review the delta and get fresh approval. Bind the review to the reviewed commit. Never merge or edit the PR as part of reviewing it.
