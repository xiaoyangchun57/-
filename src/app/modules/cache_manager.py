import os
import json
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

class CacheManager:
    def __init__(self, cache_dir: str, max_size_mb: int = 100, ttl_hours: int = 24):
        self.cache_dir = cache_dir
        self.max_size = max_size_mb * 1024 * 1024
        self.ttl = timedelta(hours=ttl_hours)
        self.metadata_file = os.path.join(cache_dir, 'cache_metadata.json')
        
        os.makedirs(cache_dir, exist_ok=True)
        self.metadata = self._load_metadata()
        
    def _load_metadata(self) -> Dict:
        if os.path.exists(self.metadata_file):
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_metadata(self):
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
    
    def _generate_key(self, key: str) -> str:
        return hashlib.md5(key.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        cache_key = self._generate_key(key)
        if cache_key not in self.metadata:
            return None
        
        entry = self.metadata[cache_key]
        file_path = os.path.join(self.cache_dir, cache_key)
        
        if not os.path.exists(file_path):
            del self.metadata[cache_key]
            self._save_metadata()
            return None
        
        created_at = datetime.fromisoformat(entry['created_at'])
        if datetime.now() - created_at > self.ttl:
            os.remove(file_path)
            del self.metadata[cache_key]
            self._save_metadata()
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return None
    
    def set(self, key: str, value: Any):
        cache_key = self._generate_key(key)
        file_path = os.path.join(self.cache_dir, cache_key)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(value, f, ensure_ascii=False)
            
            self.metadata[cache_key] = {
                'created_at': datetime.now().isoformat(),
                'size': os.path.getsize(file_path)
            }
            self._save_metadata()
            self._cleanup_if_needed()
        except Exception as e:
            pass
    
    def _cleanup_if_needed(self):
        total_size = sum(entry['size'] for entry in self.metadata.values())
        if total_size <= self.max_size:
            return
        
        sorted_entries = sorted(self.metadata.items(), 
                               key=lambda x: x[1]['created_at'])
        
        for cache_key, entry in sorted_entries:
            file_path = os.path.join(self.cache_dir, cache_key)
            if os.path.exists(file_path):
                os.remove(file_path)
            del self.metadata[cache_key]
            
            total_size -= entry['size']
            if total_size <= self.max_size:
                break
        
        self._save_metadata()
    
    def clear(self):
        for cache_key in list(self.metadata.keys()):
            file_path = os.path.join(self.cache_dir, cache_key)
            if os.path.exists(file_path):
                os.remove(file_path)
            del self.metadata[cache_key]
        self._save_metadata()
    
    def clear_expired(self):
        now = datetime.now()
        expired_keys = []
        
        for cache_key, entry in self.metadata.items():
            created_at = datetime.fromisoformat(entry['created_at'])
            if now - created_at > self.ttl:
                expired_keys.append(cache_key)
        
        for cache_key in expired_keys:
            file_path = os.path.join(self.cache_dir, cache_key)
            if os.path.exists(file_path):
                os.remove(file_path)
            del self.metadata[cache_key]
        
        if expired_keys:
            self._save_metadata()
    
    def get_stats(self) -> Dict:
        total_size = sum(entry['size'] for entry in self.metadata.values())
        return {
            'cache_count': len(self.metadata),
            'total_size_mb': total_size / (1024 * 1024),
            'max_size_mb': self.max_size / (1024 * 1024),
            'ttl_hours': self.ttl.total_seconds() / 3600
        }