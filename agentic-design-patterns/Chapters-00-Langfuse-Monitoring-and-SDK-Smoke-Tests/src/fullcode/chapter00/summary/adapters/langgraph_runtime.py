"""A LangGraph with one OpenAI Responses node."""
from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from openai import AsyncOpenAI
from ..domain import PROMPT, Summary

class State(TypedDict):
    result: Summary

class LangGraphSummarizer:
    def __init__(self, model: str):
        self.model = model

    async def summarize(self) -> Summary:
        async with AsyncOpenAI(timeout=45, max_retries=0) as client:
            async def model_node(state: State) -> State:
                response = await client.responses.create(
                    model=self.model, input=PROMPT, max_output_tokens=256)
                usage = response.usage
                return {"result": Summary(response.output_text, {
                    "input": usage.input_tokens, "output": usage.output_tokens,
                    "total": usage.total_tokens} if usage else {})}
            graph = StateGraph(State)
            graph.add_node("summarize", model_node)
            graph.add_edge(START, "summarize")
            graph.add_edge("summarize", END)
            state = await graph.compile().ainvoke({})
            return state["result"]
