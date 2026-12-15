---
name: "pr-review-loop"
description: 'The one pass to run before a PR goes up. Runs release-preflight and behaviour-tests on the branch first, then hands the change to a fresh reviewer agent that reads it the way a teammate would, fixes what it finds and goes round again until it would approve. The reviewer cares about three things: evals for anything that changes agent or prompt behaviour, tests, and impact on the rest of the system, plus whether the description is short and sounds like James rather than an AI. Use this whenever James is about to open a PR, push a branch for review, wants existing patterns or duplicated code checked before review, says "review this before I put it up", "run the review loop", "would a teammate approve this", "is this PR grim to review", or when a hook says a PR review is required. Also use on an existing PR number when he asks for it to be reviewed and tightened up.'
---

# PR review loop

A PR an agent wrote tends to fail review in a predictable way: the description restates the diff at length and skips the things the reviewer actually wants to know. A teammate's feedback on one of James's PRs put it plainly. The text they cared about was the thinking around evals, the thinking around tests, and the impact on the system. That should have been all the text.

This skill fixes that by getting a second agent, with no stake in the change and none of the authoring conversation in its head, to review it before a human does. The author then answers each finding by changing something or saying why not, and the reviewer looks again. Two or three rounds is normal. The goal is a PR a teammate can approve in a couple of minutes, not a PR that has been argued with until it's long.

This is the single entry point before a PR goes up. It runs `release-preflight` and `behaviour-tests` itself in round 0, so James doesn't have to invoke them separately, and if either has already been asked for on its own it doesn't need running again here. Writing the description is still `pr-description`'s job; read that skill (and `product-doc-style`) for the template and voice.

## Inputs

Gather these before round one:

1. The task: ticket, Slack thread, or prompt the change came from. The reviewer needs it to judge whether behaviour was asked for.
2. The diff against the base branch: `git diff origin/<base>...HEAD` (or `gh pr diff <n>` for an existing PR). Use the real base branch: the repo's default branch (check it, don't assume main).
3. The draft PR title and body, written or updated in round 0.
4. What was actually run: which tests, which evals, with results. Only things that happened in this session or that James told you about. If nothing was run, that's the answer.
5. The release-preflight report from round 0.
6. The branch's commits with their bodies: `git log --reverse --format='%h %s%n%n%b' origin/<base>..HEAD`.

Don't give the reviewer the authoring conversation. Its value is that it sees what a teammate sees: the task, the diff, the description. If something important only exists in the conversation, that's a finding in itself (it should be in the description).

## The loop

### Round 0: preflight and tests

Get the branch into the shape that will actually go up before anyone reviews it, so the scouts and reviewer aren't looking at code that's about to change.

1. **Release preflight.** Read `release-preflight` and its `references/checks.md`, then do its pass on the diff. Make its fixes as commits on the branch. Keep the report: the reviewer gets it verbatim, and its "For the PR description" answers go into the body. Its proportion rule applies here too: a diff that touches no contracts and adds nothing that can throw gets a five-line report, not a contract table.
2. **Behaviour tests.** Read `behaviour-tests` and go through every test the branch adds or changes, including any preflight just wrote. Cut the ones that would never catch a real mistake, and any that test OTel or telemetry, and write any the logic needs but doesn't have. Keep one line on what was cut and why; it goes into the tests answer in the body, not a section of its own.
3. **Run what changed.** Run the tests touched in steps 1 and 2 so input 4 is true.
4. **Description.** Write the draft with `pr-description` if there isn't one, or update the existing one with the preflight answers and the tests line.

Preflight goes first because it can add tests and change code; behaviour-tests goes second so it filters those tests too.

If preflight ends with "needs a decision", don't stop the loop for it. Treat it like an escalated finding: carry on, and put it in the hand-off. If preflight already ran on this commit earlier in the session, reuse that report.

Skip round 0 for description-only edits. For prompt or copy tweaks with no code, skip behaviour-tests and let preflight's proportion rule keep its report to a few lines.

### Round 1: scouts

Before the reviewer, spawn two Sonnet subagents in parallel to look at architecture. They search the codebase so the reviewer doesn't have to:

- Patterns scout, brief in `references/scout-patterns.md`: does the change rebuild something the codebase already has, or ignore how the codebase usually does this?
- Duplication scout, brief in `references/scout-duplication.md`: is code repeated within the branch that should be consolidated before it merges?

Give each the base branch, the diff and its brief. Run them as Sonnet: pass `model: sonnet` if the Task/Agent tool accepts it, otherwise use the agent definitions in `agents/` (copy them to `.claude/agents/` once; they pin `model: sonnet` and read-only tools). The orchestrator spawns them, not the reviewer, because subagents can't spawn their own subagents.

Skip the scouts when the change has no real code in it: description-only edits, prompt or copy tweaks, or a diff of a few lines. Say in the hand-off that they were skipped.

### Round 1: review

Spawn a reviewer subagent (the Task/Agent tool in Claude Code) with the brief in `references/reviewer.md`, the six inputs above, and both scouts' output verbatim. Paste the inputs into the prompt or write them to files under `.git/pr-review/` and give it the paths. Ask it to return its review in the format the brief specifies.

If no subagent tool is available, run `claude -p` headless with the same brief so the reviewer still gets a clean context. Only if neither is possible, do the review yourself: re-read the brief, then read only the task, diff and description as if for the first time, and say in the hand-off that the review wasn't independent.

