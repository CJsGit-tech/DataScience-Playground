# Lesson 00 · Standalone Langfuse Monitoring

## Objective Of The Lesson

Set up Langfuse with Docker Compose, sign in to the Chapter 00 project, and run a LangGraph smoke test against a fictional company profile. Verify that Langfuse stored the root run and SDK call, then tear down the stack while keeping its data. Use `--provider openai` or `--provider anthropic` to run the same graph with either model provider.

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

The selected provider returns the summary to the smoke test. Langfuse processes the trace in the background and stores its observations in ClickHouse. The smoke test polls Langfuse Web until it can read both `chapter00.summary` and its child `langgraph.runtime-call`. [Chapter 00 Compose file](compose.yaml) · [Langfuse architecture](https://langfuse.com/self-hosting#architecture)

### First-start account and project

On the first startup of a fresh stack, Compose asks Langfuse to create the course organization, the **Chapter 00** project, and the initial organization owner. The owner's email comes from `LANGFUSE_INIT_USER_EMAIL` in `.env.example`. The initializer generates the password and writes it to `LANGFUSE_INIT_USER_PASSWORD` in the local `.env`. Use that email and password to sign in. You can choose different values in `.env` before the first startup. [Environment template](.env.example) · [Langfuse headless initialization](https://langfuse.com/self-hosting/administration/headless-initialization#environment-variables)

The initializer also generates a project API key pair so the smoke test can authenticate as soon as Langfuse creates the Chapter 00 project. Langfuse also supports creating the account, project, and keys manually in the dashboard. This course's Compose file enables automatic setup and requires nonempty values for those startup settings. [Initializer](scripts/init_env.py) · [Compose startup settings](compose.yaml)

If you create another project in the dashboard, open **Project Settings → API Keys** in that project and create a key pair there. The Chapter 00 keys still point to Chapter 00. Give the Python smoke test the new pair as `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` when you want its traces to go to the new project. [Langfuse project API keys](https://langfuse.com/docs/administration/rbac#api-keys)

## Folder ASCII Tree

```text
monitoring/                         START HERE · Lesson 00
├── README.md
├── compose.yaml                    Standalone Langfuse services
├── .env.example
├── scripts/init_env.py             Standard-library configuration setup
├── pyproject.toml                  Optional Python exercise package
├── requirements.txt                Pinned exercise dependencies
├── examples/
│   ├── __main__.py                 python -m monitoring.examples
│   ├── cli.py
│   └── summary/                    LangGraph + two model providers
├── tests/                          Offline contracts and live smoke workflow
└── docs/                           Setup and trace walkthroughs
```


Langfuse starts independently of the factory application and Python SDK packages. Keep the existing `.env`; the Compose project name and named volumes are preserved so the existing accounts and traces are reused.

## Start Langfuse first

From the course root:

```sh
cd monitoring
python3 scripts/init_env.py
docker compose config --quiet
docker compose up -d
curl --fail http://localhost:3100/api/public/health
```

The initializer preserves an existing `.env`. Open http://localhost:3100 and use the credentials in that local file. No model API key is needed to run Langfuse.

## Optional Python smoke-test exercise

Use Python 3.12 or newer. From `monitoring/`:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m monitoring.examples run langgraph --provider openai
```

Configure `OPENAI_API_KEY` and `OPENAI_MODEL`, or use `--provider anthropic` with `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL`. The CLI prints a summary and waits for Langfuse to store its trace. Add `--fail` to produce a deliberate error trace without calling a model; exit status 1 is expected after receipt is confirmed.

The Python exercise is independent of `application/`. The factory application will send its own traces to Langfuse through configured endpoint/project keys.

### Updating an existing checkout

The old chapter and `application/monitoring/` have been combined here. Recreate and activate `.venv` at the new path; virtual environments cannot safely be moved. The command is now `python -m monitoring.examples`. Do not regenerate the existing `.env` or delete service volumes during this rearrangement.

## Links To Files

1. [001 · LangGraph Smoke Test](docs/001-smoke-test-langraph.md)
2. [002 · Send Traces to the Right Langfuse Project](docs/002-langfuse-project-routing.md)

[Chapter 00 test guide](tests/README.md)

## Switch model providers

Refresh dependencies with `python -m pip install -e .`. Configure `OPENAI_API_KEY` and `OPENAI_MODEL` for OpenAI, or `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` for Anthropic. Then run:

```sh
python -m monitoring.examples run langgraph --provider openai
python -m monitoring.examples run langgraph --provider anthropic
```

`MODEL_PROVIDER` sets the default provider; without it, OpenAI remains the default. The CLI flag overrides that default. Existing `CLAUDE_MODEL` settings remain a fallback for `ANTHROPIC_MODEL`. The former `run openai` and `run claude` runtime commands are replaced by these provider selections.
