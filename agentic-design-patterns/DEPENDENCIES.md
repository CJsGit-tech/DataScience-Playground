# Dependency planning outline

The [supplied requirements](references/source-documents/README.md) are an unpinned input inventory, not a validated lockfile.

| Stage | Dependency responsibilities |
| --- | --- |
| Monitoring and first runs | Langfuse/telemetry, LangGraph, provider clients, OpenAI Agents SDK, Claude Agent SDK; integration packages verified later |
| Persistence | Application PostgreSQL and the selected checkpoint integration |
| MCP | FastMCP and a compatible client integration |
| RAG | LlamaIndex, Qdrant, embeddings; optional Docling and Ragas extensions |
| Remote agents | A2A client/server integration |
| Capstone service | FastAPI, configuration, HTTP client, optional artifact storage |

Verify external runtime prerequisites independently of pip packages. Record the supported service/SDK combination before writing install instructions. No requirements, project configuration, dependency installation, or lockfile is generated in this documentation-only stage.
