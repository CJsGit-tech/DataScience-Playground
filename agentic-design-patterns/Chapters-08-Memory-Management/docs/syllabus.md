# Chapter 08 · Memory Management · Syllabus

Part Two — Memory, Adaptation, and Context · Suggested study allowance: 3–5 hours (planning estimate).

Conversation history, checkpoints, long-term facts, namespaces. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 01](../../Chapters-01-Prompt-Chaining/README.md), [Chapter 07](../../Chapters-07-Multi-Agent/README.md)

## Central question

How does memory management improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Separate history, task state, and long-term facts
2. Design thread and user namespaces
3. Plan durable resume and selective retention
4. Evaluate isolation, deletion, and stale memories

## Framework focus

Langfuse, LangGraph, OpenAI Agents SDK, Claude Agent SDK. Langfuse measurement accompanies the primary LangGraph path. SDK comparison outlines are included here.

## Baseline

Each request starts with no retained state.

## Reading

Atlas mapping: pattern chapter 08 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
