"""Round 1: Config and env loading tests."""
import os
import pytest


class TestConfig:
    def test_loads_env_file(self):
        """Config 应从 .env 文件加载真实值"""
        from app.config import settings
        assert settings.deepseek_api_key != ""
        assert "sk-" in settings.deepseek_api_key

    def test_dashscope_key_loaded(self):
        from app.config import settings
        assert settings.dashscope_api_key != ""

    def test_default_values(self):
        from app.config import settings
        assert settings.llm_model == "deepseek-chat"
        assert settings.vision_primary == "qwen-vl-max"
        assert settings.vision_fallback == "glm-4v-plus-0111"
        assert settings.app_port == 8000

    def test_zhipu_key_empty(self):
        """智谱 key 未配置时应为空字符串"""
        from app.config import settings
        assert settings.zhipu_api_key == ""


class TestLogger:
    def test_logger_creation(self):
        from app.utils.logger import get_logger
        logger = get_logger("test_module")
        assert logger.name == "test_module"
        assert logger.level <= 40  # at most WARNING, probably INFO

    def test_logger_reuse(self):
        from app.utils.logger import get_logger
        l1 = get_logger("same_name")
        l2 = get_logger("same_name")
        assert l1 is l2


class TestSchemas:
    def test_chat_request(self):
        from app.api.schemas import ChatRequest
        req = ChatRequest(message="你好")
        assert req.message == "你好"
        assert req.session_id is None

    def test_chat_request_with_session(self):
        from app.api.schemas import ChatRequest
        req = ChatRequest(message="你好", session_id="abc")
        assert req.session_id == "abc"

    def test_plan_request_defaults(self):
        from app.api.schemas import PlanRequest
        req = PlanRequest(destination="杭州")
        assert req.days == 3
        assert req.budget == 0
        assert req.preferences == ""

    def test_tool_request(self):
        from app.api.schemas import ToolRequest
        req = ToolRequest(tool_name="weather", params={"city": "北京"})
        assert req.tool_name == "weather"
        assert req.params["city"] == "北京"

    def test_vision_response(self):
        from app.api.schemas import VisionResponse
        v = VisionResponse(success=True, mode="landmark", content="故宫", model="qwen-vl-max")
        assert v.success is True
        assert v.error is None
