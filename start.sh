#!/bin/bash
# arXiv CL Monitor 启动脚本

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "========================================="
echo "  arXiv CL Monitor - 持续学习论文监控"
echo "========================================="

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    exit 1
fi

# 安装依赖
echo "[1/2] 安装依赖..."
pip install -r requirements.txt --break-system-packages -q

# 启动服务
echo "[2/2] 启动 Web 服务..."
echo ""
echo "  访问地址: http://localhost:5000"
echo "  按 Ctrl+C 停止服务"
echo ""

python3 app.py
