# Chapter 05 · Tool Use · Syllabus

Part One — Fundamental Patterns · Suggested study allowance: 3–5 hours (planning estimate).

Tool schemas, validation, dispatch, authorization. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 01](../../Chapters-01-Prompt-Chaining/README.md), [Chapter 02](../../Chapters-02-Routing/README.md)

## Central question

How does tool use improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Distinguish tool selection from authorized execution
2. Design input and output contracts
3. Handle unavailable tools and malformed responses
4. Compare runtime tool boundaries and tracing

## Framework focus

Langfuse, LangGraph, OpenAI Agents SDK, Claude Agent SDK. Langfuse measurement accompanies the primary LangGraph path. SDK comparison outlines are included here.

## Baseline

A host application calls one fixed synthetic lookup directly.

## Reading

Atlas mapping: pattern chapter 05 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
