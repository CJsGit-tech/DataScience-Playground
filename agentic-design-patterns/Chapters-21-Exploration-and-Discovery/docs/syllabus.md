# Chapter 21 · Exploration and Discovery · Syllabus

Part Four — Advanced Patterns · Suggested study allowance: 3–5 hours (planning estimate).

Candidate frontier, novelty, evidence coverage, stopping. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 03](../../Chapters-03-Parallelization/README.md), [Chapter 06](../../Chapters-06-Planning/README.md), [Chapter 14](../../Chapters-14-Knowledge-Retrieval-RAG/README.md), [Chapter 16](../../Chapters-16-Resource-Aware-Optimization/README.md), [Chapter 19](../../Chapters-19-Evaluation-and-Monitoring/README.md), [Chapter 20](../../Chapters-20-Prioritization/README.md)

## Central question

How does exploration and discovery improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Define an evidence frontier and exploration objective
2. Track visited candidates and source provenance
3. Rank novelty and expand useful branches
4. Stop at coverage, marginal value, or budget limits

## Framework focus

Langfuse, LangGraph. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

Read only the first matching company document.

## Reading

Atlas mapping: pattern chapter 21 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
