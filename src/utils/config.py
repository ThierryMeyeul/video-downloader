import json
from pathlib import Path
from typing import Any, Dict

class ConfigManager:
    """Gestionnaire de configuration"""
    
    def __init__(self, config_path: str = "config/settings.json"):
        self.config_path = Path(config_path)
        self.config = self._load_default_config()
        self._ensure_config_exists()
        self.load()
    
    def _load_default_config(self) -> Dict:
        """Charge la configuration par défaut"""
        return {
            "download_path": "downloads",
            "default_format": "best",
            "max_concurrent_downloads": 3,
            "auto_convert_mp3": False,
            "save_metadata": True,
            "proxy": None,
            "cookies_file": None,
            "ffmpeg_location": None,
            "theme": "System",
            "recent_urls": []
        }
    
    def _ensure_config_exists(self):
        """S'assure que le fichier de config existe"""
        self.config_path.parent.mkdir(exist_ok=True)
        if not self.config_path.exists():
            self.save()
    
    def load(self):
        """Charge la configuration depuis le fichier"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    self.config.update(loaded_config)
        except Exception as e:
            print(f"Erreur lors du chargement de la config: {e}")
    
    def save(self):
        """Sauvegarde la configuration"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Erreur lors de la sauvegarde de la config: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Récupère une valeur de configuration"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Définit une valeur de configuration"""
        self.config[key] = value
        self.save()