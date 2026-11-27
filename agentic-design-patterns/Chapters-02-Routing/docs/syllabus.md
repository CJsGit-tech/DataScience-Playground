# Chapter 02 · Routing · Syllabus

Part One — Fundamental Patterns · Suggested study allowance: 3–5 hours (planning estimate).

Intent classification, explicit routes, fallback. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 01](../../Chapters-01-Prompt-Chaining/README.md)

## Central question

How does routing improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Define intents and allowed destinations
2. Separate model classification from routing policy
3. Handle uncertainty and unsupported labels
4. Evaluate routes by category and fallback behavior

## Framework focus

Langfuse, LangGraph. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

Every question enters the same company-summary workflow.

## Reading

Atlas mapping: pattern chapter 02 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
