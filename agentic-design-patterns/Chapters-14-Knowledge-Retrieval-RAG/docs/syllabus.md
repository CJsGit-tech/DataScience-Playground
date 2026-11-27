# Chapter 14 · Knowledge Retrieval RAG · Syllabus

Part Three — Reliability and Knowledge · Suggested study allowance: 3–5 hours (planning estimate).

LlamaIndex ingestion, Qdrant retrieval, evidence grading, grounded answers. The chapter develops this capability through a company and industry research assistant using synthetic material.

## Prerequisites

[Chapter 00](../../Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md), [Chapter 01](../../Chapters-01-Prompt-Chaining/README.md), [Chapter 02](../../Chapters-02-Routing/README.md), [Chapter 05](../../Chapters-05-Tool-Use/README.md), [Chapter 08](../../Chapters-08-Memory-Management/README.md), [Chapter 12](../../Chapters-12-Exception-Handling-and-Recovery/README.md)

## Central question

How does knowledge retrieval rag improve the research assistant, and what additional complexity does it introduce?

## Learning sequence

1. Design corpus identity, provenance, and access scope
2. Outline LlamaIndex ingestion and chunking
3. Plan embeddings, Qdrant collections, and filters
4. Evaluate retrieval before grounded generation
5. Route weak evidence to rewrite or abstention
6. Verify citations and assess optional Docling/Ragas extensions

## Framework focus

Langfuse, LangGraph, LlamaIndex, Qdrant. Langfuse measurement accompanies the primary LangGraph path. Other SDK mappings are conceptual reading topics; separate runtime exercises are deferred.

## Baseline

Answer using the entire small supplied paragraph.

## Reading

Atlas mapping: pattern chapter 14 in `agentic_design_patterns_study_atlas_v3.html`. See [source provenance](../../references/source-documents/README.md).

| Source | Reading purpose |
| --- | --- |
| [Langfuse](https://langfuse.com/docs) | Find observation and evaluation guidance relevant to the chapter. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Find state and control-flow guidance for the design. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | Compare runtime boundaries and host responsibilities. |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Compare runtime, permissions, and session responsibilities. |
| [LlamaIndex](https://docs.llamaindex.ai/) | Plan ingestion and retrieval reading. |
| [Qdrant](https://qdrant.tech/documentation/) | Plan vector storage and metadata-filter reading. |

Continue with the [guided lab](lab.md).
