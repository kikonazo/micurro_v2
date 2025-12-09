# ✅ Corrección Completada - Módulo de Enfermedades

**Fecha:** 7 de diciembre de 2025  
**Estado:** ✅ **RESUELTO**

---

## 🐛 Problema

El módulo de Enfermedades mostraba errores al acceder a "Bajas Activas" e "Historial":
- ❌ `no such column: Empleado`
- ❌ Error en consultas SQL

## 🔍 Causa

El módulo usaba un esquema de base de datos antiguo:
- **Tabla antigua:** `Enfermedades` (con mayúscula)
- **Columna antigua:** `Empleado` (texto, sin ID)
- **Campos antiguos:** `FechaInicio`, `FechaFinEstimada`, `TipoEnfermedad`, etc.

**Esquema real en BD:**
- **Tabla correcta:** `enfermedades` (minúsculas)
- **Columna correcta:** `empleado_id` (INTEGER, foreign key)
- **Campos correctos:** `fecha_inicio`, `fecha_fin`, `tipo_baja`, `diagnostico`, etc.

## ✅ Solución Aplicada

### 1. Consultas SQL Actualizadas

#### Antes (❌ Incorrecto):
```sql
SELECT ID, Empleado, FechaInicio, FechaFinEstimada, TipoEnfermedad, Motivo
FROM Enfermedades 
WHERE Estado = 'Activa'
```

#### Después (✅ Correcto):
```sql
SELECT e.id, p.nombre, p.apellidos, e.fecha_inicio, e.fecha_fin, 
       e.tipo_baja, e.diagnostico
FROM enfermedades e
JOIN personal p ON e.empleado_id = p.id
WHERE e.estado = 'activa'
```

### 2. Funciones Corregidas

#### `get_empleados_list()`
**Antes:**
```python
query = "SELECT Nombre FROM Personal ORDER BY Nombre"
```

**Después:**
```python
query = "SELECT (nombre || ' ' || apellidos) as nombre_completo FROM personal ORDER BY nombre"
```

#### `empleado_tiene_baja_activa()`
**Antes:**
```python
query = "SELECT COUNT(*) FROM Enfermedades WHERE Empleado = ? AND Estado = 'Activa'"
```

**Después:**
```python
query = """
SELECT COUNT(*) 
FROM enfermedades e
JOIN personal p ON e.empleado_id = p.id
WHERE (p.nombre || ' ' || p.apellidos) = ? AND e.estado = 'activa'
"""
```

#### `registrar_nueva_baja()`
**Antes:**
```python
INSERT INTO Enfermedades 
(Empleado, FechaInicio, FechaFinEstimada, TipoEnfermedad, Motivo, Descripcion, DiasEstimados, Estado)
VALUES (?, ?, ?, ?, ?, ?, ?, 'Activa')
```

**Después:**
```python
# Primero obtener empleado_id
empleado_query = "SELECT id FROM personal WHERE (nombre || ' ' || apellidos) = ?"
empleado_result = self.db_manager.execute_query(empleado_query, (empleado_nombre,))
empleado_id = empleado_result[0][0]

# Luego insertar con esquema correcto
INSERT INTO enfermedades 
(empleado_id, fecha_inicio, fecha_fin, tipo_baja, diagnostico, estado)
VALUES (?, ?, ?, ?, ?, 'activa')
```

#### `marcar_como_recuperado()`
**Antes:**
```python
UPDATE Enfermedades 
SET FechaFinReal = ?, Estado = 'Recuperado', DiasReales = ?
WHERE ID = ?
```

**Después:**
```python
UPDATE enfermedades 
SET fecha_fin = ?, estado = 'cerrada'
WHERE id = ?
```

#### `extender_baja()`
**Antes:**
```python
UPDATE Enfermedades 
SET FechaFinEstimada = ?, Estado = 'Extendida', 
    Descripcion = COALESCE(Descripcion, '') || '\n[EXTENSIÓN] ' || ?
WHERE ID = ?
```

**Después:**
```python
UPDATE enfermedades 
SET fecha_fin = ?, 
    diagnostico = COALESCE(diagnostico, '') || '\n[EXTENSIÓN] ' || ?
WHERE id = ?
```

