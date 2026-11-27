# Chapter 01 · Prompt Chaining · Syllabus

Part One — Fundamental Patterns · Suggested study allowance: 3–5 hours (planning estimate).

Typed stages and intermediate contracts. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md)

## Central question

How does prompt chaining improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Choose stage boundaries and define typed outputs
2. Separate extraction, validation, and report generation
3. Propagate state while preventing unsupported claims
4. Evaluate stage failures and cumulative quality

## Framework focus

Langfuse, LangGraph. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

One prompt produces a complete company brief.

## Reading

Atlas mapping: pattern chapter 01 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
