# Chapter 17 · Reasoning Techniques · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

Bounded candidates are verified against a fixed set of facts before selection.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: generate one answer and accept it without verification.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 17-NORMAL | Generate one answer and accept it without verification | Bounded candidates are verified against a fixed set of facts before selection |
| 17-FAIL-1 | Candidates repeat the same false assumption | Detect shared unsupported claims |
| 17-FAIL-2 | Verifier receives conflicting evidence | Record uncertainty and source conflict |
| 17-FAIL-3 | No candidate satisfies the acceptance rubric | Abstain or escalate rather than selecting an invalid candidate |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record verified-answer accuracy; candidate diversity; verification failures; cost per correct result. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Compare candidate strategies on observable answers and verification results; measure accuracy versus added cost.

- [ ] Detect shared unsupported claims
- [ ] Record uncertainty and source conflict
- [ ] Abstain or escalate rather than selecting an invalid candidate
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Verified-answer accuracy
- Candidate diversity
- Verification failures
- Cost per correct result

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. What can be evaluated without private chain-of-thought?
2. When do multiple candidates fail to add independence?
3. What qualifies evidence for accepting a candidate?

[Back to syllabus](syllabus.md)
