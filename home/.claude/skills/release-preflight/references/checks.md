# Preflight checks in detail

## Contents

- Release mechanics
- Finding where code runs
- What can throw
- Contracts: how to spot them in a diff
- Fix patterns
- Accidental behaviour change: what to scan for
- Reading tests for what they prove
- Worked examples

## Release mechanics

The usual shape of a web app release. Check the team's own release docs if they exist; this is a summary of the common case.

- **Frontend and backend.** The backend is released first. For a short period the old frontend talks to the new backend. In a rollback the new frontend talks to the old backend for a few minutes. A user who never refreshes can stay on an old frontend for much longer. So each frontend and backend version must be safe with either version of the other, which usually means more than one PR.
- **Queues.** Services talk through message queues. Around a release, old messages are consumed by new services, and in a rollback new messages by old services. A message queued on one version can be picked up on the next. A new required field arrives as null when an old message is deserialised.
- **Database.** Stored data is long-lived and is read by a wide range of versions: history from years ago, and workers kept alive to finish a long job that are still writing the old shape while the main app has moved on.
- **Migrations** must be compatible with both the old and the new code, and should run somewhere non-production first.

Tips worth applying when the diff touches serialised data:

- Give anything serialised its own DTO type, mapped to and from the object the rest of the code uses, so renames and type changes elsewhere cannot change the wire format.
- Keep a unit test that deserialises a large frozen string of the serialised form.
- For large JSON payloads that will change, version the payload so the reader can pick the right schema.

## Finding where code runs

Start at the changed method and search for callers until you hit an entry point. Entry points to recognise:

- controller actions (HTTP routes)
- queue or message consumers, and anything that executes a serialised job
- scheduled jobs
- long-running pipelines and batch jobs
- agent tools and other non-UI callers, which call service methods directly and bypass controllers and UI checks

Record the path in one line: "`SizeCalculator.Calculate` ← `ExportRunner.Run` ← every export, manual and scheduled".

If a method has many callers, the answer is the most frequent and the most damaging, not a list of all of them.

When frequency matters to the verdict and reasoning from call sites is not enough, query for it (trace span counts for the entry point, or the analytics events table). Say what you queried.

## What can throw

Scan added lines for:

- process execution, file and network IO, calls to third-party APIs
- parsing: `int.Parse`, `Enum.Parse`, indexers on split strings, `Single`/`First` without a default, JSON deserialisation into non-nullable members
- new dereferences of values that can be null on a failure path
- code in `finally` or `catch` blocks, which runs when things have already gone wrong
- `await` added to something previously fire-and-forget, or the reverse

For each, decide core or incidental (see SKILL.md question 2).

A narrow catch looks like: try around the incidental call only; catch; log through the logger with the exception as the first argument and structured properties, not string interpolation; continue with a default. Not a catch around the whole operation, and not an empty catch.

## Contracts: how to spot them in a diff

| Signal in the diff | Contract |
| --- | --- |
| A controller action's return type, parameter list, route or verb changes; a DTO returned by a controller gains, loses or renames a member | HTTP endpoint |
| A frontend call site changes what it sends or what it reads from a response | HTTP endpoint (other side) |
| A class that is serialised to a queue, a job payload, or passed to an out-of-process executor changes | Queue message |
| A migration file is added; SQL in a store changes column names | Database schema |
| A type that is serialised into a JSON column, a blob, a cache or a file changes; an enum that is stored by name or number gains, loses or reorders members | Stored data |
| Local storage keys, cookie names or formats, URL or route formats change | Browser-held state |
| New config keys, feature flags, environment variables, secrets | Config |
| A service method used by an agent tool or other non-UI caller changes its signature, exceptions or checks | Tool path |

Enums deserve a second look. Stored as a number, reordering breaks old data. Stored as a name, renaming does. Sent to an old frontend, a new member may hit a `switch` with no default.

Additive changes are usually safe in one direction only. A new optional response field is safe for an old frontend; a new frontend that requires it is not safe against an old backend after a rollback.

## Fix patterns

