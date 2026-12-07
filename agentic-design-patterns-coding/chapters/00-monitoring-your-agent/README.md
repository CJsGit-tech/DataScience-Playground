# Chapter 00 · Monitoring Your Agent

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
00-monitoring-your-agent/
|-- README.md                          Chapter objectives, file map, and lesson links
|-- .env.example                       Template for local service and provider settings
|-- .gitignore                         Keeps local secrets and generated files out of Git
|-- compose.yaml                       Runs Langfuse and its backing services
|-- pyproject.toml                     Defines the installable Python package
|-- requirements.txt                   Pins the Python dependencies
|-- docs/                              Step-by-step lesson guides
|   |-- 001-smoke-test-langraph.md      Starts Langfuse, runs LangGraph, and verifies the trace
|   `-- 002-langfuse-project-routing.md  Shows how code chooses a trace's destination project
|-- scripts/                           Local setup commands
|   `-- init_env.py                    Generates .env with local Langfuse credentials
|-- src/                               Python package used by `python -m src`
|   |-- __init__.py                    Marks the Python package
|   |-- __main__.py                    Reads command-line arguments and reports errors
|   `-- summary/                       Monitored company-summary feature
|       |-- __init__.py                Marks the feature package
|       |-- application.py             Runs the task and handles the controlled failure
|       |-- config.py                  Loads and validates settings for the summary
|       |-- domain.py                  Defines the prompt and result contract
|       |-- token_usage.py             Maps provider token usage for both providers
|       |-- telemetry.py               Connects to Langfuse and checks trace storage
|       |-- fixtures/                  Synthetic inputs shared by the examples
|       |   `-- aster-v1.txt            Fictional Aster Devices company profile
|       `-- adapters/                  Runs one graph with either model provider
|           |-- __init__.py            Marks the adapters package
|           |-- langgraph_runtime.py   Runs the graph with OpenAI or Anthropic
`-- tests/                             Offline checks and the live smoke test
    |-- README.md                      What each test checks and how to run it
    |-- __init__.py                    Marks the test package imported by the CLI
    |-- smoke_test.py                  Runs a live summary and waits for its trace
    `-- test_summary.py                Checks the task, adapters, setup, and trace receipt
```

## Links To Files

1. [001 · LangGraph Smoke Test](docs/001-smoke-test-langraph.md)
2. [002 · Send Traces to the Right Langfuse Project](docs/002-langfuse-project-routing.md)

[Chapter 00 test guide](tests/README.md)

## Switch model providers

Refresh dependencies with `python -m pip install -e .`. Configure `OPENAI_API_KEY` and `OPENAI_MODEL` for OpenAI, or `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` for Anthropic. Then run:

```sh
python -m src run langgraph --provider openai
python -m src run langgraph --provider anthropic
```

`MODEL_PROVIDER` sets the default provider; without it, OpenAI remains the default. The CLI flag overrides that default. Existing `CLAUDE_MODEL` settings remain a fallback for `ANTHROPIC_MODEL`. The former `run openai` and `run claude` runtime commands are replaced by these provider selections.
