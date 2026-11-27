# Chapter 07 · Multi Agent · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

Researcher, reviewer, and writer exchange bounded evidence with a terminating supervisor.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: one agent researches and writes a brief.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 07-NORMAL | One agent researches and writes a brief | Researcher, reviewer, and writer exchange bounded evidence with a terminating supervisor |
| 07-FAIL-1 | Specialist returns an incompatible result | Validate the boundary and reject incompatible data |
| 07-FAIL-2 | Delegation repeatedly loops between roles | Stop at a bounded delegation limit |
| 07-FAIL-3 | Private context leaks across specialists | Apply scoped context and record an isolation failure |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record delegation accuracy; final report quality; handoff count; added latency/cost. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Coordinate researcher, reviewer, and writer roles; compare against a single-agent baseline.

- [ ] Validate the boundary and reject incompatible data
- [ ] Stop at a bounded delegation limit
- [ ] Apply scoped context and record an isolation failure
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Delegation accuracy
- Final report quality
- Handoff count
- Added latency/cost

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Why add a specialist instead of a workflow stage?
2. Who retains control after a handoff?
3. What evidence would justify removing an agent?

[Back to syllabus](syllabus.md)