- **Expand, then contract.** Add the new endpoint, field, column or message version beside the old. Ship. Move readers. Ship. Remove the old in a later PR. Three small PRs beat one unsafe one.
- **Tolerant reader.** New code accepts both shapes: nullable for a field old messages will not have, a default for a missing JSON member.
- **Keep the old path untouched.** If an old endpoint or column is going away in a couple of releases, do not refactor it on the way. Leave the old one in place, completely unchanged, so you can't change its behaviour by accident.
- **Backend first, frontend later.** Put the backend change in one PR and the frontend that depends on it in the next.
- **Flag.** New behaviour behind a feature flag, off by default, so deploy and release are separate. State what happens with the flag off.
- **Write both, read old, then switch.** For stored data moving shape: populate the new column from the old in the migration, write both for a release, then switch reads, then drop.
- **Wait before dropping.** Drop columns only after every running version has stopped reading them, with a snapshot if data loss is possible.

## Accidental behaviour change: what to scan for

- Removed lines in files the task did not mention.
- Changed literals: defaults, timeouts, limits, page sizes, retry counts.
- Conditions that gained or lost a clause; `&&` and `||` swapped; negations.
- `First` ↔ `Single` ↔ `FirstOrDefault`, which differ in when they throw.
- Null handling that got stricter (nullable annotations, removed null checks) or looser.
- Exceptions newly caught, or newly thrown, or with a changed type that a caller matches on.
- Ordering of results; sort keys.
- Logging or error grouping keys that monitoring depends on.
- Tests: expected values edited, assertions loosened, cases deleted, `Ignore` or skip added. A changed test is a changed behaviour unless the task says otherwise.
- "Tidy up" in the title or description. Look harder.

For removed code, the history commands: `git log -S'<distinctive text>' -- <file>` to find when it arrived, `git log -L<start>,<end>:<file>` for the line range, then read that PR's description and review.

## Reading tests for what they prove

For each test ask: if I deleted the production change, would this fail? If I introduced the most likely bug, would this fail?

Weak signals:

- The test builds a mock that returns X and asserts the code returns X.
- The expected value was copied from the actual output of the code under test.
- Only the happy path is exercised, when the diff added failure handling.
- The assertion is on an exact message string that will change (assert on the part that matters, such as an id being present).
- `Task.Delay` or `Thread.Sleep` to wait for something.
- A real external dependency in a unit test (belongs in an integration test).

Strong shapes:

- For a wrapper around something external, a basic test that it runs the command and returns a sensible value.
- Real captured output fed to the parser.
- Pass nulls for everything that can be null, and check `GetHashCode` and `Equals` don't throw.
- Round trip: serialise, deserialise, compare.
- Frozen blob: an existing serialised string kept in the test, deserialised and checked, since it proves the existing data still works.
- One failing dependency does not stop the others (a failing webhook doesn't stop other webhooks being notified).

## Worked examples

These are the kinds of problem preflight should catch before review.

**Analytics on a hot path.** A call to measure repo size was added to every clone, read in a `finally`. Review found: no tests; the `finally` dereferenced a value that was null if the clone failed; a parse failure in the analytics call would fail the user's operation. Fixes, one commit each: tests for the command and the parser; a default when null; make the measurement never stop the operation; structured error logging. Preflight should produce exactly this list before review.

**Endpoint shape.** An endpoint changed from returning one object to an array, with the frontend updated in the same PR. Anyone with the old frontend loaded would break. Fix: go back to the original endpoint for compatibility, with the array version arriving in the next PR.

**Stored format.** A new serialised format that old code could not parse after a rollback. In one case the risk was accepted with the bound stated (a download unavailable until the next release). In another the description said so itself: "easy to roll back" left unticked, with the reason, and the old columns kept until every node had the new code; the columns were dropped in a later PR after a wait and a snapshot.

**A field assumed present.** A new field was read from a third-party API response and assumed present. It was absent for some account types, and a different feature that shared the code broke in production. What would have caught it: tracing callers (question 1) to find the second user of the code, and a test with a real response from an ordinary account. The redo made the fields nullable and stated the failure policy.

**Null reference from a hash code.** A hash code read a member that could be null on one path. The follow-up test passed nulls for everything it could.
