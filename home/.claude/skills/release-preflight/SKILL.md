---
name: release-preflight
description: Before a PR goes up, answer the production questions about the diff the way a careful senior reviewer would ask them, by reading the code rather than asserting. Covers how often the changed code runs and for whom, what must never fail a user's operation, version skew between old and new frontend, backend, queue messages and stored data during a release or rollback, existing behaviour changed by accident, and what the tests actually prove. Fixes what it can and writes honest answers for the PR template's testing, release and version sections. Use this whenever a change is about to become a PR, whenever James says "preflight this", "is this safe to release", "what happens on rollback", "is this version safe", "what's the blast radius", or asks for the release sections of a description to be filled in, and whenever a diff touches an endpoint's shape, a DTO, a queue message, a migration, stored JSON, or code on a hot path, even if nobody asked for a safety check.
---

# Release preflight

## Why this exists

An agent can write a correct change that breaks production, because correctness in the diff is not the same as safety in a release. The questions that catch this are the ones a good reviewer presses hardest, and they are the ones a PR description most often answers with a reflexive "yes". The kind of thing they ask:

> "We're changing this endpoint from a single object to an array. Won't that break anyone who doesn't refresh the frontend?"
> "If the main operation fails we definitely want to throw. But if this analytics parse fails we don't want to fail someone's operation."
> "We'll have to be careful releasing this. If we roll back, the old code won't be able to read the new format?"
> "Since it's pre-existing code I'd lean towards keeping how it worked, just in case."

This skill makes the author (usually an agent) answer them with evidence before a human has to ask. It is not a general code review. `pr-review-loop` does that, and `pr-description` writes the description. This produces the facts those two need.

## The rule that matters most

Every answer is either **checked** (you read the code, ran the test, or queried the data, and can say where) or **assumed** (you could not check, and you say so). Never write an answer that sounds checked when it was assumed. "Version safe: yes" with nothing behind it is worse than "not checked: I couldn't find the consumer of this message", because the second one tells the reviewer where to look.

## Inputs

1. The diff against the base branch (`git diff origin/<base>...HEAD`, where the base is the repo's default branch; check it, don't assume main).
2. The task it came from, if available. It tells you which behaviour changes were intended.
3. Access to the repo to trace callers and consumers. Most of this skill is reading code outside the diff.
4. Optional: tracing or analytics data for how often something runs. Use it when the answer changes the verdict; otherwise reason from call sites.

## The pass

Work through the five questions. `references/checks.md` has what to look for in each, the patterns that fix each problem, and the usual release mechanics. Read it before the first run in a session.

### 1. Where does this run, and how often?

For each changed code path, trace upward until you reach something a user or a schedule triggers: a controller action, a queue consumer, a scheduled job, a pipeline step. Name it. "Every request to the search page", "every background sync", "once per CI run", "when an admin opens the audit page" are the kind of answer wanted.

Then say who is hurt if it throws: the user's operation in progress, a background job that will retry, or nobody.

### 2. What must never fail, and what must fail loudly?

Classify each new thing that can throw (external call, process, parse, deserialise, file or network IO, new non-null assumption):

- **Core to the operation.** If it is broken the user's operation should fail, visibly. Do not swallow it.
- **Incidental.** Analytics, logging, metrics, enrichment, a nice-to-have in the UI. It must not be able to fail the operation it is attached to. Catch narrowly around the incidental call only, log with the exception, carry on.

Check the unhappy path in the diff as written: code in a `finally` that dereferences something set in the `try`; a null from a failed step flowing into the next; an exception that replaces the original one. State what happens when the first new line throws.

### 3. Is every version pair safe?

During a release the backend usually goes out first, so for a while the old frontend talks to the new backend. During a rollback it is the other way round. Queued messages and stored data outlive both.

List every **contract** the diff touches, then check each pair. A contract is anything one process writes and another reads:

