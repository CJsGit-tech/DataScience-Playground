# Chapter 15 · Inter Agent Communication A2A · Syllabus

Part Four — Advanced Patterns · Suggested study allowance: 3–5 hours (planning estimate).

Remote agents, discovery, task lifecycle, cancellation, identity boundaries. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 07](../../Chapters-07-Multi-Agent/README.md), [Chapter 10](../../Chapters-10-Model-Context-Protocol/README.md), [Chapter 12](../../Chapters-12-Exception-Handling-and-Recovery/README.md)

## Central question

How does inter agent communication a2a improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Separate local delegation from remote interoperability
2. Define remote capabilities and task contracts
3. Plan task status, cancellation, and correlation
4. Handle duplicate requests and remote failures

## Framework focus

Langfuse, LangGraph, A2A SDK. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

Call a local specialist within the same application.

## Reading

Atlas mapping: pattern chapter 15 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
