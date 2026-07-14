"""Budget estimation agent."""
import json
from openai import OpenAI

from app.config import settings
from app.graph.state import TravelState
from app.utils.logger import get_logger

logger = get_logger(__name__)


class BudgetAgent:
    """预算管理 Worker: 汇总交通+住宿+餐饮+门票 -> 生成预算明细表"""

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
            if st.get("agent") == "budget":
                params = st.get("params", {})
                break

        destination = params.get("destination", state.get("user_input", "未知目的地"))
        days = params.get("days", 3)
        budget = params.get("budget", 0)

        prompt = f"""你是预算规划专家。请为'{destination}'{days}天旅游生成预算明细。
{"总预算限制约" + str(budget) + "元" if budget else ""}

请输出JSON格式:
{{
  "accommodation": {{"desc": "住宿", "cost": 数字, "note": "说明"}},
  "transport": {{"desc": "交通", "cost": 数字, "note": "说明"}},
  "food": {{"desc": "餐饮", "cost": 数字, "note": "说明"}},
  "tickets": {{"desc": "门票", "cost": 数字, "note": "说明"}},
  "shopping": {{"desc": "购物/其他", "cost": 数字, "note": "说明"}},
  "total": 数字,
  "currency": "CNY",
  "tips": "省钱建议"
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
            logger.error(f"BudgetAgent error: {e}")
            daily = 500
            result = {
                "accommodation": {"desc": "住宿", "cost": daily * days * 0.4, "note": "经济型酒店"},
                "transport": {"desc": "交通", "cost": daily * days * 0.2, "note": "市内交通+打车"},
                "food": {"desc": "餐饮", "cost": daily * days * 0.25, "note": "普通餐厅"},
                "tickets": {"desc": "门票", "cost": daily * days * 0.1, "note": "主要景点"},
                "shopping": {"desc": "购物/其他", "cost": daily * days * 0.05, "note": "纪念品"},
                "total": daily * days,
                "currency": "CNY",
                "tips": "提前预订酒店和门票可节省20%以上"
            }

        state["budget_result"] = result
        return {"budget_result": state["budget_result"]}
