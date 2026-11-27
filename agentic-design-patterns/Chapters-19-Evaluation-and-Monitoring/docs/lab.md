# Chapter 19 · Evaluation and Monitoring · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

A version comparison reports quality, reliability, latency, and available cost with reproducible inputs.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: review a few successful outputs manually.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 19-NORMAL | Review a few successful outputs manually | A version comparison reports quality, reliability, latency, and available cost with reproducible inputs |
| 19-FAIL-1 | Evaluation cases leak into prompt development | Hold out a separate final assessment set |
| 19-FAIL-2 | Model judge disagrees with a human label | Adjudicate disagreement with the documented rubric |
| 19-FAIL-3 | Overall score hides failure on one category | Report category-level results and uncertainty |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record category pass rate; judge agreement; operational failures; latency distribution; cost per successful task. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Run a fixed suite, compare versions, review failure categories, and produce an evaluation report.

- [ ] Hold out a separate final assessment set
- [ ] Adjudicate disagreement with the documented rubric
- [ ] Report category-level results and uncertainty
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Category pass rate
- Judge agreement
- Operational failures
- Latency distribution
- Cost per successful task

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. What makes an experiment reproducible?
2. Why should deterministic tests and model evaluations be separated?
3. What evidence supports accepting a regression tradeoff?

[Back to syllabus](syllabus.md)
