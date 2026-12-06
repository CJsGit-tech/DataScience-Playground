"""One agent, one turn. The outer application owns Langfuse spans."""
from agents import Agent, Runner, RunConfig

from src.summary.domain import INSTRUCTIONS, SOURCE, Summary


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
        usage = result.context_wrapper.usage
        return Summary(
            text=str(result.final_output),
            usage={"input": usage.input_tokens, "output": usage.output_tokens, "total": usage.total_tokens},
        )
