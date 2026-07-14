"""Vision Adapter abstract base class and data models."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class VisionMode(Enum):
    LANDMARK = "landmark"          # 景点/地标识别
    FOOD = "food"                  # 美食/菜品识别
    SCENE = "scene"                # 场景描述
    MENU = "menu"                  # 菜单 OCR + 推荐
    MULTI = "multi_compare"        # 多图对比
    TRANSLATE = "translate"        # 图片文字翻译


@dataclass
class VisionResult:
    success: bool
    mode: str
    content: str                   # 识别结果文本
    structured: dict | None = None  # 结构化数据
    model: str = ""                # 使用的模型名
    error: str | None = None


class VisionAdapter(ABC):
    """多模态模型适配器抽象基类"""

    @abstractmethod
    async def analyze_image(
        self,
        image_bytes: bytes,
        mode: VisionMode = VisionMode.LANDMARK,
        extra_images: list[bytes] | None = None,
    ) -> VisionResult:
        """分析图片，返回识别结果"""
        ...

    @abstractmethod
    async def health_check(self) -> bool:
        """健康检查"""
        ...
