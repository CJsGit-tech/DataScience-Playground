# Chapter 00 reference implementation

Python 3.12+; Docker Engine/Desktop with Compose v2. Run commands from this folder.
The [hands-on guide](../../docs/hands-on-guide.html) teaches every source and configuration file and includes the full solutions inline for offline use.

## Setup

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install --no-deps -e .
python scripts/init_env.py
docker compose config --quiet
docker compose up -d
docker compose ps
```

Open http://localhost:3000. Create an account, organization and a Chapter 00 project, then create project API keys in project settings. Enter the keys in `.env` in your editor. Fill `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_MODEL` and `CLAUDE_MODEL` using models accessible to your provider accounts. Do not put secrets in shell history or chat. Only local service secrets are generated automatically; no provider accounts or paid requests are created by setup.

The Python process runs on your host. Langfuse web and MinIO bind to localhost ports 3000 and 9090. Backing services have no published ports. One shared Compose project serves fullcode, template and practice; start it from one workspace only. Use the same Langfuse project keys and endpoint in the other workspaces.

## Reading the Compose file

The configuration uses expanded dependency, port, volume and command lists so each item is easier to follow. `&dependencies` names a reusable block; `*dependencies` uses it again. `&langfuse-env` names the shared Langfuse settings, and `<<: *langfuse-env` copies them into the web service before its overrides.

Compose fills `${NAME}` from your shell or the workspace `.env` file. `${NAME:?Run init_env.py}` stops with that message if the value is missing or empty. The explicit `environment` blocks select what each container receives. `env_file` instead passes variables from a file directly into a container; our current `.env` does not contain every required Langfuse setting, so that option alone cannot replace these blocks. See Docker's [variable substitution](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/) and [container environment](https://docs.docker.com/compose/how-tos/environment-variables/set-environment-variables/) documentation.

## Run and verify

```sh
python -m chapter00 run langgraph
python -m chapter00 run openai
python -m chapter00 run claude
python -m chapter00 run langgraph --fail
python -m chapter00 run openai --fail
python -m chapter00 run claude --fail
# Replace this filename with each actual printed evidence path:
python -m chapter00 verify evidence/REPLACE-WITH-RUN-ID.json
python -m unittest discover -s tests -v
```

Normal runs incur provider usage. `--fail` deliberately fails before a model call and returns exit code 1. Receipt checks return 2 until both expected observations can be read from storage. Wait for ingestion and retry. A successful flush does not confirm delivery: the exporter may log errors without raising. Check the trace URL or locate the trace ID in the configured project.

Every run writes a private local JSON record under `evidence/`. It includes run identity, fixture version, SDK/Python versions, environment, configured model, application outcome, duration and available usage/cost. Human grounding review stays pending. Missing usage and cost are not replaced with zero. Exception payloads are withheld; error type names remain available.

## Structure and trace coverage

`chapter00/summary/domain.py` defines the fixture and Summarizer port; `application.py` implements the use case. The three files under `summary/adapters/` implement that port using real SDKs. `__main__.py` assembles them. Configuration and telemetry adapters stay outside the domain.

All runtimes emit one root span and one manual generation wrapping the entire SDK invocation. This is SDK aggregate coverage, not individual provider-call timing. There is no automatic Langfuse instrumentation. OpenAI Agents tracing is disabled for these runs to avoid a second exporter. Claude has no tools and loads no project settings. Its runtime runs in a temporary directory. Live Claude startup still depends on its bundled CLI and provider access.

The fixed Aster fixture is synthetic. The mask removes known secret environment values, not arbitrary personal information. Keep the exercise synthetic. Returned summaries need manual fact checking. Models may differ between providers, so timings do not establish framework performance.

## Versions and operations

Direct dependencies are pinned in requirements.txt. Langfuse Python 5 requires server 4.59.0 or later; this Compose layout uses the upstream 4 series. Langfuse web/worker, PostgreSQL, Redis and MinIO tags are mutable. Record image digests before distributing a repeatable classroom environment, and save `python -m pip freeze` locally. Version pins alone do not establish live compatibility.

`docker compose restart` exercises restart; reopen an old trace to check persistence. `docker compose stop` pauses services, while `docker compose down` retains named volumes. Adding `-v` erases course data. Before upgrades, stop writers and take a coordinated backup of all named volumes. Rehearse restoration separately and verify old traces. Rollback after migrations requires matching pre-upgrade data and images.

Sources: [upstream Compose](https://github.com/langfuse/langfuse/blob/main/docker-compose.yml), [Langfuse Python v5 migration](https://langfuse.com/docs/observability/sdk/upgrade-path/python-v4-to-v5), [LangGraph](https://docs.langchain.com/oss/python/langgraph/quickstart), [OpenAI Agents](https://openai.github.io/openai-agents-python/), [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/python). Reviewed 2026-11-27.

## Authoring validation

On 2026-11-27, all ten offline contract, receipt and setup tests passed on Python 3.12.7 with the pinned SDK versions. Compose configuration validation and one-time environment generation passed in a temporary project copy. Claude API checks used its source distribution; the bundled executable and real runtime startup were not exercised. Live provider runs, Langfuse ingestion, service startup, restart persistence and backup/restore remain unverified until performed with local credentials and services. Offline tests mock provider responses and do not establish model accuracy. The guide passed static link and JavaScript syntax checks; browser preview was blocked by the local-file browser policy, so visual layout, mobile behavior, clipboard and saved-progress interactions remain unverified.
