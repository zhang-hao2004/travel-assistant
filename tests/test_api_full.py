"""API route integration tests using FastAPI TestClient with lifespan."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

# TestClient 必须用上下文管理器才能触发 lifespan
# 注意：health/chat/plan/vision 测试依赖 lifespan 初始化的 app.state


def test_root():
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert "Travel Assistant" in response.json()["message"]


def test_health():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "vision_models" in data
        assert len(data["agents"]) == 6


def test_tools_weather():
    """调用 MCP weather 工具"""
    with TestClient(app) as client:
        response = client.post("/api/v1/tools", json={
            "tool_name": "weather",
            "params": {"city": "Beijing", "days": 1}
        })
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert "forecast" in data["result"]


def test_tools_currency():
    """调用 MCP currency 工具"""
    with TestClient(app) as client:
        response = client.post("/api/v1/tools", json={
            "tool_name": "currency",
            "params": {"amount": 100, "from_currency": "USD"}
        })
        assert response.status_code == 200
        data = response.json()
        assert data["result"]["result"] > 600  # 100 USD > 600 CNY


def test_tools_nonexistent():
    """调用不存在的工具应返回400"""
    with TestClient(app) as client:
        response = client.post("/api/v1/tools", json={
            "tool_name": "nonexistent_tool",
            "params": {}
        })
        assert response.status_code == 400


def test_tools_emergency():
    """调用紧急信息工具"""
    with TestClient(app) as client:
        response = client.post("/api/v1/tools", json={
            "tool_name": "emergency",
            "params": {"city": "上海"}
        })
        assert response.status_code == 200
        data = response.json()
        assert data["result"]["police"] == "110"


def test_chat_ask():
    """对话接口 - ask 意图（真实调用 DeepSeek）"""
    with TestClient(app) as client:
        response = client.post("/api/v1/chat", json={
            "message": "你好",
            "session_id": "test_ask"
        })
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        assert len(data["reply"]) > 0


def test_chat_plan():
    """对话接口 - plan_trip 意图（真实调用 DeepSeek + 多 Agent）"""
    with TestClient(app) as client:
        response = client.post("/api/v1/chat", json={
            "message": "我想去杭州玩3天",
            "session_id": "test_plan"
        })
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        # plan_trip 意图应触发多 Agent 协作，返回较长内容
        assert len(data["reply"]) > 50
