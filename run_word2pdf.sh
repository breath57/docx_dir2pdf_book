#!/bin/bash
# Word转PDF批量转换工具启动脚本

# 激活虚拟环境
if [ -d ".venv" ]; then
    source .venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ 错误: 未找到虚拟环境"
    exit 1
fi

# 运行程序
python3 src/word2pdf.py "$@"