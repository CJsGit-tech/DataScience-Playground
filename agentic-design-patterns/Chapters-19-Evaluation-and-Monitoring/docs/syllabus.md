# Chapter 19 · Evaluation and Monitoring · Syllabus

Part Four — Advanced Patterns · Suggested study allowance: 3–5 hours (planning estimate).

Dataset design, regression experiments, online outcomes. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 09](../../Chapters-09-Learning-and-Adaptation/README.md), [Chapter 14](../../Chapters-14-Knowledge-Retrieval-RAG/README.md), [Chapter 16](../../Chapters-16-Resource-Aware-Optimization/README.md), [Chapter 18](../../Chapters-18-Guardrails-and-Safety/README.md)

## Central question

How does evaluation and monitoring improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Build representative fixed datasets and rubric labels
2. Separate deterministic behavior from model quality
3. Compare versions with trace-linked experiments
4. Monitor live outcomes and turn failures into cases

## Framework focus

Langfuse, LangGraph. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

Review a few successful outputs manually.

## Reading

Atlas mapping: pattern chapter 19 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
