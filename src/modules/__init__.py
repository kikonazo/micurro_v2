"""
🎯 __init__.py - Módulos de MiCurro v2.0
=======================================

Inicialización del paquete de módulos.
Centraliza todos los módulos principales de la aplicación.
"""

# Módulos principales
from .personal_module import PersonalModule
from .vacaciones_module import VacacionesModule
from .enfermedad_module import EnfermedadModule
from .herramientas_module import HerramientasModule

# Módulos de soporte
from .calendario_module import CalendarioManager

# Submódulos de enfermedad
from .historial_enfermedad_module import HistorialEnfermedadModule
from .estadisticas_enfermedad_module import EstadisticasEnfermedadModule

__all__ = [
    # Módulos principales
    'PersonalModule',
    'VacacionesModule', 
    'EnfermedadModule',
    'HerramientasModule',
    
    # Módulos de soporte
    'CalendarioManager',
    
    # Submódulos
    'HistorialEnfermedadModule',
    'EstadisticasEnfermedadModule'
]
