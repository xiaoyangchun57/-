import os
import re
from datetime import datetime
from typing import List, Dict, Optional, Tuple

class BatchRename:
    def __init__(self):
        self.file_list = []
        self.rename_mapping = []
        self.patterns = {
            '{name}': '原始文件名（不含扩展名）',
            '{ext}': '文件扩展名',
            '{num}': '序号（从1开始）',
            '{date}': '当前日期（YYYYMMDD）',
            '{time}': '当前时间（HHMMSS）',
            '{datetime}': '当前日期时间（YYYYMMDD_HHMMSS）',
            '{prefix}': '自定义前缀',
            '{suffix}': '自定义后缀'
        }
        
    def set_files(self, files: List[str]):
        self.file_list = files
        self.rename_mapping = []
        
    def generate_new_names(self, pattern: str, prefix: str = "", suffix: str = "", 
                          start_num: int = 1, num_padding: int = 3) -> List[Tuple[str, str]]:
        """生成新文件名列表"""
        result = []
        date_str = datetime.now().strftime("%Y%m%d")
        time_str = datetime.now().strftime("%H%M%S")
        datetime_str = f"{date_str}_{time_str}"
        
        for i, file_path in enumerate(self.file_list, start=start_num):
            dir_name = os.path.dirname(file_path)
            file_name = os.path.basename(file_path)
            name_without_ext = os.path.splitext(file_name)[0]
            ext = os.path.splitext(file_name)[1]
            
            num_str = str(i).zfill(num_padding)
            
            new_name = pattern
            new_name = new_name.replace('{name}', name_without_ext)
            new_name = new_name.replace('{ext}', ext)
            new_name = new_name.replace('{num}', num_str)
            new_name = new_name.replace('{date}', date_str)
            new_name = new_name.replace('{time}', time_str)
            new_name = new_name.replace('{datetime}', datetime_str)
            new_name = new_name.replace('{prefix}', prefix)
            new_name = new_name.replace('{suffix}', suffix)
            
            if not new_name.endswith(ext):
                new_name = f"{new_name}{ext}"
            
            new_path = os.path.join(dir_name, new_name)
            result.append((file_path, new_path))
        
        self.rename_mapping = result
        return result
    
    def execute_rename(self) -> Tuple[int, int, List[Tuple[str, str]]]:
        """执行重命名操作"""
        success_count = 0
        failed_count = 0
        errors = []
        
        for old_path, new_path in self.rename_mapping:
            try:
                if old_path != new_path:
                    os.rename(old_path, new_path)
                success_count += 1
            except Exception as e:
                failed_count += 1
                errors.append((old_path, str(e)))
        
        return success_count, failed_count, errors
    
    def validate_pattern(self, pattern: str) -> bool:
        """验证命名规则是否有效"""
        if not pattern:
            return False
        return True
    
    def get_pattern_examples(self) -> Dict[str, str]:
        """获取规则示例"""
        examples = {
            '{prefix}_{name}_{num}{ext}': '前缀_原始名_001.xlsx',
            '{name}_{date}{ext}': '原始名_20240101.xlsx',
            '{num}_{name}{ext}': '001_原始名.xlsx',
            '{prefix}_{num}_{name}_{suffix}{ext}': '前缀_001_原始名_后缀.xlsx'
        }
        return examples