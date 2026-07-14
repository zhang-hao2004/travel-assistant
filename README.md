# 🗺️ 知行旅游助手

基于 LangGraph 构建的多 Agent 协作智能旅游规划系统，集成国产多模态 Vision 识别（Qwen-VL-Max + GLM-4V-Plus）与 RAG 知识库检索。

## 架构亮点

- **6 个专用 Agent 协作**：意图识别( Orchestrator )、行程规划、景点推荐、餐饮推荐、交通规划、预算管理
- **Vision Adapter 模式**：抽象统一多模态接口，主备模型自动降级，成本较 GPT-4V 降低 83%
- **MCP 工具注册中心**：8 个标准化旅游工具（天气、路线、POI、汇率、酒店、翻译、门票、紧急信息）
- **RAG 知识库**：ChromaDB + BGE Embedding，支持游记/攻略检索增强

## 快速启动

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 填入 DASHSCOPE_API_KEY / ZHIPU_API_KEY / DEEPSEEK_API_KEY

# 3. 启动 API
uvicorn app.main:app --reload

# 4. 启动前端 (新终端)
streamlit run frontend/app.py
```

## API 接口

| 方法 | 路径 | 功能 |
|------|------|------|
| POST | /api/v1/chat | 对话交互 |
| POST | /api/v1/plan | 生成完整行程 |
| POST | /api/v1/vision | 图片识别 (支持6种模式) |
| POST | /api/v1/tools | MCP工具调用 |
| GET  | /api/v1/health | 健康检查 |

## 项目结构

```
travel-assistant/
├── app/
│   ├── agents/          # 6个Agent实现
│   ├── api/             # FastAPI路由
│   ├── graph/           # LangGraph状态机
│   ├── mcp/             # MCP工具注册中心
│   ├── rag/             # RAG检索
│   ├── vision/          # 国产多模态Vision模块
│   ├── config.py
│   └── main.py
├── frontend/
│   └── app.py           # Streamlit前端
├── data/                # 游记/攻略示例数据
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## 技术栈

- Python 3.11 / FastAPI / Uvicorn
- LangGraph / LangChain
- OpenAI SDK (兼容 DeepSeek / DashScope / 智谱)
- ChromaDB / BGE Embedding
- Streamlit
- Docker

## 配置说明

| 环境变量 | 说明 |
|----------|------|
| DASHSCOPE_API_KEY | 阿里云百炼 API Key (主Vision模型) |
| ZHIPU_API_KEY | 智谱 AI API Key (备选Vision模型) |
| DEEPSEEK_API_KEY | DeepSeek API Key (Agent LLM) |

## Vision 识别模式

- `landmark` — 景点/地标识别
- `food` — 美食/菜品识别
- `scene` — 场景描述
- `menu` — 菜单 OCR + 推荐
- `multi_compare` — 多图对比
- `translate` — 图片文字翻译
