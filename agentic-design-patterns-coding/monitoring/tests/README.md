# Chapter 00 tests

Run these commands from the monitoring directory with the monitoring Python environment active.

| Check | Command | What it tells you |
| --- | --- | --- |
| Offline suite | `python -m unittest discover -s tests -v` | Checks summary behavior, LangGraph provider calls, local setup, and trace handling with fake responses. It runs without Docker or API keys. |
| Live LangGraph smoke test | `python -m monitoring.examples run langgraph` | Calls the configured model and waits for Langfuse to store the trace. A successful run prints the summary, trace ID, and dashboard link when available. |
| Controlled-failure smoke test | `python -m monitoring.examples run langgraph --fail` | Sends a deliberate application error to Langfuse without calling a model. The command exits with status `1` when Langfuse confirms the error trace. |

The offline tests live in [test_summary.py](test_summary.py). The CLI calls [smoke_test.py](smoke_test.py) for the live runs. See the [LangGraph walkthrough](../docs/001-smoke-test-langraph.md) for setup and dashboard steps.

## What each offline test checks

### Summary and adapters (`ContractTests`)

- `test_empty_answer_rejected` checks that a blank summary raises an error.
- `test_controlled_failure_never_calls_adapter` checks that `--fail` raises the deliberate error before the adapter runs, including when no adapter has been created.
- `test_live_summary_requires_an_adapter` checks that starting a live summary without an adapter raises a clear error.
- `test_result_retains_missing_usage` checks that a valid summary can have an empty usage dictionary and no reported cost.
- `test_langgraph_node_records_non_overlapping_token_types` checks that the LangGraph node calls the model once and separates regular, cached, and reasoning tokens without double-counting. It also checks zero-valued categories and the case where usage is absent.

### Telemetry redaction (`RedactionTests`)

- `test_nested_known_secret_is_removed` checks that a known credential inside nested telemetry is replaced with `[REDACTED]`.

### CLI settings and package entry points (`ConfigurationTests`)

- `test_installed_entry_points_work_outside_their_source_directories` launches the installed example CLI from a temporary working directory, checking that the rearranged packages resolve without relying on the source directory.
- `test_examples_use_the_standalone_monitoring_configuration` checks that the example code locates the standalone monitoring configuration and Compose setup.
- `test_cli_names_missing_settings` checks that the CLI names the required settings that are missing and exits with status `2` before creating a Langfuse client.
- `test_cli_names_invalid_timeouts_without_printing_values` checks that the CLI identifies an invalid timeout by name and keeps the supplied value out of the error message.

### Trace receipt and local setup (`ReceiptTests`)

- `test_smoke_waits_for_linked_observations_and_prints_dashboard_url` checks that the smoke test waits until the child observation points to the correct root, then prints the dashboard link.
- `test_smoke_reports_error_when_trace_wait_times_out` checks that the smoke test reports the timeout, exits with status `2`, and shuts down the Langfuse client.
- `test_environment_initializer_is_private_and_never_overwrites` checks that the setup script writes a private `.env` with generated values and preserves the file when run again.

Provider tests also verify Anthropic text-block extraction and cache counts, missing usage, and errors from both providers. Configuration tests cover provider selection, provider-specific credentials, and the legacy `CLAUDE_MODEL` alias.

Run both live paths after configuring their credentials:

```sh
python -m monitoring.examples run langgraph --provider openai
python -m monitoring.examples run langgraph --provider anthropic
```

Install the standalone example package from the monitoring directory with `python -m pip install -e .`. Tests import the `monitoring.examples` implementation. The standalone example CLI is `python -m monitoring.examples`; from the course root use `python -m monitoring.examples`.

The server requires only Docker Compose and the standard-library initializer. Python dependencies below this setup are for the optional examples and offline tests; installing the factory application is not required.
