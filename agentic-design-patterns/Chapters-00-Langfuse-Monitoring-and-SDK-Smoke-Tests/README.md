# Chapter 00 · Langfuse Monitoring and SDK Smoke Tests

We’re building a company and industry research assistant. This chapter builds its monitoring foundation in Langfuse. We use one fictional company profile and the same one-sentence summary request across LangGraph, OpenAI Agents SDK, and Claude Agent SDK.

## What you’ll learn

- Map the Langfuse services and configure application connections.
- Plan one monitored run per runtime using the same summary task.
- Compare trace coverage and define how to find a controlled failure.

## Start here

1. [Watch the Chapter 00 introduction](video/glass-cut/chapter-00-introduction.mp4) (1:48).
2. [Read the syllabus](docs/syllabus.md) and follow the eight steps.
3. [Build the project with the hands-on guide](docs/hands-on-guide.html), using `src/template` or `src/practice`.
4. [Review the lab cases](docs/lab.md) and record live trace evidence.

## Run the full source

To run the completed project directly, use `src/fullcode`. You need Python 3.12+ and Docker Desktop running. Start from this chapter's folder:

```sh
cd src/fullcode
python3.12 -m venv .langfuse_env
source .langfuse_env/bin/activate
python -m pip install -r requirements.txt
python -m pip install --no-deps -e .
```

For a new setup, generate the local service passwords and start Langfuse:

```sh
python scripts/init_env.py
docker compose config --quiet
docker compose up -d
docker compose ps
```

If you already started Langfuse from `template`, keep using that stack. Copy your existing `template/.env` into `fullcode/.env` locally if the destination does not exist, and skip the four commands above. The workspaces share one Compose project; keep the same service passwords and Langfuse project keys.

Once the services are ready, open http://localhost:3000. Create an account, organization and project, then create project API keys in project settings. In `fullcode/.env`, fill `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`. For LangGraph and OpenAI Agents, also fill `OPENAI_API_KEY` and `OPENAI_MODEL`. For Claude, fill `ANTHROPIC_API_KEY` and `CLAUDE_MODEL`. Choose model IDs available to your accounts. Keep keys in your local editor.

Run whichever runtimes you configured:

```sh
python -m chapter00 run langgraph
python -m chapter00 run openai
python -m chapter00 run claude
```

Each normal run uses your provider account and prints a summary, trace URL and evidence file path. To confirm the trace was stored, replace the example filename below with the actual printed evidence filename. If receipt is incomplete, wait briefly and retry.

```sh
python -m chapter00 verify evidence/REPLACE-WITH-RUN-ID.json
```

To try a deliberate failure before any paid model call, run `python -m chapter00 run openai --fail`. It still needs the Langfuse keys and deliberately exits with code 1. When finished, `docker compose stop` stops the stack while preserving data. See the [full source README](src/fullcode/README.md) for coverage and operations details.

## Chapter folders

- [docs/](docs/syllabus.md) — syllabus, lessons, lab, exercises, and references.
- [video/](video/) — final introduction.
- [src/](src/README.md) — Docker Compose and application code as the chapter is implemented.

**Current stage:** reference implementation and hands-on guide available. `src/fullcode` contains the completed project; `template` and `practice` are learning workspaces whose starter files are filled during the exercises. Live provider execution and stored trace evidence remain pending. The implementation checkpoint is to find a Langfuse trace from each runtime, identify a controlled failure, and record coverage.

[Course roadmap](../ROADMAP.md) · [Next chapter](../Chapters-01-Prompt-Chaining/README.md)
