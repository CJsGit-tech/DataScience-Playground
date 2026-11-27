# Chapter 08 · Memory Management · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

A research job resumes after restart while user memories remain isolated.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: each request starts with no retained state.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 08-NORMAL | Each request starts with no retained state | A research job resumes after restart while user memories remain isolated |
| 08-FAIL-1 | Two users share similar company questions | Prevent cross-user retrieval |
| 08-FAIL-2 | Process restarts during a task | Resume from durable state using stable identity |
| 08-FAIL-3 | A user requests removal of a remembered fact | Delete scoped memory and verify future use excludes it |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record resume correctness; isolation violations; memory relevance; retained context size. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Resume after restart using PostgreSQL; demonstrate thread/user isolation and selective deletion.

- [ ] Prevent cross-user retrieval
- [ ] Resume from durable state using stable identity
- [ ] Delete scoped memory and verify future use excludes it
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Resume correctness
- Isolation violations
- Memory relevance
- Retained context size

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Why are traces insufficient as application memory?
2. Which data belongs in a checkpoint versus long-term storage?
3. How should a corrected fact supersede an old one?

[Back to syllabus](syllabus.md)
