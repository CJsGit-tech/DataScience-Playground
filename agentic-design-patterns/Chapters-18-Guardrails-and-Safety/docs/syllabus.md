# Chapter 18 · Guardrails and Safety · Syllabus

Part Four — Advanced Patterns · Suggested study allowance: 3–5 hours (planning estimate).

Input/output policies, tool authorization, injection resistance. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 05](../../Chapters-05-Tool-Use/README.md), [Chapter 10](../../Chapters-10-Model-Context-Protocol/README.md), [Chapter 13](../../Chapters-13-Human-in-the-Loop/README.md), [Chapter 14](../../Chapters-14-Knowledge-Retrieval-RAG/README.md)

## Central question

How does guardrails and safety improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Map input, evidence, tool, and output trust boundaries
2. Define policies and action authorization
3. Design fail-closed checks and escalation
4. Evaluate attacks alongside legitimate requests

## Framework focus

Langfuse, LangGraph, OpenAI Agents SDK, Claude Agent SDK. Langfuse measurement accompanies the primary LangGraph path. SDK comparison outlines are included here.

## Baseline

Trust all supplied documents and requested tool actions.

## Reading

Atlas mapping: pattern chapter 18 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
