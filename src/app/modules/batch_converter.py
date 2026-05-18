import os
import shutil
import openpyxl
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from .mapping_table import MappingTable

class BatchConverter:
    def __init__(self):
        self.mapping_table = MappingTable()
    
    def set_mapping_table(self, table_path: str):
        """设置对应表路径"""
        self.mapping_table.load_table(table_path)
    
    def convert_files(self, input_files: List[str], template_config: Dict, output_dir: str, 
                     progress_callback=None) -> Tuple[int, int, List[Tuple[str, str]]]:
        """批量转换文件到新模板格式"""
        success_count = 0
        failed_count = 0
        errors = []
        
        total_files = len(input_files)
        headers = template_config.get('headers', [])
        
        for i, input_file in enumerate(input_files):
            try:
                file_name = os.path.basename(input_file)
                output_path = os.path.join(output_dir, file_name)
                
                self._convert_single_file(input_file, output_path, headers, file_name)
                
                success_count += 1
                
                if progress_callback:
                    progress_callback(f"已转换: {file_name}")
                    progress_callback(f"已完成 {i+1}/{total_files}")
                    
            except Exception as e:
                failed_count += 1
                errors.append((input_file, str(e)))
                
                if progress_callback:
                    progress_callback(f"转换失败: {file_name} - {str(e)}")
        
        return success_count, failed_count, errors
    
    def _convert_single_file(self, input_path: str, output_path: str, headers: List[Dict], file_name: str):
        """转换单个文件（以输入文件为基础）"""
        wb = openpyxl.load_workbook(input_path)
        ws = wb.active
        
        for header in headers:
            row = header['row']
            col = header['col']
            label = header['label']
            
            source_key = header.get('source_key', '')
            if not source_key or source_key == '':
                continue
            
            target_col = self._get_next_column(col)
            cell = f"{target_col}{row}"
            
            value = None
            
            mapping_type = header.get('mapping_type')
            
            if mapping_type == 'table':
                if source_key == 'auto':
                    value = self.mapping_table.get_value(file_name, label)
                elif source_key:
                    value = self.mapping_table.get_value(file_name, source_key)
            elif header.get('mapped'):
                input_wb = openpyxl.load_workbook(input_path)
                input_ws = input_wb.active
                value = self._find_value_by_key(input_ws, source_key)
                input_wb.close()
            
            if value is not None:
                ws[cell] = value
        
        wb.save(output_path)
        wb.close()
    
    def _get_template_file(self, headers: List[Dict]) -> Optional[str]:
        """从headers中提取模板文件路径"""
        for header in headers:
            if 'template_file' in header:
                return header['template_file']
        return None
    
    def _get_next_column(self, col: str) -> str:
        """获取下一列字母（A→B, B→C, ..., Z→AA）"""
        if len(col) == 1:
            if col == 'Z':
                return 'AA'
            return chr(ord(col) + 1)
        else:
            first = col[0]
            second = col[1]
            if second == 'Z':
                return chr(ord(first) + 1) + 'A'
            return first + chr(ord(second) + 1)
    
    def _find_value_by_key(self, ws, key: str) -> str:
        """根据字段键名查找值"""
        for row in range(1, 30):
            cell_value = ws[f'A{row}'].value
            if cell_value:
                cell_key = self._generate_key(str(cell_value))
                if cell_key == key:
                    return ws[f'B{row}'].value or ''
        return ''
    
    def _generate_key(self, label: str) -> str:
        """生成规范化的字段键名"""
        key = label.lower()
        key = key.replace(' ', '_')
        key = key.replace('(', '_').replace(')', '_')
        key = key.replace('（', '_').replace('）', '_')
        key = key.replace(':', '_').replace('：', '_')
        key = key.replace('-', '_').replace('—', '_')
        
        while '__' in key:
            key = key.replace('__', '_')
        
        if key.endswith('_'):
            key = key[:-1]
        
        return key
    
    def migrate_format(self, input_dir: str, template_config: Dict, output_dir: str,
                      mapping_table_path: str = None, progress_callback=None) -> Tuple[int, int, List[Tuple[str, str]]]:
        """迁移整个目录的文件格式"""
        os.makedirs(output_dir, exist_ok=True)
        
        if mapping_table_path:
            self.set_mapping_table(mapping_table_path)
        
        headers = template_config.get('headers', [])
        template_file = template_config.get('template_file', '')
        
        for header in headers:
            header['template_file'] = template_file
        
        excel_files = [f for f in os.listdir(input_dir) if f.endswith('.xlsx')]
        input_files = [os.path.join(input_dir, f) for f in excel_files]
        
        return self.convert_files(input_files, template_config, output_dir, progress_callback)