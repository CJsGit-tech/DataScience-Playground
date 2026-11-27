# Chapter 01 · Prompt Chaining · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

A three-stage brief with inspectable intermediate facts and validation results.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: one prompt produces a complete company brief.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 01-NORMAL | One prompt produces a complete company brief | A three-stage brief with inspectable intermediate facts and validation results |
| 01-FAIL-1 | Required company name is absent | Return an explicit validation failure |
| 01-FAIL-2 | Extraction output has the wrong field type | Stop downstream processing |
| 01-FAIL-3 | A later stage invents an unsupported product | Flag the claim and retain source provenance |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record stage acceptance rate; end-to-end supported-claim rate; stage latency and usage. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Extract company facts, validate them, and create a brief; invalid output prevents later stages.

- [ ] Return an explicit validation failure
- [ ] Stop downstream processing
- [ ] Flag the claim and retain source provenance
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Stage acceptance rate
- End-to-end supported-claim rate
- Stage latency and usage

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Which intermediate contract prevents silent error propagation?
2. When would a single prompt be sufficient?
3. How do you distinguish extraction failure from writing failure?

[Back to syllabus](syllabus.md)
