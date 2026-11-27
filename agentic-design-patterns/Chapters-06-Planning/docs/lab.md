# Chapter 06 · Planning · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

A structured plan handles dependencies and revises after a failed step.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: a fixed list of research steps executes in order.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 06-NORMAL | A fixed list of research steps executes in order | A structured plan handles dependencies and revises after a failed step |
| 06-FAIL-1 | Plan contains a dependency cycle | Reject the invalid plan before execution |
| 06-FAIL-2 | A prerequisite lookup fails | Block dependent steps and revise explicitly |
| 06-FAIL-3 | Replanning repeats an already completed action | Reuse completed evidence and prevent duplicate effects |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record plan completion; blocked steps; replan count; redundant work. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Execute a research plan, detect blocked/cyclic work, and revise after a failed step.

- [ ] Reject the invalid plan before execution
- [ ] Block dependent steps and revise explicitly
- [ ] Reuse completed evidence and prevent duplicate effects
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Plan completion
- Blocked steps
- Replan count
- Redundant work

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. How is a plan different from an execution record?
2. What should happen to descendants of a failed task?
3. Which plan changes require fresh approval?

[Back to syllabus](syllabus.md)
