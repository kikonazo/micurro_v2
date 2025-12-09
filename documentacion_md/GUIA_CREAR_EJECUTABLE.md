# 📦 Guía para Crear el Ejecutable de MiCurro v2.0

**Fecha**: 6 de diciembre de 2025  
**Versión**: 2.0  
**Estado**: ✅ LISTO PARA COMPILAR

---

## 🎯 Objetivo

Convertir **MiCurro v2.0** en un archivo ejecutable (.exe) independiente para Windows que pueda ejecutarse sin necesidad de tener Python instalado.

---

## 📋 Requisitos Previos

✅ **PyInstaller instalado**
```bash
pip install pyinstaller
```

✅ **Todas las dependencias del proyecto instaladas**
```bash
pip install -r requirements.txt
```

✅ **Proyecto funcionando correctamente**

---

## 🚀 Método 1: Script Automático (RECOMENDADO)

### Opción A: PowerShell

```powershell
# Ejecutar script automático
.\crear_exe.ps1
```

Este script:
1. ✅ Limpia builds anteriores
2. ✅ Ejecuta PyInstaller con la configuración correcta
3. ✅ Verifica que se creó el ejecutable
4. ✅ Muestra la ubicación del .exe
5. ✅ Ofrece abrir la carpeta

---

## 🛠️ Método 2: Manual

### Paso 1: Limpiar builds anteriores (opcional)

```powershell
Remove-Item -Recurse -Force build, dist
```

### Paso 2: Ejecutar PyInstaller

```bash
pyinstaller micurro_v2.spec
```

### Paso 3: Verificar

El ejecutable estará en:
```
dist/MiCurro/MiCurro.exe
```

---

## 📂 Estructura del Ejecutable

Después de compilar, tendrás:

```
dist/
└── MiCurro/
    ├── MiCurro.exe          # ⭐ Ejecutable principal
    ├── _internal/           # Librerías y dependencias
    ├── data/                # Configuración
    │   └── config/
    ├── logs/                # Logs e imágenes
    │   └── imagenes_nissan/
    ├── imagenes/            # Iconos del sistema
    └── csv_excel/           # Archivos de ejemplo
```

---

## ⚙️ Configuración del .spec

El archivo `micurro_v2.spec` incluye:

### Datos Incluidos
- ✅ Carpeta `data/config/`
- ✅ Carpeta `logs/imagenes_nissan/` (splash screen)
- ✅ Carpeta `imagenes/` (iconos)
- ✅ Carpeta `csv_excel/` (ejemplos)
- ✅ Archivo `config.json`

### Módulos Ocultos
- ✅ CustomTkinter
- ✅ Todos los módulos de src/
- ✅ PIL/Pillow
- ✅ win32com (para PowerPoint)
- ✅ SQLite3

### Optimizaciones
- ✅ UPX compression habilitado
- ✅ Console deshabilitado (aplicación GUI)
- ✅ Módulos innecesarios excluidos

---

## 🎨 Icono del Ejecutable

El ejecutable usa el icono:
```
imagenes/agenda_256x256.png
```

Para cambiar el icono, edita en `micurro_v2.spec`:
```python
icon='ruta/a/tu/icono.ico'
```

**Nota**: El icono debe ser formato `.ico`. Puedes convertir PNG a ICO online.

---

## 📊 Tamaño del Ejecutable

**Estimado**:
- Carpeta completa: ~150-200 MB
- Ejecutable principal: ~5-10 MB
- Dependencias: ~140-180 MB

**Incluye**:
- Python runtime
- CustomTkinter
- Pillow
- SQLite
- Win32com
- Todas las librerías

---

## 🚀 Distribución

### Opción 1: Carpeta Completa

Comprimir toda la carpeta `dist/MiCurro/` en un ZIP:

```powershell
Compress-Archive -Path "dist\MiCurro" -DestinationPath "MiCurro_v2.0.zip"
```

**Ventajas**:
- Fácil de distribuir
- Usuario solo descomprime y ejecuta
- Incluye todos los recursos

### Opción 2: Instalador (Avanzado)

Usar **Inno Setup** o **NSIS** para crear un instalador:

1. Descarga Inno Setup
2. Crea script de instalación
3. Incluye la carpeta MiCurro
4. Genera `MiCurro_Setup.exe`

---

## ✅ Verificación Post-Compilación

### 1. Probar el Ejecutable

```powershell
cd dist\MiCurro
.\MiCurro.exe
```

Verificar:
- ✅ Splash screen aparece
- ✅ Aplicación principal se abre
- ✅ Todos los módulos funcionan
- ✅ Base de datos se crea
- ✅ Imágenes se cargan

### 2. Probar en Máquina Limpia

**Importante**: Probar en una PC **sin Python instalado** para asegurar que es verdaderamente independiente.

---

