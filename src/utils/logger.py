"""
Sistema de logging centralizado para MiCurro v2.0
"""

import logging
import logging.handlers
from src.utils.paths import get_user_data_path

def setup_logger(name="micurro", config=None):
    """Configura y retorna un logger personalizado."""
    
    # Configuración por defecto
    if config is None:
        log_file = get_user_data_path("data/logs/micurro.log")
        log_level = "INFO"
        max_size_mb = 10
        backup_count = 5
    else:
        log_file_rel = config.get('logging.file', 'data/logs/micurro.log')
        log_file = get_user_data_path(log_file_rel)
        log_level = config.get('logging.level', 'INFO')
        max_size_mb = config.get('logging.max_size_mb', 10)
        backup_count = config.get('logging.backup_count', 5)
    
    # Crear directorio de logs si no existe
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # Configurar logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Evitar duplicar handlers
    if logger.handlers:
        return logger
    
    # Formatter personalizado
    formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler para archivo con rotación
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=max_size_mb * 1024 * 1024,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Handler para consola
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

class ModuleLogger:
    """Logger específico para módulos."""
    
    def __init__(self, module_name, main_logger=None):
        """Inicializa logger de módulo."""
        if main_logger:
            self.logger = main_logger.getChild(module_name)
        else:
            self.logger = setup_logger(f"micurro.{module_name}")
    
    def info(self, message):
        """Log de información."""
        self.logger.info(f"📝 {message}")
    
    def success(self, message):
        """Log de éxito."""
        self.logger.info(f"✅ {message}")
    
    def warning(self, message):
        """Log de advertencia."""
        self.logger.warning(f"⚠️ {message}")
    
    def error(self, message):
        """Log de error."""
        self.logger.error(f"❌ {message}")
    
    def debug(self, message):
        """Log de debug."""
        self.logger.debug(f"🔍 {message}")
