#!/usr/bin/env python3
"""
简单测试脚本
"""

import sys
import os
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """测试模块导入"""
    print("测试模块导入...")
    try:
        from word2pdf.scanner import DirectoryScanner
        from word2pdf.converter import WordToPdfConverter
        from word2pdf.merger import PdfMerger
        from word2pdf.bookmarks import BookmarkGenerator
        print("✅ 所有模块导入成功")
        return True
    except Exception as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def test_scanner():
    """测试目录扫描"""
    print("\n测试目录扫描...")
    try:
        from word2pdf.scanner import DirectoryScanner
        
        test_dir = Path("test_data")
        if not test_dir.exists():
            print("❌ 测试目录不存在")
            return False
        
        scanner = DirectoryScanner(str(test_dir))
        word_files = scanner.scan()
        
        print(f"找到 {len(word_files)} 个Word文件")
        for wf in word_files:
            print(f"  - {wf.relative_path}")
        
        print("✅ 目录扫描测试成功")
        return True
    except Exception as e:
        print(f"❌ 目录扫描失败: {e}")
        return False

def test_libreoffice():
    """测试LibreOffice"""
    print("\n测试LibreOffice...")
    try:
        import subprocess
        result = subprocess.run(['libreoffice', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ LibreOffice可用: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ LibreOffice错误: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ LibreOffice测试失败: {e}")
        return False

def main():
    print("=== Word2PDF 简单测试 ===")
    
    tests = [
        test_imports,
        test_scanner,
        test_libreoffice,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n=== 测试结果: {passed}/{total} 通过 ===")
    
    if passed == total:
        print("🎉 所有测试通过！可以进行转换了。")
    else:
        print("⚠️ 有测试失败，请检查问题。")

if __name__ == "__main__":
    main()
