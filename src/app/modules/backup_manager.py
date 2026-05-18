import os
import shutil
import json
import zipfile
from datetime import datetime
from typing import List, Dict, Optional

class BackupManager:
    def __init__(self, backup_dir: str):
        self.backup_dir = backup_dir
        self.config_file = os.path.join(backup_dir, 'backups.json')
        self.backups = self._load_config()
        
        os.makedirs(backup_dir, exist_ok=True)
    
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
            json.dump(self.backups, f, ensure_ascii=False, indent=2)
    
    def create_backup(self, source_path: str, backup_name: str = "") -> bool:
        if not os.path.exists(source_path):
            return False
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if not backup_name:
            backup_name = f"backup_{timestamp}"
        
        backup_filename = f"{backup_name}.zip"
        backup_path = os.path.join(self.backup_dir, backup_filename)
        
        try:
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                if os.path.isdir(source_path):
                    for root, dirs, files in os.walk(source_path):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, source_path)
                            zipf.write(file_path, arcname)
                else:
                    zipf.write(source_path, os.path.basename(source_path))
            
            backup_info = {
                'id': len(self.backups) + 1,
                'name': backup_name,
                'file_name': backup_filename,
                'file_path': backup_path,
                'source_path': source_path,
                'size': os.path.getsize(backup_path),
                'created_at': datetime.now().isoformat(),
                'file_count': self._count_files(source_path)
            }
            self.backups.append(backup_info)
            self._save_config()
            return True
        except Exception as e:
            return False
    
    def _count_files(self, path: str) -> int:
        count = 0
        if os.path.isdir(path):
            for _, _, files in os.walk(path):
                count += len(files)
        else:
            count = 1
        return count
    
    def restore_backup(self, backup_id: int, dest_path: str) -> bool:
        backup = self.get_backup_by_id(backup_id)
        if not backup:
            return False
        
        try:
            with zipfile.ZipFile(backup['file_path'], 'r') as zipf:
                zipf.extractall(dest_path)
            return True
        except Exception as e:
            return False
    
    def delete_backup(self, backup_id: int) -> bool:
        for i, backup in enumerate(self.backups):
            if backup['id'] == backup_id:
                file_path = backup['file_path']
                if os.path.exists(file_path):
                    os.remove(file_path)
                del self.backups[i]
                self._save_config()
                return True
        return False
    
    def get_all_backups(self) -> List[Dict]:
        return self.backups
    
    def get_backup_by_id(self, backup_id: int) -> Optional[Dict]:
        for backup in self.backups:
            if backup['id'] == backup_id:
                return backup
        return None
    
    def get_latest_backup(self) -> Optional[Dict]:
        if not self.backups:
            return None
        return max(self.backups, key=lambda x: x['created_at'])
    
    def auto_backup(self, source_path: str) -> bool:
        return self.create_backup(source_path, f"auto_backup_{datetime.now().strftime('%Y%m%d')}")
    
    def cleanup_old_backups(self, keep_days: int = 7) -> int:
        deleted_count = 0
        cutoff_time = datetime.now().timestamp() - (keep_days * 24 * 60 * 60)
        
        to_delete = []
        for i, backup in enumerate(self.backups):
            created_at = datetime.fromisoformat(backup['created_at']).timestamp()
            if created_at < cutoff_time:
                to_delete.append((i, backup))
        
        to_delete.reverse()
        for i, backup in to_delete:
            if os.path.exists(backup['file_path']):
                os.remove(backup['file_path'])
            del self.backups[i]
            deleted_count += 1
        
        if deleted_count > 0:
            self._save_config()
        
        return deleted_count