# Chapter 16 · Resource Aware Optimization · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

A bounded workflow chooses a cost-aware path and records the stop reason.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: use one model and fixed settings for every request.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 16-NORMAL | Use one model and fixed settings for every request | A bounded workflow chooses a cost-aware path and records the stop reason |
| 16-FAIL-1 | One request would exceed the remaining allowance | Stop or choose a declared lower-cost alternative |
| 16-FAIL-2 | Concurrent workers reserve the same budget | Account for shared budget before dispatch |
| 16-FAIL-3 | A cheap model lowers cost but fails quality criteria | Reject the cheaper configuration under the rubric |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record estimated cost per successful task; latency distribution; quality; budget overruns. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Compare quality/cost/latency under fixed workloads; stop work at an application-defined budget.

- [ ] Stop or choose a declared lower-cost alternative
- [ ] Account for shared budget before dispatch
- [ ] Reject the cheaper configuration under the rubric
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Estimated cost per successful task
- Latency distribution
- Quality
- Budget overruns

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Why is average cost per run insufficient?
2. How do estimated and billed cost differ?
3. How should a workflow reserve capacity for concurrent work?

[Back to syllabus](syllabus.md)
