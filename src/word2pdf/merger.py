"""
PDF合并模块

将多个PDF文件合并为单个PDF文件，保持页面质量和原始文件顺序。
"""

import PyPDF2
from pathlib import Path
from typing import List, Tuple, Optional
import tempfile
import os


class MergeError(Exception):
    """合并错误异常"""
    pass


class PdfMerger:
    """PDF合并器"""
    
    def __init__(self):
        """初始化合并器"""
        self.page_info = []  # 存储每个文件的页面信息 [(file_path, start_page, end_page)]
    
    def merge_files(self, pdf_files: List[Path], output_path: Path, 
                   progress_callback=None) -> None:
        """
        合并多个PDF文件
        
        Args:
            pdf_files: PDF文件路径列表
            output_path: 输出文件路径
            progress_callback: 进度回调函数 callback(current, total, filename)
            
        Raises:
            MergeError: 合并失败时抛出
        """
        if not pdf_files:
            raise MergeError("没有要合并的PDF文件")
        
        # 确保输出目录存在
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 清空页面信息
        self.page_info = []
        
        try:
            # 创建PDF写入器
            pdf_writer = PyPDF2.PdfWriter()
            current_page = 0
            
            for i, pdf_path in enumerate(pdf_files):
                if progress_callback:
                    progress_callback(i + 1, len(pdf_files), pdf_path.name)
                
                if not pdf_path.exists():
                    print(f"警告: PDF文件不存在，跳过: {pdf_path}")
                    continue
                
                try:
                    # 读取PDF文件
                    with open(pdf_path, 'rb') as pdf_file:
                        pdf_reader = PyPDF2.PdfReader(pdf_file)
                        
                        if len(pdf_reader.pages) == 0:
                            print(f"警告: PDF文件为空，跳过: {pdf_path}")
                            continue
                        
                        start_page = current_page
                        
                        # 添加所有页面
                        for page_num, page in enumerate(pdf_reader.pages):
                            try:
                                pdf_writer.add_page(page)
                                current_page += 1
                            except Exception as e:
                                print(f"警告: 添加页面失败 {pdf_path} 第{page_num+1}页: {e}")
                                continue
                        
                        end_page = current_page - 1
                        
                        # 记录文件页面信息
                        if end_page >= start_page:
                            self.page_info.append((pdf_path, start_page, end_page))
                
                except Exception as e:
                    print(f"警告: 处理PDF文件失败，跳过 {pdf_path}: {e}")
                    continue
            
            if current_page == 0:
                raise MergeError("没有成功处理任何PDF页面")
            
            # 写入合并后的PDF
            with open(output_path, 'wb') as output_file:
                pdf_writer.write(output_file)
            
            print(f"合并完成: {len(pdf_files)} 个文件, {current_page} 页 -> {output_path}")
            
        except Exception as e:
            if isinstance(e, MergeError):
                raise
            raise MergeError(f"合并PDF文件时发生错误: {str(e)}")
    
    def get_page_info(self) -> List[Tuple[Path, int, int]]:
        """
        获取页面信息
        
        Returns:
            (文件路径, 起始页码, 结束页码)列表
        """
        return self.page_info.copy()
    
    def validate_pdf_file(self, pdf_path: Path) -> dict:
        """
        验证PDF文件有效性
        
        Args:
            pdf_path: PDF文件路径
            
        Returns:
            包含验证信息的字典
        """
        info = {
            'valid': False,
            'page_count': 0,
            'file_size': 0,
            'error': None
        }
        
        try:
            if not pdf_path.exists():
                info['error'] = "文件不存在"
                return info
            
            info['file_size'] = pdf_path.stat().st_size
            
            if info['file_size'] == 0:
                info['error'] = "文件为空"
                return info
            
            with open(pdf_path, 'rb') as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                info['page_count'] = len(pdf_reader.pages)
                info['valid'] = True
                
        except Exception as e:
            info['error'] = str(e)
        
        return info
    
    def merge_with_bookmarks(self, pdf_files_with_titles: List[Tuple[Path, str]], 
                           output_path: Path, progress_callback=None) -> None:
        """
        合并PDF文件并添加基本书签
        
        Args:
            pdf_files_with_titles: (PDF文件路径, 书签标题)列表
            output_path: 输出文件路径
            progress_callback: 进度回调函数
        """
        if not pdf_files_with_titles:
            raise MergeError("没有要合并的PDF文件")
        
        # 确保输出目录存在
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 清空页面信息
        self.page_info = []
        
        try:
            pdf_writer = PyPDF2.PdfWriter()
            current_page = 0
            
            for i, (pdf_path, title) in enumerate(pdf_files_with_titles):
                if progress_callback:
                    progress_callback(i + 1, len(pdf_files_with_titles), pdf_path.name)
                
                if not pdf_path.exists():
                    print(f"警告: PDF文件不存在，跳过: {pdf_path}")
                    continue
                
                try:
                    with open(pdf_path, 'rb') as pdf_file:
                        pdf_reader = PyPDF2.PdfReader(pdf_file)
                        
                        if len(pdf_reader.pages) == 0:
                            print(f"警告: PDF文件为空，跳过: {pdf_path}")
                            continue
                        
                        start_page = current_page
                        
                        # 添加书签（指向第一页）
                        if title:
                            pdf_writer.add_outline_item(title, current_page)
                        
                        # 添加所有页面
                        for page in pdf_reader.pages:
                            pdf_writer.add_page(page)
                            current_page += 1
                        
                        end_page = current_page - 1
                        
                        # 记录文件页面信息
                        if end_page >= start_page:
                            self.page_info.append((pdf_path, start_page, end_page))
                
                except Exception as e:
                    print(f"警告: 处理PDF文件失败，跳过 {pdf_path}: {e}")
                    continue
            
            if current_page == 0:
                raise MergeError("没有成功处理任何PDF页面")
            
            # 写入合并后的PDF
            with open(output_path, 'wb') as output_file:
                pdf_writer.write(output_file)
            
            print(f"合并完成（含书签）: {len(pdf_files_with_titles)} 个文件, {current_page} 页 -> {output_path}")
            
        except Exception as e:
            if isinstance(e, MergeError):
                raise
            raise MergeError(f"合并PDF文件时发生错误: {str(e)}")
    
    def print_merge_summary(self) -> None:
        """打印合并摘要"""
        if not self.page_info:
            print("没有合并信息")
            return
        
        print("\n合并摘要:")
        total_pages = 0
        for i, (pdf_path, start_page, end_page) in enumerate(self.page_info, 1):
            page_count = end_page - start_page + 1
            total_pages += page_count
            print(f"  {i:3d}. {pdf_path.name:<30} 页面 {start_page+1:3d}-{end_page+1:3d} ({page_count:2d} 页)")
        
        print(f"\n总计: {len(self.page_info)} 个文件, {total_pages} 页")


def test_merger():
    """测试合并器功能"""
    merger = PdfMerger()
    
    # 创建测试文件列表
    test_files = [
        Path("test1.pdf"),
        Path("test2.pdf"),
    ]
    
    # 过滤存在的文件
    existing_files = [f for f in test_files if f.exists()]
    
    if existing_files:
        try:
            output_path = Path("merged_test.pdf")
            merger.merge_files(existing_files, output_path)
            merger.print_merge_summary()
        except MergeError as e:
            print(f"合并失败: {e}")
    else:
        print("没有找到测试PDF文件")


if __name__ == "__main__":
    test_merger()
