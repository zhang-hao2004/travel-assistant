"""Round 2: MCP tools full integration tests."""
import pytest
from app.mcp.registry import MCPRegistry, ToolSchema
from app.mcp.tools import weather, route, poi, currency, hotel, translate, ticket, emergency


class TestMCPRegistry:
    def setup_method(self):
        self.reg = MCPRegistry()

    def _register_all(self):
        self.reg.register(ToolSchema(name="weather", description="w", parameters={}), weather.get_weather)
        self.reg.register(ToolSchema(name="route", description="r", parameters={}), route.get_route)
        self.reg.register(ToolSchema(name="poi_search", description="p", parameters={}), poi.search_poi)
        self.reg.register(ToolSchema(name="currency", description="c", parameters={}), currency.convert_currency)
        self.reg.register(ToolSchema(name="hotel", description="h", parameters={}), hotel.search_hotels)
        self.reg.register(ToolSchema(name="translate", description="t", parameters={}), translate.translate_text)
        self.reg.register(ToolSchema(name="ticket", description="tk", parameters={}), ticket.query_ticket)
        self.reg.register(ToolSchema(name="emergency", description="e", parameters={}), emergency.get_emergency_info)

    def test_register_count(self):
        self._register_all()
        assert len(self.reg.tools) == 8

    def test_list_tools_format(self):
        self._register_all()
        tools = self.reg.list_tools()
        assert len(tools) == 8
        for t in tools:
            assert t["type"] == "function"
            assert "function" in t
            assert "name" in t["function"]
            assert "description" in t["function"]

    @pytest.mark.asyncio
    async def test_call_nonexistent_tool(self):
        with pytest.raises(ValueError, match="Tool not found"):
            await self.reg.call("nonexistent", {})

    @pytest.mark.asyncio
    async def test_call_weather(self):
        self._register_all()
        result = await self.reg.call("weather", {"city": "Shanghai", "days": 1})
        assert "city" in result
        assert "forecast" in result

    @pytest.mark.asyncio
    async def test_call_route(self):
        self._register_all()
        result = await self.reg.call("route", {"origin": "天安门", "destination": "故宫", "mode": "walking"})
        assert "distance_km" in result
        assert "duration_min" in result

    @pytest.mark.asyncio
    async def test_call_poi(self):
        self._register_all()
        result = await self.reg.call("poi_search", {"query": "美食", "location": "成都"})
        assert "results" in result
        assert isinstance(result["results"], list)

    def test_call_currency_sync(self):
        self._register_all()
        result = currency.convert_currency(100, "USD", "CNY")
        assert result["result"] > 600  # 100 USD > 600 CNY

    def test_call_currency_unsupported(self):
        result = currency.convert_currency(100, "XYZ", "CNY")
        assert "error" in result

    @pytest.mark.asyncio
    async def test_call_hotel(self):
        self._register_all()
        result = await self.reg.call("hotel", {"city": "杭州", "check_in": "2026-07-10", "check_out": "2026-07-12"})
        assert "hotels" in result
        assert len(result["hotels"]) > 0

    def test_call_translate(self):
        self._register_all()
        result = translate.translate_text("hello", "zh")
        assert "translation" in result

    @pytest.mark.asyncio
    async def test_call_ticket(self):
        self._register_all()
        result = await self.reg.call("ticket", {"attraction": "故宫"})
        assert "adult_price" in result
        assert "student_price" in result

    @pytest.mark.asyncio
    async def test_call_emergency(self):
        self._register_all()
        result = await self.reg.call("emergency", {"city": "北京"})
        assert result["police"] == "110"
        assert result["ambulance"] == "120"
