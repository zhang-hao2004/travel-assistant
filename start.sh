#!/bin/bash
# 单容器启动脚本：同时启动后端 API 和前端 Streamlit
# Streamlit 监听对外端口，API 在内部通信

set -e

# Render 会传入 $PORT 环境变量，我们用它作为 Streamlit 的端口
# 如果没有设置，默认 8501
STREAMLIT_PORT=${PORT:-8501}

echo "🚀 启动后端 API 服务 (内部 8000 端口)..."
uvicorn app.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!

echo "⏳ 等待后端启动..."
for i in {1..30}; do
    if curl -s http://127.0.0.1:8000/api/v1/health > /dev/null 2>&1; then
        echo "✅ 后端启动成功"
        break
    fi
    sleep 1
done

echo "🎨 启动前端 Streamlit (端口 ${STREAMLIT_PORT})..."
export API_BASE=http://127.0.0.1:8000/api/v1
streamlit run frontend/app.py \
    --server.port ${STREAMLIT_PORT} \
    --server.address 0.0.0.0 \
    --server.headless true \
    --server.enableCORS true \
    --server.enableXsrfProtection false &
FRONTEND_PID=$!

echo "🎉 服务全部启动！"
echo "   前端地址: http://localhost:${STREAMLIT_PORT}"

# 等待任一进程退出
wait -n
exit $?
