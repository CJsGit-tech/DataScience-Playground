"""One agent, one turn. The outer application owns Langfuse spans."""
from agents import Agent, Runner, RunConfig
from ..domain import INSTRUCTIONS, SOURCE, Summary

class OpenAIAgentsSummarizer:
    def __init__(self, model: str):
        self.model = model

    async def summarize(self) -> Summary:
        agent = Agent(name="Aster summarizer", instructions=INSTRUCTIONS,
                      model=self.model, tools=[])
        result = await Runner.run(agent, SOURCE, max_turns=1,
                                  run_config=RunConfig(tracing_disabled=True))
        usage = result.context_wrapper.usage
        return Summary(str(result.final_output), {
            "input": usage.input_tokens, "output": usage.output_tokens,
            "total": usage.total_tokens})
