"""Offline contract tests: never call providers or start Docker."""
import unittest
from unittest.mock import AsyncMock, patch
from types import SimpleNamespace
from chapter00.summary.application import summarize_company
from chapter00.summary.domain import ControlledFailure, Summary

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

    async def test_result_retains_missing_usage(self):
        result = Summary("Aster makes sensors and monitoring software.")
        adapter = SimpleNamespace(summarize=AsyncMock(return_value=result))
        self.assertEqual(await summarize_company(adapter), result)
        self.assertIsNone(result.cost_usd)
        self.assertEqual(result.usage, {})

    async def test_langgraph_node_preserves_usage(self):
        from chapter00.summary.adapters import langgraph_runtime as module
        client = AsyncMock()
        client.responses.create.return_value = SimpleNamespace(
            output_text="Sensors and software.", usage=SimpleNamespace(
                input_tokens=20, output_tokens=4, total_tokens=24))
        manager = AsyncMock()
        manager.__aenter__.return_value = client
        with patch.object(module, "AsyncOpenAI", return_value=manager):
            result = await module.LangGraphSummarizer("test-model").summarize()
        self.assertEqual(result.usage["total"], 24)
        client.responses.create.assert_awaited_once()

    async def test_agents_turn_limit_and_usage(self):
        from chapter00.summary.adapters import openai_runtime as module
        fake = SimpleNamespace(final_output="Sensors and software.",
            context_wrapper=SimpleNamespace(usage=SimpleNamespace(
                input_tokens=20, output_tokens=4, total_tokens=24)))
        with patch.object(module.Runner, "run", AsyncMock(return_value=fake)) as run:
            result = await module.OpenAIAgentsSummarizer("test-model").summarize()
        self.assertEqual(result.usage["total"], 24)
        self.assertEqual(run.call_args.kwargs["max_turns"], 1)
        self.assertTrue(run.call_args.kwargs["run_config"].tracing_disabled)

    async def test_claude_terminal_result_and_tool_scope(self):
        from chapter00.summary.adapters import claude_runtime as module
        result = module.ResultMessage(subtype="success", duration_ms=1,
            duration_api_ms=1, is_error=False, num_turns=1, session_id="test",
            result="Sensors and software.", usage={"input_tokens": 20,
            "output_tokens": 4, "cache_read_input_tokens": 3})
        captured = {}
        async def query(**kwargs):
            captured.update(kwargs)
            yield result
        with patch.object(module, "query", query):
            summary = await module.ClaudeSummarizer("test-model").summarize()
        self.assertEqual(summary.usage["cache_read_input_tokens"], 3)
        self.assertEqual(captured["options"].tools, [])
        self.assertEqual(captured["options"].setting_sources, [])

    async def test_claude_error_is_failure(self):
        from chapter00.summary.adapters import claude_runtime as module
        async def query(**kwargs):
            yield module.ResultMessage(subtype="error_max_turns", duration_ms=1,
                duration_api_ms=1, is_error=True, num_turns=1, session_id="test")
        with patch.object(module, "query", query):
            with self.assertRaises(RuntimeError):
                await module.ClaudeSummarizer("test-model").summarize()

class RedactionTests(unittest.TestCase):
    def test_nested_known_secret_is_removed(self):
        from chapter00.telemetry import mask
        with patch.dict("os.environ", {"OPENAI_API_KEY": "synthetic-secret-for-test"}):
            self.assertEqual(mask(data={"nested": ["synthetic-secret-for-test"]}),
                             {"nested": ["[REDACTED]"]})

class ReceiptTests(unittest.TestCase):
    def test_receipt_requires_both_observations(self):
        import json, tempfile
        from pathlib import Path
        from chapter00 import __main__ as cli
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "evidence").mkdir()
            path = root / "evidence/run.json"
            path.write_text(json.dumps({"trace_id": "test", "runtime": "langgraph"}))
            fake = SimpleNamespace(api=SimpleNamespace(observations=SimpleNamespace(
                get_many=lambda **kwargs: SimpleNamespace(data=[]))), shutdown=lambda: None)
            with patch.object(cli, "ROOT", root), patch.object(cli.Settings, "load"), patch.object(cli, "client", return_value=fake):
                self.assertEqual(cli.verify(SimpleNamespace(evidence=str(path))), 2)
                self.assertNotIn("trace_received", json.loads(path.read_text()))
                fake.api.observations.get_many = lambda **kwargs: SimpleNamespace(data=[
                    SimpleNamespace(name="chapter00.summary"),
                    SimpleNamespace(name="langgraph.runtime-call")])
                self.assertEqual(cli.verify(SimpleNamespace(evidence=str(path))), 0)
                self.assertEqual(json.loads(path.read_text())["trace_received"], "confirmed")

    def test_environment_initializer_is_private_and_never_overwrites(self):
        import os, subprocess, sys, tempfile
        from pathlib import Path
        from chapter00.config import ROOT
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "scripts").mkdir()
            script = root / "scripts/init_env.py"
            script.write_text((ROOT / "scripts/init_env.py").read_text())
            (root / ".env.example").write_text((ROOT / ".env.example").read_text())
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
