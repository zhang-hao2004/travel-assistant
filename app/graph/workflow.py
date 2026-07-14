"""LangGraph workflow builder for travel assistant."""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from app.graph.state import TravelState
from app.agents.orchestrator import OrchestratorAgent
from app.agents.itinerary_agent import ItineraryAgent
from app.agents.attraction_agent import AttractionAgent
from app.agents.food_agent import FoodAgent
from app.agents.transport_agent import TransportAgent
from app.agents.budget_agent import BudgetAgent


def route_by_intent(state: TravelState) -> str:
    return state.get("intent", "ask")


def _fmt_attractions(items: list) -> str:
    """将景点 JSON 列表格式化为自然对话文本"""
    if not items:
        return ""
    lines = ["🏛️ **景点推荐**"]
    for i, item in enumerate(items[:5], 1):
        name = item.get("name", "未知景点")
        desc = item.get("description", "")
        time = item.get("recommended_time", "")
        price = item.get("ticket_price", "")
        tips = item.get("tips", "")
        lines.append(f"\n**{i}. {name}**")
        if desc:
            lines.append(f"> {desc}")
        parts = []
        if time:
            parts.append(f"🕐 建议游玩：{time}")
        if price:
            parts.append(f"🎫 门票：{price}")
        if tips:
            parts.append(f"💡 贴士：{tips}")
        if parts:
            lines.append(" · ".join(parts))
    return "\n".join(lines)


def _fmt_food(items: list) -> str:
    """将餐饮 JSON 列表格式化为自然对话文本"""
    if not items:
        return ""
    lines = ["🍜 **餐饮推荐**"]
    for i, item in enumerate(items[:5], 1):
        name = item.get("name", "未知餐厅")
        cuisine = item.get("cuisine_type", "")
        dish = item.get("signature_dish", "")
        price = item.get("price_range", "")
        rating = item.get("rating", "")
        tips = item.get("tips", "")
        lines.append(f"\n**{i}. {name}**")
        meta = []
        if cuisine:
            meta.append(f"🏷️ {cuisine}")
        if dish:
            meta.append(f"🍽️ 招牌：{dish}")
        if price:
            meta.append(f"💵 {price}")
        if rating:
            meta.append(f"⭐ {rating}")
        if meta:
            lines.append(" · ".join(meta))
        if tips:
            lines.append(f"💡 {tips}")
    return "\n".join(lines)


def _fmt_transport(t: dict) -> str:
    """将交通 dict 格式化为自然对话文本"""
    if not t:
        return ""
    lines = ["🚗 **交通建议**"]
    if t.get("arrival"):
        lines.append(f"\n✈️ **抵达方式**：{t['arrival']}")
    if t.get("local_transport"):
        lines.append(f"🚇 **市内交通**：{t['local_transport']}")
    routes = t.get("routes", [])
    if routes:
        lines.append("\n📍 **推荐路线**：")
        for r in routes:
            lines.append(f"- {r.get('from','')} → {r.get('to','')}：{r.get('mode','')}，约 {r.get('time','')}")
    if t.get("tips"):
        lines.append(f"\n💡 **温馨提示**：{t['tips']}")
    return "\n".join(lines)


def _fmt_budget(b: dict) -> str:
    """将预算 dict 格式化为自然对话文本"""
    if not b:
        return ""
    lines = ["💰 **预算估算**"]
    cats = [("accommodation", "🏨 住宿"), ("transport", "🚗 交通"),
            ("food", "🍜 餐饮"), ("tickets", "🎫 门票"), ("shopping", "🛍️ 其他")]
    for key, label in cats:
        item = b.get(key)
        if isinstance(item, dict):
            cost = item.get("cost", 0)
            note = item.get("note", "")
            lines.append(f"- {label}：约 ¥{cost:.0f}（{note}）")
    total = b.get("total", 0)
    lines.append(f"\n**💵 总计约 ¥{total:.0f}**")
    if b.get("tips"):
        lines.append(f"\n💡 **省钱建议**：{b['tips']}")
    return "\n".join(lines)


def aggregate_results(state: TravelState) -> TravelState:
    """Aggregate results from all worker agents into a natural dialogue response."""
    # ask 意图已由 orchestrator 直接回答，保留其结果
    if state.get("intent") == "ask" and state.get("final_plan"):
        return state

    parts = []

    # 行程安排
    if state.get("itinerary_result"):
        parts.append(f"📅 **行程安排**\n\n{state['itinerary_result']}")

    # 景点
    if state.get("attraction_result"):
        parts.append(_fmt_attractions(state["attraction_result"]))

    # 餐饮
    if state.get("food_result"):
        parts.append(_fmt_food(state["food_result"]))

    # 交通
    if state.get("transport_result"):
        parts.append(_fmt_transport(state["transport_result"]))

    # 预算
    if state.get("budget_result"):
        parts.append(_fmt_budget(state["budget_result"]))

    # 生成自然对话式回复
    if parts:
        state["final_plan"] = "\n\n".join(parts)
    else:
        state["final_plan"] = "已收到您的请求，正在为您处理..."
    return state


def build_workflow(checkpointer=None):
    graph = StateGraph(TravelState)

    graph.add_node("orchestrator", OrchestratorAgent().run)
    graph.add_node("itinerary", ItineraryAgent().run)
    graph.add_node("attraction", AttractionAgent().run)
    graph.add_node("food", FoodAgent().run)
    graph.add_node("transport", TransportAgent().run)
    graph.add_node("budget", BudgetAgent().run)
    graph.add_node("aggregate", aggregate_results)

    graph.set_entry_point("orchestrator")

    def conditional_edges(state):
        intent = state.get("intent", "ask")
        if intent == "plan_trip":
            return ["itinerary", "attraction", "food", "transport", "budget"]
        elif intent == "recommend":
            return ["attraction"]
        elif intent == "vision":
            return ["attraction"]
        else:
            return "aggregate"

    graph.add_conditional_edges("orchestrator", conditional_edges)

    for node in ["itinerary", "attraction", "food", "transport", "budget"]:
        graph.add_edge(node, "aggregate")

    graph.add_edge("aggregate", END)

    if checkpointer is None:
        checkpointer = MemorySaver()

    return graph.compile(checkpointer=checkpointer)