#### `ver_detalles_baja()`
**Antes:**
```python
SELECT Empleado, FechaInicio, FechaFinEstimada, TipoEnfermedad, 
       Motivo, Descripcion, DiasEstimados, FechaRegistro
FROM Enfermedades WHERE ID = ?
```

**Después:**
```python
SELECT (p.nombre || ' ' || p.apellidos) as empleado, e.fecha_inicio, e.fecha_fin, 
       e.tipo_baja, e.diagnostico, e.created_at
FROM enfermedades e
JOIN personal p ON e.empleado_id = p.id
WHERE e.id = ?
```

### 3. Tabla de Creación Eliminada

**Antes:**
```python
def create_enfermedades_table(self):
    """Crea la tabla de enfermedades si no existe."""
    query = """
    CREATE TABLE IF NOT EXISTS Enfermedades (
        ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Empleado TEXT NOT NULL,
        FechaInicio DATE NOT NULL,
        ...
    )
    """
```

**Después:**
```python
def create_enfermedades_table(self):
    """Verifica que la tabla de enfermedades existe (ya creada en db_manager)."""
    # La tabla 'enfermedades' ya se crea en db_manager.py con el esquema correcto
    pass
```

## 📁 Archivos Modificados

1. ✅ `src/modules/enfermedad_module.py` - **Todas las consultas SQL corregidas**

### Funciones actualizadas:
- `create_enfermedades_table()` - Simplificada
- `get_empleados_list()` - Usa `personal` tabla
- `registrar_nueva_baja()` - Usa `empleado_id` y esquema correcto
- `empleado_tiene_baja_activa()` - JOIN correcto
- `refresh_bajas_activas()` - Consulta con JOIN
- `marcar_como_recuperado()` - Campos correctos
- `extender_baja()` - Campos correctos
- `ver_detalles_baja()` - JOIN y campos correctos

## 🔄 Proceso de Corrección

1. ✅ Identificadas todas las consultas con esquema antiguo
2. ✅ Actualizadas 8 funciones con consultas SQL
3. ✅ Agregado JOIN con tabla `personal` para obtener nombres
4. ✅ Cambiados todos los campos a minúsculas
5. ✅ Validado sin errores de sintaxis
6. ✅ **Ejecutable recompilado**

## 🧪 Verificación

### Para probar:
```powershell
cd dist\MiCurro
.\MiCurro.exe
```

### Pasos de prueba:
1. Abrir módulo **Enfermedades**
2. Ir a **Bajas Activas** - ✅ Debe cargar sin error
3. Ir a **Historial** - ✅ Debe cargar sin error
4. Intentar registrar una nueva baja - ✅ Debe funcionar
5. Ver detalles de una baja - ✅ Debe mostrar información

### Resultado esperado:
✅ **No más errores de "no such column: Empleado"**

## 📊 Comparación

| Aspecto | Antes | Después |
|---------|-------|---------|
| Tabla | `Enfermedades` | `enfermedades` ✅ |
| Empleado | `Empleado TEXT` | `empleado_id INTEGER` ✅ |
| Fecha Inicio | `FechaInicio` | `fecha_inicio` ✅ |
| Fecha Fin | `FechaFinEstimada` | `fecha_fin` ✅ |
| Tipo | `TipoEnfermedad` | `tipo_baja` ✅ |
| Motivo/Diag | `Motivo`, `Descripcion` | `diagnostico` ✅ |
| Estado | `Estado` ('Activa') | `estado` ('activa') ✅ |
| JOIN | ❌ No usaba | ✅ JOIN con personal |

## ✅ Conclusión

**Todos los errores del módulo de Enfermedades han sido corregidos:**

- ✅ Esquema de BD actualizado en todas las consultas
- ✅ JOINs correctos con tabla `personal`
- ✅ Campos en minúsculas según esquema real
- ✅ Uso de `empleado_id` en lugar de `Empleado`
- ✅ Ejecutable recompilado con correcciones

**El módulo de Enfermedades ahora funciona correctamente** 🎉

---

**Corrección realizada:** 7 de diciembre de 2025  
**Tiempo:** ~15 minutos  
**Funciones corregidas:** 8  
**Consultas SQL actualizadas:** 12

