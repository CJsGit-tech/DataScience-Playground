"""One LangGraph workflow with selectable OpenAI or Anthropic models."""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

from monitoring.examples.summary.domain import PROMPT, Summary
from monitoring.examples.summary.token_usage import openai_token_counts, anthropic_token_counts


class SummaryState(TypedDict):
    # The graph carries the summary result from the node to the caller.
    result: Summary


class LangGraphSummarizer:
    def __init__(self, model: str, provider: str = "openai") -> None:
        if provider not in ("openai", "anthropic"):
            raise ValueError("Unsupported model provider")
        self.model = model
        self.provider = provider

    async def summarize(self) -> Summary:
        client_class = AsyncOpenAI if self.provider == "openai" else AsyncAnthropic
        async with client_class(timeout=45, max_retries=0) as client:
            async def model_node(_state: SummaryState) -> SummaryState:
                # This lesson uses a fixed prompt, so the node needs no values from state.
                if self.provider == "openai":
                    response = await client.responses.create(
                        model=self.model, input=PROMPT, max_output_tokens=256,
                    )
                    result = Summary(response.output_text, openai_token_counts(response.usage))
                else:
                    response = await client.messages.create(
                        model=self.model,
                        messages=[{"role": "user", "content": PROMPT}],
                        max_tokens=256,
                    )
                    text = "".join(block.text for block in response.content if block.type == "text")
                    result = Summary(text, anthropic_token_counts(response.usage))
                return {"result": result}

            # Register the function and wire the path START -> summarize -> END.
            graph = StateGraph(SummaryState)
            graph.add_node("summarize", model_node)
            graph.add_edge(START, "summarize")
            graph.add_edge("summarize", END)
            compiled_graph = graph.compile()
            # The node fills in result using the fixed prompt.
            final_state = await compiled_graph.ainvoke({})
            return final_state["result"]
