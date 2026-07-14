"""FastAPI entry point for travel assistant."""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.graph.workflow import build_workflow
from app.vision.service import VisionService
from app.rag.retriever import RAGRetriever
from app.mcp.registry import registry, ToolSchema
from app.mcp.tools import weather, route, poi, currency, hotel, translate, ticket, emergency
from app.utils.logger import get_logger

logger = get_logger(__name__)


def _register_mcp_tools():
    """Register all MCP tools on startup."""
    registry.register(ToolSchema(
        name="weather",
        description="查询指定城市未来几天的天气",
        parameters={"type": "object", "properties": {
            "city": {"type": "string", "description": "城市名"},
            "days": {"type": "integer", "default": 3}
        }, "required": ["city"]}
    ), weather.get_weather)

    registry.register(ToolSchema(
        name="route",
        description="计算两地之间的交通路线和时间",
        parameters={"type": "object", "properties": {
            "origin": {"type": "string"},
            "destination": {"type": "string"},
            "mode": {"type": "string", "default": "driving"}
        }, "required": ["origin", "destination"]}
    ), route.get_route)

    registry.register(ToolSchema(
        name="poi_search",
        description="搜索指定地点周边的POI",
        parameters={"type": "object", "properties": {
            "query": {"type": "string"},
            "location": {"type": "string"},
            "radius": {"type": "integer", "default": 10000}
        }, "required": ["query", "location"]}
    ), poi.search_poi)

    registry.register(ToolSchema(
        name="currency",
        description="货币换算",
        parameters={"type": "object", "properties": {
            "amount": {"type": "number"},
            "from_currency": {"type": "string"},
            "to_currency": {"type": "string", "default": "CNY"}
        }, "required": ["amount", "from_currency"]}
    ), currency.convert_currency)

    registry.register(ToolSchema(
        name="hotel",
        description="搜索城市酒店",
        parameters={"type": "object", "properties": {
            "city": {"type": "string"},
            "check_in": {"type": "string"},
            "check_out": {"type": "string"},
            "budget": {"type": "integer", "default": 500}
        }, "required": ["city", "check_in", "check_out"]}
    ), hotel.search_hotels)

    registry.register(ToolSchema(
        name="translate",
        description="翻译文本",
        parameters={"type": "object", "properties": {
            "text": {"type": "string"},
            "target_lang": {"type": "string", "default": "zh"}
        }, "required": ["text"]}
    ), translate.translate_text)

    registry.register(ToolSchema(
        name="ticket",
        description="查询景点门票",
        parameters={"type": "object", "properties": {
            "attraction": {"type": "string"},
            "date": {"type": "string", "default": ""}
        }, "required": ["attraction"]}
    ), ticket.query_ticket)

    registry.register(ToolSchema(
        name="emergency",
        description="获取城市紧急联系信息",
        parameters={"type": "object", "properties": {
            "city": {"type": "string"}
        }, "required": ["city"]}
    ), emergency.get_emergency_info)

    logger.info(f"Registered {len(registry.tools)} MCP tools")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up Travel Assistant...")
    _register_mcp_tools()
    app.state.workflow = build_workflow()
    app.state.rag = RAGRetriever()
    app.state.mcp = registry
    app.state.vision = VisionService()
    vision_status = await app.state.vision.startup_check()
    logger.info(f"Vision status: {vision_status}")
    yield
    # Shutdown
    logger.info("Shutting down Travel Assistant...")


app = FastAPI(
    title="Travel Assistant API",
    description="知行旅游助手 — 多Agent协作智能规划系统",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "Travel Assistant API is running", "docs": "/docs"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=os.getenv("APP_HOST", "0.0.0.0"),
        port=int(os.getenv("APP_PORT", "8000")),
        reload=True,
    )
