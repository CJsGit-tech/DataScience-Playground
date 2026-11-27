# Chapter 10 · Model Context Protocol · Syllabus

Part Two — Memory, Adaptation, and Context · Suggested study allowance: 3–5 hours (planning estimate).

MCP discovery, transport, client/server boundaries, permissions. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 05](../../Chapters-05-Tool-Use/README.md), [Chapter 08](../../Chapters-08-Memory-Management/README.md)

## Central question

How does model context protocol improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Identify MCP client, server, and tool boundaries
2. Outline FastMCP tool discovery and invocation
3. Validate permissions and untrusted tool results
4. Compare framework integrations and failure handling

## Framework focus

Langfuse, LangGraph, OpenAI Agents SDK, Claude Agent SDK, FastMCP. Langfuse measurement accompanies the primary LangGraph path. SDK comparison outlines are included here.

## Baseline

The workflow calls a local lookup function.

## Reading

Atlas mapping: pattern chapter 10 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
