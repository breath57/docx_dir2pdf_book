#!/bin/bash

# Word转PDF批量转换工具安装脚本

set -e

echo "=== Word转PDF批量转换工具安装脚本 ==="
echo

# 检查Python版本
echo "检查Python版本..."
python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "当前Python版本: $python_version"

if ! python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" 2>/dev/null; then
    echo "❌ 错误: 需要Python 3.12或更高版本"
    exit 1
fi
echo "✅ Python版本符合要求"

# 检查LibreOffice
echo
echo "检查LibreOffice..."
if command -v libreoffice >/dev/null 2>&1; then
    libreoffice_version=$(libreoffice --version 2>&1 | head -n1)
    echo "✅ LibreOffice已安装: $libreoffice_version"
else
    echo "❌ 错误: 未找到LibreOffice"
    echo "请安装LibreOffice:"
    echo "  Ubuntu/Debian: sudo apt update && sudo apt install libreoffice"
    echo "  或访问: https://www.libreoffice.org/download/"
    exit 1
fi

# 检查uv是否安装
echo
echo "检查包管理器..."
if command -v uv >/dev/null 2>&1; then
    echo "✅ uv已安装"
    USE_UV=true
else
    echo "⚠️  uv未安装，将使用pip"
    USE_UV=false
fi

# 创建虚拟环境和安装依赖
echo
echo "创建虚拟环境和安装依赖..."

if [ "$USE_UV" = true ]; then
    echo "使用uv创建虚拟环境..."
    uv venv
    source .venv/bin/activate
    echo "安装依赖包..."
    uv pip install python-docx PyPDF2 tqdm
else
    echo "使用pip创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    echo "升级pip..."
    pip install --upgrade pip
    echo "安装依赖包..."
    pip install python-docx PyPDF2 tqdm
fi

echo "✅ 依赖安装完成"

# 测试安装
echo
echo "测试安装..."
if python3 -c "import docx, PyPDF2, tqdm; print('✅ 所有依赖包导入成功')" 2>/dev/null; then
    echo "✅ 安装测试通过"
else
    echo "❌ 安装测试失败"
    exit 1
fi

# 创建启动脚本
echo
echo "创建启动脚本..."
cat > run_word2pdf.sh << 'EOF'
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
EOF

chmod +x run_word2pdf.sh
echo "✅ 启动脚本创建完成: run_word2pdf.sh"

echo
echo "=== 安装完成 ==="
echo
echo "使用方法:"
echo "  ./run_word2pdf.sh <输入目录> <输出文件.pdf>"
echo
echo "示例:"
echo "  ./run_word2pdf.sh \"/mnt/d/documents\" \"output.pdf\""
echo
echo "获取帮助:"
echo "  ./run_word2pdf.sh --help"
echo
echo "注意: 每次使用前都需要激活虚拟环境，或直接使用 run_word2pdf.sh 脚本"
