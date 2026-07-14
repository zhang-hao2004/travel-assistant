"""State definitions for LangGraph travel assistant workflow."""
from typing import TypedDict, Annotated, List, Optional
from langgraph.graph.message import add_messages
import operator


def _keep_last(existing, new):
    """Reducer: keep the latest value for parallel fan-out."""
    return new


class TravelState(TypedDict):
    messages: Annotated[list, add_messages]
    user_input: Annotated[str, _keep_last]
    intent: Annotated[str, _keep_last]               # "plan_trip" | "recommend" | "ask" | "vision"
    vision_mode: Annotated[str, _keep_last]           # "landmark" | "food" | "scene" | "menu" | "multi" | "translate"
    subtasks: Annotated[List[dict], _keep_last]       # [{agent, task, params}]
    itinerary_result: Annotated[str, _keep_last]
    attraction_result: Annotated[List[dict], _keep_last]
    food_result: Annotated[List[dict], _keep_last]
    transport_result: Annotated[dict, _keep_last]
    budget_result: Annotated[dict, _keep_last]
    final_plan: Annotated[str, _keep_last]
    session_id: Annotated[str, _keep_last]