| Contract | Pairs to check |
| --- | --- |
| HTTP endpoint (route, verb, request or response shape, status codes) | old frontend → new backend; new frontend → old backend |
| Queue message or anything serialised between services | old message → new consumer; new message → old consumer |
| Database schema | new schema with old code; old schema with new code if the migration runs later |
| Stored serialised data (JSON columns, blobs, cached values) | old data read by new code; new data read by old code after rollback; long-running jobs still writing the old shape |
| Browser-held state (local storage, cookies, URL formats, cached bundles) | old state read by new frontend |
| Config, feature flags, environment variables | code deployed before the config exists; flag off |
| Agent tools or other non-UI callers of a changed service method | the tool path gets the same checks as the UI path |

If a pair breaks, the default fix is the safe one: leave the old thing unchanged, add the new one beside it, and remove the old one in a follow-up PR once every version in play understands the new one. Do that, or split the PR, rather than documenting the breakage. Only if neither is practical, say exactly what else must happen (deploy in isolation, ordering, a flag) and put it in the description.

### 4. Did any existing behaviour change that the task did not ask for?

Read the diff for changes to things that already existed: a default, a condition, an ordering, an error that was thrown and is now swallowed (or the reverse), a null that was tolerated and now is not, a test whose expected value changed, a test that was deleted or loosened. For each, decide whether the task asked for it.

- Asked for: fine, and say so in the description.
- Not asked for: revert it, or move it to its own PR, or surface it as a decision for the human. Do not leave it riding along.

For code being removed or "simplified", check why it was there before trusting that it is dead: `git log -L` or `git log -S` for the lines, and the PR that added them. If the history gives a reason, the removal needs to address it. If you cannot tell, say so.

Code that is about to be deleted anyway should be left completely alone until it is.

### 5. What do the tests prove?

For each new or changed test, write one line: what would have to break for this test to fail? Then compare against questions 1 to 4.

- Is there a test for the unhappy path identified in question 2?
- For anything serialised and stored or queued: is there a test that deserialises a frozen string of the existing format, so a later change cannot silently break old data?
- Is the interesting logic (a parser, a mapping, a decision) tested directly with real captured input, or only through mocks that restate the implementation?
- Did any test only pass because it asserts what the code does rather than what it should do?
- Don't write or ask for tests of OTel or other telemetry, and cut any the branch adds.

If a gap matters, write the test. A finding about a missing test is best answered by the test.

## Output

Fix what you can first. Then report, briefly:

```
## Preflight: <branch or PR title>

**Runs:** <where and how often, one or two lines>
**Verdict:** safe to release as is | safe now, after the fixes made in this pass | not safe as is: fixes listed below are not yet applied | needs a decision

### Fixed in this pass
- <one line each, with the commit or file>

### To fix before it goes up
- <only when you could not or should not make the change yourself: what breaks, for whom, and the fix>

### Needs a decision
- <the question, the options, what you would do>

### Not checked
- <what, and why not>

### For the PR description
**Which automated tests cover this change?** <what each proves, and what is not covered>
**Can this be released by deploying only this code?** <yes, or what else>
**Is this PR compatible with different versions of the app?** <each contract and pair, one line each; or "no contracts touched" with what you looked at>
```

The description answers must be true of the code that will actually be pushed. If fixes are still outstanding, write the answers for the diff as it stands and note what they become once the fixes land. Never hand over a "yes" that depends on work nobody has done yet.

If you are working from a pasted diff with no repo, say so at the top of "Not checked", do the pass on what you can see, and list the callers and consumers you would have traced.

Keep it short. A change that touches no contracts and adds nothing that can throw gets a five-line report. Do not pad the list to look thorough: an honest "nothing here" is the result most of the time, and inflating it teaches people to skim.

Hand the description text to `pr-description` for voice, or paste it into the existing draft. Leave posting or editing a PR to the human unless asked.

## Judgement

- **Proportion.** A one-line copy change does not need a contract table. Decide in the first minute whether the diff touches anything in questions 2 and 3; if not, say so and stop.
- **Bounded risk is acceptable if named.** "I'm happy with the risk; the worst that happens is users can't download the export until we release again." If the worst case is small and short-lived, say what it is and let the human accept it. Do not block on it and do not hide it.
- **Usage decides.** "Nobody is using it yet" changes what is safe. If a query can settle it, run the query.
- **Do not widen the PR to fix old problems.** If preflight finds something unsafe that predates the diff, report it as a follow-up.
