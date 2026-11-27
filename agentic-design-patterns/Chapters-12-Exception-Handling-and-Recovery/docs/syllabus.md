# Chapter 12 · Exception Handling and Recovery · Syllabus

Part Three — Reliability and Knowledge · Suggested study allowance: 3–5 hours (planning estimate).

Transient/terminal failures, retry limits, idempotency, replay. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 05](../../Chapters-05-Tool-Use/README.md), [Chapter 08](../../Chapters-08-Memory-Management/README.md), [Chapter 11](../../Chapters-11-Goal-Setting-and-Monitoring/README.md)

## Central question

How does exception handling and recovery improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Classify transient, permanent, and unknown failures
2. Set retry and recovery boundaries
3. Use durable state and idempotency for side effects
4. Review crash/replay evidence

## Framework focus

Langfuse, LangGraph. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

Any tool failure aborts the entire job.

## Reading

Atlas mapping: pattern chapter 12 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