### Round 1: respond

Go through the findings one at a time. For each, do one of:

- Fix it. Change the code, add or run the test or eval, or edit the description. A finding about missing tests is usually best answered by writing the test, not by writing about the test, and the test should pass the `behaviour-tests` bar. A finding about version safety or failure handling is answered with the fix patterns in `release-preflight`'s `references/checks.md` (expand then contract, tolerant reader, narrow catch), and the preflight answers in the body are updated to match.
- Push back. Write one sentence saying why the finding doesn't apply. The reviewer is useful, not authoritative.
- Defer. An architectural finding the scouts sized as large (consolidating something used across the codebase, adopting a pattern that means touching unrelated files) usually belongs in a follow-up PR. Name the follow-up in the description rather than quietly widening this one.
- Escalate. If the fix is a product call, a scope change, or needs something only James has (eval access, staging, a decision), don't make it silently. Note it for the hand-off.

Never answer a finding by claiming something happened that didn't. If an eval wasn't run, the description says so and why, the way James already writes it ("no eval this time; it's a two-line prompt tweak and I'd rather ship it today and add a case next week").

### Round 2 and on

Spawn a fresh reviewer with the updated diff and description, plus the previous findings and your response to each. The brief tells it not to relitigate findings that were reasonably pushed back on. Re-run the scouts only if the code changed in a way they'd care about (new helpers, moved logic, a consolidation you did because of them), and scope them to the files that changed since the last round. Likewise redo the preflight pass only for what changed since, and only if a fix touched a contract or added something that can throw; otherwise pass the earlier report forward. Apply `behaviour-tests` to any test added during the round. Stop when:

- the verdict is `approve`, or
- only `nit` findings remain, or
- three rounds have run.

Three is a cap, not a target. If round three still has blocking findings, stop and hand them to James; going further usually means the reviewer and author disagree about something a human should decide.

### Final review: GPT-6.2 Astra

When the loop ends on `approve` or only nits, get one review from a different model: GPT-6.2 Astra at low reasoning effort. It catches what a Claude reviewer and a Claude author both read past. It runs once and is not another round. Skip it when the loop stopped at the cap with blocking findings; those go to James first.

In Amp, start it with `create_thread`, setting `model: "openai/gpt-6.2-astra"`, `effort: "low"` and `intent: "independent-review"`. If your Amp setup routes OpenAI models, nothing else needs selecting. The new thread can't see this checkout, so paste `references/reviewer.md` in full into its prompt, then the final six inputs (the diff and commit log themselves, not paths) and the scouts' reports, and name the branch if it's pushed so it can read the code around the diff. Leave out earlier findings and responses, so the earlier rounds don't steer it. Tell it to do the review itself without editing, pushing or starting other threads, and to end with the review in the brief's format. Then `wait_for_threads` on it and read its review with `read_thread`.

Where nothing can start a GPT-6.2 Astra reviewer, such as in Claude Code, skip this step and say so in the hand-off.

Answer its findings the way you answer a round's (fix, push back, defer, escalate), but don't send the change back to it or restart the loop. If a fix changes code, run the tests it touches, and redo preflight only if it touched a contract or added something that can throw.

### Hand-off

Tell James, briefly:

- the verdict and how many rounds it took
- the preflight verdict, plus anything it left as not checked or needing a decision
- what changed because of preflight, behaviour-tests and the review (one line each, tests cut included)
- anything escalated or still open, and pushbacks the reviewer didn't accept
- the Astra verdict and what you did with each of its findings, or why it was skipped
- the final title and body, ready to paste or already applied

Then record that the review ran, so the hook lets the PR through:

```bash
mkdir -p "$(git rev-parse --git-dir)/pr-review" && touch "$(git rev-parse --git-dir)/pr-review/$(git rev-parse HEAD)"
```

Record it even when the loop ended with open findings. The hook makes sure the review happened, not that it passed; James decides whether to open the PR anyway. If commits are added afterwards, HEAD changes and the hook will ask again, which is the point.

For an existing PR, apply the final body with `gh pr edit <n> --body-file <file>` only if James asked for that. Otherwise show it.

## Keeping the description short

The three things the reviewer checks (evals, tests, impact) replace text rather than adding to it. If a round makes the description longer, something went wrong: the reviewer should be cutting diff restatement at least as fast as it's adding substance. As a rough guide, a small PR (under ~100 changed lines, one concern) should have a body that fits on one screen, with most template answers one line or one word.

## Small commits over a small PR

Small commits matter more than a small PR. A big PR is fine if each of its commits reads alone; a 100-line PR in one tangled commit isn't. `pr-description` has the commit rules. Fix a commit-shape finding by splitting, reordering or rewording commits while the branch is unpushed. Once it's pushed, that needs a force push, so escalate it to James, along with any finding that the history needs a clean replacement PR.

## Repo specifics

Fill these in as they're learnt so later runs don't have to rediscover them.

- Agent eval suite: TODO location and command. Until filled in, look for it in the repo and ask James if it isn't obvious.
- Changes that need an eval: system prompts, skills, tool descriptions, anything shaping what the agent does in a conversation.
- Test commands: TODO.
- Base branch: the repo's default branch (check it, don't assume main).

## Hook

`hooks/require-pr-review.sh` is a Claude Code PreToolUse hook that blocks `gh pr create` until this loop has run for the current commit. Setup is in `hooks/README.md`.
