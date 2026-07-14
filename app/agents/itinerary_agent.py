"""Itinerary planning agent."""
import json
from openai import OpenAI

from app.config import settings
from app.graph.state import TravelState
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ItineraryAgent:
    """行程规划 Worker: 接收目的地+天数 -> 生成日程框架"""

    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.llm_base_url,
        )
        self.model = settings.llm_model

    async def run(self, state: TravelState) -> TravelState:
        subtasks = state.get("subtasks", [])
        params = {}
        for st in subtasks:
            if st.get("agent") == "itinerary":
                params = st.get("params", {})
                break

        destination = params.get("destination", "未知目的地")
        days = params.get("days", 3)
        preferences = params.get("preferences", "")

        prompt = f"""你是行程规划专家。为目的地生成{days}天旅游行程框架。

目的地: {destination}
偏好: {preferences}

请生成每天的行程安排，按上午/下午/晚上三段组织。用Markdown格式输出，每天一个二级标题。"""

        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1500,
            )
            result = resp.choices[0].message.content
        except Exception as e:
            logger.error(f"ItineraryAgent error: {e}")
            result = f"{destination} {days}天行程框架（生成失败，使用默认模板）"

        state["itinerary_result"] = result
        return {"itinerary_result": state["itinerary_result"]}
