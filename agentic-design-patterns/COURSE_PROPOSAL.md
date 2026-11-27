# Agentic Design Patterns — Course Proposal

Status: approved design; chapter outlines created 2026-11-27. Runtime implementation is deferred.

Current materials are indexed in [ROADMAP.md](ROADMAP.md). The design below includes future implementation paths; this documentation-only phase uses `lab.md`, example README files, and Markdown evaluation plans instead of runnable notebooks, source code, or test code.

## 1. Course goal

Learn to choose an agentic pattern, implement it, measure whether it helps, and explain its operational limits. The final deliverable is a reproducible research assistant with evidence-backed answers, durable execution, controlled tools, and an evaluation report.

Use one evolving project: **a company and industry research assistant**. Begin with a small, fixed corpus of synthetic company documents. Build extraction, routing, parallel research, evidence retrieval, review, and report generation incrementally. This connects to GoodMind without requiring live stock feeds or making investment recommendations.

Each chapter also has a small standalone exercise so that a learner can study it without finishing the entire application first.

Prerequisites: Python, async/await, HTTP/JSON, basic testing, Git, Docker fundamentals, and basic LLM prompting. Familiarity with FastAPI is useful for the final service. No frontend is required for the core course.

## 2. Source context and curriculum decisions

| Source | What it contributes | How the course uses it |
| --- | --- | --- |
| `agentic_design_patterns_study_atlas_v3.html` | 21 pattern chapters in four parts; seven setup lessons; objectives, framework mappings, exercises, and documentation links | Preserve chapter numbering and part boundaries; expand the atlas into lessons, runnable labs, and assessed outcomes |
| `requirements.txt` | Observability, orchestration, RAG, protocols, API, storage, and testing dependencies | Treat as the supplied unpinned dependency inventory; resolve compatible versions during implementation |

The atlas is a reference map rather than a complete runnable course. It explicitly excludes implementation code and says its Docker instructions were not deployment-tested. Its OpenAI/Claude links were retained from an earlier revision rather than individually rechecked. Source version claims and links must be verified when writing runnable lessons; this proposal does not certify them.

### Recommended organization

- Preserve **Chapters-01 through Chapters-21** so the atlas and book references remain easy to follow.
- Add **Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests** to establish monitoring first, then run minimal LangGraph, OpenAI Agents SDK, and Claude Agent SDK examples connected to Langfuse.
- Keep chapter directories directly under the course root. Represent the four parts in the roadmap and metadata rather than adding another folder level.
- Implement every core pattern with LangGraph; make Langfuse measurement part of every lab.
- Require an introductory Langfuse-connected run for all three runtimes in Chapter 00. Use OpenAI Agents SDK and Claude Agent SDK for selected deeper comparisons afterward, with conceptual mappings in all chapters.
- Introduce basic validation, budgets, and evaluation in Chapter 00; Chapters 16, 18, and 19 deepen these subjects.
- Use Markdown as the editable course source. A browsable HTML index can be generated later from the same chapter metadata.

## 3. Framework responsibilities

| Framework or component | Course responsibility | First substantial use | Study depth |
| --- | --- | --- | --- |
| Langfuse + OpenTelemetry | Trace runs, model/tool boundaries, outcomes, latency, available usage/cost data; datasets and experiments | Chapter 00 | Required throughout |
| LangGraph | State, control flow, branching, concurrency, subgraphs, persistence, interrupts | Chapter 00 | Primary implementation in all 21 chapters |
| OpenAI Agents SDK | First monitored run; later compare tool use, delegation, sessions, approval, and run behavior | Chapter 00 | Required setup smoke test, then selected comparison labs |
| Claude Agent SDK | First monitored run; later compare tool access, subagents, sessions, permissions, and hooks | Chapter 00 | Required setup smoke test, then selected comparison labs; runtime prerequisites documented separately |
| LlamaIndex | Document ingestion, chunking, retrieval integration, evidence provenance | Chapter 14 | Required RAG lab |
| Qdrant + qdrant-client | Store/query embeddings and apply metadata filters | Chapter 14 | Required RAG lab |
| Docling | Parse a bounded sample of PDFs/documents before indexing | Chapter 14 | Optional document-format extension after a plain-text baseline |
| FastMCP + MCP client integration | Expose and consume a research tool through MCP | Chapter 10 | Required protocol lab; LangChain MCP adapters are an optional integration |
| A2A SDK | Remote task exchange between independently running agents | Chapter 15 | Required advanced lab; can be skipped on the accelerated path |
| PostgreSQL + psycopg + LangGraph checkpoint integration | Durable task execution; later approval/restart exercises | Chapters 00 and 08 | Local baseline first, durable backend in Chapter 08 |
| FastAPI + Uvicorn + Pydantic settings + HTTPX | Serve research jobs, stream progress, validate configuration, call services | Capstone | Required final service; small service examples where protocols need them |
| pytest + pytest-asyncio | Deterministic behavior, failure injection, async integration checks | Chapter 00 | Required throughout |
| Ragas | Selected retrieval/answer quality experiments alongside explicit rubrics | Chapters 14 and 19 | Advanced evaluation extension |
| boto3 / S3-compatible storage | Optional artifact storage; distinguish application storage from Langfuse's own infrastructure | Capstone | Optional |
| React/TypeScript | Optional viewer for jobs and reports | Capstone extension | Outside the Python course baseline |

