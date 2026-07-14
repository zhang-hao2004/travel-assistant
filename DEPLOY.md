# 知行旅游助手 — 部署指南

## 方式一：Docker 部署（推荐）

### 1. 准备环境

确保服务器已安装 Docker 和 Docker Compose：

```bash
docker --version
docker-compose --version
```

### 2. 上传项目

将项目代码上传到服务器（不要上传 `.env` 文件）：

```bash
# 本地打包（排除敏感文件）
git archive --format=tar.gz -o travel-assistant.tar.gz HEAD

# 上传到服务器后解压
scp travel-assistant.tar.gz root@your-server-ip:/opt/
ssh root@your-server-ip "cd /opt && tar -xzf travel-assistant.tar.gz"
```

### 3. 配置环境变量

在服务器上创建 `.env` 文件：

```bash
cd /opt/travel-assistant
cat > .env << 'EOF'
DASHSCOPE_API_KEY=your-dashscope-key
DEEPSEEK_API_KEY=your-deepseek-key
ZHIPU_API_KEY=your-zhipu-key
VISION_PRIMARY=qwen-vl-max
VISION_FALLBACK=glm-4v-plus-0111
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com/v1
CHROMA_DB_PATH=./chroma_data
EMBEDDING_MODEL=BAAI/bge-small-zh
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=INFO
EOF
```

### 4. 启动服务

```bash
docker-compose up -d
```

访问：
- 后端 API：`http://your-server-ip:8000`
- 前端界面：`http://your-server-ip:8501`

### 5. 查看日志

```bash
docker-compose logs -f api
docker-compose logs -f frontend
```

### 6. 更新部署

```bash
docker-compose down
docker-compose up -d --build
```

---

## 方式二：Render 部署（免费）

Render 提供免费的 Web Service，适合演示，但 15 分钟无访问会休眠。

### 后端 API 部署

1. 将代码推送到 GitHub（确保 `.env` 已在 `.gitignore` 中）
2. 登录 [Render](https://render.com) → New + → Web Service
3. 选择 GitHub 仓库
4. 配置：
   - **Name**: travel-assistant-api
   - **Runtime**: Docker
   - **Dockerfile Path**: `./Dockerfile`
   - **Port**: 8000
5. 在 Environment 中添加：
   - `DASHSCOPE_API_KEY`
   - `DEEPSEEK_API_KEY`
   - `ZHIPU_API_KEY`
   - `VISION_PRIMARY=qwen-vl-max`
   - `VISION_FALLBACK=glm-4v-plus-0111`
   - `LLM_MODEL=deepseek-chat`
   - `LLM_BASE_URL=https://api.deepseek.com/v1`
   - `APP_HOST=0.0.0.0`
   - `APP_PORT=8000`
6. 点击 Create Web Service

### 前端部署（Streamlit Cloud）

1. 登录 [Streamlit Cloud](https://streamlit.io/cloud)
2. New App → 选择 GitHub 仓库
3. 配置：
   - **Main file path**: `frontend/app.py`
   - **App URL**: 自定义
4. 在 Secrets 中添加：
   ```toml
   API_BASE = "https://travel-assistant-api.onrender.com/api/v1"
   ```
5. Deploy

---

## 方式三：云服务器手动部署

### 1. 购买服务器

推荐阿里云/腾讯云/华为云轻量应用服务器（2核4G 约 99元/年）。

### 2. 安装依赖

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3-pip python3-venv git

# 安装 Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
```

### 3. 部署代码

```bash
cd /opt
git clone https://github.com/yourname/travel-assistant.git
cd travel-assistant

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 配置环境变量
export DASHSCOPE_API_KEY=your-key
export DEEPSEEK_API_KEY=your-key
export $(cat .env | xargs)
```

### 4. 使用 Systemd 管理服务

创建 `/etc/systemd/system/travel-api.service`：

```ini
[Unit]
Description=Travel Assistant API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/travel-assistant
EnvironmentFile=/opt/travel-assistant/.env
ExecStart=/opt/travel-assistant/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

创建 `/etc/systemd/system/travel-frontend.service`：

```ini
[Unit]
Description=Travel Assistant Frontend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/travel-assistant
Environment=API_BASE=http://localhost:8000/api/v1
ExecStart=/opt/travel-assistant/venv/bin/streamlit run frontend/app.py --server.port 8501 --server.address 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable travel-api travel-frontend
sudo systemctl start travel-api travel-frontend
```

### 5. 配置 Nginx 反向代理（可选）

```bash
sudo apt install -y nginx
sudo tee /etc/nginx/sites-available/travel << 'EOF'
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    location /api/ {
        proxy_pass http://localhost:8000/api/;
    }
}
EOF
sudo ln -s /etc/nginx/sites-available/travel /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## 安全注意事项

1. **永远不要将 `.env` 文件提交到 Git**
2. **API Key 要定期轮换**
3. **生产环境建议加 HTTPS**（Nginx + Certbot）
4. **限制服务器防火墙端口**：只开放 80/443，不要直接暴露 8000/8501

---

## 域名 + HTTPS（Certbot）

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

自动续期已内置，无需额外配置。
