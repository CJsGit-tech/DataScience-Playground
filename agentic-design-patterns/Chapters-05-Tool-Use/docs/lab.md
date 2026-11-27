# Chapter 05 · Tool Use · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

An agent selects an allowed lookup and receives a validated result.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: a host application calls one fixed synthetic lookup directly.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 05-NORMAL | A host application calls one fixed synthetic lookup directly | An agent selects an allowed lookup and receives a validated result |
| 05-FAIL-1 | Malformed company identifier | Reject invalid arguments before invocation |
| 05-FAIL-2 | Requested tool is not permitted | Deny execution at the application boundary |
| 05-FAIL-3 | Lookup times out | Return a typed recoverable failure |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record tool-selection correctness; argument validity; rejected calls; tool success and latency. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Call a synthetic company-data tool; handle malformed arguments and failures; compare SDK approaches.

- [ ] Reject invalid arguments before invocation
- [ ] Deny execution at the application boundary
- [ ] Return a typed recoverable failure
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Tool-selection correctness
- Argument validity
- Rejected calls
- Tool success and latency

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Where is authorization enforced?
2. What makes a tool response safe to use as evidence?
3. How do runtime permissions differ from business authorization?

[Back to syllabus](syllabus.md)
