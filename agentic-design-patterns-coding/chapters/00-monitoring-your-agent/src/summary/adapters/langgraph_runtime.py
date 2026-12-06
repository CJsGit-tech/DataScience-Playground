"""A LangGraph with one OpenAI Responses node."""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from openai import AsyncOpenAI
from openai.types.responses import ResponseUsage

from src.summary.domain import PROMPT, Summary


class State(TypedDict):
    # The graph carries the summary result from the node to the caller.
    result: Summary


def _token_counts(usage: ResponseUsage | None) -> dict[str, int]:
    if usage is None:
        return {}

    input_details = getattr(usage, "input_tokens_details", None)
    output_details = getattr(usage, "output_tokens_details", None)
    cached_input = getattr(input_details, "cached_tokens", 0) or 0
    cache_write = getattr(input_details, "cache_write_tokens", 0) or 0
    reasoning = getattr(output_details, "reasoning_tokens", 0) or 0

    # OpenAI includes these subtypes in its input and output counts.
    # Subtract them before sending separate counts to Langfuse.
    return {
        "input": usage.input_tokens - cached_input - cache_write,
        "input_cached_tokens": cached_input,
        "input_cache_write_tokens": cache_write,
        "output": usage.output_tokens - reasoning,
        "output_reasoning_tokens": reasoning,
    }


class LangGraphSummarizer:
    def __init__(self, model: str) -> None:
        self.model = model

    async def summarize(self) -> Summary:
        async with AsyncOpenAI(timeout=45, max_retries=0) as client:
            async def model_node(_state: State) -> State:
                # This lesson uses a fixed prompt, so the node needs no values from state.
                response = await client.responses.create(
                    model=self.model,
                    input=PROMPT,
                    max_output_tokens=256,
                )
                # LangGraph merges this update into the graph state.
                return {
                    "result": Summary(
                        text=response.output_text,
                        usage=_token_counts(response.usage),
                    )
                }

            # Register the function and wire the path START -> summarize -> END.
            graph = StateGraph(State)
            graph.add_node("summarize", model_node)
            graph.add_edge(START, "summarize")
            graph.add_edge("summarize", END)
            compiled_graph = graph.compile()
            # The node fills in result using the fixed prompt.
            final_state = await compiled_graph.ainvoke({})
            return final_state["result"]
