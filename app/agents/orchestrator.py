"""Orchestrator agent: intent recognition and task routing."""
import json
from openai import OpenAI

from app.config import settings
from app.graph.state import TravelState
from app.utils.logger import get_logger

logger = get_logger(__name__)


class OrchestratorAgent:
    """调度器 Agent: 接收用户输入 -> LLM 意图识别 -> 分解子任务 -> 路由到对应 Worker"""

    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.llm_base_url,
        )
        self.model = settings.llm_model

    async def run(self, state: TravelState) -> TravelState:
        user_input = state.get("user_input", "")

        # Intent recognition
        intent_prompt = f"""分析用户输入的意图，返回严格JSON格式（不要markdown代码块）：
{{
  "intent": "plan_trip" | "recommend" | "ask" | "vision",
  "destination": "城市名或空字符串",
  "days": 数字或0,
  "budget": 数字或0,
  "preferences": "偏好描述或空字符串"
}}

- "plan_trip": 用户想规划完整旅行（包含目的地+天数等）
- "recommend": 用户想获取推荐（景点/美食等）
- "ask": 用户有一般性问题
- "vision": 用户上传了图片或提到图片识别

用户输入: {user_input}
"""
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": intent_prompt}],
                temperature=0.3,
            )
            content = resp.choices[0].message.content
            # Strip markdown code block if present
            content = content.strip()
            if content.startswith("```"):
                content = content.split("```", 2)[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            result = json.loads(content)
        except Exception as e:
            logger.warning(f"Intent parsing failed: {e}, defaulting to ask")
            result = {"intent": "ask", "destination": "", "days": 0, "budget": 0, "preferences": ""}

        intent = result.get("intent", "ask")
        state["intent"] = intent

        # Task decomposition
        if intent == "plan_trip":
            state["subtasks"] = [
                {"agent": "itinerary", "task": "生成行程框架", "params": {
                    "destination": result.get("destination", ""),
                    "days": result.get("days", 3),
                    "preferences": result.get("preferences", ""),
                }},
                {"agent": "attraction", "task": "推荐景点", "params": {
                    "destination": result.get("destination", ""),
                }},
                {"agent": "food", "task": "推荐餐厅", "params": {
                    "destination": result.get("destination", ""),
                }},
                {"agent": "transport", "task": "规划交通", "params": {
                    "destination": result.get("destination", ""),
                }},
                {"agent": "budget", "task": "预算估算", "params": {
                    "destination": result.get("destination", ""),
                    "days": result.get("days", 3),
                    "budget": result.get("budget", 0),
                }},
            ]
        elif intent == "recommend":
            state["subtasks"] = [
                {"agent": "attraction", "task": "推荐景点", "params": {
                    "destination": result.get("destination", user_input),
                }},
            ]
        elif intent == "vision":
            state["subtasks"] = [
                {"agent": "attraction", "task": "图片识别后的景点推荐", "params": {}},
            ]
        else:
            state["subtasks"] = []
            # Direct answer for ask intent
            answer_prompt = f"""你是知行旅游助手，一位专业的旅游顾问。请简洁回答用户问题：

用户: {user_input}
"""
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": answer_prompt}],
                    temperature=0.7,
                )
                state["final_plan"] = resp.choices[0].message.content
            except Exception as e:
                state["final_plan"] = f"抱歉，暂时无法回答: {e}"

        logger.info(f"Orchestrator intent={intent}, subtasks={len(state['subtasks'])}")
        return state
