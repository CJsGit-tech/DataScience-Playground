"""Claude Agent SDK, with no tools or project settings loaded."""
import tempfile

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

from src.summary.domain import INSTRUCTIONS, SOURCE, Summary
from src.summary.token_usage import claude_token_counts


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

                return Summary(
                    text=message.result or "",
                    usage=claude_token_counts(message.usage),
                    cost_usd=message.total_cost_usd,
                )
        raise RuntimeError("Claude returned no terminal ResultMessage")