Use the provider clients and embedding integrations from the supplied requirements as needed. Start with one model provider and one embedding configuration, then compare alternatives. FastEmbed is an optional local embedding path. Heavy local embedding dependencies remain optional. Do not add a reranker or pgvector to the baseline.

Do not introduce the high-level LangChain agent runtime as another course framework. Label any LangChain-compatible callbacks, model wrappers, or MCP adapters as integrations.

## 4. Chapter roadmap

Folder names follow `Chapters-<two-digit-number>-<Topic>`. All names below are proposed, not existing chapter directories.

### Foundation

| Proposed folder | Study focus | Lab outcome / completion evidence |
| --- | --- | --- |
| `Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests` | Langfuse monitoring first; three minimal runtime integrations | See a real trace for LangGraph, OpenAI Agents SDK, and Claude Agent SDK; inspect an injected failure and record integration coverage |

Chapter 00 lesson sequence:

1. **Set up Langfuse monitoring.** Understand the service boundaries, review/pin the deployment configuration, start the monitoring stack, and create a course project. This is the first hands-on lesson.
2. **Prepare application connections.** Set up the Python environment, runtime prerequisites, provider access, Langfuse configuration, and redaction. Document prerequisites independently for each SDK.
3. **Run LangGraph → Langfuse.** Build the smallest useful graph containing one model-call node. Send one short prompt and inspect the resulting trace before introducing graph patterns.
4. **Run OpenAI Agents SDK → Langfuse.** Run one agent with one short request. Inspect the corresponding Langfuse trace and identify run/model observations captured by the selected integration.
5. **Run Claude Agent SDK → Langfuse.** Run one agent with one short request. Inspect the corresponding Langfuse trace and document what the selected integration captures.
6. **Inspect and compare the three runs.** Use the same task, such as summarizing a fixed synthetic company paragraph in one sentence. Tag each run with framework, environment, release, and a unique run ID. Compare telemetry coverage rather than treating different models as a controlled framework benchmark.
7. **Verify failure visibility.** Inject a controlled application error for each integration, confirm the failed run is visible, and check that short-lived processes export their telemetry. Record missing token/cost fields explicitly rather than inventing values.
8. **Close the setup milestone.** Complete the trace checklist; document restart, backup/restore, maintenance, and upgrade procedures. Learn only the graph basics needed for the first example; expand control flow in subsequent chapters, persistence in Chapter 08, and approvals in Chapter 13.

The seven atlas setup lessons remain reference material: architecture (00.1), deployment (00.2), configuration (00.3), integration (00.4), smoke tests (00.5), operations (00.6), and graph foundations (00.7). This course expands the integration lesson to all three runtimes.

Chapter 00 folder layout:

```text
Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/
├── README.md          Chapter overview
├── docs/              Syllabus, lessons, lab, and reference material
├── video/             Final introduction and editable video project
└── src/               Chapter code and Docker Compose configuration as implemented
```

Chapter 00 exit criteria apply to **each** runtime:

- A documented command produces an answer and a trace that can be found in the course Langfuse project.
- The learner can identify the run and model-call boundaries, input/output, latency, and available usage/cost fields; unsupported fields and gaps are recorded.
- A controlled failure is identifiable, telemetry is exported before process exit, and secrets are excluded.
- The checklist records runtime and integration versions plus the observed result. A healthy dashboard alone does not pass the integration check.

