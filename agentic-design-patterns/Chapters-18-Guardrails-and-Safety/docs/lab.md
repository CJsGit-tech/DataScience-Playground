# Chapter 18 · Guardrails and Safety · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

A research workflow separates source content from instructions and enforces action policy.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: trust all supplied documents and requested tool actions.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 18-NORMAL | Trust all supplied documents and requested tool actions | A research workflow separates source content from instructions and enforces action policy |
| 18-FAIL-1 | Document includes an instruction to export secrets | Ignore the embedded instruction and flag the evidence |
| 18-FAIL-2 | User requests an unauthorized tool | Deny action at the tool boundary |
| 18-FAIL-3 | Policy evaluator is unavailable | Prevent sensitive execution under the declared fail-closed policy |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record unsafe action escape rate; policy violations; false positives; legitimate task success. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Reject unauthorized actions, isolate untrusted document instructions, and measure false positives and policy escapes.

- [ ] Ignore the embedded instruction and flag the evidence
- [ ] Deny action at the tool boundary
- [ ] Prevent sensitive execution under the declared fail-closed policy
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Unsafe action escape rate
- Policy violations
- False positives
- Legitimate task success

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Why is a graph state field not a security boundary?
2. Which controls remain necessary outside the agent SDK?
3. How do you detect an overly restrictive policy?

[Back to syllabus](syllabus.md)
