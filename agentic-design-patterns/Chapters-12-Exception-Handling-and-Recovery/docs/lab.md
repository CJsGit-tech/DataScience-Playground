# Chapter 12 · Exception Handling and Recovery · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

A recoverable job retries bounded failures and avoids duplicate simulated effects.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: any tool failure aborts the entire job.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 12-NORMAL | Any tool failure aborts the entire job | A recoverable job retries bounded failures and avoids duplicate simulated effects |
| 12-FAIL-1 | Temporary lookup timeout | Retry within the declared bound |
| 12-FAIL-2 | Permanently invalid company identifier | Fail without repeating an invalid request |
| 12-FAIL-3 | Crash occurs after a simulated external write | Reconcile the action identity before replay |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record recovery success; retry count; duplicated effects; recovery duration. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Inject a timeout and a crash after a simulated side effect; resume without duplicating that effect.

- [ ] Retry within the declared bound
- [ ] Fail without repeating an invalid request
- [ ] Reconcile the action identity before replay
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Recovery success
- Retry count
- Duplicated effects
- Recovery duration

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Why can checkpoint replay duplicate an external effect?
2. Which failures should not be retried?
3. What evidence distinguishes a failed write from an unknown write outcome?

[Back to syllabus](syllabus.md)
