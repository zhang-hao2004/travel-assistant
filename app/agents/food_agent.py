"""Food recommendation agent."""
import json
from openai import OpenAI

from app.config import settings
from app.graph.state import TravelState
from app.utils.logger import get_logger

logger = get_logger(__name__)


class FoodAgent:
    """餐饮推荐 Worker: 按位置/评分/价格推荐餐厅"""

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
            if st.get("agent") == "food":
                params = st.get("params", {})
                break

        destination = params.get("destination", state.get("user_input", "未知目的地"))

        prompt = f"""你是美食推荐专家。请推荐'{destination}'的Top 5餐厅/美食。

请输出JSON数组，每个餐厅包含: name, cuisine_type, signature_dish, price_range, rating, address, tips
价格范围用"人均XX元"表示。"""

        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1200,
            )
            content = resp.choices[0].message.content
            content = content.strip()
            if content.startswith("```"):
                content = content.split("```", 2)[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            result = json.loads(content)
        except Exception as e:
            logger.error(f"FoodAgent error: {e}")
            result = [{"name": f"{destination}特色美食", "cuisine_type": "地方菜", "signature_dish": "招牌菜", "price_range": "人均80元", "rating": 4.5, "address": "市中心", "tips": "建议提前预订"}]

        state["food_result"] = result
        return {"food_result": state["food_result"]}
