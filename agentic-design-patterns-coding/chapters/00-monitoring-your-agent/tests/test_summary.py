"""Offline contract tests: never call providers or start Docker."""
import unittest
from unittest.mock import AsyncMock, MagicMock, Mock, patch
from types import SimpleNamespace
from src.summary.application import summarize_company
from src.summary.domain import ControlledFailure, Summary

class ContractTests(unittest.IsolatedAsyncioTestCase):
    async def test_empty_answer_rejected(self):
        adapter = SimpleNamespace(summarize=AsyncMock(return_value=Summary("  ")))
        with self.assertRaises(ValueError):
            await summarize_company(adapter)

    async def test_controlled_failure_never_calls_adapter(self):
        adapter = SimpleNamespace(summarize=AsyncMock())
        with self.assertRaises(ControlledFailure):
            await summarize_company(adapter, fail=True)
        adapter.summarize.assert_not_awaited()
        with self.assertRaises(ControlledFailure):
            await summarize_company(None, fail=True)

    async def test_live_summary_requires_an_adapter(self):
        with self.assertRaisesRegex(ValueError, "A runtime adapter is required"):
            await summarize_company(None)

    async def test_result_retains_missing_usage(self):
        result = Summary("Aster makes sensors and monitoring software.")
        adapter = SimpleNamespace(summarize=AsyncMock(return_value=result))
        self.assertEqual(await summarize_company(adapter), result)
        self.assertIsNone(result.cost_usd)
        self.assertEqual(result.usage, {})

    async def test_langgraph_node_records_non_overlapping_token_types(self):
        from src.summary.adapters import langgraph_runtime as module
        client = AsyncMock()
        manager = AsyncMock()
        manager.__aenter__.return_value = client
        detailed_usage = SimpleNamespace(
            input_tokens=20,
            output_tokens=8,
            total_tokens=28,
            input_tokens_details=SimpleNamespace(cached_tokens=5, cache_write_tokens=3),
            output_tokens_details=SimpleNamespace(reasoning_tokens=2),
        )
        cases = (
            (detailed_usage, {"input": 12, "input_cached_tokens": 5,
                              "input_cache_write_tokens": 3, "output": 6,
                              "output_reasoning_tokens": 2}),
            (SimpleNamespace(input_tokens=20, output_tokens=8, total_tokens=28),
             {"input": 20, "input_cached_tokens": 0, "input_cache_write_tokens": 0,
              "output": 8, "output_reasoning_tokens": 0}),
            (None, {}),
        )
        for usage, expected in cases:
            with self.subTest(usage=usage):
                client.responses.create.reset_mock()
                client.responses.create.return_value = SimpleNamespace(
                    output_text="Sensors and software.", usage=usage,
                )
                with patch.object(module, "AsyncOpenAI", return_value=manager):
                    result = await module.LangGraphSummarizer("test-model").summarize()
                self.assertEqual(result.usage, expected)
                client.responses.create.assert_awaited_once()

    async def test_agents_turn_limit_and_usage(self):
        from agents.usage import Usage
        from openai.types.responses.response_usage import InputTokensDetails, OutputTokensDetails
        from src.summary.adapters import openai_runtime as module

        for cached_input, cache_write, reasoning in ((5, 3, 2), (0, 0, 0)):
            with self.subTest(cached_input=cached_input, cache_write=cache_write, reasoning=reasoning):
                usage = Usage(
                    input_tokens=20, output_tokens=8, total_tokens=28,
                    input_tokens_details=InputTokensDetails(
                        cached_tokens=cached_input, cache_write_tokens=cache_write,
                    ),
                    output_tokens_details=OutputTokensDetails(reasoning_tokens=reasoning),
                )
                fake = SimpleNamespace(
                    final_output="Sensors and software.", context_wrapper=SimpleNamespace(usage=usage),
                )
                with patch.object(module.Runner, "run", AsyncMock(return_value=fake)) as run:
                    result = await module.OpenAIAgentsSummarizer("test-model").summarize()
                self.assertEqual(result.usage, {
                    "input": 20 - cached_input - cache_write,
                    "input_cached_tokens": cached_input,
                    "input_cache_write_tokens": cache_write,
                    "output": 8 - reasoning,
                    "output_reasoning_tokens": reasoning,
                })
                self.assertEqual(run.call_args.kwargs["max_turns"], 1)
                self.assertTrue(run.call_args.kwargs["run_config"].tracing_disabled)

    async def test_claude_terminal_result_and_tool_scope(self):
        from src.summary.adapters import claude_runtime as module
        result = module.ResultMessage(subtype="success", duration_ms=1,
            duration_api_ms=1, is_error=False, num_turns=1, session_id="test",
            result="Sensors and software.", total_cost_usd=0.001, usage={"input_tokens": 20,
            "output_tokens": 4, "cache_read_input_tokens": 3, "cache_creation_input_tokens": 0})
        captured = {}
        async def query(**kwargs):
            captured.update(kwargs)
            yield result
        with patch.object(module, "query", query):
            summary = await module.ClaudeSummarizer("test-model").summarize()
        self.assertEqual(summary.usage, {
            "input": 20, "output": 4, "cache_read_input_tokens": 3, "cache_creation_input_tokens": 0,
        })
        self.assertEqual(summary.cost_usd, 0.001)
        self.assertEqual(captured["options"].tools, [])
        self.assertEqual(captured["options"].setting_sources, [])

    async def test_claude_error_is_failure(self):
        from src.summary.adapters import claude_runtime as module
        async def query(**kwargs):
            yield module.ResultMessage(subtype="error_max_turns", duration_ms=1,
                duration_api_ms=1, is_error=True, num_turns=1, session_id="test")
        with patch.object(module, "query", query):
            with self.assertRaises(RuntimeError):
                await module.ClaudeSummarizer("test-model").summarize()

