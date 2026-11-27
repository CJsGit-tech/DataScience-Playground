# Chapter 09 · Learning and Adaptation · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

A measured candidate revision is accepted or rejected with rollback evidence.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: keep one fixed prompt and policy version.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 09-NORMAL | Keep one fixed prompt and policy version | A measured candidate revision is accepted or rejected with rollback evidence |
| 09-FAIL-1 | Candidate improves training cases but harms held-out cases | Reject the candidate on the declared rubric |
| 09-FAIL-2 | Feedback contains an unverified correction | Require evidence before using the correction |
| 09-FAIL-3 | A released prompt introduces a regression | Restore the previous version and retain the failure case |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record held-out quality change; regression rate; policy versions; rollback frequency. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Turn a failure into a regression case; accept or reject a candidate change on held-out examples.

- [ ] Reject the candidate on the declared rubric
- [ ] Require evidence before using the correction
- [ ] Restore the previous version and retain the failure case
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Held-out quality change
- Regression rate
- Policy versions
- Rollback frequency

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. What changed if model weights stayed fixed?
2. How can evaluation leakage create false improvement?
3. What makes feedback suitable for a regression case?

[Back to syllabus](syllabus.md)
