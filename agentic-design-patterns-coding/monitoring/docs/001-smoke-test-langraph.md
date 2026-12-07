# 001 · LangGraph Smoke Test

Start Langfuse locally, run the LangGraph company summary, and verify that Langfuse stored both observations.

[Back to Chapter 00](../README.md)

## Langfuse architecture

```mermaid
flowchart LR
    subgraph Mac["On your Mac"]
        Smoke["Python smoke test<br/>LangGraph + Langfuse SDK"]
        Browser["Browser<br/>Langfuse dashboard"]
    end

    OpenAI["OpenAI or Anthropic API"]

    subgraph Docker["Docker Compose · agentic-coding-chapter00"]
        Web["Langfuse Web<br/>UI and API"]
        Worker["Langfuse Worker<br/>Background processing"]
        Redis["Redis<br/>Job queue"]
        MinIO[("MinIO<br/>Raw event storage")]
        Postgres[("PostgreSQL<br/>Accounts and projects")]
        ClickHouse[("ClickHouse<br/>Traces and observations")]
    end

    Smoke -->|Requests a summary| OpenAI
    Smoke -->|Sends the trace and polls for it| Web
    Browser -->|Opens localhost:3100| Web

    Web -->|Stores incoming events| MinIO
    Web -->|Queues an event reference| Redis
    Redis -->|Supplies queued jobs| Worker
    MinIO -->|Supplies raw events| Worker
    Worker -->|Writes observations| ClickHouse
    Web -->|Reads stored observations| ClickHouse
    Web -->|Reads accounts and projects| Postgres

    classDef client fill:#E8F1FC,stroke:#234A73,color:#142E47
    classDef app fill:#EAF5EA,stroke:#30613B,color:#193D22
    classDef data fill:#FFF2D6,stroke:#8A5A16,color:#4B3010
    classDef queue fill:#E4F5F6,stroke:#28636D,color:#123C43
    classDef external fill:#F0EAF7,stroke:#493271,color:#382652

    class Browser client
    class Smoke,Web,Worker app
    class MinIO,Postgres,ClickHouse data
    class Redis queue
    class OpenAI external
```

**Color key** — Blue for the browser, green for application code and services, amber for storage, cyan for the queue, and violet for the external model provider.

