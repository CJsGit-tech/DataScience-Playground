"""One agent, one turn. The outer application owns Langfuse spans."""
from agents import Agent, Runner, RunConfig

from src.summary.domain import INSTRUCTIONS, SOURCE, Summary
from src.summary.token_usage import openai_token_counts


class OpenAIAgentsSummarizer:
    def __init__(self, model: str) -> None:
        self.model = model

    async def summarize(self) -> Summary:
        agent = Agent(
            name="Aster summarizer",
            instructions=INSTRUCTIONS,
            model=self.model,
            tools=[],
        )
        result = await Runner.run(
            agent,
            SOURCE,
            max_turns=1,
            # Keep the chapter's Langfuse observations as the trace for this run.
            run_config=RunConfig(tracing_disabled=True),
        )
        return Summary(
            text=str(result.final_output),
            usage=openai_token_counts(result.context_wrapper.usage),
        )
