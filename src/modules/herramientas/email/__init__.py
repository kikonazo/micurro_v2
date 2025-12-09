"""
Módulo de Email - Gestión de contactos y envío de correos
==========================================================

Submódulo de Herramientas para:
- Gestionar libreta de direcciones
- Enviar emails a múltiples destinatarios
- Gestionar plantillas y configuraciones SMTP
"""

from .email_data_manager import EmailDataManager
from .libreta_direcciones import LibretaDirecciones

__all__ = ['EmailDataManager', 'LibretaDirecciones']