These are planned labs; integrations and compatibility must be verified against official documentation during implementation. No SDK connection or monitored run has been executed as part of this proposal update.

### Part One — Fundamental patterns

| Proposed folder | Study focus | Lab outcome / completion evidence |
| --- | --- | --- |
| `Chapters-01-Prompt-Chaining` | Typed stages and intermediate contracts | Extract company facts, validate them, and create a brief; invalid output prevents later stages |
| `Chapters-02-Routing` | Intent classification, explicit routes, fallback | Route company, product, and unsupported questions; report accuracy on labeled cases |
| `Chapters-03-Parallelization` | Independent branches, fan-out, merge, partial failures | Research separate document sections concurrently; merge once per result and measure elapsed time versus serial execution |
| `Chapters-04-Reflection` | Generate, critique, revise, bounded termination | Review a draft against a fixed rubric; compare first-pass and final quality and cost |
| `Chapters-05-Tool-Use` | Tool schemas, validation, dispatch, authorization | Call a synthetic company-data tool; handle malformed arguments and failures; compare SDK approaches |
| `Chapters-06-Planning` | Structured plans, dependencies, step state, replanning | Execute a research plan, detect blocked/cyclic work, and revise after a failed step |
| `Chapters-07-Multi-Agent` | Supervisor, specialists, subgraph boundaries, handoff | Coordinate researcher, reviewer, and writer roles; compare against a single-agent baseline |

Milestone A: a traced research workflow that routes requests, gathers facts, reviews drafts, and produces a structured report.

### Part Two — Memory, adaptation, and context

| Proposed folder | Study focus | Lab outcome / completion evidence |
| --- | --- | --- |
| `Chapters-08-Memory-Management` | Conversation history, checkpoints, long-term facts, namespaces | Resume after restart using PostgreSQL; demonstrate thread/user isolation and selective deletion |
| `Chapters-09-Learning-and-Adaptation` | Feedback datasets, versioned prompts/policies, rollback | Turn a failure into a regression case; accept or reject a candidate change on held-out examples |
| `Chapters-10-Model-Context-Protocol` | MCP discovery, transport, client/server boundaries, permissions | Expose a research tool with FastMCP, consume it from the workflow, and handle disconnection and untrusted results |
| `Chapters-11-Goal-Setting-and-Monitoring` | Success criteria, progress, stalls, deadlines, stop rules | Stop on success, stalled progress, or exhausted budget and expose a clear terminal status |

Milestone B: a resumable research assistant with controlled external tools, explicit goals, and a measured feedback loop. Adaptation means evaluated application changes; persistence does not imply model training.

### Part Three — Reliability and knowledge

| Proposed folder | Study focus | Lab outcome / completion evidence |
| --- | --- | --- |
| `Chapters-12-Exception-Handling-and-Recovery` | Transient/terminal failures, retry limits, idempotency, replay | Inject a timeout and a crash after a simulated side effect; resume without duplicating that effect |
| `Chapters-13-Human-in-the-Loop` | Prepare, interrupt, authorize, approve/reject, resume | Pause a proposed action; restart; resume with a validated approval or rejection |
| `Chapters-14-Knowledge-Retrieval-RAG` | LlamaIndex ingestion, Qdrant retrieval, evidence grading, grounded answers | Ingest the course corpus, answer with document citations, and abstain when evidence is insufficient |

Chapter 14 supporting lesson sequence: corpus/schema → plain-text ingestion → chunking/embedding → Qdrant metadata and filters → retrieval evaluation → LangGraph retrieval/grade/answer flow → citation verification → optional Docling parsing and Ragas experiments. No reranker is required.

Milestone C: an evidence-backed assistant that survives expected failures, requests approval when needed, and can demonstrate where its answers came from.

### Part Four — Advanced patterns

