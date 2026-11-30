# Chapter 00 · Lab

**Project:** a company and industry research assistant. This lab connects the design work to live evidence. First complete the implementation in the [hands-on guide](hands-on-guide.html), then run its success and controlled-failure cases and record what Langfuse actually receives. The guide has eleven build lessons; this lab focuses on the design questions and evidence to examine after the build.

## Shared task

Aster Devices is a fictional industrial sensor supplier. It offers temperature sensors and a fleet-monitoring application. Its product sheet names no customers and makes no claim about semiconductor production.

Ask each runtime to summarize the company in one sentence using only that paragraph. A good answer mentions industrial sensors and monitoring software. It should make no unsupported claims about customers, semiconductor capabilities, or financial results.

## Walkthrough

1. Before implementation, draw the baseline: a healthy monitoring dashboard with no application traces. Map the application, model call, telemetry receiver, worker, and storage. Define the input, output, stop condition, and responsible process at each boundary.
2. Use the same source and request for LangGraph, OpenAI Agents SDK, and Claude Agent SDK. Record runtime, integration, and model versions. Sketch the expected run and model observations.
3. Complete the eleven implementation lessons in the hands-on guide. It uses a shared synthetic fixture and manual root plus runtime-call observations; its generation covers the whole SDK call rather than internal provider or tool events.
4. Run the normal and controlled-failure cases for each runtime. Inspect the dashboard and verify stored observations by trace ID; a printed answer or successful flush alone is not receipt evidence.
5. Compare captured, missing, unsupported, and unverified fields. Different models prevent a fair framework speed comparison.

## Cases and expected outcomes

| Case | What to check |
| --- | --- |
| Successful summary | The answer stays grounded in the source, and its application trace appears in the correct Langfuse project. |
| Healthy dashboard, missing trace | Check application endpoint and project configuration, ingestion evidence, and whether telemetry was exported. |
| Controlled application error or failed export | Identify the failed run when export succeeds. Check shutdown and ingestion separately when export fails. |
| Model span or usage fields missing | Record which fields are missing or unsupported and inspect the instrumentation scope. |
| Duplicate observations | Check for overlapping automatic and manual instrumentation. |

## Trace evidence for live execution

For **each runtime**, record run identity, environment, fixture version, runtime and model configuration, redacted inputs and outputs, run and model boundaries, latency, and usage or cost if available. Confirm the successful run and a controlled failure are visible, telemetry exports before exit, and observations are not duplicated. Mark unverified or unsupported fields explicitly. A service health check or a printed answer alone does not prove Langfuse received the trace.

## Design submission

- A workflow sketch and an input and output contract.
- A normal walkthrough and a case table with expected failure behavior.
- A trace coverage and measurement plan that explains the baseline and any tradeoffs.
- A variation that changes one input category or business requirement, using synthetic material.

Leave actual trace IDs, timings, and case results pending until live execution. Keep the design submission separate from the evidence record, and mark checks that you have not performed as unverified. Answer the review questions below as part of the design.

## Review questions

1. What proves that an application run reached Langfuse?
2. Which fields are captured for each runtime, and which are missing?
3. Why do different models prevent a fair framework performance comparison?

[Back to syllabus](syllabus.md)
