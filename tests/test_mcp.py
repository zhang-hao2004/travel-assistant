"""Tests for MCP registry and tools."""
import pytest
from app.mcp.registry import MCPRegistry, ToolSchema
from app.mcp.tools.currency import convert_currency


def test_registry_register():
    reg = MCPRegistry()
    reg.register(ToolSchema(name="test", description="test tool", parameters={}), lambda: 42)
    assert "test" in reg.tools


def test_currency_conversion():
    result = convert_currency(100, "USD", "CNY")
    assert "result" in result
    assert result["from"] == "USD"
    assert result["to"] == "CNY"


def test_currency_same_currency():
    result = convert_currency(50, "CNY", "CNY")
    assert result["result"] == 50


@pytest.mark.asyncio
async def test_mcp_call_async():
    from app.mcp.tools.weather import get_weather
    reg = MCPRegistry()
    reg.register(ToolSchema(name="weather", description="w", parameters={}), get_weather)
    result = await reg.call("weather", {"city": "Beijing", "days": 1})
    assert "city" in result