| Proposed folder | Study focus | Lab outcome / completion evidence |
| --- | --- | --- |
| `Chapters-15-Inter-Agent-Communication-A2A` | Remote agents, discovery, task lifecycle, cancellation, identity boundaries | Run a separate research agent service and exchange tasks; handle timeout, duplicate submission, and incompatible payloads |
| `Chapters-16-Resource-Aware-Optimization` | Model routing, tokens, latency, concurrency, cost budgets | Compare quality/cost/latency under fixed workloads; stop work at an application-defined budget |
| `Chapters-17-Reasoning-Techniques` | Decomposition, candidate generation, evidence-based verification | Compare candidate strategies on observable answers and verification results; measure accuracy versus added cost |
| `Chapters-18-Guardrails-and-Safety` | Input/output policies, tool authorization, injection resistance | Reject unauthorized actions, isolate untrusted document instructions, and measure false positives and policy escapes |
| `Chapters-19-Evaluation-and-Monitoring` | Dataset design, regression experiments, online outcomes | Run a fixed suite, compare versions, review failure categories, and produce an evaluation report |
| `Chapters-20-Prioritization` | Eligibility, urgency, dependencies, fairness, tie-breaking | Schedule research jobs reproducibly; test urgent insertion, blocked jobs, ties, and starvation |
| `Chapters-21-Exploration-and-Discovery` | Candidate frontier, novelty, evidence coverage, stopping | Explore a synthetic industry corpus; prevent repeated work and stop on coverage or budget criteria |

Milestone D: a measured and bounded research service with optional remote-agent collaboration, reproducible scheduling, and a defensible evaluation report.

## 5. Standard chapter package

Each chapter has a short overview and two student documents.

| Relative path | Purpose |
| --- | --- |
| `README.md` | Chapter overview and links to the syllabus and lab |
| `docs/syllabus.md` | Prerequisites, learning sequence, and reading |
| `docs/lab.md` | Guided walkthrough, synthetic inputs, expected outcomes, evidence, and review questions |
| `src/` | Implementation, tests, and Docker Compose as needed |
| `video/` | Final video and its editable source when produced |

Course metadata and chapter links live in [curriculum.yaml](curriculum.yaml). Chapter 00 plans LangGraph, OpenAI Agents SDK, and Claude Agent SDK smoke tests. Later SDK comparison labs are planned for Chapters 05, 07, 08, 10, 13, and 18.

Keep generated traces, notebook outputs, reports, and caches in ignored output directories. Keep credentials and raw private traces out of version control.

## 6. Shared supporting files and directories

These are proposed future paths, not a scaffold created by this proposal.

| Root path | Supporting content |
| --- | --- |
| `README.md` | Course entry point and links to parts, chapters, setup, and capstone |
| `COURSE_PROPOSAL.md` | This design and its pending implementation scope |
| `ROADMAP.md` | Study sequence, milestones, prerequisites, and progress checklist |
| `curriculum.yaml` | Ordered chapter index used to build navigation and validate chapter metadata |
| `references/source-documents/` | Unmodified copies of the two supplied documents, plus a provenance README |
| `requirements.txt` | Preserve supplied inventory at first; document its unpinned status |
| `pyproject.toml` and `uv.lock` | Tested environment and optional dependency groups once compatibility is validated |
| `.env.example` | Application configuration names with placeholders only |
| `infrastructure/langfuse/` | Reviewed Compose configuration, service versions, setup/runbook, backup/restore notes |
| `infrastructure/application-services/` | Qdrant and application PostgreSQL configuration; separate lifecycle from telemetry services |
| `src/course_shared/` | Small reusable configuration, telemetry, schemas, and model-client helpers extracted when repetition justifies them |
| `data/fixtures/` | Synthetic documents, companies, questions, expected citations, and provenance metadata |
| `evaluation/` | Shared runner, baseline datasets, rubric definitions, and version-comparison reporting |
| `scripts/` | Setup checks, example runners, chapter-metadata/link validation, and later HTML index generation |
| `templates/` | Chapter and evaluation templates for consistent expansion |
| `glossary.md` | Agent, workflow, checkpoint, memory, tool, MCP, A2A, trace, and evaluation vocabulary |
| `troubleshooting.md` | Verified recurring setup/runtime issues and fixes |
| `capstone/` | Research service brief, implementation, API contracts, evaluations, and final report |

Install only the dependency groups needed for the current stage. Proposed groups: core orchestration/observability/testing; PostgreSQL persistence; SDK comparisons; MCP; RAG; A2A; API/storage. Keep the supplied requirements inventory and the tested environment clearly distinguished. Docker services and optional Claude runtime prerequisites are separate from Python package installation.

