# AIoT with Agents

Build one factory operations application for an OEM/ODM electronics-manufacturing context through ordered lessons. A live fictional factory stream feeds a dashboard; agents investigate issues, retrieve cited procedures, coordinate specialists and apply operator-approved actions to simulated state.

## Start here: monitoring first

[Lesson 00 · Monitoring Your Agent](monitoring/README.md) is the first runnable checkpoint. Start Langfuse, run the LangGraph workflow and verify successful and deliberate-failure traces before adding factory features. The current exercise uses a fictional company summary.

### Start Langfuse

Install Python 3.12 or newer and start Docker with Compose available. On macOS with Homebrew, use `brew install python@3.12` if you need Python 3.12. If Homebrew exposes it as `python3.12`, substitute that command for `python3` below.

From the course root (`agentic-design-patterns-coding/`), run these commands. The initializer preserves an existing `.env`.

```sh
cd monitoring
python3 scripts/init_env.py
docker compose config --quiet
docker compose up -d --wait
curl --fail http://localhost:3100/api/public/health
```

Open [Langfuse](http://localhost:3100) and sign in with `LANGFUSE_INIT_USER_EMAIL` and `LANGFUSE_INIT_USER_PASSWORD` from `monitoring/.env`.

### Install the Python exercise

From `monitoring/`, create and activate the virtual environment, install the example package, and run the offline tests.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
```

For the live exercise, publish the initial template with `python scripts/seed_prompt.py`. Then set `OPENAI_API_KEY` and `OPENAI_MODEL` in `monitoring/.env`, then run:

```sh
python -m monitoring.examples run langgraph --provider openai
```

For Anthropic, set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` and use `--provider anthropic`. Use the [monitoring guide](monitoring/README.md) for existing checkout migration and trace verification.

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
├── application/               Shared factory application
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


The standalone monitoring foundation and Chapter 001 streaming foundation are implemented. Four synthetic event types feed PostgreSQL history/current state and a read-only dashboard with Temperature, Orders and Materials views. Quality holds and recovery, recurring orders, cancellations/returns and replay are verified. Later agent features remain planned. The existing unrelated image-segmentation and monitoring-application projects remain outside this course.

## Run the completed factory foundation

Follow [Chapter 001](chapters/01-stream-a-fictional-factory/README.md#run-the-complete-demonstration) to provision PostgreSQL, start the dashboard, and publish all four event types with fault/recovery, quality holds, cancellations/returns and materials. The operator interface now uses a command bar, strong last-observed readouts, thermal history, order lifecycle tracks and material-volume columns. It remains read-only; agent investigations and approved actions belong to later chapters.

Chapter 001 has 48 automated checks: 28 simulator offline, 13 factory live, five dashboard HTTP/source and two dashboard live-snapshot checks. See its [verification section](chapters/01-stream-a-fictional-factory/README.md#verification-and-completion) for commands and the separate, disruptive PostgreSQL restart check.

## Lesson roadmap

| Lesson | Status | Deliverable |
| --- | --- | --- |
| [00 · Monitoring Your Agent](monitoring/README.md) | Runnable | LangGraph provider selection and verified Langfuse traces. |
| [01 · Stream a fictional factory](chapters/01-stream-a-fictional-factory/README.md) | Complete | Four event types, PostgreSQL history/current state, paced pause/resume, quality-gated orders, material movements, deterministic replay and three dashboard views. |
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
