# Study roadmap

Start with Langfuse monitoring and the three required runtime walkthroughs in Chapter 00. Continue through the 21 pattern chapters in atlas order. Chapter 00 includes a reference implementation and hands-on guide. Chapters 01–21 remain outlines; live execution and runtime assessment remain pending.

## Foundation

| Study | Chapter | Focus |
| --- | --- | --- |
| [ ] | [00 — Langfuse Monitoring and SDK Smoke Tests](Chapters-00-Langfuse-Monitoring-and-SDK-Smoke-Tests/README.md) | Langfuse monitoring first; three minimal runtime integrations |

## Part One — Fundamental Patterns

| Study | Chapter | Focus |
| --- | --- | --- |
| [ ] | [01 — Prompt Chaining](Chapters-01-Prompt-Chaining/README.md) | Typed stages and intermediate contracts |
| [ ] | [02 — Routing](Chapters-02-Routing/README.md) | Intent classification, explicit routes, fallback |
| [ ] | [03 — Parallelization](Chapters-03-Parallelization/README.md) | Independent branches, fan-out, merge, partial failures |
| [ ] | [04 — Reflection](Chapters-04-Reflection/README.md) | Generate, critique, revise, bounded termination |
| [ ] | [05 — Tool Use](Chapters-05-Tool-Use/README.md) | Tool schemas, validation, dispatch, authorization |
| [ ] | [06 — Planning](Chapters-06-Planning/README.md) | Structured plans, dependencies, step state, replanning |
| [ ] | [07 — Multi Agent](Chapters-07-Multi-Agent/README.md) | Supervisor, specialists, subgraph boundaries, handoff |

## Part Two — Memory, Adaptation, and Context

| Study | Chapter | Focus |
| --- | --- | --- |
| [ ] | [08 — Memory Management](Chapters-08-Memory-Management/README.md) | Conversation history, checkpoints, long-term facts, namespaces |
| [ ] | [09 — Learning and Adaptation](Chapters-09-Learning-and-Adaptation/README.md) | Feedback datasets, versioned prompts/policies, rollback |
| [ ] | [10 — Model Context Protocol](Chapters-10-Model-Context-Protocol/README.md) | MCP discovery, transport, client/server boundaries, permissions |
| [ ] | [11 — Goal Setting and Monitoring](Chapters-11-Goal-Setting-and-Monitoring/README.md) | Success criteria, progress, stalls, deadlines, stop rules |

## Part Three — Reliability and Knowledge

| Study | Chapter | Focus |
| --- | --- | --- |
| [ ] | [12 — Exception Handling and Recovery](Chapters-12-Exception-Handling-and-Recovery/README.md) | Transient/terminal failures, retry limits, idempotency, replay |
| [ ] | [13 — Human in the Loop](Chapters-13-Human-in-the-Loop/README.md) | Prepare, interrupt, authorize, approve/reject, resume |
| [ ] | [14 — Knowledge Retrieval RAG](Chapters-14-Knowledge-Retrieval-RAG/README.md) | LlamaIndex ingestion, Qdrant retrieval, evidence grading, grounded answers |

## Part Four — Advanced Patterns

| Study | Chapter | Focus |
| --- | --- | --- |
| [ ] | [15 — Inter Agent Communication A2A](Chapters-15-Inter-Agent-Communication-A2A/README.md) | Remote agents, discovery, task lifecycle, cancellation, identity boundaries |
| [ ] | [16 — Resource Aware Optimization](Chapters-16-Resource-Aware-Optimization/README.md) | Model routing, tokens, latency, concurrency, cost budgets |
| [ ] | [17 — Reasoning Techniques](Chapters-17-Reasoning-Techniques/README.md) | Decomposition, candidate generation, evidence-based verification |
| [ ] | [18 — Guardrails and Safety](Chapters-18-Guardrails-and-Safety/README.md) | Input/output policies, tool authorization, injection resistance |
| [ ] | [19 — Evaluation and Monitoring](Chapters-19-Evaluation-and-Monitoring/README.md) | Dataset design, regression experiments, online outcomes |
| [ ] | [20 — Prioritization](Chapters-20-Prioritization/README.md) | Eligibility, urgency, dependencies, fairness, tie-breaking |
| [ ] | [21 — Exploration and Discovery](Chapters-21-Exploration-and-Discovery/README.md) | Candidate frontier, novelty, evidence coverage, stopping |

## Milestone reviews

- Foundation: define the expected trace evidence for LangGraph, OpenAI Agents SDK, and Claude Agent SDK.
- A, after Chapter 07: a routed research workflow with justified delegation.
- B, after Chapter 11: durable context, controlled MCP tools, and measurable goals.
- C, after Chapter 14: recoverable, approval-aware, evidence-backed answers.
- D, after Chapter 21: bounded exploration, scheduling, and a reproducible evaluation plan.
- Final: the [company research assistant capstone](capstone/company-research-assistant/README.md).

## Suggested pace

Use the 12-week, 80–110-hour planning allowance in the [proposal](COURSE_PROPOSAL.md). Time is a study estimate, not measured runtime work. Chapters 00, 14, and 19 may warrant extra study time.

## Accelerated path

00 → 01 → 02 → 05 → 08 → 12 → 13 → 14 → 16 → 18 → 19 → capstone. Return to the remaining chapters for the full course. Respect each chapter's prerequisite list; review missing prerequisite concepts before attempting the accelerated exercise.

## How to track progress

Mark a chapter's outline reviewed separately from its practical lab completed. A paper walkthrough is sufficient for an outline review; runtime verification requires later implementation, real traces, and case-level results.
