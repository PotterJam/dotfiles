# Example PR bodies

An edit of an agent draft, then two example bodies in James's style. They're illustrative, not real PRs. Note the length, the named source in "Why", the bulleted reviewer section, and the one-word answers where one word is honest.

## Editing an agent draft: "Search: apply the user's saved filters"

The edit cuts the draft by about a quarter. Each pair is the agent's draft, then the edited version.

Why, draft: "On top of #456. Nothing reads a user's saved filters yet. I saved 'only open items' as a default filter, then searched for 'invoices' and asked why closed ones showed up. The search ignored the filter entirely. This is step 2 of the design write-up: search applies the filters and shows which one it used."

Why, edited: "On top of #456, nothing reads the saved filters yet. This PR applies them."

Reviewer section, draft: five equal bullets, the scope decision third, plus a bullet explaining which analytics flag the new event carries and a paragraph on why the filter is applied server-side rather than parsed from the query string.

Reviewer section, edited: the "Main thing to focus on is:" / "Other decisions I made:" version in SKILL.md. The scope decision is promoted, what might change later is added ("A cache might make sense later if the lists grow."), the analytics bullet is cut and the server-side bullet is shortened to one line.

Tests, draft: a paragraph designing the missing eval, naming the harness classes and the scoring checks.

Tests, edited: "There's no eval for this yet. I'll add a few once the eval harness PR is merged, hopefully this week 🤞"

Staging, added after the steps:

Input I've been using to save filters:
```
only show open items, hide anything older than a year, and put my team's items first
```

Compatibility, draft: "Yes. No endpoint, schema or stored shape changes. After a rollback, a saved filter is ignored, and it's behind the flag." Edited: "Yes"

## Backend: "Fix the export button and skip the confirm step for admins"

### Why do we need this?

Sam spotted that "Export all" starts an export without reliably including archived items, then changes to "Export" and "Try again". It's confusing.

### What does this PR change?

- "Export" starts an export. The checkbox controls whether archived items are included.
- Shows "Exporting…" while the export runs and prevents repeat clicks.
- Admins skip the confirm step.

### What should reviewers pay attention to and what other solutions did you consider?

Only admins skip the confirm step. Everyone else still follows the existing flow.

### How can this be checked on staging?

Untick "Include archived", then click "Export". It should start one export, leave the box unticked and show "Exporting…". As an admin, it shouldn't ask you to confirm.

### What are the security implications of this change?

No new permission checks needed; the admin check reuses the existing role lookup.

### Which automated tests cover this change?

Controller, export runner and export button UI tests cover the exporting state, repeat clicks and the admin path.

### Can this be released by deploying only this code?

Yes

### Is this PR compatible with different versions of the app?

Yes. Older backends omit `IsExporting`, which the frontend treats as false.

### What do users need to know about this change?

Nothing

## Frontend, part of a stack: "Dashboard: make the status panel handle multiple checks"

### Why do we need this?
The next PR in this stack (#789) adds a lint check as a second check on the dashboard. The status panel was built when the build was the only check, and a second one made the rough edges obvious.

### What does this PR change?
- each row now says which check it is (icon + "Build" / "Lint"), so two checks reporting the same outcome are tellable apart
- the CSS module and component had drifted apart, so the details link rendered as a raw browser link and row icons/labels misaligned
- a check that's being re-run shows "Re-running…" with no actions. This is driven by a new `IsRerunning` field that the next PR starts sending - absent reads as false, so nothing changes until then
- the section is now "Checks" rather than "Build", since it won't only hold the build

<screenshot>

### What should reviewers pay attention to and what other solutions did you consider?
- Frontend only. Until the next PR ships, the only visible changes are the header, the "Build" label on the existing row, and the alignment/link fixes.
- The per-check label row copies another branch's implementation so the merge conflict with that branch resolves easily.

### How can this be checked on staging?
Open a project dashboard and push a commit. The panel header reads Checks, the build row shows a "Build" label, icons/labels line up across statuses, and the status text still links through to the run.

### What are the security implications of this change?
None, frontend only.

### Which automated tests cover this change?
The existing dashboard jest suites; the check test factory gains the `isRerunning` field.

### Can this be released by deploying only this code?
Yes

### Is this PR compatible with different versions of the app?
Yes - backends that don't send `IsRerunning` read as false and the panel behaves as it does today.

### What do users need to know about this change?
Nothing

## Patterns worth copying

- Quote the user verbatim when the source is feedback, then link the thread: `> couldn't tell which branch the release was cut from`.
- Admit thin tests plainly: "It's a two-line prompt tweak, so no eval this time. I'd rather ship it today and add a case next week."
- Say what's deferred and where: "I left out a server-side job that would finish these with the tab closed. It's a small follow up that reuses the logic in this PR, but it should be in a PR of its own."
- Paste the exact input you used to reproduce, in a code block, when it isn't obvious how to make the failure happen.
- Ticket ref last, on its own line.
