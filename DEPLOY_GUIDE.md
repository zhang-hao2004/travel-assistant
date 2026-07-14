# 知行旅游助手 — Render 部署指南

## 快速部署（3 步搞定）

### 第 1 步：上传代码到 GitHub

1. 打开你的 GitHub 仓库：https://github.com/zhang-hao2004/travel-assistant
2. 点击「Add file」→「Upload files」
3. 把整个项目文件夹里的**所有文件**拖拽上传（除了 `chroma_data/` 和 `.env`）
4. 底部选择「Commit directly to the `main` branch」，点击「Commit changes」

> 必须上传的文件/文件夹：
> - `app/` （整个文件夹）
> - `frontend/` （整个文件夹）
> - `data/` （整个文件夹）
> - `.streamlit/` （整个文件夹）
> - `requirements.txt`
> - `Dockerfile.single`
> - `render.yaml`
> - `start.sh`
> - `.gitignore`
> - `README.md`

---

### 第 2 步：在 Render 上创建服务

1. 打开 https://render.com 并登录
2. 点击右上角「New +」→ 选择「Web Service」
3. 选择「Build and deploy from a Git repository」
4. 找到你的 `travel-assistant` 仓库，点击「Connect」

**填写配置：**
- **Name**: `travel-assistant` （随便起，会成为你的子域名）
- **Region**: 选一个离你近的（比如 Singapore）
- **Runtime**: `Docker`
- **Dockerfile**: `./Dockerfile.single`
- **Docker Context**: `./`
- **Plan**: `Free` （免费套餐）

---

### 第 3 步：配置环境变量（关键！）

在创建服务的页面，找到「Environment Variables」，点击「Add Environment Variable」，
添加以下变量（**至少填前 3 个 API Key**，其他可以用默认值）：

| 变量名 | 说明 | 必填 |
|--------|------|------|
| `DASHSCOPE_API_KEY` | 阿里云百炼 API Key（用于 Qwen-VL 视觉模型） | ✅ 是 |
| `DEEPSEEK_API_KEY` | DeepSeek API Key（用于对话 LLM） | ✅ 是 |
| `ZHIPU_API_KEY` | 智谱 AI API Key（用于 GLM-4V 视觉备用模型） | ⚠️ 建议 |
| `VISION_PRIMARY` | 主视觉模型，默认 `qwen-vl-max` | 否 |
| `VISION_FALLBACK` | 备用视觉模型，默认 `glm-4v-plus-0111` | 否 |
| `LLM_MODEL` | 对话模型，默认 `deepseek-chat` | 否 |
| `LLM_BASE_URL` | LLM API 地址，默认 `https://api.deepseek.com/v1` | 否 |

填完后点击「Create Web Service」开始部署。

---

## 等待部署完成

- 部署时间大约 **5-10 分钟**（第一次需要构建 Docker 镜像，比较慢）
- 你会看到实时日志输出
- 当看到 `Your service is live` 时就部署成功了！
- 点击上方的 URL 就能访问你的旅游助手了

地址格式类似：`https://travel-assistant-xxx.onrender.com`

---

## 常见问题

### Q: 部署失败怎么办？
A: 点击「Logs」查看错误日志，常见原因：
1. API Key 没填或填错了
2. GitHub 仓库里缺少必要文件
3. 免费套餐内存不够（可以升级到 Starter 套餐）

### Q: 访问速度慢？
A: Render 免费套餐服务器在海外，国内访问会慢一些，属于正常现象。

### Q: 一段时间不用就休眠了？
A: 免费套餐 15 分钟无流量会休眠，再次访问需要等几十秒唤醒。可以用 UptimeRobot 等服务定时访问保活。

### Q: 如何更新代码？
A: 直接 push 到 GitHub 的 main 分支，Render 会自动重新部署。

---

## 获取 API Key

- **DeepSeek**: https://platform.deepseek.com/api_keys
- **阿里云百炼 (DashScope)**: https://dashscope.console.aliyun.com/apiKey
- **智谱 AI (Zhipu)**: https://open.bigmodel.cn/usercenter/apikeys
