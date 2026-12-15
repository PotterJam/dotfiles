---
name: pr-description
description: >-
  How James writes pull requests: the repo's PR template filled in his terse
  style, title conventions, how to split work into commits and PRs, commit
  messages and the honesty rules he holds himself to. Use this whenever
  creating, drafting, rewriting or reviewing a PR description or PR title for
  James, including "open a PR for this", "write the PR description", "make
  this a PR", "tidy up my PR body", when splitting a branch into commits or a
  feature into PRs, or when pushing a branch that will become a PR. Also use
  when he says a PR description is too long, too AI, or doesn't match his
  other PRs.
---

# Pull requests, James's way

The reader is a teammate who reviews a dozen PRs a week. They want to know why this exists, what it does, where to look, and how to check it, in under two minutes. Everything below serves that reader.

Read `product-doc-style` too if it's available. Its voice rules apply here (plain words, no em dashes, no corporate language, no keynote lines). This skill adds the PR-specific shape.

## Before writing

1. Read the repo's PR template (often `PULL_REQUEST_TEMPLATE.md` at the root or under `.github/`). Keep every heading exactly as written, in order. Delete the HTML comments. If there's no template, use the sections below as the shape.
2. Read the diff and the commits, not just the conversation. The description has to match what actually changed.
3. Find out who raised it and where. James's "Why" almost always names the person or the source: "Sam noticed...", "From the onboarding feedback:" with a quote and a link. If you don't know, ask or leave a `[who raised this?]` marker rather than inventing a motive.
4. Check for a stack. If this PR depends on or is followed by another, say so with `#number` links in the first section.

## Editing a description that already exists

James often rewrites descriptions by hand so they sound less AI, and an agent overwriting one throws that work away. Agents may post through his GitHub login, so the edit history can't tell his edits from an agent's. You know he made the last edit only when he says so or it shows in the thread, such as him asking you to leave his wording alone.

When you know James made the last edit, leave the description alone. Propose the change in the thread instead: the new wording in his voice and which section it goes in. Apply only what he approves. Otherwise edit the description as normal.

Comments and review replies on the PR follow `james-voice`.

## Title

- Imperative, sentence case, no full stop. "Only retry the sync for the failed account." "Fix the export button and skip the confirm step for admins."
- Area prefix when the repo is broad and the change is in one product area: "Search: show results from archived projects", "Billing: tell the user which card failed".
- Says what the code does now, not what the problem was. No ticket numbers in the title.

## Filling the template

Answer each heading in as few words as it honestly takes. Some answers are usually one word. Don't pad a section to look thorough. The sections below are the common ones; map them onto whatever the repo's template calls them.

### Why do we need this?

Two to four sentences. Who noticed, what they saw, why it matters, and the evidence when there is some: a trace, a repro, a screenshot. Mechanism over adjectives: "any save woke every open tab on the page" beats "caused significant resource usage". Stack context goes here too: "First of a three PR stack...", "The frontend has been merged so this is rollback safe (#123)". For a planned step of James's own feature, the stack link and one plain line are enough: "On top of #456, nothing reads the saved filters yet. This PR applies them." Don't retell the conversation that showed the gap or link the design doc.

### What does this PR change?

The mechanism, in the reader's terms. One paragraph for a single change, bullets for several. When the commits are split one step each (see Commits and slicing), make it a numbered list that matches the commits one to one, introduced with "It reads best commit by commit:". Name the new type or field in backticks if a reviewer will search for it. Leave out detail the diff already shows. Name user settings the way users see them: 'If a user selected "Just mention it"', not "Under Just mention it". Frontend changes get a screenshot. If part of the work is deliberately left for a follow-up PR, say which PR or that it's coming.

### What should reviewers pay attention to?

Open with "Main thing to focus on is:" and one bullet: the decision a reviewer should push back on if it's wrong, stated plainly with why and what might change later. Then "Other decisions I made:" and the rest as short bullets. For example:

Main thing to focus on is:
- All saved filters load on every page view, without caching. With a handful per user it's cheap, and we don't know which ones a view needs before it renders. A cache might make sense later if the lists grow.

Other decisions I made:
- Filters apply from the next page load, so one saved mid-session doesn't change what's on screen
- A failed load fails the page, rather than silently showing unfiltered results
- Nothing validates a filter against the current schema yet

Other decisions are what was rejected, what was left out on purpose and where it lives, a side effect a reviewer might object to ("Refreshing from the GET is a side effect, but it's idempotent"), and anything unused until a later PR ships. Give each the decision and a few words of why, not an argument. Drop bullets that only explain an internal setting. If nothing is contentious, one sentence is fine.

### How can this be checked?

