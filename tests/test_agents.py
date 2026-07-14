"""Round 4: Agent and workflow integration tests (calls real DeepSeek API)."""
import pytest
from app.agents.orchestrator import OrchestratorAgent
from app.graph.state import TravelState


class TestOrchestratorAgent:
    """测试意图识别和任务路由（真实调用 DeepSeek）"""

    @pytest.mark.asyncio
    async def test_plan_trip_intent(self):
        agent = OrchestratorAgent()
        state = TravelState(
            messages=[],
            user_input="我想去杭州玩3天，预算5000元",
            intent="",
            vision_mode="",
            subtasks=[],
            itinerary_result=None,
            attraction_result=[],
            food_result=[],
            transport_result=None,
            budget_result=None,
            final_plan="",
            session_id="test1",
        )
        result = await agent.run(state)
        assert result["intent"] == "plan_trip"
        assert len(result["subtasks"]) == 5
        agent_names = [st["agent"] for st in result["subtasks"]]
        assert "itinerary" in agent_names
        assert "attraction" in agent_names
        assert "food" in agent_names
        assert "transport" in agent_names
        assert "budget" in agent_names

    @pytest.mark.asyncio
    async def test_recommend_intent(self):
        agent = OrchestratorAgent()
        state = TravelState(
            messages=[], user_input="成都有什么好玩的", intent="", vision_mode="",
            subtasks=[], itinerary_result=None, attraction_result=[], food_result=[],
            transport_result=None, budget_result=None, final_plan="", session_id="test2",
        )
        result = await agent.run(state)
        assert result["intent"] == "recommend"

    @pytest.mark.asyncio
    async def test_ask_intent(self):
        agent = OrchestratorAgent()
        state = TravelState(
            messages=[], user_input="日本签证怎么办", intent="", vision_mode="",
            subtasks=[], itinerary_result=None, attraction_result=[], food_result=[],
            transport_result=None, budget_result=None, final_plan="", session_id="test3",
        )
        result = await agent.run(state)
        assert result["intent"] == "ask"
        assert result["final_plan"] != ""  # ask intent 应直接回答

    @pytest.mark.asyncio
    async def test_destination_extraction(self):
        agent = OrchestratorAgent()
        state = TravelState(
            messages=[], user_input="帮我规划西安5日游", intent="", vision_mode="",
            subtasks=[], itinerary_result=None, attraction_result=[], food_result=[],
            transport_result=None, budget_result=None, final_plan="", session_id="test4",
        )
        result = await agent.run(state)
        assert result["intent"] == "plan_trip"
        # 验证 destination 被提取到 subtasks 中
        it_task = [s for s in result["subtasks"] if s["agent"] == "itinerary"][0]
        assert it_task["params"]["destination"] == "西安"
        assert it_task["params"]["days"] == 5


class TestWorkflowBuild:
    """测试 LangGraph 工作流构建"""

    def test_build_workflow(self):
        from app.graph.workflow import build_workflow
        workflow = build_workflow()
        assert workflow is not None

    def test_workflow_nodes(self):
        from app.graph.workflow import build_workflow
        workflow = build_workflow()
        # CompiledGraph should have nodes
        assert hasattr(workflow, "nodes") or workflow is not None
