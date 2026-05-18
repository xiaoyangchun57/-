import os
import json
import shutil
from datetime import datetime
from typing import List, Dict, Optional
from .template_parser import TemplateParser

class VersionManager:
    def __init__(self, version_dir: str):
        self.version_dir = version_dir
        self.parser = TemplateParser()
        os.makedirs(version_dir, exist_ok=True)
    
    def create_version(self, template_path: str, version_name: str, description: str = "") -> bool:
        """创建新的模板版本"""
        if not os.path.exists(template_path):
            return False
        
        version_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        version_folder = os.path.join(self.version_dir, version_id)
        os.makedirs(version_folder, exist_ok=True)
        
        template_dest = os.path.join(version_folder, 'template.xlsx')
        shutil.copy2(template_path, template_dest)
        
        headers = self.parser.parse_template(template_path)
        
        config = {
            'id': version_id,
            'name': version_name,
            'description': description,
            'template_file': template_dest,
            'created_at': datetime.now().isoformat(),
            'headers': headers,
            'is_active': False
        }
        
        config_path = os.path.join(version_folder, 'config.json')
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        self._update_index(version_id, version_name, description)
        return True
    
    def _update_index(self, version_id: str, version_name: str, description: str):
        """更新版本索引"""
        index_path = os.path.join(self.version_dir, 'index.json')
        
        if os.path.exists(index_path):
            with open(index_path, 'r', encoding='utf-8') as f:
                index = json.load(f)
        else:
            index = {'versions': []}
        
        index['versions'].append({
            'id': version_id,
            'name': version_name,
            'description': description,
            'created_at': datetime.now().isoformat(),
            'is_active': False
        })
        
        with open(index_path, 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=2)
    
    def get_all_versions(self) -> List[Dict]:
        """获取所有版本列表"""
        index_path = os.path.join(self.version_dir, 'index.json')
        
        if not os.path.exists(index_path):
            return []
        
        try:
            with open(index_path, 'r', encoding='utf-8') as f:
                index = json.load(f)
            return index.get('versions', [])
        except Exception as e:
            return []
    
    def get_version_config(self, version_id: str) -> Optional[Dict]:
        """获取指定版本的配置"""
        version_folder = os.path.join(self.version_dir, version_id)
        config_path = os.path.join(version_folder, 'config.json')
        
        if not os.path.exists(config_path):
            return None
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            return None
    
    def activate_version(self, version_id: str) -> bool:
        """激活指定版本"""
        versions = self.get_all_versions()
        
        for version in versions:
            version['is_active'] = (version['id'] == version_id)
        
        index_path = os.path.join(self.version_dir, 'index.json')
        with open(index_path, 'w', encoding='utf-8') as f:
            json.dump({'versions': versions}, f, ensure_ascii=False, indent=2)
        
        version_config = self.get_version_config(version_id)
        if version_config:
            version_config['is_active'] = True
            config_path = os.path.join(self.version_dir, version_id, 'config.json')
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(version_config, f, ensure_ascii=False, indent=2)
        
        return True
    
    def delete_version(self, version_id: str) -> bool:
        """删除指定版本"""
        version_folder = os.path.join(self.version_dir, version_id)
        
        if not os.path.exists(version_folder):
            return False
        
        try:
            shutil.rmtree(version_folder)
            
            versions = self.get_all_versions()
            versions = [v for v in versions if v['id'] != version_id]
            
            index_path = os.path.join(self.version_dir, 'index.json')
            with open(index_path, 'w', encoding='utf-8') as f:
                json.dump({'versions': versions}, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            return False
    
    def get_active_version(self) -> Optional[Dict]:
        """获取当前激活的版本"""
        versions = self.get_all_versions()
        
        for version in versions:
            if version.get('is_active'):
                return self.get_version_config(version['id'])
        
        if versions:
            return self.get_version_config(versions[0]['id'])
        
        return None
    
    def update_version_mapping(self, version_id: str, headers: List[Dict]) -> bool:
        """更新版本的字段映射"""
        version_config = self.get_version_config(version_id)
        if not version_config:
            return False
        
        version_config['headers'] = headers
        config_path = os.path.join(self.version_dir, version_id, 'config.json')
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(version_config, f, ensure_ascii=False, indent=2)
        
        return True