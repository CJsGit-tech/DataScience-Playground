# Chapter 09 · Learning and Adaptation · Syllabus

Part Two — Memory, Adaptation, and Context · Suggested study allowance: 3–5 hours (planning estimate).

Feedback datasets, versioned prompts/policies, rollback. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 04](../../Chapters-04-Reflection/README.md), [Chapter 08](../../Chapters-08-Memory-Management/README.md)

## Central question

How does learning and adaptation improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Collect failures and distinguish feedback from training
2. Propose versioned prompt or policy changes
3. Evaluate candidates on held-out cases
4. Approve, reject, and roll back changes

## Framework focus

Langfuse, LangGraph. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

Keep one fixed prompt and policy version.

## Reading

Atlas mapping: pattern chapter 09 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |

Continue with the [guided lab](lab.md).