## 🐛 Problemas Comunes

### Error: "Failed to execute script"

**Solución**:
```bash
# Agregar --debug all para ver errores
pyinstaller --debug all micurro_v2.spec
```

### Error: "Cannot find module X"

**Solución**: Agregar módulo a `hiddenimports` en `.spec`:
```python
hiddenimports=[
    'nombre_del_modulo',
    # ... otros módulos
]
```

### Error: "No se encuentran las imágenes"

**Solución**: Verificar que las rutas en `datas` del `.spec` sean correctas.

### Ejecutable muy grande

**Solución**: Excluir más módulos no necesarios:
```python
excludes=[
    'matplotlib',
    'numpy',
    'scipy',
    'pandas',
    'pytest',
]
```

---

## 🔧 Personalización Avanzada

### Compilar en un Solo Archivo

Editar `.spec`:
```python
exe = EXE(
    # ... parámetros existentes ...
    one_file=True,  # Un solo .exe (más lento al iniciar)
)
```

### Agregar Splash Screen de PyInstaller

```python
splash = Splash(
    'logs/imagenes_nissan/logo.png',
    binaries=a.binaries,
    datas=a.datas,
    text_pos=(10, 50),
    text_size=12,
    text_color='white'
)
```

### Firmar Digitalmente

```bash
# Requiere certificado digital
signtool sign /f certificado.pfx /p password MiCurro.exe
```

---

## 📈 Optimizaciones

### Reducir Tamaño

1. **Excluir módulos no usados**
2. **Usar UPX compression** (ya habilitado)
3. **No incluir archivos de desarrollo**

### Mejorar Velocidad de Inicio

1. **No usar --onefile** (usar carpeta)
2. **Minimizar imports al inicio**
3. **Lazy loading de módulos pesados**

---

## 📦 Checklist de Distribución

Antes de distribuir, verificar:

- [ ] Ejecutable funciona en PC sin Python
- [ ] Splash screen se muestra correctamente
- [ ] Todos los módulos son accesibles
- [ ] Base de datos se crea automáticamente
- [ ] Imágenes y recursos se cargan
- [ ] No hay errores en logs
- [ ] Rendimiento es aceptable
- [ ] Tamaño del paquete es razonable
- [ ] Archivo README incluido
- [ ] Versión documentada

---

## 📝 Archivo README para Usuario Final

Incluir un `README.txt` en la carpeta del ejecutable:

```txt
MiCurro v2.0
============

Sistema Integral de Gestión de Personal

INSTALACIÓN:
1. Descomprime el archivo ZIP
2. Ejecuta MiCurro.exe
3. ¡Listo!

REQUISITOS:
- Windows 10 o superior
- 4 GB RAM mínimo
- 500 MB espacio en disco

SOPORTE:
- Email: soporte@micurro.com
- Web: www.micurro.com

© 2025 MiCurro. Todos los derechos reservados.
```

---

## 🎊 Resultado Final

Después de seguir esta guía tendrás:

✅ **MiCurro.exe** - Ejecutable independiente
✅ **Carpeta portable** - Lista para distribuir
✅ **Sin dependencias** - No requiere Python
✅ **Profesional** - Splash screen incluido
✅ **Completo** - Todos los módulos funcionando

---

## 💡 Comandos Rápidos

```bash
# Crear ejecutable
pyinstaller micurro_v2.spec

# Con script automático
.\crear_exe.ps1

# Limpiar y recompilar
Remove-Item -Recurse -Force build, dist; pyinstaller micurro_v2.spec

# Comprimir para distribución
Compress-Archive -Path "dist\MiCurro" -DestinationPath "MiCurro_v2.0.zip"
```

---

## 🏆 Ventajas del Ejecutable

### Para el Usuario
- ✅ No necesita instalar Python
- ✅ No necesita instalar dependencias
- ✅ Doble click y funciona
- ✅ Portable (USB, nube, etc.)
- ✅ Sin conflictos de versiones

### Para Distribución
- ✅ Fácil de compartir
- ✅ Aspecto profesional
- ✅ Control de versiones
- ✅ Actualizaciones simples
- ✅ Listo para producción

---

## 📊 Tiempo Estimado

- **Primera compilación**: 3-5 minutos
- **Compilaciones posteriores**: 1-2 minutos
- **Pruebas**: 5-10 minutos
- **Total**: ~10-15 minutos

---

## ✅ Estado

**Configuración**: ✅ COMPLETA  
**Script**: ✅ LISTO  
**Documentación**: ✅ COMPLETA  
**Listo para compilar**: ✅ SÍ

---

**Creado por**: GitHub Copilot  
**Fecha**: 6 de diciembre de 2025  
**Versión MiCurro**: 2.0  
**Estado**: ✅ **LISTO PARA CREAR EJECUTABLE**

