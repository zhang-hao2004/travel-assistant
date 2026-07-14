"""Transport planning agent."""
import json
from openai import OpenAI

from app.config import settings
from app.graph.state import TravelState
from app.utils.logger import get_logger

logger = get_logger(__name__)


class TransportAgent:
    """交通规划 Worker: 计算景点间距离和时间"""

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
            if st.get("agent") == "transport":
                params = st.get("params", {})
                break

        destination = params.get("destination", state.get("user_input", "未知目的地"))

        prompt = f"""你是交通规划专家。请为'{destination}'旅游提供交通建议。

请输出JSON格式:
{{
  "arrival": "抵达方式建议",
  "local_transport": "市内交通建议",
  "routes": [
    {{"from": "景点A", "to": "景点B", "mode": "推荐交通方式", "time": "约XX分钟"}}
  ],
  "tips": "交通省钱/省时技巧"
}}"""

        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1000,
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
            logger.error(f"TransportAgent error: {e}")
            result = {
                "arrival": f"可乘飞机/高铁抵达{destination}",
                "local_transport": "地铁+打车组合",
                "routes": [],
                "tips": "建议使用网约车，避免黑车"
            }

        state["transport_result"] = result
        return {"transport_result": state["transport_result"]}
