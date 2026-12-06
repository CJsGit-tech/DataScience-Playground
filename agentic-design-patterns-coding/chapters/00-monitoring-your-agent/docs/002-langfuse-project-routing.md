# 002 · Send Traces to the Right Langfuse Project

Use this lesson after the [LangGraph smoke test](001-smoke-test-langraph.md). It shows how application code can choose a Langfuse project for each execution.

## What the Chapter 00 `.env` does

The local `.env` serves the Docker Compose setup and the smoke test. Compose uses it to set up the initial account, project, and project keys. The Python smoke test uses `LANGFUSE_BASE_URL`, `LANGFUSE_PUBLIC_KEY`, and `LANGFUSE_SECRET_KEY` as defaults for that run. [Chapter 00 setup](../README.md#first-start-account-and-project) · [Langfuse headless initialization environment variables](https://langfuse.com/self-hosting/administration/headless-initialization#environment-variables) · [Python settings loader](../src/summary/config.py)

## Choose the project in application code

The base URL selects the Langfuse server. The public and secret keys select a project on that server. A trace or observation name describes the run inside its project. [Langfuse SDK credentials](https://langfuse.com/docs/observability/sdk/overview#configure-credentials) · [Langfuse project API keys](https://langfuse.com/docs/administration/rbac#api-keys)

For example, suppose the research assistant has separate **sandbox** and **internal** projects on the same server. Create a key pair in each project under **Project Settings → API Keys**. Load those credentials from trusted application configuration, then select the intended project before starting the trace. In this example, `project_settings` is a mapping supplied by the application, and `destination` comes from its settings for the current run.

```python
from langfuse import Langfuse

project = project_settings[destination]
langfuse = Langfuse(
    base_url=project.base_url,
    public_key=project.public_key,
    secret_key=project.secret_key,
)

with langfuse.start_as_current_observation(
    name="company.summary",
    as_type="span",
) as span:
    summary = run_summary()
    span.update(output=summary)

langfuse.flush()
```

Use the same selected client for the root observation and its SDK observation. Keep project keys in local secrets or a secret manager. Open the resulting trace in the dashboard and check that it appears under the project you selected.

## How token counts and cost reach Langfuse

### Token counts come from OpenAI

The LangGraph adapter reads `response.usage` from the OpenAI Responses API. The OpenAI Agents SDK adapter reads the run's `context_wrapper.usage`. Both use the same helper to subtract cache reads and writes from input and reasoning tokens from output before sending those counts separately. Each token is counted once. [OpenAI Responses API reference](https://developers.openai.com/api/reference/resources/responses/methods/create) · [Shared OpenAI token counting](../src/summary/token_usage.py)

For example, if OpenAI reports 20 input tokens with 5 cache hits and 8 output tokens with 2 reasoning tokens, the adapter sends these counts to `langgraph.runtime-call`:

| Usage key | Tokens |
| --- | ---: |
| `input` | 15 |
| `input_cached_tokens` | 5 |
| `input_cache_write_tokens` | 0 |
| `output` | 6 |
| `output_reasoning_tokens` | 2 |

Langfuse adds these to get 28 tokens. When the provider supplies usage, the chapter sends all five keys. A missing subcategory is recorded as `0`. In the dashboard, open `langgraph.runtime-call` and click the token badge to see the breakdown. [Langfuse usage categories](https://langfuse.com/docs/observability/features/token-and-cost-tracking#usage-details-contract)

### Langfuse estimates cost from model prices

The OpenAI-backed adapters send the model name and token counts and leave `Summary.cost_usd` as `None`. At ingestion, Langfuse matches the model name to a model definition. For each usage key with a matching price, it multiplies the token count by that price per token and adds the results. If you start with rates quoted per million tokens, divide each count-times-rate by 1,000,000. [Smoke-test trace update](../tests/smoke_test.py) · [Langfuse model definitions and prices](https://langfuse.com/docs/observability/features/token-and-cost-tracking#infer) · [OpenAI model pricing](https://developers.openai.com/api/docs/pricing)

The dashboard amount is an estimate based on the prices configured in Langfuse. Check **Project Settings → Models** for the matching model and its prices. A usage key without a matching price remains unpriced. To inspect the estimate for a run, click the dollar badge on `langgraph.runtime-call`. [Langfuse model resolution](https://langfuse.com/docs/observability/features/token-and-cost-tracking#model-resolution)

### Claude reports cache counts separately

Claude's `input_tokens` already excludes cache reads and writes. The shared `claude_token_counts()` helper keeps those separate counts when the SDK reports them and sends `total_cost_usd` when available. [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching#tracking-cache-performance) · [Claude Agent SDK result usage and cost](https://platform.claude.com/cookbook/claude-agent-sdk-04-migrating-from-openai-agents-sdk) · [Claude adapter](../src/summary/adapters/claude_runtime.py)

[Back to Chapter 00](../README.md)
