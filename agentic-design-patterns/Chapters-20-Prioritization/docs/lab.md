# Chapter 20 · Prioritization · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

Eligible research jobs follow a documented priority and fairness policy.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: process all research jobs in arrival order.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 20-NORMAL | Process all research jobs in arrival order | Eligible research jobs follow a documented priority and fairness policy |
| 20-FAIL-1 | High-priority job depends on unfinished work | Keep blocked work undispatched |
| 20-FAIL-2 | Urgent jobs repeatedly delay ordinary jobs | Apply the documented anti-starvation rule |
| 20-FAIL-3 | Two eligible jobs have equal priority | Resolve using a deterministic tie-breaker |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record priority violations; deadline attainment; starvation; queue wait by class. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Schedule research jobs reproducibly; test urgent insertion, blocked jobs, ties, and starvation.

- [ ] Keep blocked work undispatched
- [ ] Apply the documented anti-starvation rule
- [ ] Resolve using a deterministic tie-breaker
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Priority violations
- Deadline attainment
- Starvation
- Queue wait by class

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Why can the highest-priority task be ineligible?
2. What fairness rule is suitable for this workload?
3. How should urgent insertion affect running work?

[Back to syllabus](syllabus.md)
