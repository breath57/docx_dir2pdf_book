#!/usr/bin/env python3
"""
Word转PDF批量转换工具命令行脚本

用法:
python src/word2pdf.py <输入目录> <输出文件.pdf>

示例:
python src/word2pdf.py "/mnt/d/BaiduNetdiskDownload/LLM应用开发/【0】代码+PDF课件+电子书/电子书（word版本，代码可复制，独家提供）" "output.pdf"
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from word2pdf.main import main

if __name__ == "__main__":
    main()
