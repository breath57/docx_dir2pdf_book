"""
目录扫描模块

用于递归扫描指定目录，查找所有 .docx 格式的 Word 文件，
并按照文件名自然顺序排序，保持目录层级结构信息。
"""

import os
import re
from pathlib import Path
from typing import List, Tuple, Dict, Any
from dataclasses import dataclass


@dataclass
class WordFile:
    """Word文件信息"""
    full_path: Path
    relative_path: Path
    name: str
    parent_dir: str
    depth: int
    
    def __post_init__(self):
        """后处理，确保路径为Path对象"""
        if isinstance(self.full_path, str):
            self.full_path = Path(self.full_path)
        if isinstance(self.relative_path, str):
            self.relative_path = Path(self.relative_path)


def natural_sort_key(text: str) -> List[Any]:
    """
    自然排序键函数，支持数字和文本的混合排序
    例如: ['file1.docx', 'file10.docx', 'file2.docx'] -> ['file1.docx', 'file2.docx', 'file10.docx']
    """
    def convert(text_part):
        return int(text_part) if text_part.isdigit() else text_part.lower()
    
    return [convert(c) for c in re.split('([0-9]+)', text)]


class DirectoryScanner:
    """目录扫描器"""
    
    def __init__(self, root_directory: str):
        """
        初始化扫描器
        
        Args:
            root_directory: 要扫描的根目录路径
        """
        self.root_directory = Path(root_directory)
        if not self.root_directory.exists():
            raise FileNotFoundError(f"目录不存在: {root_directory}")
        if not self.root_directory.is_dir():
            raise NotADirectoryError(f"路径不是目录: {root_directory}")
    
    def scan(self) -> List[WordFile]:
        """
        扫描目录，查找所有Word文件
        
        Returns:
            WordFile对象列表，按自然顺序排序
        """
        word_files = []
        
        # 递归遍历目录
        for root, dirs, files in os.walk(self.root_directory):
            root_path = Path(root)
            
            # 过滤Word文件
            docx_files = [f for f in files if self._is_valid_word_file(f)]
            
            # 按自然顺序排序
            docx_files.sort(key=natural_sort_key)
            
            for file_name in docx_files:
                full_path = root_path / file_name
                relative_path = full_path.relative_to(self.root_directory)
                depth = len(relative_path.parts) - 1  # 减1因为文件本身不算层级
                
                word_file = WordFile(
                    full_path=full_path,
                    relative_path=relative_path,
                    name=file_name,
                    parent_dir=root_path.name,
                    depth=depth
                )
                word_files.append(word_file)
        
        # 按相对路径排序，保持目录结构
        word_files.sort(key=lambda x: natural_sort_key(str(x.relative_path)))
        
        return word_files
    
    def _is_valid_word_file(self, filename: str) -> bool:
        """
        检查文件是否为有效的Word文件
        
        Args:
            filename: 文件名
            
        Returns:
            是否为有效的Word文件
        """
        # 排除临时文件（以 ~$ 开头）
        if filename.startswith('~$'):
            return False
        
        # 只处理 .docx 文件
        return filename.lower().endswith('.docx')
    
    def get_directory_structure(self, word_files: List[WordFile]) -> Dict[str, Any]:
        """
        生成目录结构树，用于后续生成书签
        
        Args:
            word_files: Word文件列表
            
        Returns:
            目录结构字典
        """
        structure = {}
        
        for word_file in word_files:
            current = structure
            parts = word_file.relative_path.parts
            
            # 构建目录树
            for i, part in enumerate(parts[:-1]):  # 排除文件名
                if part not in current:
                    current[part] = {'_files': [], '_subdirs': {}}
                current = current[part]['_subdirs']
            
            # 添加文件到最后一级目录
            if len(parts) > 1:
                parent_dir = parts[-2]
                if parent_dir not in current:
                    current[parent_dir] = {'_files': [], '_subdirs': {}}
                current[parent_dir]['_files'].append(word_file)
            else:
                # 根目录下的文件
                if '_root_files' not in structure:
                    structure['_root_files'] = []
                structure['_root_files'].append(word_file)
        
        return structure
    
    def print_scan_summary(self, word_files: List[WordFile]) -> None:
        """
        打印扫描结果摘要
        
        Args:
            word_files: Word文件列表
        """
        print(f"扫描目录: {self.root_directory}")
        print(f"找到Word文件: {len(word_files)} 个")
        
        if word_files:
            print("\n文件列表:")
            for i, word_file in enumerate(word_files, 1):
                print(f"  {i:3d}. {word_file.relative_path}")
            
            # 统计目录层级
            depths = [wf.depth for wf in word_files]
            print(f"\n目录层级: {min(depths)} - {max(depths)}")
        else:
            print("未找到任何Word文件")


if __name__ == "__main__":
    # 测试代码
    import sys
    
    if len(sys.argv) != 2:
        print("使用方法: python scanner.py <目录路径>")
        sys.exit(1)
    
    try:
        scanner = DirectoryScanner(sys.argv[1])
        word_files = scanner.scan()
        scanner.print_scan_summary(word_files)
        
        print("\n目录结构:")
        structure = scanner.get_directory_structure(word_files)
        print(structure)
        
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)
