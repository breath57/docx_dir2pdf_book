# 使用指南

## 快速开始

### 1. 安装
```bash
cd /home/breath/projects/python-scripts/word2pdf
./install.sh
```

### 2. 转换文档
```bash
# 使用启动脚本（推荐）
./run_word2pdf.sh "/mnt/d/BaiduNetdiskDownload/LLM应用开发/【0】代码+PDF课件+电子书/电子书（word版本，代码可复制，独家提供）" "LLM课程教材.pdf"

# 或手动激活环境
source .venv/bin/activate  # 或 source venv/bin/activate
python src/word2pdf.py "/mnt/d/BaiduNetdiskDownload/LLM应用开发/【0】代码+PDF课件+电子书/电子书（word版本，代码可复制，独家提供）" "LLM课程教材.pdf"
```

## 具体针对需求文档中的目录

根据需求文档，需要转换的目录是：
```
D:\BaiduNetdiskDownload\LLM应用开发\【0】代码+PDF课件+电子书\电子书（word版本，代码可复制，独家提供）
```

在WSL中对应的路径是：
```
/mnt/d/BaiduNetdiskDownload/LLM应用开发/【0】代码+PDF课件+电子书/电子书（word版本，代码可复制，独家提供）
```

### 转换命令
```bash
./run_word2pdf.sh "/mnt/d/BaiduNetdiskDownload/LLM应用开发/【0】代码+PDF课件+电子书/电子书（word版本，代码可复制，独家提供）" "LLM应用开发完整教程.pdf"
```

## 验证转换结果

转换完成后，检查：
- [ ] PDF文件已生成
- [ ] 文件大小合理
- [ ] 包含所有Word文档内容
- [ ] 书签结构正确
- [ ] 书签可以正确跳转

## 故障排除

### 路径问题
如果路径包含特殊字符，请使用引号：
```bash
./run_word2pdf.sh "/path/with spaces/目录" "输出文件.pdf"
```

### 权限问题
确保对输入目录有读权限，对输出目录有写权限：
```bash
ls -la "/mnt/d/BaiduNetdiskDownload/LLM应用开发/"
```

### LibreOffice问题
测试LibreOffice是否正常工作：
```bash
libreoffice --headless --convert-to pdf --outdir /tmp/ /mnt/d/BaiduNetdiskDownload/LLM应用开发/【0】代码+PDF课件+电子书/电子书（word版本，代码可复制，独家提供）/*.docx
```

## 性能预期

对于需求中提到的测试目录：
- 文档数量：预计3-10个文档
- 转换时间：预计1-3分钟
- 最终PDF：预计10-50MB
