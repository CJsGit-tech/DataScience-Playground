# Chapter 11 · Goal Setting and Monitoring · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

Completion is determined by supported claims, progress, and explicit limits.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: the assistant stops when it generates any answer.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 11-NORMAL | The assistant stops when it generates any answer | Completion is determined by supported claims, progress, and explicit limits |
| 11-FAIL-1 | Draft is fluent but required evidence is missing | Keep the task incomplete |
| 11-FAIL-2 | Repeated actions produce no new evidence | Stop or replan using a stall policy |
| 11-FAIL-3 | A deadline expires mid-task | Return a deadline terminal status with partial evidence |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record goal success; stalled runs; stop reason correctness; budget overrun. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Stop on success, stalled progress, or exhausted budget and expose a clear terminal status.

- [ ] Keep the task incomplete
- [ ] Stop or replan using a stall policy
- [ ] Return a deadline terminal status with partial evidence
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Goal success
- Stalled runs
- Stop reason correctness
- Budget overrun

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Who defines the acceptance criteria?
2. How do progress and activity differ?
3. What should a partial result say about unfinished work?

[Back to syllabus](syllabus.md)