class RedactionTests(unittest.TestCase):
    def test_nested_known_secret_is_removed(self):
        from src.summary.telemetry import _redact_credentials
        with patch.dict("os.environ", {"OPENAI_API_KEY": "synthetic-secret-for-test"}):
            self.assertEqual(_redact_credentials(data={"nested": ["synthetic-secret-for-test"]}),
                             {"nested": ["[REDACTED]"]})

class ConfigurationTests(unittest.TestCase):
    def test_cli_names_missing_settings(self):
        error = self._configuration_error({"LANGFUSE_BASE_URL": "http://localhost:3100"})
        self.assertIn(
            "Missing settings: LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, OPENAI_API_KEY, OPENAI_MODEL.",
            error,
        )

    def test_cli_names_invalid_timeouts_without_printing_values(self):
        valid = {
            "LANGFUSE_BASE_URL": "http://localhost:3100",
            "LANGFUSE_PUBLIC_KEY": "example-public",
            "LANGFUSE_SECRET_KEY": "example-secret",
            "OPENAI_API_KEY": "example-provider-key",
            "OPENAI_MODEL": "example-model",
        }
        for name in ("RUN_TIMEOUT_SECONDS", "TRACE_TIMEOUT_SECONDS"):
            for value in ("example-sensitive-value", "0", "nan"):
                with self.subTest(name=name, value=value):
                    error = self._configuration_error({**valid, name: value})
                    self.assertIn(f"{name} must be a positive, finite number of seconds.", error)
                    self.assertNotIn(value, error)

    def _configuration_error(self, environment):
        from contextlib import redirect_stderr
        from io import StringIO
        from src import __main__ as cli
        from src.summary import config

        stderr = StringIO()
        with (
            patch.dict("os.environ", environment, clear=True),
            patch.object(config, "load_dotenv"),
            patch("sys.argv", ["src", "run", "langgraph"]),
            patch("tests.smoke_test.create_langfuse_client") as client,
            redirect_stderr(stderr),
        ):
            self.assertEqual(cli.main(), 2)
            client.assert_not_called()
        self.assertTrue(stderr.getvalue().startswith("Configuration error: "))
        return stderr.getvalue()


