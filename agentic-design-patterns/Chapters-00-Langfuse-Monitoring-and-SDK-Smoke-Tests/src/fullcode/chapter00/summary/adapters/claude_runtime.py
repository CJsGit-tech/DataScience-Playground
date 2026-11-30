"""Claude Agent SDK, with no tools or project settings loaded."""
import tempfile
from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query
from ..domain import INSTRUCTIONS, SOURCE, Summary

class ClaudeSummarizer:
    def __init__(self, model: str):
        self.model = model

    async def summarize(self) -> Summary:
        with tempfile.TemporaryDirectory(prefix="ch00-claude-") as cwd:
            options = ClaudeAgentOptions(
                model=self.model, system_prompt=INSTRUCTIONS, tools=[],
                mcp_servers={}, setting_sources=[], permission_mode="default",
                max_turns=1, max_budget_usd=0.25, cwd=cwd)
            async for message in query(prompt=SOURCE, options=options):
                if isinstance(message, ResultMessage):
                    if message.is_error or message.subtype != "success":
                        raise RuntimeError("Claude did not complete successfully")
                    usage = message.usage or {}
                    # Retain provider field names: cached tokens are not silently dropped.
                    counts = {k: v for k, v in usage.items()
                              if isinstance(v, int) and not isinstance(v, bool)}
                    if "input_tokens" in counts:
                        counts["input"] = counts.pop("input_tokens")
                    if "output_tokens" in counts:
                        counts["output"] = counts.pop("output_tokens")
                    return Summary(message.result or "", counts, message.total_cost_usd)
        raise RuntimeError("Claude returned no terminal ResultMessage")
