"""
Word转PDF批量转换工具主模块

将包含多个Word文档的目录结构批量转换为单个PDF文件，
并保持原有的目录层级作为PDF书签结构。
"""

import sys
import argparse
import tempfile
import shutil
from pathlib import Path
from typing import Optional
from tqdm import tqdm
import time

from .scanner import DirectoryScanner
from .converter import WordToPdfConverter, ConversionError
from .merger import PdfMerger, MergeError
from .bookmarks import BookmarkGenerator, BookmarkError


class Word2PdfApp:
    """Word转PDF应用程序"""
    
    def __init__(self, input_dir: str, output_file: str, 
                 libreoffice_path: Optional[str] = None):
        """
        初始化应用程序
        
        Args:
            input_dir: 输入目录路径
            output_file: 输出PDF文件路径
            libreoffice_path: LibreOffice可执行文件路径
        """
        self.input_dir = Path(input_dir)
        self.output_file = Path(output_file)
        self.libreoffice_path = libreoffice_path
        
        # 验证输入
        if not self.input_dir.exists():
            raise FileNotFoundError(f"输入目录不存在: {input_dir}")
        if not self.input_dir.is_dir():
            raise NotADirectoryError(f"输入路径不是目录: {input_dir}")
        
        # 确保输出目录存在
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 创建临时目录
        self.temp_dir = Path(tempfile.mkdtemp(prefix="word2pdf_"))
        
        # 初始化组件
        self.scanner = DirectoryScanner(str(self.input_dir))
        self.converter = None
        self.merger = PdfMerger()
        self.bookmark_generator = BookmarkGenerator()
        
        # 统计信息
        self.stats = {
            'word_files_found': 0,
            'files_converted': 0,
            'files_failed': 0,
            'total_pages': 0,
            'start_time': None,
            'end_time': None
        }
    
    def run(self) -> bool:
        """
        运行转换过程
        
        Returns:
            转换是否成功
        """
        self.stats['start_time'] = time.time()
        
        try:
            print("=== Word转PDF批量转换工具 ===\\n")
            
            # 步骤1: 扫描目录
            print("📁 扫描目录中...")
            word_files = self._scan_directory()
            if not word_files:
                print("❌ 未找到任何Word文件")
                return False
            
            # 步骤2: 转换文件
            print(f"\\n📄 转换 {len(word_files)} 个Word文件为PDF...")
            converted_files = self._convert_files(word_files)
            if not converted_files:
                print("❌ 没有文件转换成功")
                return False
            
            # 步骤3: 合并PDF
            print(f"\\n📚 合并 {len(converted_files)} 个PDF文件...")
            merged_file = self._merge_pdfs(converted_files)
            
            # 步骤4: 添加书签
            print("\\n🔖 生成并添加书签...")
            self._add_bookmarks(word_files, merged_file)
            
            # 步骤5: 移动到最终位置
            print(f"\\n💾 保存到: {self.output_file}")
            shutil.move(str(merged_file), str(self.output_file))
            
            # 打印统计信息
            self._print_summary()
            
            return True
            
        except KeyboardInterrupt:
            print("\\n❌ 用户中断操作")
            return False
        except Exception as e:
            print(f"\\n❌ 转换失败: {e}")
            return False
        finally:
            # 清理临时文件
            self._cleanup()
            self.stats['end_time'] = time.time()
    
    def _scan_directory(self) -> list:
        """扫描目录，查找Word文件"""
        word_files = self.scanner.scan()
        self.stats['word_files_found'] = len(word_files)
        
        print(f"   找到 {len(word_files)} 个Word文件")
        
        if word_files:
            print("   文件列表:")
            for i, word_file in enumerate(word_files[:10], 1):  # 只显示前10个
                print(f"     {i:3d}. {word_file.relative_path}")
            
            if len(word_files) > 10:
                print(f"     ... 还有 {len(word_files) - 10} 个文件")
        
        return word_files
    
    def _convert_files(self, word_files) -> list:
        """转换Word文件为PDF"""
        # 初始化转换器
        try:
            self.converter = WordToPdfConverter(self.libreoffice_path)
        except ConversionError as e:
            print(f"❌ 初始化转换器失败: {e}")
            return []
        
        converted_files = []
        
        # 创建进度条
        with tqdm(total=len(word_files), desc="转换进度", unit="文件") as pbar:
            for word_file in word_files:
                try:
                    pdf_path = self.converter.convert_file(
                        word_file.full_path, 
                        self.temp_dir
                    )
                    converted_files.append((word_file.full_path, pdf_path))
                    self.stats['files_converted'] += 1
                    
                    pbar.set_postfix_str(f"成功: {word_file.name}")
                    
                except ConversionError as e:
                    print(f"\\n⚠️  转换失败: {word_file.name} - {e}")
                    self.stats['files_failed'] += 1
                    pbar.set_postfix_str(f"失败: {word_file.name}")
                
                pbar.update(1)
        
        print(f"   转换完成: {self.stats['files_converted']} 成功, {self.stats['files_failed']} 失败")
        return converted_files
    
    def _merge_pdfs(self, converted_files) -> Path:
        """合并PDF文件"""
        pdf_files = [pdf_path for _, pdf_path in converted_files]
        merged_file = self.temp_dir / "merged.pdf"
        
        def progress_callback(current, total, filename):
            percent = (current / total) * 100
            print(f"\\r   合并进度: {current}/{total} ({percent:.1f}%) - {filename}", end="")
        
        self.merger.merge_files(pdf_files, merged_file, progress_callback)
        print()  # 换行
        
        # 获取页面信息
        page_info = self.merger.get_page_info()
        self.stats['total_pages'] = sum(end - start + 1 for _, start, end in page_info)
        
        print(f"   合并完成: {len(pdf_files)} 个文件, {self.stats['total_pages']} 页")
        return merged_file
    
    def _add_bookmarks(self, word_files, merged_file: Path) -> None:
        """添加书签到PDF"""
        try:
            # 获取页面信息
            page_info = self.merger.get_page_info()
            
            # 生成书签
            bookmarks = self.bookmark_generator.generate_from_word_files(
                word_files, page_info
            )
            
            if bookmarks:
                # 应用书签到PDF
                self.bookmark_generator.apply_bookmarks_to_pdf(merged_file)
                bookmark_count = self.bookmark_generator.get_bookmark_count()
                print(f"   书签添加完成: {bookmark_count} 个书签")
            else:
                print("   没有生成书签")
                
        except BookmarkError as e:
            print(f"⚠️  添加书签失败: {e}")
    
    def _print_summary(self) -> None:
        """打印转换摘要"""
        duration = (self.stats['end_time'] or time.time()) - (self.stats['start_time'] or time.time())
        
        print("\\n" + "="*50)
        print("📊 转换摘要")
        print("="*50)
        print(f"输入目录: {self.input_dir}")
        print(f"输出文件: {self.output_file}")
        print(f"处理时间: {duration:.1f} 秒")
        print(f"Word文件: {self.stats['word_files_found']} 个")
        print(f"转换成功: {self.stats['files_converted']} 个")
        print(f"转换失败: {self.stats['files_failed']} 个")
        print(f"总页数: {self.stats['total_pages']} 页")
        
        if self.output_file.exists():
            file_size = self.output_file.stat().st_size / (1024 * 1024)
            print(f"文件大小: {file_size:.1f} MB")
        
        success_rate = (self.stats['files_converted'] / self.stats['word_files_found'] * 100 
                       if self.stats['word_files_found'] > 0 else 0)
        print(f"成功率: {success_rate:.1f}%")
        print("="*50)
        print("✅ 转换完成!")
    
    def _cleanup(self) -> None:
        """清理临时文件"""
        try:
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
        except Exception as e:
            print(f"⚠️  清理临时文件失败: {e}")


def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="Word转PDF批量转换工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python -m word2pdf.main "/path/to/word/files" "output.pdf"
  python -m word2pdf.main "/mnt/d/documents" "merged_book.pdf" --libreoffice-path /usr/bin/libreoffice

注意:
  - 确保已安装LibreOffice
  - 支持 .docx 格式的Word文件
  - 会自动跳过临时文件（~$开头的文件）
        """
    )
    
    parser.add_argument(
        "input_dir",
        help="包含Word文件的输入目录路径"
    )
    
    parser.add_argument(
        "output_file", 
        help="输出PDF文件路径"
    )
    
    parser.add_argument(
        "--libreoffice-path",
        help="LibreOffice可执行文件路径（可选，默认自动查找）"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="Word2PDF 1.0.0"
    )
    
    return parser.parse_args()


def main():
    """主函数"""
    try:
        args = parse_arguments()
        
        # 创建应用程序实例
        app = Word2PdfApp(
            input_dir=args.input_dir,
            output_file=args.output_file,
            libreoffice_path=args.libreoffice_path
        )
        
        # 运行转换
        success = app.run()
        
        # 退出
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\\n用户中断操作")
        sys.exit(1)
    except Exception as e:
        print(f"程序错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