class ReceiptTests(unittest.TestCase):
    def test_smoke_waits_for_linked_observations_and_prints_dashboard_url(self):
        client = MagicMock()
        client.get_current_trace_id.return_value = "trace-123"
        client.get_trace_url.return_value = "http://localhost:3100/traces/trace-123"
        root = SimpleNamespace(name="chapter00.summary", id="root")
        unlinked = SimpleNamespace(name="langgraph.runtime-call", parent_observation_id="other")
        child = SimpleNamespace(name="langgraph.runtime-call", parent_observation_id="root")
        client.api.observations.get_many.side_effect = [
            SimpleNamespace(data=[root, unlinked]),
            SimpleNamespace(data=[root, child]),
        ]
        status, stdout, stderr = self._run_smoke(client)

        self.assertEqual(status, 0)
        self.assertEqual(stderr, "")
        self.assertIn("Trace stored in Langfuse.", stdout)
        self.assertIn("http://localhost:3100/traces/trace-123", stdout)
        self.assertEqual(client.api.observations.get_many.call_count, 2)
        client.flush.assert_called_once()
        client.shutdown.assert_called_once()

    def test_smoke_reports_error_when_trace_wait_times_out(self):
        client = MagicMock()
        client.get_current_trace_id.return_value = "trace-123"
        client.api.observations.get_many.return_value = SimpleNamespace(data=[])
        status, stdout, stderr = self._run_smoke(client, clock=[0, 0, 1])

        self.assertEqual(status, 2)
        self.assertIn("Trace ID: trace-123", stdout)
        self.assertNotIn("Trace stored", stdout)
        self.assertIn("Error: Langfuse did not confirm the trace within 1s.", stderr)
        client.shutdown.assert_called_once()

    def _run_smoke(self, client, clock=None):
        from contextlib import redirect_stderr, redirect_stdout
        from io import StringIO
        from src import __main__ as cli
        from src.summary import telemetry

        settings = SimpleNamespace(runtime="langgraph", model="test", timeout=1, trace_timeout=1)
        adapter = SimpleNamespace(summarize=AsyncMock(return_value=Summary("Sensors and software.")))
        stdout, stderr = StringIO(), StringIO()
        with (
            patch("sys.argv", ["src", "run", "langgraph"]),
            patch("src.summary.config.Settings.load", return_value=settings),
            patch("tests.smoke_test.create_langfuse_client", return_value=client),
            patch("tests.smoke_test._adapter_for", return_value=adapter),
            patch.object(telemetry, "time", Mock(monotonic=Mock(side_effect=clock, return_value=0))),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            status = cli.main()
        return status, stdout.getvalue(), stderr.getvalue()

    def test_environment_initializer_is_private_and_never_overwrites(self):
        import os, subprocess, sys, tempfile
        from pathlib import Path
        from src.summary.config import CHAPTER_DIR
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "scripts").mkdir()
            script = root / "scripts/init_env.py"
            script.write_text((CHAPTER_DIR / "scripts/init_env.py").read_text())
            (root / ".env.example").write_text((CHAPTER_DIR / ".env.example").read_text())
            first = subprocess.run([sys.executable, str(script)], capture_output=True)
            self.assertEqual(first.returncode, 0)
            before = (root / ".env").read_bytes()
            self.assertNotIn(b"GENERATE_LOCALLY", before)
            if os.name == "posix":
                self.assertEqual((root / ".env").stat().st_mode & 0o777, 0o600)
            second = subprocess.run([sys.executable, str(script)], capture_output=True)
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual((root / ".env").read_bytes(), before)

if __name__ == "__main__":
    unittest.main()
