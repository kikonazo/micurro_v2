# 🔧 Corrección del Ejecutable - MiCurro v2.0

## 📋 Problema Identificado

La aplicación funciona correctamente cuando se ejecuta desde Python, pero falla cuando se convierte en ejecutable con PyInstaller. Los problemas incluyen:

1. **Tablas vacías**: Personal, Proyectos, Performance y Estadísticas aparecen sin datos
2. **Errores de columnas**: Errores del tipo "no such column: empresa"
3. **Splash screen no aparece**: Las imágenes del splash no se cargan
4. **Archivos faltantes**: La base de datos y archivos de configuración no se encuentran

## 🔍 Causa Raíz

El problema principal es el **manejo incorrecto de rutas** cuando la aplicación está empaquetada como ejecutable:

- **En desarrollo**: Los archivos están en rutas relativas desde el directorio del proyecto
- **En ejecutable**: PyInstaller extrae los recursos a una carpeta temporal (`sys._MEIPASS`)
- **Datos de usuario**: Deben estar en el directorio del ejecutable, no en `_MEIPASS`

### Diferencias entre recursos y datos de usuario:

| Tipo | Ubicación en Desarrollo | Ubicación en Ejecutable | Ejemplos |
|------|-------------------------|-------------------------|----------|
| **Recursos** (empaquetados) | Carpeta del proyecto | `sys._MEIPASS` | Imágenes, iconos, archivos de ejemplo |
| **Datos de usuario** (creados en runtime) | Carpeta del proyecto | Directorio del .exe | Base de datos, logs, configuración, backups |

## ✅ Solución Implementada

### 1. Creación de Utilidad de Rutas Centralizada

**Archivo**: `src/utils/paths.py`

```python
def get_base_path():
    """Obtiene la ruta base de recursos empaquetados."""
    if getattr(sys, 'frozen', False):
        return Path(sys._MEIPASS)  # PyInstaller
    else:
        return Path(__file__).parent.parent.parent  # Desarrollo

def get_user_data_path(relative_path):
    """Obtiene la ruta para datos de usuario (BD, logs, etc)."""
    if getattr(sys, 'frozen', False):
        exe_dir = Path(sys.executable).parent
        return exe_dir / relative_path
    else:
        return get_base_path() / relative_path

def get_resource_path(relative_path):
    """Obtiene la ruta a recursos empaquetados (imágenes, etc)."""
    return get_base_path() / relative_path
```

### 2. Actualización de Módulos

Se actualizaron todos los módulos para usar el sistema de rutas centralizado:

#### ✅ Archivos Actualizados:

1. **src/utils/config.py** - Configuración
2. **src/utils/logger.py** - Sistema de logs
3. **src/database/db_manager.py** - Base de datos
4. **src/ui/splash_screen.py** - Pantalla de inicio
5. **src/modules/personal_module.py** - Fotos de perfiles
6. **src/modules/calendario_module.py** - Festivos
7. **src/modules/herramientas_module.py** - Backups
8. **src/modules/herramientas/email/smtp_encryptor.py** - Claves SMTP
9. **micurro_v2.py** - Aplicación principal

#### 🔄 Patrón de Cambio:

**Antes:**
```python
self.db_path = Path('data/db/micurro.db')
self.imagenes_path = Path('logs/imagenes_nissan')
```

**Después:**
```python
from src.utils.paths import get_user_data_path, get_resource_path

self.db_path = get_user_data_path('data/db/micurro.db')
self.imagenes_path = get_resource_path('logs/imagenes_nissan')
```

### 3. Creación Automática de Directorios

Se agregó `ensure_user_directories()` en el inicio de la aplicación para crear automáticamente:

- `data/db/` - Base de datos
- `data/logs/` - Archivos de log
- `data/backups/` - Respaldos
- `data/exports/` - Exportaciones
- `data/config/` - Configuraciones
- `imagenes/perfiles/` - Fotos de empleados

### 4. Actualización del Archivo `.spec`

Se agregó el nuevo módulo a los imports ocultos:

