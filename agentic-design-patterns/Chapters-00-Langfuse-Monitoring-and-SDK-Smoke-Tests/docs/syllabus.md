# Chapter 00 — Syllabus

**Prerequisites:** Python, HTTP and JSON, Git, and Docker fundamentals. No prior chapter is required. Allow 6–8 hours as a planning estimate.

## Central question

How do Langfuse monitoring and SDK smoke tests help us understand the research assistant’s behavior, and what complexity do they introduce?

## Baseline to examine

A monitoring dashboard with no application telemetry.

## Learning sequence

This eight-part sequence is the **design syllabus**. For the guided build, use the [hands-on guide](hands-on-guide.html), which expands the work into eleven implementation lessons. Complete the build before attempting the lab's live trace checks.

| Lesson | What you’ll design |
| --- | --- |
| 1. Langfuse setup | Map the application, telemetry receiver, worker, and backing services. Plan a course project and separate health, ingestion, and storage checks. |
| 2. Application connections | Record Python and model prerequisites, reachable endpoints, credentials, redaction, run metadata, and export at shutdown. |
| 3. LangGraph | Sketch one model-call node with input and output state. Mark the run and model observations. |
| 4. OpenAI Agents SDK | Define one agent, one request, and a completion condition. Identify what the integration captures and where application instrumentation might be needed. |
| 5. Claude Agent SDK | Plan runtime, model, and Langfuse access, with narrowly scoped tools and an expected trace shape. |
| 6. Trace coverage | Compare captured, missing, unsupported, and unverified fields. Record model differences before interpreting latency. |
| 7. Failure visibility | Plan a controlled error and distinguish an application failure from a failed export. |
| 8. Operations review | Record versions and plan restart, persistence, backup, restore, upgrade, and rollback checks. |

## Reading

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [hands-on implementation guide](hands-on-guide.html) and [lab cases](lab.md). The [chapter overview](../README.md) links to the final introduction video.
