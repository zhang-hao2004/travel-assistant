"""Tests for vision module."""
import pytest
from app.vision.base import VisionMode, VisionResult
from app.vision.service import VisionService


@pytest.mark.asyncio
async def test_vision_service_format():
    service = VisionService()
    result = VisionResult(
        success=True,
        mode="landmark",
        content='{"name": "故宫"}',
        model="qwen-vl-max",
    )
    formatted = service._format_response(result)
    assert formatted["success"] is True
    assert formatted["mode"] == "landmark"
    assert formatted["model"] == "qwen-vl-max"


def test_vision_mode_enum():
    assert VisionMode.LANDMARK.value == "landmark"
    assert VisionMode.FOOD.value == "food"
    assert VisionMode.SCENE.value == "scene"


@pytest.mark.asyncio
async def test_startup_check():
    service = VisionService()
    status = await service.startup_check()
    assert "primary" in status
    assert "fallback" in status
