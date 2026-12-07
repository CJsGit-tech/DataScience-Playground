# AIoT with Agents

Build one factory operations application for an OEM/ODM electronics-manufacturing context through ordered lessons. A live fictional factory stream feeds a dashboard; agents investigate issues, retrieve cited procedures, coordinate specialists and apply operator-approved actions to simulated state.

## Start here: monitoring first

[Lesson 00 · Monitoring Your Agent](monitoring/README.md) is the first runnable checkpoint. Start Langfuse, run the LangGraph workflow and verify successful and deliberate-failure traces before adding factory features. The current exercise uses a fictional company summary.

The local `.env`, Docker Compose project name and service volumes are preserved. Its setup and optional Python example now live together in `monitoring/`. Refresh the existing environment from the monitoring directory:

```sh
cd monitoring
source .venv/bin/activate
python -m pip install -e .
python -m monitoring.examples run langgraph --provider openai
# Or use --provider anthropic after configuring its credentials.
```

For a first-time environment, follow the monitoring README’s complete setup instructions. The optional Python example entry is `python -m monitoring.examples run langgraph`.

## Project structure

```text
agentic-design-patterns-coding/
├── monitoring/                START HERE · Lesson 00, standalone setup
│   ├── compose.yaml               Langfuse and backing services
│   ├── scripts/                   Local configuration initializer
│   ├── examples/                  Optional LangGraph trace exercise
│   ├── tests/                     Contracts and live smoke workflow
│   ├── docs/
│   ├── pyproject.toml
│   └── requirements.txt           Example dependencies
├── chapters/                  Lessons 01–15, incrementally extending the app
├── application/               Planned shared factory application
│   ├── dashboard/
│   ├── factory_simulation/
│   ├── equipment_health/
│   ├── product_quality/
│   ├── energy_cooling/
│   ├── production_planning/
│   ├── material_replenishment/
│   ├── changeover_readiness/
│   ├── specialist_escalation/
│   └── shared/                   Future client-side integrations
├── skills/
├── fixtures/
├── evaluation/
├── infrastructure/
├── pyproject.toml             Factory application scaffold package
└── AGENTS.md
```


Only the standalone monitoring foundation is implemented. Planned directories contain scope notes, not executable features. The existing unrelated image-segmentation and monitoring-application projects remain outside this course.

## Lesson roadmap

| Lesson | Status | Deliverable |
| --- | --- | --- |
| [00 · Monitoring Your Agent](monitoring/README.md) | Runnable | LangGraph provider selection and verified Langfuse traces. |
| [01 · Stream a fictional factory](chapters/01-stream-a-fictional-factory/README.md) | Planned | Publish timestamped sensor readings and operational events, update the dashboard, and support deterministic replay. |
| [02 · Query and investigate equipment](chapters/02-investigate-equipment/README.md) | Planned | Route an equipment question, query bounded history and chain evidence into a structured investigation. |
| [03 · Retrieve factory knowledge](chapters/03-retrieve-factory-knowledge/README.md) | Planned | Use LlamaIndex to retrieve versioned manuals and procedures with source citations. |
| [04 · Investigate test failures and review conclusions](chapters/04-investigate-test-failures/README.md) | Planned | Compare passing and failing racks, gather independent evidence in parallel, and review hypotheses. |
| [05 · Explain energy and cooling anomalies](chapters/05-investigate-energy/README.md) | Planned | Compare consumption against production load and operating conditions. |
| [06 · Plan around a production disruption](chapters/06-replan-production/README.md) | Planned | Coordinate maintenance, quality and planning specialists to compare constraint-checked schedules. |
| [07 · Connect tools through MCP](chapters/07-connect-mcp-tools/README.md) | Planned | Expose shared factory query tools over MCP and investigate material shortages. |
| [08 · Approve and apply simulated actions](chapters/08-approve-simulated-actions/README.md) | Planned | Pause proposed actions for approval and apply accepted actions once to the simulator. |
| [09 · Prepare a process changeover](chapters/09-prepare-changeover/README.md) | Planned | Check recipe compatibility, calibration and SOP versions before a simulated change. |
| [10 · Delegate through A2A](chapters/10-delegate-through-a2a/README.md) | Planned | Send bounded tasks to a separately hosted specialist agent. |
| [11 · Recover within resource limits](chapters/11-recover-within-limits/README.md) | Planned | Bound retries, model calls, context, delegation and investigation duration. |
| [12 · Remember and resume investigations](chapters/12-remember-investigations/README.md) | Planned | Persist checkpoints and recall relevant past incidents with provenance and scope. |
| [13 · Improve from reviewed feedback](chapters/13-learn-from-feedback/README.md) | Planned | Evaluate versioned prompt, retrieval or skill improvements using verified outcomes and operator corrections. |
| [14 · Build and run Agent Skills](chapters/14-build-agent-skills/README.md) | Planned | Author reusable SKILL.md packages with references and optional bounded helper scripts. |
| [15 · Evaluate the connected factory demo](chapters/15-evaluate-connected-demo/README.md) | Planned | Integrate all seven use cases and the 20 selected patterns plus Agent Skills. |

## Seven connected use cases

Equipment health, product test/quality, energy/cooling, production replanning, material replenishment, changeover readiness and cross-site specialist escalation share one coherent fictional factory. Data arrives continuously; faults, stale readings and recoveries can be replayed. Approved actions update the simulator, and later events establish whether they worked.

## Stack and concept coverage

LangGraph coordinates workflows and OpenAI/Anthropic model calls. Langfuse observes and evaluates agent execution. Planned additions are LlamaIndex for versioned retrieval, MCP for tools, A2A for remote specialist tasks, and an Agent Skills loader for reusable procedures. Numerical checks and schedule feasibility belong in explicit tools.

The course covers original pattern IDs 00–16 and 18–20: monitoring, chaining, routing, parallelization, reflection, tools, planning, multi-agent coordination, memory, learning/adaptation, MCP, goals, recovery, human approval, RAG, A2A, resource limits, guardrails, evaluation and prioritization. Agent Skills is an additional capability. Dedicated reasoning-technique experiments (17) and exploration/discovery (21) remain deferred.

## Working guidelines

- Keep Lesson 00 and its optional example in monitoring; keep Lessons 01–15 in chapters and factory runtime code in application. Reuse features rather than cloning them per lesson.
- Organize behavior and focused tests by feature; extract shared adapters only when callers require them.
- Keep lesson setup, commands and links synchronized with actual code. Clearly label planned capabilities.
- Keep credentials local. Preserve citations, document applicability and data provenance.
- Bound planning, reviews, retries and delegation. Require approval for simulated state changes and verify outcomes separately.
- Evaluate reviewed feedback changes on held-out replay cases before promotion; retain rollback.

## Verification

From Lesson 00, run `python -m unittest discover -s tests -v`. These tests use fake model and Langfuse responses without Docker or provider keys. The manual live commands require running Langfuse and provider credentials. CI installs the standalone monitoring example package before running the same contracts; the manual live workflow selects a provider and model.

Later lessons must add their promised normal and failure checks, actual MCP/A2A exchanges and visible dashboard outcomes. A folder or plausible answer alone is not evidence that a capability works.