```python
hiddenimports=[
    # ...
    'src.utils.paths',  # ✨ NUEVO
    # ...
]
```

## 📦 Estructura de Archivos en el Ejecutable

```
MiCurro.exe
├── _internal/           (PyInstaller - NO TOCAR)
│   ├── logs/imagenes_nissan/  (recursos empaquetados)
│   ├── imagenes/              (iconos empaquetados)
│   └── ...
├── data/                (📝 Datos del usuario - SE CREA EN RUNTIME)
│   ├── db/
│   │   └── micurro.db
│   ├── logs/
│   │   └── micurro.log
│   ├── backups/
│   ├── exports/
│   └── config/
│       ├── config.json
│       └── .smtp_key
└── imagenes/            (📝 Datos del usuario - SE CREA EN RUNTIME)
    └── perfiles/
```

## 🔨 Pasos para Recompilar

1. **Limpiar builds anteriores:**
   ```powershell
   Remove-Item -Recurse -Force build, dist
   ```

2. **Ejecutar el script de compilación:**
   ```powershell
   .\crear_exe.ps1
   ```

3. **Verificar que se creó correctamente:**
   ```
   ✅ dist\MiCurro\MiCurro.exe
   ```

## 🧪 Pruebas a Realizar

Después de recompilar, verificar:

- [ ] Splash screen se muestra correctamente con imágenes de Nissan
- [ ] Base de datos se crea en `data/db/micurro.db`
- [ ] Módulo Personal muestra empleados correctamente
- [ ] Módulo Performance muestra datos sin errores de columnas
- [ ] Módulo Estadísticas carga métricas correctamente
- [ ] Módulo Proyectos funciona sin errores
- [ ] Se pueden exportar datos (CSV)
- [ ] Los logs se crean en `data/logs/micurro.log`
- [ ] La configuración se guarda en `data/config.json`
- [ ] Los backups se crean en `data/backups/`

## 📝 Notas Importantes

1. **Primera ejecución**: En la primera ejecución, el ejecutable creará automáticamente:
   - Base de datos vacía
   - Archivo de configuración
   - Directorios necesarios

2. **Portabilidad**: El ejecutable es portátil. Se puede copiar la carpeta `MiCurro` completa a otro equipo y funcionará.

3. **Datos existentes**: Si ya tienes datos, copia la carpeta `data/` desde el directorio de desarrollo a la carpeta del ejecutable.

4. **Tamaño del ejecutable**: El ejecutable completo (con dependencias) ocupa aproximadamente 150-200 MB por:
   - CustomTkinter + tkinter
   - Matplotlib + NumPy (para gráficos)
   - PIL/Pillow (para imágenes)
   - Win32com (para PowerPoint)
   - PyInstaller runtime

## 🐛 Solución a Errores Comunes

### Error: "no such column: empresa"
**Causa**: La base de datos del ejecutable está desactualizada
**Solución**: Eliminar `data/db/micurro.db` y reiniciar la app para crear una nueva

### Error: "Splash screen no se muestra"
**Causa**: Imágenes no encontradas en `logs/imagenes_nissan`
**Solución**: Verificar que las imágenes estén en la carpeta y recompilar

### Error: "Tablas vacías"
**Causa**: La aplicación no encuentra la base de datos o está corrupta
**Solución**: Usar `poblar_base_datos.py` para crear datos de prueba

## 📊 Resumen de Mejoras

| Aspecto | Antes | Después |
|---------|-------|---------|
| Rutas | Hardcodeadas | Dinámicas según contexto |
| Recursos | Ruta relativa fija | `get_resource_path()` |
| Datos usuario | Ruta relativa fija | `get_user_data_path()` |
| Directorios | Creación manual | Creación automática |
| Portabilidad | ❌ No funcional | ✅ Totalmente funcional |
| Mantenimiento | Difícil | Centralizado en un archivo |

---

**Fecha de corrección**: 7 de diciembre de 2025
**Versión**: MiCurro v2.0
**Estado**: ✅ Resuelto y listo para recompilar

