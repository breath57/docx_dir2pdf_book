"""
文档转换模块

使用LibreOffice将Word文档转换为PDF格式，保持文档格式和内容完整性。
"""

import os
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import Optional, Tuple
import time


class ConversionError(Exception):
    """转换错误异常"""
    pass


class WordToPdfConverter:
    """Word转PDF转换器"""
    
    def __init__(self, libreoffice_path: Optional[str] = None):
        """
        初始化转换器
        
        Args:
            libreoffice_path: LibreOffice可执行文件路径，如果为None则自动查找
        """
        self.libreoffice_path = libreoffice_path or self._find_libreoffice()
        if not self.libreoffice_path:
            raise ConversionError("未找到LibreOffice，请确保已安装LibreOffice")
        
        # 验证LibreOffice是否可用
        self._verify_libreoffice()
    
    def _find_libreoffice(self) -> Optional[str]:
        """
        自动查找LibreOffice可执行文件
        
        Returns:
            LibreOffice路径，如果未找到则返回None
        """
        possible_paths = [
            'libreoffice',
            '/usr/bin/libreoffice',
            '/usr/local/bin/libreoffice',
            '/opt/libreoffice*/program/soffice',
            '/snap/bin/libreoffice',
        ]
        
        for path in possible_paths:
            if '*' in path:
                # 处理通配符路径
                import glob
                matches = glob.glob(path)
                if matches:
                    path = matches[0]
            
            if shutil.which(path):
                return path
        
        return None
    
    def _verify_libreoffice(self) -> None:
        """验证LibreOffice是否可用"""
        try:
            result = subprocess.run(
                [self.libreoffice_path, '--version'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0:
                raise ConversionError(f"LibreOffice验证失败: {result.stderr}")
        except subprocess.TimeoutExpired:
            raise ConversionError("LibreOffice响应超时")
        except FileNotFoundError:
            raise ConversionError(f"LibreOffice文件不存在: {self.libreoffice_path}")
    
    def convert_file(self, word_file_path: Path, output_dir: Optional[Path] = None) -> Path:
        """
        转换单个Word文件为PDF
        
        Args:
            word_file_path: Word文件路径
            output_dir: 输出目录，如果为None则使用临时目录
            
        Returns:
            生成的PDF文件路径
            
        Raises:
            ConversionError: 转换失败时抛出
        """
        if not word_file_path.exists():
            raise ConversionError(f"Word文件不存在: {word_file_path}")
        
        if not word_file_path.suffix.lower() == '.docx':
            raise ConversionError(f"不支持的文件格式: {word_file_path.suffix}")
        
        # 准备输出目录
        if output_dir is None:
            output_dir = Path(tempfile.mkdtemp())
        else:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
        
        # 预期的PDF文件路径
        pdf_filename = word_file_path.name.replace('.docx', '.pdf')
        expected_pdf_path = output_dir / pdf_filename
        
        # 如果PDF已存在，先删除
        if expected_pdf_path.exists():
            expected_pdf_path.unlink()
        
        try:
            # 执行转换命令
            # 确保使用绝对路径
            abs_word_path = word_file_path.absolute()
            abs_output_dir = output_dir.absolute()
            
            cmd = [
                self.libreoffice_path,
                '--headless',  # 无界面模式
                '--convert-to', 'pdf',  # 转换为PDF
                '--outdir', str(abs_output_dir),  # 输出目录
                str(abs_word_path)  # 输入文件
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5分钟超时
                cwd=str(abs_output_dir)  # 设置工作目录
            )
            
            if result.returncode != 0:
                error_msg = result.stderr or result.stdout or "未知错误"
                raise ConversionError(f"LibreOffice转换失败: {error_msg}")
            
            # 检查输出文件是否存在
            if not expected_pdf_path.exists():
                raise ConversionError(f"转换完成但未找到输出文件: {expected_pdf_path}")
            
            # 验证PDF文件大小
            if expected_pdf_path.stat().st_size == 0:
                raise ConversionError("生成的PDF文件为空")
            
            return expected_pdf_path
            
        except subprocess.TimeoutExpired:
            raise ConversionError(f"转换超时: {word_file_path}")
        except Exception as e:
            if isinstance(e, ConversionError):
                raise
            raise ConversionError(f"转换过程中发生错误: {str(e)}")
    
    def convert_multiple_files(self, word_files, output_dir: Optional[Path] = None, 
                             progress_callback=None) -> list[Tuple[Path, Path]]:
        """
        批量转换多个Word文件
        
        Args:
            word_files: WordFile对象列表或Path列表
            output_dir: 输出目录
            progress_callback: 进度回调函数 callback(current, total, filename)
            
        Returns:
            (word_file_path, pdf_file_path)元组列表
        """
        if output_dir is None:
            output_dir = Path(tempfile.mkdtemp())
        else:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
        
        converted_files = []
        total_files = len(word_files)
        
        for i, word_file in enumerate(word_files):
            # 处理不同的输入类型
            if hasattr(word_file, 'full_path'):
                word_path = word_file.full_path
                filename = word_file.name
            else:
                word_path = Path(word_file)
                filename = word_path.name
            
            try:
                if progress_callback:
                    progress_callback(i + 1, total_files, filename)
                
                pdf_path = self.convert_file(word_path, output_dir)
                converted_files.append((word_path, pdf_path))
                
            except ConversionError as e:
                print(f"警告: 转换失败 {filename}: {e}")
                # 继续处理下一个文件，不中断整个过程
                continue
        
        return converted_files
    
    def get_conversion_info(self, word_file_path: Path) -> dict:
        """
        获取文件转换相关信息
        
        Args:
            word_file_path: Word文件路径
            
        Returns:
            包含文件信息的字典
        """
        info = {
            'file_path': str(word_file_path),
            'file_size': 0,
            'exists': False,
            'readable': False
        }
        
        try:
            if word_file_path.exists():
                info['exists'] = True
                info['file_size'] = word_file_path.stat().st_size
                info['readable'] = os.access(word_file_path, os.R_OK)
        except Exception as e:
            info['error'] = str(e)
        
        return info


def test_converter():
    """测试转换器功能"""
    converter = WordToPdfConverter()
    print(f"LibreOffice路径: {converter.libreoffice_path}")
    
    # 这里可以添加测试文件路径进行测试
    test_file = Path("test.docx")
    if test_file.exists():
        try:
            pdf_path = converter.convert_file(test_file)
            print(f"转换成功: {pdf_path}")
        except ConversionError as e:
            print(f"转换失败: {e}")


if __name__ == "__main__":
    test_converter()
