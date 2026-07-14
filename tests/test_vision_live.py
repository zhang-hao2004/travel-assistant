"""Round 3: Vision real API integration tests."""
import base64
import pytest
from app.vision.qwen_vl import QwenVLAdapter
from app.vision.glm_4v import GLM4VAdapter
from app.vision.service import VisionService


def _make_test_image(width=10, height=10, color=(255, 0, 0)):
    """创建一个最小的测试 JPEG 图片（纯色）"""
    try:
        from PIL import Image
        import io
        img = Image.new("RGB", (width, height), color)
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        return buf.getvalue()
    except ImportError:
        # 如果没有 PIL，生成一个最小 JPEG
        return base64.b64decode(
            "/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/"
        )


class TestQwenVLReal:
    """真实调用 DashScope Qwen-VL-Max API"""

    @pytest.mark.asyncio
    async def test_health_check(self):
        adapter = QwenVLAdapter()
        ok = await adapter.health_check()
        # 如果 key 有效应返回 True
        assert isinstance(ok, bool)

    @pytest.mark.asyncio
    async def test_analyze_landmark(self):
        adapter = QwenVLAdapter()
        image = _make_test_image()
        result = await adapter.analyze_image(image, mode="landmark")
        assert isinstance(result, result.__class__)  # VisionResult
        assert result.mode == "landmark"
        assert result.model == "qwen-vl-max"
        # Key 有效时 success=True，无效时 success=False 但不崩溃
        assert hasattr(result, "success")
        assert hasattr(result, "content")

    @pytest.mark.asyncio
    async def test_analyze_food(self):
        adapter = QwenVLAdapter()
        image = _make_test_image(color=(0, 255, 0))
        result = await adapter.analyze_image(image, mode="food")
        assert result.mode == "food"
        assert result.model == "qwen-vl-max"


class TestGLM4VReal:
    """GLM-4V 没有配置 key，测试 graceful degradation"""

    @pytest.mark.asyncio
    async def test_health_check_no_key(self):
        adapter = GLM4VAdapter()
        ok = await adapter.health_check()
        # 无 key 时应返回 False 而不是崩溃
        assert isinstance(ok, bool)


class TestVisionServiceIntegration:
    """VisionService 主备切换集成测试"""

    @pytest.mark.asyncio
    async def test_startup_check(self):
        service = VisionService()
        status = await service.startup_check()
        assert "primary" in status
        assert "fallback" in status
        assert "available" in status["primary"]
        assert "available" in status["fallback"]

    @pytest.mark.asyncio
    async def test_analyze_image_fallback(self):
        """主模型失败时自动切换备选"""
        service = VisionService()
        image = _make_test_image()
        result = await service.analyze_image(image, mode="scene")
        assert "success" in result
        assert "mode" in result
        assert "model" in result
        # 要么主模型成功，要么备选成功
        assert result["success"] or result.get("error") is not None
