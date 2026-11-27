# Chapter 00 · Lab

**Project:** a company and industry research assistant. This checkpoint designs the first monitored task. Complete the walkthrough on paper now and record actual evidence during later implementation.

## Shared task

Aster Devices is a fictional industrial sensor supplier. It offers temperature sensors and a fleet-monitoring application. Its product sheet names no customers and makes no claim about semiconductor production.

Ask each runtime to summarize the company in one sentence using only that paragraph. A good answer mentions industrial sensors and monitoring software. It should make no unsupported claims about customers, semiconductor capabilities, or financial results.

## Walkthrough

1. Draw the baseline with a healthy monitoring dashboard and no application traces.
2. Map the application, model call, telemetry receiver, worker, and storage. Define the input, output, stop condition, and responsible process at each boundary.
3. Use the same source and request for LangGraph, OpenAI Agents SDK, and Claude Agent SDK. Record runtime, integration, and model versions. Sketch the expected run and model spans.
4. Walk the success case and each failure below. Describe what you expect to see in Langfuse and how you would locate it.
5. Compare coverage by runtime. Different models prevent a fair framework speed comparison.

## Cases and expected outcomes

| Case | What to check |
| --- | --- |
| Successful summary | The answer stays grounded in the source, and its application trace appears in the correct Langfuse project. |
| Healthy dashboard, missing trace | Check application endpoint and project configuration, ingestion evidence, and whether telemetry was exported. |
| Controlled application error or failed export | Identify the failed run when export succeeds. Check shutdown and ingestion separately when export fails. |
| Model span or usage fields missing | Record which fields are missing or unsupported and inspect the instrumentation scope. |
| Duplicate observations | Check for overlapping automatic and manual instrumentation. |

## Trace evidence for later implementation

For **each runtime**, record run identity, environment, fixture version, runtime and model configuration, redacted inputs and outputs, run and model boundaries, latency, and usage or cost if available. Confirm the successful run and a controlled failure are visible, telemetry exports before exit, and observations are not duplicated. Mark unverified or unsupported fields explicitly. A service health check or a printed answer alone does not prove Langfuse received the trace.

## What to submit now

- A workflow sketch and an input and output contract.
- A normal walkthrough and a case table with expected failure behavior.
- A trace coverage and measurement plan that explains the baseline and any tradeoffs.
- A variation that changes one input category or business requirement, using synthetic material.

Leave actual trace IDs, timings, and case results pending until execution. Answer the review questions below as part of the design.

## Review questions

1. What proves that an application run reached Langfuse?
2. Which fields are captured for each runtime, and which are missing?
3. Why do different models prevent a fair framework performance comparison?

[Back to syllabus](syllabus.md)
