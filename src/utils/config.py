"""
Sistema de configuración centralizada para MiCurro v2.0
"""

import json
from src.utils.paths import get_user_data_path

class Config:
    """Gestión de configuración de la aplicación."""
    
    def __init__(self, config_file="data/config.json"):
        """Inicializa la configuración."""
        self.config_file = get_user_data_path(config_file)
        self.config_file.parent.mkdir(parents=True, exist_ok=True)

        # Configuración por defecto
        self.default_config = {
            "app_name": "MiCurro v2.0",
            "version": "2.0.0",
            "theme": "dark",
            "color_theme": "blue",
            "window_size": "1200x800",
            "database": {
                "path": "data/db/micurro.db",
                "backup_enabled": True,
                "backup_interval": 24  # horas
            },
            "logging": {
                "level": "INFO",
                "file": "data/logs/micurro.log",
                "max_size_mb": 10,
                "backup_count": 5
            },
            "ui": {
                "font_family": "Segoe UI",
                "font_size": 12,
                "corner_radius": 10
            }
        }
        
        self.config = self.load_config()
    
    def load_config(self):
        """Carga la configuración desde archivo."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                
                # Combinar con configuración por defecto
                config = self.default_config.copy()
                config.update(loaded_config)
                return config
                
            except Exception as e:
                print(f"⚠️ Error cargando configuración: {e}")
                return self.default_config.copy()
        else:
            # Crear archivo de configuración por defecto
            self.save_config(self.default_config)
            return self.default_config.copy()
    
    def save_config(self, config=None):
        """Guarda la configuración en archivo."""
        if config is None:
            config = self.config
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Error guardando configuración: {e}")
    
    def get(self, key, default=None):
        """Obtiene un valor de configuración."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key, value):
        """Establece un valor de configuración."""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        self.save_config()
