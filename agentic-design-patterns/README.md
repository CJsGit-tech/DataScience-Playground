# Agentic Design Patterns

A practical study course for designing, implementing, and evaluating a company and industry research assistant.

**Current stage: course outlines.** All 22 chapter directories (00–21) contain learning outcomes, lesson agendas, paper lab walkthroughs, exercises, assessments, evaluation plans, references, and study notes. Implementation code, executable notebooks, dependencies, deployment configuration, and live runs are deferred.

Start with the [study roadmap](ROADMAP.md), then [Chapter 00: Langfuse Monitoring and SDK Smoke Tests](Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md). The approved design remains in [COURSE_PROPOSAL.md](COURSE_PROPOSAL.md).

## Learning approach

Set up Langfuse monitoring first in the planned practical course, then make simple connected runs with LangGraph, OpenAI Agents SDK, and Claude Agent SDK. Use LangGraph as the main pattern implementation path and Langfuse throughout. Selected later chapters compare the two agent SDKs. RAG uses LlamaIndex and Qdrant; protocol chapters cover FastMCP/MCP and A2A.

At this stage, work through the documents and describe expected behavior. Record real observations only after a later implementation is executed.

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

`lab.md` describes the future notebook; `examples/*/README.md` describes future runtime examples; `tests/README.md` describes future automated checks. Evaluation cases and rubrics are readable Markdown plans. No runnable files or lockfiles are created until implementation and dependency verification begin. Metadata marks every chapter as `outline_ready` and every runtime assessment as `not_run`.
