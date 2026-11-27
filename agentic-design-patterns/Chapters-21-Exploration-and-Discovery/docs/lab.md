# Chapter 21 · Exploration and Discovery · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

Explore a bounded synthetic industry corpus and report coverage and remaining gaps.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: read only the first matching company document.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 21-NORMAL | Read only the first matching company document | Explore a bounded synthetic industry corpus and report coverage and remaining gaps |
| 21-FAIL-1 | Multiple candidates point to the same evidence | Deduplicate source and candidate identities |
| 21-FAIL-2 | New branches produce little useful information | Stop at the declared marginal-value rule |
| 21-FAIL-3 | Exploration allowance expires with unanswered questions | Return a bounded partial report with open questions |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record useful evidence yield; duplicate exploration; coverage; cost per useful finding. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Explore a synthetic industry corpus; prevent repeated work and stop on coverage or budget criteria.

- [ ] Deduplicate source and candidate identities
- [ ] Stop at the declared marginal-value rule
- [ ] Return a bounded partial report with open questions
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Useful evidence yield
- Duplicate exploration
- Coverage
- Cost per useful finding

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. How is novelty different from relevance?
2. What makes a stop condition reproducible?
3. How do you communicate incomplete industry coverage?

[Back to syllabus](syllabus.md)
