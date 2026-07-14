"""FastAPI routes for travel assistant."""
from fastapi import APIRouter, Request, UploadFile, File, Form
from typing import List, Optional

from app.api.schemas import (
    ChatRequest, ChatResponse,
    PlanRequest, PlanResponse,
    ToolRequest, ToolResponse,
    VisionResponse, HealthResponse,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, request: Request):
    """对话交互入口，通过LangGraph状态机处理."""
    workflow = request.app.state.workflow
    session_id = req.session_id or "default"

    result = await workflow.ainvoke(
        {
            "user_input": req.message,
            "messages": [],
            "session_id": session_id,
        },
        config={"configurable": {"thread_id": session_id}},
    )
    return ChatResponse(
        reply=result.get("final_plan", ""),
        session_id=session_id,
    )


@router.post("/plan", response_model=PlanResponse)
async def plan(req: PlanRequest, request: Request):
    """生成完整行程规划."""
    workflow = request.app.state.workflow
    session_id = "plan_session"

    result = await workflow.ainvoke(
        {
            "user_input": f"我想去{req.destination}玩{req.days}天，预算{req.budget}元，偏好：{req.preferences}",
            "messages": [],
            "session_id": session_id,
        },
        config={"configurable": {"thread_id": session_id}},
    )

    return PlanResponse(
        final_plan=result.get("final_plan", ""),
        itinerary=result.get("itinerary_result", ""),
        attractions=result.get("attraction_result", []),
        restaurants=result.get("food_result", []),
        transport=result.get("transport_result", {}),
        total_cost=result.get("budget_result", {}),
    )


@router.post("/vision", response_model=VisionResponse)
async def vision(
    file: UploadFile,
    mode: str = Form("landmark"),
    extra_files: List[UploadFile] = File(default=[]),
    request: Request = None,
):
    """图片识别入口，支持多模态Vision."""
    vision = request.app.state.vision
    image = await file.read()
    extras = [await f.read() for f in extra_files]

    result = await vision.analyze_image(image, mode=mode, extra_images=extras)
    return VisionResponse(**result)


@router.post("/tools", response_model=ToolResponse)
async def call_tool(req: ToolRequest, request: Request):
    """直接调用MCP工具."""
    mcp = request.app.state.mcp
    try:
        result = await mcp.call(req.tool_name, req.params)
    except ValueError as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=str(e))
    return ToolResponse(result=result)


@router.get("/health", response_model=HealthResponse)
async def health(request: Request):
    """健康检查."""
    vision_status = await request.app.state.vision.startup_check()
    return HealthResponse(
        status="ok",
        vision_models=vision_status,
        agents=["orchestrator", "itinerary", "attraction", "food", "transport", "budget"],
        rag_status="ready" if request.app.state.rag.is_ready() else "empty",
    )
