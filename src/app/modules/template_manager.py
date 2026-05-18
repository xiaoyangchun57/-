import os
import json
import shutil
from typing import List, Dict, Optional, Callable
from datetime import datetime

class TemplateManager:
    def __init__(self, template_dir: str):
        self.template_dir = template_dir
        self.config_file = os.path.join(template_dir, 'templates.json')
        self.templates = self._load_config()
        self._change_listeners = []
    
    def add_change_listener(self, callback: Callable):
        self._change_listeners.append(callback)
    
    def _notify_change(self):
        for callback in self._change_listeners:
            callback()
    
    def _load_config(self) -> List[Dict]:
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _save_config(self):
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.templates, f, ensure_ascii=False, indent=2)
    
    def get_all_templates(self) -> List[Dict]:
        return self.templates
    
    def add_template(self, name: str, file_path: str, description: str = "") -> bool:
        if not os.path.exists(file_path):
            return False
        
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in ['.xlsx', '.xlsm']:
            return False
        
        template_name = os.path.basename(file_path)
        dest_path = os.path.join(self.template_dir, template_name)
        
        if os.path.exists(dest_path):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name_parts = os.path.splitext(template_name)
            template_name = f"{name_parts[0]}_{timestamp}{name_parts[1]}"
            dest_path = os.path.join(self.template_dir, template_name)
        
        shutil.copy2(file_path, dest_path)
        
        template = {
            'id': len(self.templates) + 1,
            'name': name,
            'file_name': template_name,
            'file_path': dest_path,
            'description': description,
            'is_default': False,
            'created_at': datetime.now().isoformat()
        }
        self.templates.append(template)
        self._save_config()
        self._notify_change()
        return True
    
    def delete_template(self, template_id: int) -> bool:
        for i, template in enumerate(self.templates):
            if template['id'] == template_id:
                file_path = template['file_path']
                if os.path.exists(file_path):
                    os.remove(file_path)
                del self.templates[i]
                self._save_config()
                self._notify_change()
                return True
        return False
    
    def set_default(self, template_id: int) -> bool:
        for template in self.templates:
            template['is_default'] = (template['id'] == template_id)
        self._save_config()
        self._notify_change()
        return True
    
    def get_default_template(self) -> Optional[Dict]:
        for template in self.templates:
            if template['is_default']:
                return template
        return None
    
    def get_template_by_id(self, template_id: int) -> Optional[Dict]:
        for template in self.templates:
            if template['id'] == template_id:
                return template
        return None
    
    def update_template(self, template_id: int, name: str = None, description: str = None) -> bool:
        for template in self.templates:
            if template['id'] == template_id:
                if name:
                    template['name'] = name
                if description:
                    template['description'] = description
                self._save_config()
                return True
        return False