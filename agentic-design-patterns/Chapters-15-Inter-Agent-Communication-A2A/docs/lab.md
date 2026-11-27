# Chapter 15 · Inter Agent Communication A2A · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

A separately running agent receives a task and returns a correlated result.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: call a local specialist within the same application.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 15-NORMAL | Call a local specialist within the same application | A separately running agent receives a task and returns a correlated result |
| 15-FAIL-1 | Remote task times out | Reconcile status before resubmission |
| 15-FAIL-2 | A task submission is repeated | Use stable identity and a duplicate policy |
| 15-FAIL-3 | Remote agent advertises incompatible input | Reject before dispatch and report incompatibility |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record remote task success; timeout/cancellation rate; duplicate tasks; cross-service trace coverage. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Run a separate research agent service and exchange tasks; handle timeout, duplicate submission, and incompatible payloads.

- [ ] Reconcile status before resubmission
- [ ] Use stable identity and a duplicate policy
- [ ] Reject before dispatch and report incompatibility
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Remote task success
- Timeout/cancellation rate
- Duplicate tasks
- Cross-service trace coverage

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Why is a local SDK handoff not necessarily A2A?
2. How does cancellation affect already completed remote work?
3. Which service owns the authoritative task status?

[Back to syllabus](syllabus.md)
