# -*- mode: python ; coding: utf-8 -*-
"""
Archivo de configuración de PyInstaller para MiCurro v2.0
=========================================================

Para crear el ejecutable, ejecuta:
    pyinstaller micurro_v2.spec
"""

import os
from pathlib import Path

# Configuración básica
block_cipher = None
project_name = 'MiCurro'
main_script = 'micurro_v2.py'

# Directorios
base_path = Path('.')
src_path = base_path / 'src'
data_path = base_path / 'data'
logs_path = base_path / 'logs'
imagenes_path = base_path / 'imagenes'
csv_path = base_path / 'csv_excel'

# Recolectar todos los archivos de datos
datas_list = [
    # Carpeta completa de src (código fuente)
    (str(src_path), 'src'),
    # Imágenes del splash screen y otros recursos en logs
    (str(logs_path / 'imagenes_nissan'), 'logs/imagenes_nissan'),
    (str(logs_path / 'team_l_logo.png'), 'logs'),
    # Iconos del sistema
    (str(imagenes_path), 'imagenes'),
    # Archivos de ejemplo
    (str(csv_path), 'csv_excel'),
]

# Agregar carpeta data completa con todas las subcarpetas
if (data_path / 'config').exists():
    datas_list.append((str(data_path / 'config'), 'data/config'))

# Agregar config.json si existe
if (data_path / 'config.json').exists():
    datas_list.append((str(data_path / 'config.json'), 'data'))

# Agregar base de datos si existe
if (data_path / 'db').exists():
    datas_list.append((str(data_path / 'db'), 'data/db'))

# Crear carpetas vacías para exports, backups y logs
# PyInstaller creará estas carpetas durante la compilación

# Análisis del script principal
a = Analysis(
    [main_script],
    pathex=[str(base_path), str(src_path)],
    binaries=[],
    datas=datas_list,
    hiddenimports=[
        # CustomTkinter y dependencias
        'customtkinter',
        'PIL._tkinter_finder',
        'darkdetect',

        # Todos los módulos de UI
        'src',
        'src.ui',
        'src.ui.main_window',
        'src.ui.splash_screen',

        # Utils
        'src.utils',
        'src.utils.logger',
        'src.utils.config',
        'src.utils.paths',

        # Database
        'src.database',
        'src.database.db_manager',
        'src.database.db_schema',

        # Módulos principales
        'src.modules',
        'src.modules.personal_module',
        'src.modules.vacaciones_module',
        'src.modules.enfermedad_module',
        'src.modules.dashboard_module',
        'src.modules.estadisticas',
        'src.modules.herramientas_module',

        # Módulo Agenda
        'src.modules.agenda',
        'src.modules.agenda.agenda_module',
        'src.modules.agenda.agenda_data_manager',

        # Módulo Performance
        'src.modules.performance',
        'src.modules.performance.performance_module',

        # Módulo Enfermedades completo
        'src.modules.enfermedad',
        'src.modules.enfermedad.enfermedad_data_manager',
        'src.modules.enfermedad.enfermedad_estadisticas',
        'src.modules.enfermedad.enfermedad_historial',
        'src.modules.enfermedad.enfermedad_main',

        # Herramientas - Email
        'src.modules.herramientas',
        'src.modules.herramientas.email',
        'src.modules.herramientas.email.email_module',
        'src.modules.herramientas.email.email_data_manager',
        'src.modules.herramientas.email.email_composer',
        'src.modules.herramientas.email.email_contacts',
        'src.modules.herramientas.email.email_history',
        'src.modules.herramientas.email.email_templates',
        'src.modules.herramientas.email.smtp_config',

        # Herramientas - Proyectos
        'src.modules.herramientas.proyectos',
        'src.modules.herramientas.proyectos.proyectos_module',
        'src.modules.herramientas.proyectos.proyectos_data_manager',
        'src.modules.herramientas.proyectos.proyecto_detalle',
        'src.modules.herramientas.proyectos.visor_powerpoint',

        # Librerías Python estándar
        'sqlite3',
        'tkinter',
        'tkinter.ttk',
        'tkinter.messagebox',
        'tkinter.filedialog',
        'tkinter.simpledialog',

        # PIL/Pillow
        'PIL',
        'PIL.Image',
        'PIL.ImageTk',
        'PIL.ImageEnhance',
        'PIL.ImageDraw',
        'PIL.ImageFont',

        # Otras librerías estándar
        'datetime',
        'pathlib',
        'json',
        'csv',
        'logging',
        'threading',
        'subprocess',
        'platform',
        'os',
        'sys',
        'time',
        'collections',
        're',
        'email',
        'email.mime',
        'email.mime.text',
        'email.mime.multipart',
        'smtplib',

        # Win32 para PowerPoint
        'win32com',
        'win32com.client',
        'pythoncom',
        'pywintypes',
        'comtypes',
        'comtypes.client',

        # Matplotlib para gráficos (versión FULL)
        'matplotlib',
        'matplotlib.pyplot',
        'matplotlib.backends',
        'matplotlib.backends.backend_tkagg',
        'numpy',
        'numpy.core',
        'numpy.core._multiarray_umath',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Excluir solo módulos realmente no necesarios
        # matplotlib incluido para versión FULL
        'scipy',
        'pandas',
        'pytest',
        'unittest',
        'IPython',
        'notebook',
        'jupyter',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Recolectar archivos Python
pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher
)

# Crear ejecutable
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=project_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # Sin consola para aplicación GUI (versión producción)
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='imagenes/micurro.png' if os.path.exists('imagenes/micurro.png') else None,
)

# Recolectar archivos en una carpeta
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=project_name,
)

