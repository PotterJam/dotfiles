# Engineering review

## Establish intent

Start with the original request. Follow relevant ticket, proposal and discussion links for the agreed behaviour, explicit exclusions and open decisions. Cite the sources that settle a question. If they conflict or are unavailable, say what remains uncertain. Treat the PR description as a claim to check against those sources and the code. Look for missing requirements, extra behaviour and choices nobody agreed to, even when the description matches the diff.

## Trace the change

Follow a real example from entry point to observable result, including failure and retry where relevant. Check other callers, persisted data, concurrent operations, older clients and rollback where affected. Ask what the tests would actually catch and which eval exercises a change to agent behaviour. Distinguish reading a test from seeing it pass.

For scale concerns, establish what volume would cause a problem and compare it with available evidence before recommending extra complexity.

## Verify and prioritise

Try to disprove each finding. Check callers, guards, tests and the relevant revision beyond the diff. Drop disproved concerns. For a plausible risk, name the missing fact that would change the recommendation. Never propose undoing an intentional trade-off without explaining what new evidence warrants it.

Number findings by consequence. Give each a location, evidence, who is affected under what conditions, and the smallest fix or question that settles it. Separate demonstrated defects, decisions for the user and optional improvements. Keep the five most important findings plus any remaining blockers. Zero is fine.

## Private briefing

Even on a clean review, explain the agreed goal and how the behaviour works now. Say where responsibility moved, what state, dependencies or contracts changed, and what the design makes harder. Link the smallest passage worth reading personally when it would help the user decide. A local change can take one sentence. Keep this out of the public PR template.

## Approved preferences

Use `learn-review-preferences` only when asked to learn from review history. Ordinary reviews leave these rules unchanged. Investigate the relevant questions below without producing a finding for every one.

1. **Challenge the design first.** Before reviewing individual lines, ask whether the agreed behaviour needs this much code. For a new abstraction, dependency or execution path, try removing it. In the private briefing, compare the strongest simpler alternative with the proposed design. Show which requirement it fails or what it saves. If the extra complexity buys nothing, say so directly and identify the code to cut.

2. **Put responsibility where the information lives.** When several callers repeat a check, reconstruct the same information or pass overlapping representations of the same thing, look for a boundary that can make the decision once. Consider a more specific input that cannot represent the invalid case. Don't move responsibility across a boundary if doing so loses information or couples unrelated concerns.

3. **Investigate precedent.** Find the closest existing implementation and explain whether it handles this case. Check its assumptions and callers before recommending reuse. If the existing pattern is itself awkward, say why. Consistency alone is insufficient reason to reproduce a mistake.

4. **Construct a concrete counterexample.** For a suspected defect, construct the smallest realistic input or sequence of events that exposes it. Follow it through the actual code. Consider missing or partial data, unusual combinations, repeated operations and simultaneous failures where relevant. Distinguish a demonstrated failure from a question that still needs answering.

5. **Distinguish expected outcomes from failures.** Check whether a negative result is an expected answer or an actual failure. Avoid exceptions used only to communicate an ordinary result. Check that unexpected failures remain visible, the user gets an appropriate response and existing error handling doesn't already do the work. Don't recommend catching, logging or retrying without tracing what happens next.

6. **Review the feature as someone using it.** Walk through what the user sees, what they would reasonably expect and what they can do next. Look for interactions that require hidden knowledge, misleading success states, confusing empty states and restrictions that also prevent legitimate use. Explain the user consequence before suggesting a change.

7. **Demand tests that distinguish correct from plausible incorrect behaviour.** Identify a plausible mistake the proposed test should catch. Check whether the test would fail for that mistake. Prefer meaningful values and outcomes over counts or implementation details. Question tests that mock away the behaviour under examination. Don't request a test merely because code changed.

8. **Make the code explain its own meaning.** Read names and call sites without relying on the author's explanation. Flag misleading names, magic values, implicit conventions and helpers that obscure a simpler expression. Suggest a name or representation that communicates the distinction. Treat equivalent stylistic alternatives as optional.

9. **Check whether we'd understand a production failure.** Imagine receiving the error report or telemetry without the surrounding code. Could we identify which operation failed, which path produced it and what to investigate next? Check existing reporting before suggesting more. Avoid duplicate reports and unnecessary sensitive or high-volume data.

10. **Separate improvements from reasons to delay merging.** For each requested change, explain why it belongs in this PR. Treat demonstrated regressions, unmet requirements and credible unresolved risks with serious consequences as reasons to delay approval. Let independent refactors, unrelated existing problems and cosmetic improvements wait unless leaving them makes this change materially harder to understand or maintain.