## 7. Learning order and time budget

Estimated effort is a planning allowance, not a completion guarantee: **80–110 hours**, spread over roughly **12 weeks at 7–9 hours/week**. SDK extensions, model experiments, and infrastructure troubleshooting may add time.

| Suggested period | Chapters / work | Checkpoint |
| --- | --- | --- |
| Week 1 | 00 | Langfuse monitoring plus verified traces from all three runtimes |
| Weeks 2–3 | 01–05 | Typed, routed, parallel, reviewed tool workflow |
| Week 4 | 06–07 | Milestone A; compare single versus multi-agent behavior |
| Weeks 5–6 | 08–11 | Milestone B; persistence, feedback, MCP, bounded goals |
| Weeks 7–8 | 12–14 | Milestone C; recovery, approval, RAG and citations |
| Week 9 | 15–16 | Remote task exchange and resource tradeoffs |
| Week 10 | 17–19 | Verification strategies, guardrails, evaluation report |
| Week 11 | 20–21 | Scheduling and bounded exploration |
| Week 12 | Capstone integration and final review | Demonstrate and explain the complete service |

Default order follows the atlas. For a faster product-building path, use 00 → 01 → 02 → 05 → 08 → 12 → 13 → 14 → 16 → 18 → 19 → capstone, then return to the remaining chapters. Optional SDK comparison labs can be deferred. The complete course still covers all 21 patterns.

RAG does not block earlier chapters: they operate on supplied text or deterministic fixtures. Early chapters include a basic evaluation rubric, limits, and argument validation so learners do not have to wait for Chapters 16, 18, or 19 to use them.

## 8. Assessment and completion

Every chapter follows: **understand → inspect a baseline → implement → inject failure → measure → explain the tradeoff**.

A chapter is complete when the learner can:

1. Explain when the pattern helps and when a simpler workflow is sufficient.
2. Run the reference example and independent exercise with documented commands.
3. Pass deterministic behavior checks and demonstrate at least one meaningful failure case.
4. Find the corresponding Langfuse trace, identify the important boundaries, and explain the outcome.
5. Record the relevant outcome, latency, and available usage/cost measurements against a baseline.
6. Write a short decision note explaining the result and limitations.

Separate deterministic checks from live-model evaluation. Use small fake model/tool responses for routing, state, limits, retries, and authorization tests. Run model quality experiments explicitly on fixed datasets; record provider/model identity, prompts, corpus version, dependency versions, and evaluator configuration. Establish numeric thresholds per lab after measuring a baseline; do not invent passing quality scores in advance.

## 9. Capstone acceptance criteria

The final research assistant should accept a company or industry question and produce a structured report with claims, document references, uncertainty, and a clear completion status.

Required demonstrations:

- Reproduce a run from documented setup and a versioned synthetic corpus.
- Route the request and retrieve relevant evidence through LlamaIndex/Qdrant.
- Show a simple single-agent baseline and justify any additional specialists.
- Resume a persisted job after restart; show recovery without duplicate simulated actions.
- Require a validated human decision before a designated action.
- Stop at configured iteration/time/cost-policy limits and report why execution stopped.
- Abstain on unsupported claims and verify citation targets against the fixture corpus.
- Show traces and an evaluation report covering ordinary questions, weak evidence, tool failures, and injected document instructions.
- Serve job submission, status, and result through a documented FastAPI interface.

Advanced extension: delegate one task to an independent A2A service. Optional extensions: SDK implementation comparison, a report viewer, object-storage artifacts, and local embedding experiments.

## 10. Implementation sequence after review

1. Confirm this chapter naming, LangGraph-first depth, and research-assistant project direction.
2. Preserve the source documents; create the roadmap, chapter metadata, and lightweight templates.
3. Implement and run Chapter 00 monitoring setup and all three runtime smoke tests, followed by Chapter 01 as a representative course slice; validate infrastructure and dependency compatibility.
4. Adjust the chapter template based on that slice before expanding the remaining chapters.
5. Build the rest in milestone order, running the relevant examples and assessments as each chapter is added.
6. Generate the navigable HTML index from the same metadata, then integrate and assess the capstone.

Current stage: all 22 chapter outlines and supporting documentation have been created. Framework installation, runnable examples, executable notebooks, automated tests, deployments, and live verification remain deferred at the user's request.
