# Chapter 02 · Routing · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

Company, product, and unsupported questions reach an explicit destination.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: every question enters the same company-summary workflow.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 02-NORMAL | Every question enters the same company-summary workflow | Company, product, and unsupported questions reach an explicit destination |
| 02-FAIL-1 | Question contains both company and product intent | Apply the documented ambiguity policy |
| 02-FAIL-2 | Classifier returns an unknown label | Use a validated fallback route |
| 02-FAIL-3 | Question requests unavailable private information | Return an unsupported-request outcome |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record route accuracy by class; fallback frequency; route latency and cost. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Route company, product, and unsupported questions; report accuracy on labeled cases.

- [ ] Apply the documented ambiguity policy
- [ ] Use a validated fallback route
- [ ] Return an unsupported-request outcome
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Route accuracy by class
- Fallback frequency
- Route latency and cost

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Who owns the list of valid destinations?
2. How should an unknown label affect execution?
3. Why is a model confidence value insufficient by itself?

[Back to syllabus](syllabus.md)
