---
name: product-doc-style
description: James's writing style for product docs, strategy docs, problem definitions, roadmap arguments, and internal write-ups. Use whenever drafting, editing, or simplifying prose documents for James — especially anything going to colleagues or leadership. Also use when he says "simplify this", "less fluff", "be more like me", or pushes back that something "sounds AI".
---

# Product doc style

How to write product and strategy documents the way James does. The goal is a doc a busy senior colleague reads in three minutes and comes away convinced, or at least clear on where they disagree.

## Voice

- **Terse, fragment-heavy.** Sentences can lack verbs if the meaning is obvious. "The PMF question." "Cheapest test of the core hypothesis." Fragments are fine as full sentences.
- **Plain words.** "Fix this" not "addressing this challenge". "So why ours?" not "this raises the question of differentiation". If a shorter word exists, use it.
- **No corporate language.** Banned: leverage, utilize, streamline, empower, robust, seamless, holistic, synergy, journey, delight, unlock (as a verb of vague benefit), "drive value", "at scale" as filler.
- **No em dashes.** Use colons, commas, parentheses, or a full stop and a new sentence.
- **No AI-isms.** Avoid punchy standalone summary lines that sound like a keynote ("That's the whole growth path." "This changes everything."). If a sentence exists only to sound decisive, cut it or fold the claim into a working sentence with content around it.
- **Direct claims, owned.** "Generic tools can't ship a baseline for our platform. We can." Not "we believe there may be an opportunity to". Short declaratives beat hedged compounds.
- **Rhetorical questions sparingly**, only to frame a section ("So why ours?"), never as filler.

## Structure

- **Argument-led, not template-led.** Section headings state the argument's move, in plain speech: "Why the tool fails today", "Why us, not X", "What we build first", "How we'll know it's working". Not "Background", "Problem Statement", "Proposed Solution".
- **Lead with the job or the claim.** First section states what the user/team wants in one or two sentences, then the failure chain: what goes wrong → consequence → why it matters commercially. Causal chains written as arrows are fine in prose ("misses show up at review → rework → trust erodes → adoption stalls").
- **Numbered reasons over bullet soup.** When there are 2-3 reasons, number them with a bold one-line claim, then one or two supporting sentences. Don't nest.
- **Every section earns its place.** If a section doesn't serve the core argument (should we do this, why us, what first, how measured), cut it or move it to an appendix. Personas, feature tables, and scoring matrices usually go to the appendix.
- **Sequence as prose**, not roadmap tables: "X first (reason) → Y when Z happens → W last."

## Evidence

- **Named, specific, minimal.** Cite the company or person inline in parentheses: maintaining config files is "a nightmare" (Acme), setup takes a full sprint (Globex). One clause each, no block quotes.
- **Revealed preference beats stated preference.** "Customers building the workaround themselves is about as strong as demand evidence gets" is a stronger move than listing quotes. Prefer evidence of what people did over what they said.
- **Show the failure side too.** Demand evidence paired with rejection evidence (who gave up, and why) is more credible than demand alone.

## Honesty

- **Name the weakest link.** End with the caveat the author would rather hide: the untested assumption, the missing evidence, what the first slice actually proves. One or two sentences, not a risks section.
- **Correctness over polish.** If the argument has a gap, say so rather than papering over it. Never inflate: "one of the most consistent asks" not "overwhelming demand" unless it literally is.
- **Metrics honest about what they are.** Distinguish plumbing/funnel metrics from success metrics. Name the headline metric and the north star explicitly.

## Editing moves (when asked to simplify)

1. Cut to roughly a third. State what was cut and where it went (appendix vs deleted).
2. Fold personas, insight lists, and comparison tables into the sections that use them.
3. Replace every abstract benefit with its concrete mechanism ("less rework" → "output passes review first time").
4. Keep numbers and names; cut adjectives.
5. Read every sentence asking "would James say this out loud?" If not, rewrite or delete.

## Quick self-check before delivering

- Any em dashes? Remove.
- Any sentence that's pure vibe with no content? Remove.
- Does each heading state a move in the argument? If it's a generic label, rename.
- Is the weakest part of the argument named somewhere? If not, add one line.
- Could a sceptical exec find the "why us" answer in under a minute? If not, restructure.
