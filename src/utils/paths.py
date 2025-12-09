"""
Utilidad de gestión de rutas para MiCurro v2.0
==============================================

Maneja rutas correctamente tanto en desarrollo como en ejecutable empaquetado.
"""

import sys
from pathlib import Path


def get_base_path():
    """
    Obtiene la ruta base de la aplicación.

    Returns:
        Path: Ruta base (directorio donde está el ejecutable o script)
    """
    if getattr(sys, 'frozen', False):
        # Ejecutable empaquetado con PyInstaller
        # sys._MEIPASS es la carpeta temporal donde PyInstaller extrae los archivos
        return Path(sys._MEIPASS)
    else:
        # Modo desarrollo - ir al directorio raíz del proyecto
        return Path(__file__).parent.parent.parent


def get_resource_path(relative_path):
    """
    Obtiene la ruta a un recurso (imagen, archivo de datos, etc.).

    Args:
        relative_path: Ruta relativa desde la raíz del proyecto

    Returns:
        Path: Ruta completa al recurso
    """
    base_path = get_base_path()
    return base_path / relative_path


def get_user_data_path(relative_path):
    """
    Obtiene la ruta para datos de usuario (BD, logs, configs).
    Estos archivos NO deben estar en _MEIPASS sino en el directorio del ejecutable.

    Args:
        relative_path: Ruta relativa desde la raíz (data/db/micurro.db, etc.)

    Returns:
        Path: Ruta completa para datos de usuario
    """
    if getattr(sys, 'frozen', False):
        # Ejecutable: usar el directorio donde está el .exe
        # sys.executable es la ruta al .exe
        exe_dir = Path(sys.executable).parent
        return exe_dir / relative_path
    else:
        # Desarrollo: usar el directorio del proyecto
        return get_base_path() / relative_path


def ensure_user_directories():
    """
    Crea los directorios necesarios para datos de usuario si no existen.
    """
    directories = [
        'data/db',
        'data/logs',
        'data/backups',
        'data/exports',
        'data/config',
    ]

    for directory in directories:
        path = get_user_data_path(directory)
        path.mkdir(parents=True, exist_ok=True)


def get_imagenes_nissan_path():
    """
    Obtiene la ruta a las imágenes del splash screen.

    Returns:
        Path: Ruta a la carpeta de imágenes
    """
    return get_resource_path('logs/imagenes_nissan')


def get_imagenes_path():
    """
    Obtiene la ruta a la carpeta de imágenes/iconos.

    Returns:
        Path: Ruta a la carpeta de imágenes
    """
    return get_resource_path('imagenes')


# Variables de conveniencia
BASE_PATH = get_base_path()
USER_DATA_PATH = get_user_data_path('')

