#!/usr/bin/env python3
"""
创建测试Word文档的脚本
"""

from docx import Document
from pathlib import Path

def create_test_document(title, content, output_path):
    """创建一个简单的Word文档"""
    doc = Document()
    
    # 添加标题
    doc.add_heading(title, 0)
    
    # 添加内容段落
    for para in content:
        doc.add_paragraph(para)
    
    # 保存文档
    doc.save(output_path)
    print(f"已创建: {output_path}")

def main():
    """创建测试文档"""
    test_dir = Path("test_data")
    
    # 创建第一章文档
    create_test_document(
        "第1章 Python基础",
        [
            "本章将介绍Python编程语言的基础知识。",
            "Python是一种高级编程语言，具有简洁的语法和强大的功能。",
            "在本章中，我们将学习变量、数据类型、控制结构等基本概念。",
            "Python广泛应用于Web开发、数据科学、人工智能等领域。"
        ],
        test_dir / "chapter1" / "1.1 Python简介.docx"
    )
    
    create_test_document(
        "第1章第2节 环境搭建",
        [
            "在开始Python编程之前，我们需要搭建开发环境。",
            "推荐安装Python 3.8或更高版本。",
            "可以选择PyCharm、VS Code等集成开发环境。",
            "确保正确配置PATH环境变量。"
        ],
        test_dir / "chapter1" / "1.2 环境搭建.docx"
    )
    
    # 创建第二章文档
    create_test_document(
        "第2章 数据结构",
        [
            "Python提供了多种内置数据结构。",
            "列表(list)是最常用的数据结构之一。",
            "字典(dict)用于存储键值对数据。",
            "集合(set)用于存储唯一元素。",
            "元组(tuple)是不可变的序列类型。"
        ],
        test_dir / "chapter2" / "2.1 内置数据结构.docx"
    )
    
    create_test_document(
        "第2章第2节 算法基础",
        [
            "算法是解决问题的步骤和方法。",
            "排序算法包括冒泡排序、快速排序等。",
            "搜索算法包括线性搜索、二分搜索等。",
            "时间复杂度和空间复杂度是评估算法效率的重要指标。"
        ],
        test_dir / "chapter2" / "2.2 算法基础.docx"
    )
    
    # 创建根目录文档
    create_test_document(
        "前言",
        [
            "欢迎学习Python编程！",
            "本教程将从基础开始，逐步深入Python的各个方面。",
            "希望通过本教程的学习，您能够掌握Python编程技能。",
            "祝您学习愉快！"
        ],
        test_dir / "前言.docx"
    )
    
    print(f"\n测试文档创建完成！")
    print(f"测试目录: {test_dir.absolute()}")
    
    # 显示文件结构
    print("\n文件结构:")
    for file_path in sorted(test_dir.rglob("*.docx")):
        relative_path = file_path.relative_to(test_dir)
        level = len(relative_path.parts) - 1
        indent = "  " * level
        print(f"{indent}- {relative_path}")

if __name__ == "__main__":
    main()
