import os
import json
import openpyxl
from typing import List, Dict, Optional
from datetime import datetime

class TemplateParser:
    def __init__(self):
        pass
    
    def parse_template(self, template_path: str) -> List[Dict]:
        """解析Excel模板，提取表头结构（支持多列）"""
        if not os.path.exists(template_path):
            return []
        
        try:
            wb = openpyxl.load_workbook(template_path, read_only=True)
            ws = wb.active
            
            headers = []
            max_rows = 50
            max_cols = 10
            
            for row in range(1, max_rows + 1):
                row_headers = []
                
                for col_num in range(1, max_cols + 1):
                    col_letter = self._num_to_col(col_num)
                    cell_value = ws[f'{col_letter}{row}'].value
                    
                    if cell_value is None:
                        continue
                    
                    label = str(cell_value).strip()
                    if not label:
                        continue
                    
                    row_headers.append({
                        'row': row,
                        'col': col_letter,
                        'col_num': col_num,
                        'label': label,
                        'key': self._generate_key(label),
                        'mapped': False,
                        'description': ''
                    })
                
                if row_headers:
                    headers.extend(row_headers)
            
            wb.close()
            return headers
        except Exception as e:
            return []
    
    def _num_to_col(self, num: int) -> str:
        """将列号转换为Excel列字母（如1->A, 27->AA）"""
        result = ''
        n = num
        while n > 0:
            n, remainder = divmod(n - 1, 26)
            result = chr(65 + remainder) + result
        return result
    
    def _generate_key(self, label: str) -> str:
        """从标签生成规范化的字段键名"""
        key = label.lower()
        key = key.replace(' ', '_')
        key = key.replace('(', '_')
        key = key.replace(')', '_')
        key = key.replace('（', '_')
        key = key.replace('）', '_')
        key = key.replace(':', '_')
        key = key.replace('：', '_')
        key = key.replace('-', '_')
        key = key.replace('—', '_')
        
        while '__' in key:
            key = key.replace('__', '_')
        
        if key.endswith('_'):
            key = key[:-1]
        
        return key
    
    def extract_data_fields(self, excel_path: str) -> List[Dict]:
        """从Excel数据文件中提取所有可用字段"""
        if not os.path.exists(excel_path):
            return []
        
        try:
            wb = openpyxl.load_workbook(excel_path, read_only=True)
            ws = wb.active
            
            fields = []
            header_row = 1
            
            for col in range(1, 50):
                cell_value = ws.cell(row=header_row, column=col).value
                if cell_value is None:
                    continue
                
                label = str(cell_value).strip()
                if not label:
                    continue
                
                fields.append({
                    'col': col,
                    'label': label,
                    'key': self._generate_key(label),
                    'sample_value': self._get_sample_value(ws, col)
                })
            
            wb.close()
            return fields
        except Exception as e:
            return []
    
    def _get_sample_value(self, ws, col: int) -> str:
        """获取字段的示例值"""
        for row in range(2, 10):
            value = ws.cell(row=row, column=col).value
            if value is not None:
                return str(value)[:30]
        return ''
    
    def save_template_config(self, headers: List[Dict], config_path: str):
        """保存模板配置到文件"""
        config = {
            'version': '1.0',
            'created_at': datetime.now().isoformat(),
            'headers': headers
        }
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    
    def load_template_config(self, config_path: str) -> Optional[Dict]:
        """加载模板配置文件"""
        if not os.path.exists(config_path):
            return None
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            return None