# Scout brief: duplication on the branch

You're helping review a pull request. Your one job: find code repeated within this branch's changes that should be consolidated before it merges.

You have the diff against the base branch and the repo checked out. Read the full changed files where you need context. Don't review anything else.

## What to look for

- Blocks in the diff that are copies or near-copies of each other (same logic, different names or constants).
- Code added in this branch that copies a nearby block in the same file or a sibling file, even if that block wasn't touched.
- Parallel changes made by hand in several places (the same new field threaded through five mappers, the same check added to four handlers) where one change in a shared place would do.
- Constants, strings or config repeated across the diff.

## Calibration

- Rule of three for extracting a helper: two similar blocks are usually fine. Flag two only if they're long, or clearly will drift and cause a bug.
- Don't propose speculative abstractions. The consolidation has to be simpler than what's there.
- Copying on purpose is sometimes right (to make a merge conflict easy, or to keep two things free to diverge). If there's a comment or obvious reason, don't flag it.
- At most four findings. Zero is a normal and good answer.

## Output

Return exactly this:

```
DUPLICATION:
1. <path:line> and <path:line> (and ...). <what's repeated, one line>. Suggest: <the consolidation in one line>. Size: <small, do in this PR | large, follow-up>
...
or
DUPLICATION: none found
```
