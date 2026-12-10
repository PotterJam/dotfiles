---
name: "behaviour-tests"
description: "Decide which tests are worth writing or keeping, so tests cover behaviour and complexity that would hurt to regress, not scaffolding or implementation details. Use whenever writing, adding, reviewing or trimming tests, including when finishing a feature, before committing, or when asked \"what should we test\", \"too many tests\", \"cut the tests down\"."
---

# Behaviour tests

Write tests for behaviour that would be bad to regress. Don't write them to prove the code exists.

## Keep a test when

- It pins down logic with real branches or edge cases: parsing, validation, matching, ordering, fallbacks.
- A plausible future edit breaks something users or the LLM would see, and nothing else would catch it. For example, a rule template that references a parameter nobody declared renders a literal `{foo}` into the prompt.
- It checks a cross-field rule a type can't express. For example, a choice parameter's default must be one of its options.
- It locks in a bug that was fixed, or a decision that was argued over in review.

## Cut or skip a test when

- It restates the declaration: a field is non-empty, a list has items, an enum has a value, the version is >= 1.
- It tests the framework or the language: dictionary lookups, record equality, LINQ, DI wiring the container already validates.
- Something else already fails loudly. For example, a duplicate key already throws when the static initialiser runs, so a uniqueness test only repeats it.
- It polices style: casing of tags, naming formats, file layout. Those belong in review or an analyzer, unless the format is a parsed contract (a key format other code splits on counts as behaviour).
- It asserts how the code works rather than what it does: private helpers, call counts on mocks, intermediate state.
- It's a thin pass-through (a controller mapping onto a service that has its own tests).
- It checks OTel or other telemetry: spans, tags, metrics, trace events. Don't write tests for telemetry.

## How to write the ones you keep

- Name the test after the behaviour: `RuleText_OnlyReferencesDeclaredParameters`, not `Rule_IsWellFormed`.
- One behaviour per test. Fold a catch-all "is valid" test into the one or two checks that matter.
- For data catalogs, run the behaviour check over every entry with a parameterised test (such as NUnit's `TestCaseSource`) so new entries are covered automatically.
- When a test compares a whole object (a record, DTO or deserialised snapshot), assert it in one go with a structural equality assertion, such as FluentAssertions' `actual.Should().BeEquivalentTo(expected)`, rather than one assertion per property. Follow the repo's own assertion style otherwise.

## When finishing a change

Go through each test and ask: "if this went red, would it have caught a real mistake?" If the answer is no, delete it, and say in one line which tests you cut and why.