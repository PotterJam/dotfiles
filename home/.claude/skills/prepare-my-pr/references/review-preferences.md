# Engineering review for James

## Establish intent

Start with the original request. Follow relevant ticket, proposal and discussion links for the agreed behaviour, explicit exclusions and open decisions. Cite the sources that settle a question. If they conflict or are unavailable, say what remains uncertain. Treat the PR description as a claim to check against those sources and the code. Look for missing requirements, extra behaviour and choices nobody agreed to, even when the description matches the diff.

## Trace the change

Follow a real example from entry point to observable result, including failure and retry where relevant. Check other callers, persisted data, concurrent operations, older clients and rollback where affected. Ask what the tests would actually catch and which eval exercises a change to agent behaviour. Distinguish reading a test from seeing it pass.

Compare the design with existing patterns. Recommend consolidation only when it simplifies the change. For scale concerns, establish what volume would cause a problem and compare it with available evidence before recommending extra complexity.

## Verify and prioritise

Try to disprove each finding. Check callers, guards, tests and the relevant revision beyond the diff. Drop disproved concerns. For a plausible risk, name the missing fact that would change the recommendation. Never propose undoing an intentional trade-off without explaining what new evidence warrants it.

Number findings by consequence. Give each a location, evidence, who is affected under what conditions, and the smallest fix or question that settles it. Separate demonstrated defects, decisions James needs to make and optional improvements. Keep the five most important findings plus any remaining blockers. Zero is fine.

## Private briefing

Even on a clean review, explain the agreed goal and how the behaviour works now. Say where responsibility moved, what state, dependencies or contracts changed, and what the design makes harder. Give a simpler alternative when one exists and explain the trade-off. Link the smallest passage worth reading personally when it would help James decide. A local change can take one sentence. Keep this out of the public PR template.

## Approved preferences

Use `learn-review-preferences` when James asks to learn from review history. Ordinary reviews leave these rules unchanged.
