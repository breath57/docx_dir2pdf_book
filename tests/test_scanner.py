"""
目录扫描器测试
"""

import unittest
import tempfile
import os
from pathlib import Path

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from word2pdf.scanner import DirectoryScanner, WordFile, natural_sort_key


class TestNaturalSort(unittest.TestCase):
    """自然排序测试"""
    
    def test_natural_sort_key(self):
        """测试自然排序键函数"""
        files = ['file10.docx', 'file2.docx', 'file1.docx', 'file20.docx']
        sorted_files = sorted(files, key=natural_sort_key)
        expected = ['file1.docx', 'file2.docx', 'file10.docx', 'file20.docx']
        self.assertEqual(sorted_files, expected)
    
    def test_natural_sort_mixed(self):
        """测试混合字符和数字的排序"""
        files = ['chapter1.docx', 'intro.docx', 'chapter10.docx', 'appendix.docx']
        sorted_files = sorted(files, key=natural_sort_key)
        expected = ['appendix.docx', 'chapter1.docx', 'chapter10.docx', 'intro.docx']
        self.assertEqual(sorted_files, expected)


class TestDirectoryScanner(unittest.TestCase):
    """目录扫描器测试"""
    
    def setUp(self):
        """设置测试环境"""
        self.test_dir = Path(tempfile.mkdtemp())
        
        # 创建测试文件结构
        (self.test_dir / "file1.docx").touch()
        (self.test_dir / "file2.docx").touch()
        (self.test_dir / "~$temp.docx").touch()  # 临时文件
        (self.test_dir / "readme.txt").touch()   # 非Word文件
        
        # 创建子目录
        sub_dir = self.test_dir / "subdir"
        sub_dir.mkdir()
        (sub_dir / "sub1.docx").touch()
        (sub_dir / "sub2.docx").touch()
    
    def tearDown(self):
        """清理测试环境"""
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_scanner_initialization(self):
        """测试扫描器初始化"""
        scanner = DirectoryScanner(str(self.test_dir))
        self.assertEqual(scanner.root_directory, self.test_dir)
    
    def test_scanner_nonexistent_directory(self):
        """测试不存在的目录"""
        with self.assertRaises(FileNotFoundError):
            DirectoryScanner("/nonexistent/directory")
    
    def test_scanner_file_instead_of_directory(self):
        """测试传入文件而不是目录"""
        test_file = self.test_dir / "test.txt"
        test_file.touch()
        
        with self.assertRaises(NotADirectoryError):
            DirectoryScanner(str(test_file))
    
    def test_scan_word_files(self):
        """测试扫描Word文件"""
        scanner = DirectoryScanner(str(self.test_dir))
        word_files = scanner.scan()
        
        # 应该找到4个Word文件（排除临时文件和非Word文件）
        self.assertEqual(len(word_files), 4)
        
        # 检查文件名
        file_names = [wf.name for wf in word_files]
        expected_names = ['file1.docx', 'file2.docx', 'sub1.docx', 'sub2.docx']
        self.assertCountEqual(file_names, expected_names)
    
    def test_scan_excludes_temp_files(self):
        """测试排除临时文件"""
        scanner = DirectoryScanner(str(self.test_dir))
        word_files = scanner.scan()
        
        # 临时文件应该被排除
        file_names = [wf.name for wf in word_files]
        self.assertNotIn('~$temp.docx', file_names)
    
    def test_scan_excludes_non_word_files(self):
        """测试排除非Word文件"""
        scanner = DirectoryScanner(str(self.test_dir))
        word_files = scanner.scan()
        
        # 非Word文件应该被排除
        file_names = [wf.name for wf in word_files]
        self.assertNotIn('readme.txt', file_names)
    
    def test_word_file_properties(self):
        """测试WordFile对象属性"""
        scanner = DirectoryScanner(str(self.test_dir))
        word_files = scanner.scan()
        
        # 找到根目录下的file1.docx
        file1 = next(wf for wf in word_files if wf.name == 'file1.docx')
        
        self.assertEqual(file1.name, 'file1.docx')
        self.assertEqual(file1.depth, 0)  # 根目录下，深度为0
        self.assertTrue(file1.full_path.exists())
    
    def test_directory_structure(self):
        """测试目录结构生成"""
        scanner = DirectoryScanner(str(self.test_dir))
        word_files = scanner.scan()
        structure = scanner.get_directory_structure(word_files)
        
        # 应该有根目录文件和子目录
        self.assertIn('_root_files', structure)
        self.assertEqual(len(structure['_root_files']), 2)  # file1.docx, file2.docx


class TestWordFile(unittest.TestCase):
    """WordFile类测试"""
    
    def test_word_file_creation(self):
        """测试WordFile对象创建"""
        full_path = Path("/test/file.docx")
        relative_path = Path("file.docx")
        
        word_file = WordFile(
            full_path=full_path,
            relative_path=relative_path,
            name="file.docx",
            parent_dir="test",
            depth=0
        )
        
        self.assertEqual(word_file.full_path, full_path)
        self.assertEqual(word_file.relative_path, relative_path)
        self.assertEqual(word_file.name, "file.docx")
        self.assertEqual(word_file.parent_dir, "test")
        self.assertEqual(word_file.depth, 0)
    
    def test_word_file_string_paths(self):
        """测试字符串路径自动转换"""
        word_file = WordFile(
            full_path="/test/file.docx",
            relative_path="file.docx",
            name="file.docx",
            parent_dir="test",
            depth=0
        )
        
        self.assertIsInstance(word_file.full_path, Path)
        self.assertIsInstance(word_file.relative_path, Path)


if __name__ == '__main__':
    unittest.main()
