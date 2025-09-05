"""
书签生成模块

根据原始目录结构生成PDF书签，支持多级书签嵌套。
"""

import PyPDF2
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from .scanner import WordFile


class BookmarkError(Exception):
    """书签错误异常"""
    pass


class BookmarkItem:
    """书签项"""
    
    def __init__(self, title: str, page: int, level: int = 0):
        """
        初始化书签项
        
        Args:
            title: 书签标题
            page: 页面编号（从0开始）
            level: 书签层级（从0开始）
        """
        self.title = title
        self.page = page
        self.level = level
        self.children: List['BookmarkItem'] = []
        self.parent: Optional['BookmarkItem'] = None
    
    def add_child(self, child: 'BookmarkItem') -> None:
        """添加子书签"""
        child.parent = self
        child.level = self.level + 1
        self.children.append(child)
    
    def __str__(self) -> str:
        indent = "  " * self.level
        return f"{indent}{self.title} (第{self.page + 1}页)"
    
    def print_tree(self, indent: int = 0) -> None:
        """打印书签树"""
        print("  " * indent + f"{self.title} -> 第{self.page + 1}页")
        for child in self.children:
            child.print_tree(indent + 1)


class BookmarkGenerator:
    """书签生成器"""
    
    def __init__(self):
        """初始化书签生成器"""
        self.bookmarks: List[BookmarkItem] = []
    
    def generate_from_word_files(self, word_files: List[WordFile], 
                               page_info: List[Tuple[Path, int, int]]) -> List[BookmarkItem]:
        """
        从Word文件列表生成书签
        
        Args:
            word_files: Word文件列表
            page_info: 页面信息列表 (文件路径, 起始页, 结束页)
            
        Returns:
            书签项列表
        """
        # 创建文件路径到页面的映射
        path_to_page = {}
        for pdf_path, start_page, end_page in page_info:
            # 匹配Word文件到PDF页面
            word_file = self._find_matching_word_file(pdf_path, word_files)
            if word_file:
                path_to_page[word_file.full_path] = start_page
        
        # 构建目录树结构
        directory_tree = self._build_directory_tree(word_files, path_to_page)
        
        # 生成书签
        self.bookmarks = self._generate_bookmarks_from_tree(directory_tree)
        
        return self.bookmarks
    
    def _find_matching_word_file(self, pdf_path: Path, word_files: List[WordFile]) -> Optional[WordFile]:
        """
        查找与PDF文件对应的Word文件
        
        Args:
            pdf_path: PDF文件路径
            word_files: Word文件列表
            
        Returns:
            匹配的Word文件，如果未找到则返回None
        """
        pdf_stem = pdf_path.stem
        for word_file in word_files:
            if word_file.full_path.stem == pdf_stem:
                return word_file
        return None
    
    def _build_directory_tree(self, word_files: List[WordFile], 
                            path_to_page: Dict[Path, int]) -> Dict[str, Any]:
        """
        构建目录树结构
        
        Args:
            word_files: Word文件列表
            path_to_page: 文件路径到页面的映射
            
        Returns:
            目录树字典
        """
        tree = {}
        
        for word_file in word_files:
            if word_file.full_path not in path_to_page:
                continue  # 跳过未转换成功的文件
            
            page_num = path_to_page[word_file.full_path]
            parts = word_file.relative_path.parts
            
            current = tree
            
            # 处理目录层级
            for i, part in enumerate(parts[:-1]):  # 排除文件名
                if part not in current:
                    current[part] = {
                        '_type': 'directory',
                        '_children': {},
                        '_files': [],
                        '_level': i
                    }
                current = current[part]['_children']
            
            # 添加文件
            filename = parts[-1]
            file_title = word_file.full_path.stem  # 去除扩展名
            
            if len(parts) > 1:
                # 有父目录
                parent_dir = parts[-2]
                if parent_dir not in current:
                    current[parent_dir] = {
                        '_type': 'directory',
                        '_children': {},
                        '_files': [],
                        '_level': len(parts) - 2
                    }
                current[parent_dir]['_files'].append({
                    'title': file_title,
                    'page': page_num,
                    'level': len(parts) - 1
                })
            else:
                # 根目录文件
                if '_root_files' not in tree:
                    tree['_root_files'] = []
                tree['_root_files'].append({
                    'title': file_title,
                    'page': page_num,
                    'level': 0
                })
        
        return tree
    
    def _generate_bookmarks_from_tree(self, tree: Dict[str, Any], 
                                    parent_level: int = -1) -> List[BookmarkItem]:
        """
        从目录树生成书签
        
        Args:
            tree: 目录树
            parent_level: 父级别
            
        Returns:
            书签项列表
        """
        bookmarks = []
        
        # 处理根目录文件
        if '_root_files' in tree:
            for file_info in tree['_root_files']:
                bookmark = BookmarkItem(
                    title=file_info['title'],
                    page=file_info['page'],
                    level=parent_level + 1
                )
                bookmarks.append(bookmark)
        
        # 处理目录
        for dir_name, dir_info in tree.items():
            if dir_name.startswith('_'):
                continue  # 跳过特殊键
            
            if dir_info.get('_type') == 'directory':
                level = parent_level + 1
                
                # 创建目录书签（如果有文件的话）
                dir_files = dir_info.get('_files', [])
                dir_children = dir_info.get('_children', {})
                
                if dir_files or dir_children:
                    # 使用第一个文件的页面作为目录书签的页面
                    dir_page = 0
                    if dir_files:
                        dir_page = min(f['page'] for f in dir_files)
                    elif dir_children:
                        # 递归查找最小页面
                        dir_page = self._find_min_page_in_tree(dir_children)
                    
                    dir_bookmark = BookmarkItem(
                        title=dir_name,
                        page=dir_page,
                        level=level
                    )
                    
                    # 添加文件书签作为子项
                    for file_info in dir_files:
                        file_bookmark = BookmarkItem(
                            title=file_info['title'],
                            page=file_info['page'],
                            level=level + 1
                        )
                        dir_bookmark.add_child(file_bookmark)
                    
                    # 递归处理子目录
                    child_bookmarks = self._generate_bookmarks_from_tree(
                        dir_children, level
                    )
                    for child_bookmark in child_bookmarks:
                        dir_bookmark.add_child(child_bookmark)
                    
                    bookmarks.append(dir_bookmark)
        
        return bookmarks
    
    def _find_min_page_in_tree(self, tree: Dict[str, Any]) -> int:
        """
        在目录树中查找最小页面号
        
        Args:
            tree: 目录树
            
        Returns:
            最小页面号
        """
        min_page = float('inf')
        
        for key, value in tree.items():
            if key.startswith('_'):
                continue
            
            if isinstance(value, dict):
                if '_files' in value:
                    for file_info in value['_files']:
                        min_page = min(min_page, file_info['page'])
                
                if '_children' in value:
                    child_min = self._find_min_page_in_tree(value['_children'])
                    min_page = min(min_page, child_min)
        
        return min_page if min_page != float('inf') else 0
    
    def apply_bookmarks_to_pdf(self, pdf_path: Path, output_path: Path = None) -> None:
        """
        将书签应用到PDF文件
        
        Args:
            pdf_path: 输入PDF文件路径
            output_path: 输出PDF文件路径，如果为None则覆盖原文件
        """
        if output_path is None:
            output_path = pdf_path
        
        try:
            # 读取PDF
            with open(pdf_path, 'rb') as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                pdf_writer = PyPDF2.PdfWriter()
                
                # 复制所有页面
                for page in pdf_reader.pages:
                    pdf_writer.add_page(page)
                
                # 添加书签
                self._add_bookmarks_to_writer(pdf_writer, self.bookmarks)
                
                # 写入新PDF
                with open(output_path, 'wb') as output_file:
                    pdf_writer.write(output_file)
            
            print(f"书签已添加到PDF: {output_path}")
            
        except Exception as e:
            raise BookmarkError(f"添加书签到PDF失败: {str(e)}")
    
    def _add_bookmarks_to_writer(self, pdf_writer: PyPDF2.PdfWriter, 
                               bookmarks: List[BookmarkItem], 
                               parent_ref=None) -> None:
        """
        递归添加书签到PDF写入器
        
        Args:
            pdf_writer: PDF写入器
            bookmarks: 书签列表
            parent_ref: 父书签引用
        """
        for bookmark in bookmarks:
            # 添加书签
            bookmark_ref = pdf_writer.add_outline_item(
                bookmark.title, 
                bookmark.page, 
                parent=parent_ref
            )
            
            # 递归添加子书签
            if bookmark.children:
                self._add_bookmarks_to_writer(
                    pdf_writer, 
                    bookmark.children, 
                    bookmark_ref
                )
    
    def print_bookmarks(self) -> None:
        """打印书签结构"""
        if not self.bookmarks:
            print("没有书签")
            return
        
        print("书签结构:")
        for bookmark in self.bookmarks:
            bookmark.print_tree()
    
    def get_bookmark_count(self) -> int:
        """获取书签总数"""
        count = 0
        for bookmark in self.bookmarks:
            count += self._count_bookmarks(bookmark)
        return count
    
    def _count_bookmarks(self, bookmark: BookmarkItem) -> int:
        """递归计算书签数量"""
        count = 1
        for child in bookmark.children:
            count += self._count_bookmarks(child)
        return count


def test_bookmark_generator():
    """测试书签生成器"""
    # 这里需要实际的测试数据
    print("书签生成器测试需要实际的Word文件和页面信息")


if __name__ == "__main__":
    test_bookmark_generator()
