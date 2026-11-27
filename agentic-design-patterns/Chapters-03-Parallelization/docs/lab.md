# Chapter 03 · Parallelization · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

Independent section summaries merge into a complete result with explicit partial failures.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: read three company-document sections sequentially.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 03-NORMAL | Read three company-document sections sequentially | Independent section summaries merge into a complete result with explicit partial failures |
| 03-FAIL-1 | One worker fails | Apply a declared partial-result policy |
| 03-FAIL-2 | A result is delivered twice | Deduplicate using task identity |
| 03-FAIL-3 | Workers finish in a different order | Preserve deterministic output ordering where required |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record elapsed time; total work/cost; missing or duplicate results; branch failure rate. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Research separate document sections concurrently; merge once per result and measure elapsed time versus serial execution.

- [ ] Apply a declared partial-result policy
- [ ] Deduplicate using task identity
- [ ] Preserve deterministic output ordering where required
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Elapsed time
- Total work/cost
- Missing or duplicate results
- Branch failure rate

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Which tasks cannot safely run in parallel?
2. What identifies a worker result uniquely?
3. Why can reduced latency increase total cost?

[Back to syllabus](syllabus.md)
