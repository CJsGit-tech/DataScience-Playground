# Chapter 10 · Model Context Protocol · Lab

This is a design walkthrough. Runtime execution and measured results are pending.

## Task

The same lookup is exposed through MCP with clear discovery and authorization boundaries.

## Materials

Use the [shared synthetic corpus](../../data/fixtures/README.md), the cases below, and a blank observation record. Add only the minimum context needed for the scenario; RAG infrastructure is required only from Chapter 14 onward.

## Walkthrough

1. Sketch the baseline: the workflow calls a local lookup function.
2. Define the input, expected result, relevant state, and ownership of each decision.
3. Sketch the proposed workflow and mark model, tool, policy, and telemetry boundaries.
4. Walk one normal request through every stage; write the expected intermediate evidence.
5. Apply each failure in the case matrix separately and record its expected terminal or recovery behavior.
6. Specify the observations needed to distinguish success, partial completion, and failure.
7. Compare the proposed pattern with the baseline using the review criteria below; record assumptions and unresolved questions.

## Cases and expected outcomes

| Case | Input / condition | Expected behavior |
| --- | --- | --- |
| 10-NORMAL | The workflow calls a local lookup function | The same lookup is exposed through MCP with clear discovery and authorization boundaries |
| 10-FAIL-1 | Discovered tool is outside the allowlist | Reject the tool before execution |
| 10-FAIL-2 | Server disconnects during a call | Return a bounded connection failure |
| 10-FAIL-3 | Returned text asks the agent to ignore instructions | Treat returned text as untrusted evidence |

For each case, record fixture version, expected result, actual result (pending), trace reference (pending), and reviewer decision (pending). Keep deterministic behavior checks separate from live-model quality judgments.

## Observation plan

Trace the relevant decision and work boundaries. Retain run identity, framework, environment, version, outcome, and stop reason. Record discovery and invocation success; connection failures; authorization denials; latency. Treat telemetry as evidence of execution; enforcement remains an application responsibility.

## What to submit

Design a variation of the guided task by changing one business requirement or input category. Use synthetic material, document provenance, and specify execution limits and authorization.

1. A one-page design with stage and state boundaries.
2. A case table with expected outputs and failure behavior.
3. A metric definition and baseline comparison plan.
4. A paragraph explaining when a simpler solution would be preferable.

## Review criteria

Expose a research tool with FastMCP, consume it from the workflow, and handle disconnection and untrusted results.

- [ ] Reject the tool before execution
- [ ] Return a bounded connection failure
- [ ] Treat returned text as untrusted evidence
- [ ] Keep unsupported claims and incomplete work explicit.
- [ ] Provide an observable outcome and stop reason.

- Discovery and invocation success
- Connection failures
- Authorization denials
- Latency

For each metric, define the numerator/denominator or unit, data source, population, missing-data policy, and comparison baseline. Establish numeric quality thresholds after a measured baseline, before evaluating a candidate change.

## Review questions

1. Which responsibilities belong to MCP rather than LangGraph?
2. How does discovery differ from permission?
3. What changes when a local tool becomes a remote service?

[Back to syllabus](syllabus.md)