The selected provider returns the summary to the smoke test. Langfuse processes the trace in the background and stores its observations in ClickHouse. The smoke test polls Langfuse Web until it can read both `chapter00.summary` and its child `langgraph.runtime-call`. [Chapter 00 Compose file](../compose.yaml) · [Langfuse architecture](https://langfuse.com/self-hosting#architecture)

## 1. Open the Chapter 00 workspace

Start Docker Desktop. From the `DataScience-Playground` repository root, open the chapter directory. Run the rest of the session from here.

```sh
cd agentic-design-patterns-coding/monitoring
```

## 2. Prepare Python and local configuration

For a first-time setup, create a virtual environment with Python 3.12, install the chapter, and generate `.env`.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python scripts/init_env.py
```

If `.venv` and `.env` already exist, activate the environment with `source .venv/bin/activate` and continue to step 3. The initializer creates the local service passwords, the Langfuse team owner’s password, and the Chapter 00 project API keys. Keep `.env` private.

## 3. Start and check Langfuse

```sh
docker compose config --quiet
docker compose up -d
docker compose ps
```

`config --quiet` succeeds without printing the configuration. In `docker compose ps`, look for the web app and worker to be running and the four backing services to be healthy. To check that the web app is ready to accept requests, run the following command. Wait a few seconds and retry if the app is still starting.

```sh
curl --fail http://localhost:3100/api/public/health
```

## 4. Sign in and open the project

1. Open [local Langfuse](http://localhost:3100).
2. Open the chapter’s `.env` in your editor. Sign in with `LANGFUSE_INIT_USER_EMAIL` and `LANGFUSE_INIT_USER_PASSWORD`.
3. Open the **Agentic Design Patterns Coding** organization, then the **Chapter 00** project. On first startup, Langfuse creates the account, organization, project, and project API keys from the Compose settings. [Langfuse headless initialization](https://langfuse.com/self-hosting/administration/headless-initialization)

## 5. Run the LangGraph smoke test

The default provider is OpenAI. In the chapter’s `.env`, set `OPENAI_API_KEY` to your existing key and `OPENAI_MODEL` to a model available to your account. If these are already set in your terminal environment, the runner uses those values first. Run the following command with `.venv` active.

```sh
python -m monitoring.examples run langgraph
```

The command prints a one-sentence summary of Aster Devices and a trace ID. It then waits for Langfuse to store both observations. On success, it prints `Trace stored in Langfuse.` and a dashboard link. If storage cannot be confirmed within 30 seconds, it prints an error and exits with status 2. Check that the Langfuse worker is running and that the project keys in `.env` match the project. You can adjust the wait with `TRACE_TIMEOUT_SECONDS`.

To follow the code, start at [the command-line entry point](../examples/cli.py), follow [the smoke-test workflow](../tests/smoke_test.py), and open [the LangGraph adapter](../examples/summary/adapters/langgraph_runtime.py) to see the graph and model call.

## 6. Inspect the trace in the dashboard

1. Open the **Chapter 00** project in Langfuse and select **Tracing**. In the **Filters** sidebar, expand **Is Root Observation**. Keep **True** checked and uncheck **False**. The table now shows one row per run.
2. Open the `chapter00.summary` row for your run. Match the trace ID in the detail view to the one printed by the smoke test. Check that the root shows the Aster Devices prompt and the final summary.
3. In the trace tree, expand `chapter00.summary`. Select `langgraph.runtime-call` nested underneath it to inspect the full LangGraph SDK call. The tree shows how the two observations belong to the same trace.

The **Langfuse dashboard** link printed by the smoke test opens this trace detail directly.

In `langgraph.runtime-call`, hover over the token count to see the **Usage breakdown**. When OpenAI returns usage, the adapter sends five categories: ordinary input, cache reads, cache writes, ordinary output, and reasoning tokens. Unused or unreported subcategories are sent as `0`. Each token belongs to one category, so Langfuse can derive the total. [Langfuse token usage](https://langfuse.com/docs/observability/features/token-and-cost-tracking#usage-details-contract)

```text
Aster Devices fixture → LangGraph summary → Langfuse trace
                                             └── chapter00.summary
                                                 └── langgraph.runtime-call
```

The first session is complete when the summary uses only the fictional profile and both observations are stored in the Chapter 00 project.

## 7. Tear down or restart Langfuse

From the chapter directory, remove the containers and network when you finish. The admin account, project, and traces stay in Docker’s named volumes.

```sh
docker compose down
docker compose ps --all
```

An empty container list confirms the teardown. To return later, start at step 3 with the same `.env` and sign in again. If you continue to the next session now, leave the stack running.

## Next sessions

1. Run `python -m monitoring.examples run langgraph --provider openai` with your OpenAI configuration.
2. Set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in `.env`. Run `python -m monitoring.examples run langgraph --provider anthropic` and compare the traces. Both runs use the same graph and observation names; trace metadata records the provider.
3. Run `python -m monitoring.examples run langgraph --fail`. This triggers an application error before calling the model. After Langfuse confirms receipt, the command exits with status 1. Open the dashboard link and check that the root and child show an error.

## Offline checks

```sh
python -m unittest discover -s tests -v
```

Pull requests run these checks without credentials. The [test guide](../tests/README.md) explains what each check covers. The [manual smoke workflow](../../../.github/workflows/agentic-chapter00-live.yml) starts its own Langfuse project and uses the repository’s `OPENAI_API_KEY` secret for a LangGraph run.


## Provider selection

`MODEL_PROVIDER=openai` is the default. Set `MODEL_PROVIDER=anthropic` in `.env` to change it, or pass `--provider openai|anthropic` for one run. The CLI flag wins over the environment setting. Only the selected provider needs credentials. Anthropic uses `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL`; existing `CLAUDE_MODEL` values remain a fallback when `ANTHROPIC_MODEL` is empty. Shell settings override `.env`.

LangGraph remains the only workflow runtime. It calls the providers through their model clients, including the [Anthropic Messages API](https://platform.claude.com/docs/en/api/python/messages/create), without either provider’s agent SDK. After pulling this change, run `python -m pip install -e .` again to refresh dependencies.
