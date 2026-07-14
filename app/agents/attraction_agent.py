"""Attraction recommendation agent with RAG."""
import json
from openai import OpenAI

from app.config import settings
from app.graph.state import TravelState
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AttractionAgent:
    """景点推荐 Worker: 调用 RAG 检索游记 -> 推荐 Top-N 景点 -> 附带攻略摘要"""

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
            if st.get("agent") == "attraction":
                params = st.get("params", {})
                break

        destination = params.get("destination", state.get("user_input", "未知目的地"))

        # Try RAG if available
        rag_results = []
        try:
            from app.rag.retriever import RAGRetriever
            retriever = RAGRetriever()
            if retriever.is_ready():
                rag_results = retriever.retrieve(f"{destination} 景点推荐 攻略", top_k=3)
        except Exception:
            pass

        rag_text = "\n".join([r["content"] for r in rag_results]) if rag_results else "暂无相关游记数据"

        prompt = f"""你是景点推荐专家。请推荐'{destination}'的Top 5景点。

参考游记:
{rag_text}

请输出JSON数组，每个景点包含: name, description, recommended_time, ticket_price, tips
如无法确定门票价格请标注"未知"。"""

        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1200,
            )
            content = resp.choices[0].message.content
            # Strip markdown
            content = content.strip()
            if content.startswith("```"):
                content = content.split("```", 2)[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            result = json.loads(content)
        except Exception as e:
            logger.error(f"AttractionAgent error: {e}")
            result = [{"name": f"{destination}热门景点", "description": "推荐信息生成中...", "recommended_time": "2小时", "ticket_price": "未知", "tips": "建议提前查询开放时间"}]

        state["attraction_result"] = result
        return {"attraction_result": state["attraction_result"]}
