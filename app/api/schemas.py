"""Pydantic request/response models."""
from typing import Optional, List
from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    session_id: Optional[str] = None


class PlanRequest(BaseModel):
    destination: str
    days: int = 3
    budget: int = 0
    preferences: str = ""


class PlanResponse(BaseModel):
    final_plan: str              # 自然语言对话式行程描述
    itinerary: str
    attractions: list
    restaurants: list
    transport: dict
    total_cost: dict


class ToolRequest(BaseModel):
    tool_name: str
    params: dict


class ToolResponse(BaseModel):
    result: dict


class VisionResponse(BaseModel):
    success: bool
    mode: str
    content: str
    model: str
    error: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    vision_models: dict
    agents: list
    rag_status: str
