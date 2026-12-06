"""A LangGraph with one OpenAI Responses node."""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from openai import AsyncOpenAI

from src.summary.domain import PROMPT, Summary
from src.summary.token_usage import openai_token_counts


class SummaryState(TypedDict):
    # The graph carries the summary result from the node to the caller.
    result: Summary


class LangGraphSummarizer:
    def __init__(self, model: str) -> None:
        self.model = model

    async def summarize(self) -> Summary:
        async with AsyncOpenAI(timeout=45, max_retries=0) as client:
            async def model_node(_state: SummaryState) -> SummaryState:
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
                        usage=openai_token_counts(response.usage),
                    )
                }

            # Register the function and wire the path START -> summarize -> END.
            graph = StateGraph(SummaryState)
            graph.add_node("summarize", model_node)
            graph.add_edge(START, "summarize")
            graph.add_edge("summarize", END)
            compiled_graph = graph.compile()
            # The node fills in result using the fixed prompt.
            final_state = await compiled_graph.ainvoke({})
            return final_state["result"]
