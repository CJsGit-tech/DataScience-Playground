# Chapter 14 · Knowledge Retrieval RAG · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

Retrieve from a synthetic corpus, cite supporting passages, and abstain on absent evidence.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: answer using the entire small supplied paragraph.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 14-NORMAL | Answer using the entire small supplied paragraph | Retrieve from a synthetic corpus, cite supporting passages, and abstain on absent evidence |
| 14-FAIL-1 | No relevant document exists | Return an explicit insufficient-evidence answer |
| 14-FAIL-2 | Retrieved passage belongs to another access scope | Exclude the passage before answer construction |
| 14-FAIL-3 | Answer cites a real document that does not support its claim | Mark citation support as failed |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record retrieval relevance/coverage; supported claims; citation correctness; abstention quality; latency. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Ingest the course corpus, answer with document citations, and abstain when evidence is insufficient.

- [ ] Return an explicit insufficient-evidence answer
- [ ] Exclude the passage before answer construction
- [ ] Mark citation support as failed
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Retrieval relevance/coverage
- Supported claims
- Citation correctness
- Abstention quality
- Latency

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. How can retrieval fail even if generation is fluent?
2. What happens after changing the embedding configuration?
3. Why does a valid document ID not prove a supported citation?

[Back to syllabus](syllabus.md)
