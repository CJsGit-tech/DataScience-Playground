# Agentic Design Patterns

A practical study course for designing, implementing, and evaluating a company and industry research assistant.

**Current stage: Chapter 00 reference implementation; Chapters 01–21 remain outlines.** All 22 chapter directories (00–21) contain learning outcomes, lesson agendas, paper lab walkthroughs, exercises, assessments, evaluation plans, references, and study notes. Chapter 00 now includes a complete Python reference, local Compose configuration, empty learning workspaces, and a [hands-on guide](Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/docs/hands-on-guide.html). Live runs remain pending. Implementation for Chapters 01–21 is deferred.

Start with the [study roadmap](ROADMAP.md), then [Chapter 00: Langfuse Monitoring and SDK Smoke Tests](Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md). The approved design remains in [COURSE_PROPOSAL.md](COURSE_PROPOSAL.md).

## Learning approach

Set up Langfuse monitoring first in the planned practical course, then make simple connected runs with LangGraph, OpenAI Agents SDK, and Claude Agent SDK. Use LangGraph as the main pattern implementation path and Langfuse throughout. Selected later chapters compare the two agent SDKs. RAG uses LlamaIndex and Qdrant; protocol chapters cover FastMCP/MCP and A2A.

For Chapter 00, follow the hands-on guide to implement or run the reference and record real observations after execution. For Chapters 01–21, work through the design documents and describe expected behavior.

## Navigation

- [All chapters and milestones](ROADMAP.md)
- [Machine-readable curriculum](curriculum.yaml)
- [Glossary](glossary.md)
- [Troubleshooting plan](troubleshooting.md)
- [Source context](references/source-documents/README.md)
- [Shared synthetic fixtures](data/fixtures/README.md)
- [Evaluation approach](evaluation/README.md)
- [Capstone outline](capstone/company-research-assistant/README.md)

## Outline conventions

`lab.md` describes the future notebook; `examples/*/README.md` describes future runtime examples; `tests/README.md` describes future automated checks. Evaluation cases and rubrics are readable Markdown plans. For Chapters 01–21, runnable files and lockfiles remain deferred. Chapter 00 has entered implementation; its runtime acceptance remains pending. Metadata marks Chapter 00 as `reference_available`, Chapters 01–21 as `outline_ready`, and every live runtime assessment as `not_run`.
