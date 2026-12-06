"""Claude Agent SDK, with no tools or project settings loaded."""
import tempfile

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

from src.summary.domain import INSTRUCTIONS, SOURCE, Summary


class ClaudeSummarizer:
    def __init__(self, model: str) -> None:
        self.model = model

    async def summarize(self) -> Summary:
        with tempfile.TemporaryDirectory(prefix="ch00-claude-") as workspace:
            options = ClaudeAgentOptions(
                model=self.model,
                system_prompt=INSTRUCTIONS,
                tools=[],
                mcp_servers={},
                setting_sources=[],
                permission_mode="default",
                max_turns=1,
                max_budget_usd=0.25,
                cwd=workspace,
            )
            async for message in query(prompt=SOURCE, options=options):
                if not isinstance(message, ResultMessage):
                    continue
                if message.is_error or message.subtype != "success":
                    raise RuntimeError("Claude did not complete successfully")

                # Map the main counts to Langfuse's names and keep provider-specific counts.
                counts = {
                    name: value for name, value in (message.usage or {}).items()
                    if isinstance(value, int) and not isinstance(value, bool)
                }
                if "input_tokens" in counts:
                    counts["input"] = counts.pop("input_tokens")
                if "output_tokens" in counts:
                    counts["output"] = counts.pop("output_tokens")
                return Summary(text=message.result or "", usage=counts, cost_usd=message.total_cost_usd)
        raise RuntimeError("Claude returned no terminal ResultMessage")
