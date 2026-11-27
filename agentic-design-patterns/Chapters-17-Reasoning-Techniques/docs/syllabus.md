# Chapter 17 · Reasoning Techniques · Syllabus

Part Four — Advanced Patterns · Suggested study allowance: 3–5 hours (planning estimate).

Decomposition, candidate generation, evidence-based verification. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 03](../../Chapters-03-Parallelization/README.md), [Chapter 04](../../Chapters-04-Reflection/README.md), [Chapter 14](../../Chapters-14-Knowledge-Retrieval-RAG/README.md), [Chapter 16](../../Chapters-16-Resource-Aware-Optimization/README.md)

## Central question

How does reasoning techniques improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Choose observable decomposition and evidence artifacts
2. Generate bounded candidate alternatives
3. Verify candidates against external evidence
4. Compare selection strategies without hidden reasoning access

## Framework focus

Langfuse, LangGraph. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

Generate one answer and accept it without verification.

## Reading

Atlas mapping: pattern chapter 17 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
