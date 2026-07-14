"""MCP protocol tool registry center."""
from pydantic import BaseModel


class ToolSchema(BaseModel):
    name: str
    description: str
    parameters: dict  # JSON Schema


class MCPRegistry:
    """MCP 协议工具注册中心 — 标准化工具 Schema + 动态调用"""
    def __init__(self):
        self.tools: dict[str, dict] = {}  # name -> {schema, handler}

    def register(self, schema: ToolSchema, handler):
        self.tools[schema.name] = {"schema": schema, "handler": handler}

    def list_tools(self) -> list[dict]:
        return [{
            "type": "function",
            "function": {
                "name": t["schema"].name,
                "description": t["schema"].description,
                "parameters": t["schema"].parameters
            }
        } for t in self.tools.values()]

    async def call(self, name: str, params: dict) -> dict:
        if name not in self.tools:
            raise ValueError(f"Tool not found: {name}")
        handler = self.tools[name]["handler"]
        if hasattr(handler, "__call__"):
            import inspect
            if inspect.iscoroutinefunction(handler):
                return await handler(**params)
        return handler(**params)


# Global registry instance
registry = MCPRegistry()
