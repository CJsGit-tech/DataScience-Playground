# Chapter 13 · Human in the Loop · Syllabus

Part Three — Reliability and Knowledge · Suggested study allowance: 3–5 hours (planning estimate).

Prepare, interrupt, authorize, approve/reject, resume. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 05](../../Chapters-05-Tool-Use/README.md), [Chapter 08](../../Chapters-08-Memory-Management/README.md), [Chapter 12](../../Chapters-12-Exception-Handling-and-Recovery/README.md)

## Central question

How does human in the loop improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Separate action preparation from execution
2. Define reviewer identity and authority
3. Plan pause, restart, approval, and rejection
4. Prevent stale or malformed approval from authorizing work

## Framework focus

Langfuse, LangGraph, OpenAI Agents SDK, Claude Agent SDK. Langfuse measurement accompanies the primary LangGraph path. SDK comparison outlines are included here.

## Baseline

The assistant performs a simulated action immediately.

## Reading

Atlas mapping: pattern chapter 13 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