Steps a person actually performs, then what they should see. "Turn auto-save off, edit a field, then click Save. It should save once, leave auto-save off and show 'Saving…'." Say what should stay unchanged too, such as the flow next to the one you changed. Use a bullet per step when there are more than two. Point at the log line or trace to look for, not its exact value. Paste the input or data you used in a code block under a line like "Input I've been using:".

### Security implications

Say plainly whether the change needs new permission checks and why not, in one sentence of plain words rather than type names. Frontend only: `None, frontend only.`

### Which automated tests cover this change?

Name the test classes or suites and what they cover, in one or two sentences. Be honest when coverage is thin, and say in one line when the missing eval or test is coming, not how you'd design it: "There's no eval for this yet. I'll add a few once the eval harness PR is merged, hopefully this week 🤞", "It's a two-line prompt tweak, so no eval this time. I'd rather ship it today and add a case next week." If you couldn't run the tests where you wrote them, say so: "I couldn't run them where this was written, so CI is the first run."

### Can this be released by deploying only this code?

Usually `Yes`. If not, what else and in what order.

### Is this PR compatible with different versions of the app?

`Yes` when no endpoint, stored shape or message changes. Add the one reason it's safe only when the shape does change: "Yes. Older backends omit `IsSaving`, which the frontend treats as false."

### What do users need to know about this change?

`Nothing` for internal or infra changes. Otherwise what will actually happen: "Will tell support and post an announcement." "Covered by the stack's changelog entry."

## After the template

- Ticket reference on its own line if there is one.
- If an agent co-authored, end with the attribution the session specifies (Co-Authored-By line and session link). Don't fake or omit it.

## Labels

Apply the labels the repo uses for this kind of change (team, area, frontend-only, database changes). Check James's recent PRs in the repo for the usual set.

## Commits and slicing

Small commits matter more than a small PR. A 500-line PR reviews easily when each commit is one step a reviewer can check alone, about 40 lines and 2 files, and each builds and passes its tests on its own.

- Order them as a prep refactor with no behaviour change, then the new capability with nothing using it yet, then wiring it in one call site per commit, then the follow-up fixes the change exposed. For layered work go migration, store, service, endpoint, UI.
- Bug and security fixes start with a commit holding the failing test, then the fix.
- Renames, moves and removals get their own commit or PR, which says "No behaviour change".
- If review fixups make the history hard to read, open a clean replacement PR and link the old one: "Replaces #123, which had the same changes spread across review fixups."

Slice a big feature into PRs that ship dark: the rename or refactor first, then the backend and additive schema, released before anything uses them, then the frontend, then removing the flag and the cleanup as separate PRs. Every PR's "Why" names its place in the chain ("Slice 2 of the saved filters plan", "Follow up to #…", "the frontend is #…") and what it doesn't do yet: "Nobody can actually apply a saved filter yet."

Commit headlines are plain-English imperatives about what the system now does, sentence case, no ticket, no trailing full stop: "Record who approved each export", "Throw on unknown types again", not "Add tests" or "Update service". Every non-trivial commit has a body saying why, what's deliberately left for later ("Nothing writes them yet", "which the next commit closes") and any compatibility facts, such as what old code does with a new column. Attribution trailers as the session requires.

## Honesty rules

These are what make his PRs trustworthy to reviewers. Don't trade them for tidiness.

- If the description was AI written, it's fine to say so, and fine to leave it if it's good enough ("This PR description is AI generated, but I think it's good enough considering the preview exists").
- Name what's left out and what's untested. Never imply coverage or verification that didn't happen.
- Name the follow-up work rather than quietly widening the PR.
- Plain about product calls that aren't yours to make: "Dropping that entirely is a product call for another PR."

## Register

Conversational, full sentences, first person where natural ("I use this input to..."). Terse but not staccato. Bullets can drop the full stop. Occasional casual openers and an emoji are fine ("A bunch,", "hopefully this week 🤞"). No headers beyond the template's. No bold in body text. Hyphens with spaces are fine for asides; em dashes are not.

## Self-check before opening the PR

- Every template heading present, in order, HTML comments gone?
- Does "Why" say who noticed and what they saw, or for a planned step, what this PR makes happen in one line?
- Does "What" describe the mechanism, not the benefit, and number the commits when they're one step each?
- Does each commit do one step, with a behaviour headline and a body when it's non-trivial?
- Does the reviewer section open with "Main thing to focus on is:" and one decision?
- Is anything untested, unrun, or left for later called out?
- Any `[who raised this?]` or other bracketed markers left? List them in your reply so James fills them in before the PR opens.
- Any em dashes, corporate words, or sentences that only exist to sound thorough? Cut.
- Is the whole thing readable in two minutes? Aim for one screen.

See `references/examples.md` for an edit of an agent draft and two example bodies, one backend and one frontend.
