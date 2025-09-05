"""
Word 转 PDF 批量转换工具

该包提供了将包含多个 Word 文档的目录结构批量转换为单个 PDF 文件的功能，
并保持原有的目录层级作为 PDF 书签结构。
"""

__version__ = "1.0.0"
__author__ = "Author"

from .scanner import DirectoryScanner
from .converter import WordToPdfConverter
from .merger import PdfMerger
from .bookmarks import BookmarkGenerator

__all__ = [
    "DirectoryScanner",
    "WordToPdfConverter", 
    "PdfMerger",
    "BookmarkGenerator",
]
