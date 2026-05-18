import os
import openpyxl
from typing import Dict, List, Optional

class MappingTable:
    """对应表映射管理器"""
    
    def __init__(self):
        self.data_sheet1 = {}
        self.headers_sheet1 = []
        self.data_sheet2 = {}
        self.headers_sheet2 = []
    
    def load_table(self, table_path: str) -> bool:
        """加载对应表数据（同时加载Sheet1和Sheet2）"""
        try:
            if not os.path.exists(table_path):
                return False
            
            wb = openpyxl.load_workbook(table_path, data_only=True)
            
            if 'Sheet1' in wb.sheetnames:
                ws1 = wb['Sheet1']
                self._parse_sheet(ws1, sheet_num=1)
            
            if 'Sheet2' in wb.sheetnames:
                ws2 = wb['Sheet2']
                self._parse_sheet(ws2, sheet_num=2)
            
            wb.close()
            return True
        except Exception as e:
            return False
    
    def _parse_sheet(self, ws, sheet_num=1):
        """解析工作表数据"""
        if sheet_num == 1:
            headers = []
            data = {}
        else:
            headers = []
            data = {}
        
        for col in range(1, ws.max_column + 1):
            header_value = ws.cell(row=1, column=col).value
            if header_value:
                headers.append(str(header_value).strip())
            else:
                headers.append(f"列{col}")
        
        for row in range(2, ws.max_row + 1):
            key1 = ws.cell(row=row, column=1).value
            key11 = ws.cell(row=row, column=min(11, ws.max_column)).value
            
            row_data = {}
            for col in range(1, ws.max_column + 1):
                cell_value = ws.cell(row=row, column=col).value
                if col <= len(headers):
                    row_data[headers[col-1]] = cell_value
            
            if key1:
                key1_str = str(key1).strip()
                data[key1_str] = row_data
            
            if key11 and key11 != key1:
                key11_str = str(key11).strip()
                if key11_str not in data:
                    data[key11_str] = row_data
        
        if sheet_num == 1:
            self.headers_sheet1 = headers
            self.data_sheet1 = data
        else:
            self.headers_sheet2 = headers
            self.data_sheet2 = data
    
    def _get_data_and_headers(self, file_name: str):
        """根据文件名判断使用哪个sheet"""
        file_name_lower = str(file_name).lower()
        if 'z' in file_name_lower or '纵断面' in file_name_lower:
            return self.data_sheet2, self.headers_sheet2
        return self.data_sheet1, self.headers_sheet1
    
    def find_row_by_name(self, file_name: str) -> Optional[Dict]:
        """根据文件名查找对应行数据"""
        data, _ = self._get_data_and_headers(file_name)
        file_name = str(file_name).strip()
        
        if file_name in data:
            return data[file_name]
        
        name_without_ext = os.path.splitext(file_name)[0]
        if name_without_ext in data:
            return data[name_without_ext]
        
        for key in data.keys():
            if key in file_name or file_name in key:
                return data[key]
        
        return None
    
    def get_value(self, file_name: str, header_name: str) -> Optional[str]:
        """获取指定文件名和表头名对应的值"""
        row_data = self.find_row_by_name(file_name)
        if row_data and header_name in row_data:
            return row_data[header_name]
        return None
    
    def get_headers(self, file_name: str = None) -> List[str]:
        """获取所有表头名称（可选根据文件名选择sheet）"""
        if file_name:
            _, headers = self._get_data_and_headers(file_name)
            return headers
        return self.headers_sheet1 + self.headers_sheet2
    
    def get_all_keys(self) -> List[str]:
        """获取所有可用的关键字（第1列和第11列）"""
        all_keys = list(self.data_sheet1.keys())
        all_keys.extend([k for k in self.data_sheet2.keys() if k not in all_keys])
        return all_keys
    
    def _parse_sheet(self, ws):
        """解析工作表数据"""
        self.headers = []
        self.data = {}
        
        for col in range(1, ws.max_column + 1):
            header_value = ws.cell(row=1, column=col).value
            if header_value:
                self.headers.append(str(header_value).strip())
            else:
                self.headers.append(f"列{col}")
        
        for row in range(2, ws.max_row + 1):
            key1 = ws.cell(row=row, column=1).value
            key11 = ws.cell(row=row, column=min(11, ws.max_column)).value
            
            row_data = {}
            for col in range(1, ws.max_column + 1):
                cell_value = ws.cell(row=row, column=col).value
                if col <= len(self.headers):
                    row_data[self.headers[col-1]] = cell_value
            
            if key1:
                key1_str = str(key1).strip()
                self.data[key1_str] = row_data
            
            if key11 and key11 != key1:
                key11_str = str(key11).strip()
                if key11_str not in self.data:
                    self.data[key11_str] = row_data
    
    def find_row_by_name(self, file_name: str) -> Optional[Dict]:
        """根据文件名查找对应行数据"""
        file_name = str(file_name).strip()
        
        if file_name in self.data:
            return self.data[file_name]
        
        name_without_ext = os.path.splitext(file_name)[0]
        if name_without_ext in self.data:
            return self.data[name_without_ext]
        
        for key in self.data.keys():
            if key in file_name or file_name in key:
                return self.data[key]
        
        return None
    
    def get_value(self, file_name: str, header_name: str) -> Optional[str]:
        """获取指定文件名和表头名对应的值"""
        row_data = self.find_row_by_name(file_name)
        if row_data and header_name in row_data:
            return row_data[header_name]
        return None
    
    def get_headers(self) -> List[str]:
        """获取所有表头名称"""
        return self.headers
    
    def get_all_keys(self) -> List[str]:
        """获取所有可用的关键字（第1列和第11列）"""
        return list(self.data.keys())