# Chapter 20 · Prioritization · Syllabus

Part Four — Advanced Patterns · Suggested study allowance: 3–5 hours (planning estimate).

Eligibility, urgency, dependencies, fairness, tie-breaking. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 06](../../Chapters-06-Planning/README.md), [Chapter 11](../../Chapters-11-Goal-Setting-and-Monitoring/README.md), [Chapter 12](../../Chapters-12-Exception-Handling-and-Recovery/README.md), [Chapter 16](../../Chapters-16-Resource-Aware-Optimization/README.md)

## Central question

How does prioritization improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Separate task eligibility from priority
2. Define urgency, value, dependencies, and tie-breaking
3. Prevent starvation and handle new urgent work
4. Evaluate scheduling outcomes under load

## Framework focus

Langfuse, LangGraph. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

Process all research jobs in arrival order.

## Reading

Atlas mapping: pattern chapter 20 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
