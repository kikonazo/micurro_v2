# 📧 Módulo de Email - MiCurro v2.0

## 📋 Descripción

Módulo completo para gestión de contactos y envío de emails dentro de la aplicación MiCurro v2.0.

---

## 🏗️ Estructura del Módulo

```
src/modules/herramientas/email/
├── __init__.py                    # Inicializador del módulo
├── email_data_manager.py          # Gestor de datos (CRUD)
├── contacto_form.py               # Formulario de contactos
├── libreta_direcciones.py         # Libreta de direcciones (UI principal)
└── README.md                      # Este archivo
```

---

## ✅ Estado de Implementación

| Fase | Estado | Descripción |
|------|--------|-------------|
| **Fase 1** | ✅ Completada | Base de datos (6 tablas) |
| **Fase 2** | ✅ Completada | Libreta de direcciones |
| **Fase 3** | ⏳ Pendiente | Configuración SMTP |
| **Fase 4** | ⏳ Pendiente | Envío de emails |
| **Fase 5** | ⏳ Pendiente | Plantillas e historial |
| **Fase 6** | ⏳ Pendiente | Integración y pulido |

---

## 📦 Dependencias

```python
customtkinter      # UI moderna
email-validator    # Validación de emails
cryptography       # Encriptación de contraseñas SMTP (Fase 3)
```

Instalación:
```bash
pip install customtkinter email-validator cryptography
```

---

## 🗄️ Tablas de Base de Datos

### 1. **contactos**
Almacena información de contactos de la libreta.

**Campos principales:**
- `id`, `nombre`, `email`, `telefono`
- `empresa`, `cargo`, `categoria`
- `empleado_id` (FK a `personal`)
- `notas`, `activo`

### 2. **grupos_contactos**
Define grupos para organizar contactos.

**Campos principales:**
- `id`, `nombre`, `descripcion`, `color`

### 3. **contactos_grupos**
Relación muchos a muchos entre contactos y grupos.

### 4. **historial_emails**
Registro de todos los emails enviados.

### 5. **plantillas_email**
Plantillas predefinidas de emails.

### 6. **config_smtp**
Configuraciones de servidores de correo.

---

## 🎯 Uso del Módulo

### EmailDataManager

```python
from src.modules.herramientas.email.email_data_manager import EmailDataManager

# Inicializar
manager = EmailDataManager()

# Agregar contacto
exito, mensaje, id_contacto = manager.agregar_contacto(
    nombre="Juan Pérez",
    email="juan.perez@empresa.com",
    telefono="+34 600 123 456",
    empresa="Tecnología S.L.",
    cargo="Director IT",
    categoria="Cliente"
)

# Obtener todos los contactos
contactos = manager.obtener_todos_contactos()

# Buscar contactos
resultados = manager.buscar_contactos("Juan")

# Actualizar contacto
exito, mensaje = manager.actualizar_contacto(
    contacto_id=1,
    telefono="+34 600 999 888"
)

# Eliminar contacto (soft delete)
exito, mensaje = manager.eliminar_contacto(contacto_id=1)
```

### Libreta de Direcciones (UI)

```python
from src.modules.herramientas.email.libreta_direcciones import LibretaDirecciones

# Abrir desde cualquier ventana
libreta = LibretaDirecciones(parent_window)
```

---

## 🔧 Métodos Principales

### EmailDataManager

#### Contactos
- `agregar_contacto()` - Crea un nuevo contacto
- `obtener_contacto(id)` - Obtiene un contacto específico
- `obtener_todos_contactos()` - Lista todos los contactos
- `buscar_contactos(termino)` - Busca por nombre/email/empresa
- `actualizar_contacto(id, **kwargs)` - Actualiza campos
- `eliminar_contacto(id)` - Elimina (soft delete)

#### Grupos
- `agregar_grupo()` - Crea un grupo nuevo
- `obtener_grupos()` - Lista todos los grupos
- `agregar_contacto_a_grupo()` - Asigna contacto a grupo
- `quitar_contacto_de_grupo()` - Quita contacto de grupo
- `obtener_contactos_de_grupo()` - Lista contactos de un grupo
- `obtener_grupos_de_contacto()` - Lista grupos de un contacto

#### Plantillas
- `obtener_plantillas()` - Lista plantillas disponibles
- `obtener_plantilla(id)` - Obtiene una plantilla específica

#### Historial
- `registrar_email_enviado()` - Registra un envío
- `obtener_historial_emails()` - Lista historial de envíos

#### Sincronización
- `sincronizar_empleados_como_contactos()` - Importa de tabla `personal`

---

## 🎨 Características de UI

### Libreta de Direcciones

**Panel Izquierdo:**
- 🔍 Búsqueda en tiempo real
- 👥 Filtros por grupos
- Contador de contactos por grupo

**Panel Derecho:**
- Tabla scrollable con contactos
- Columnas: Nombre, Email, Empresa, Categoría
- Acciones: ✏️ Editar, 🗑️ Eliminar

**Barra Superior:**
- ➕ Nuevo Contacto
- 🔄 Sincronizar Empleados

### Formulario de Contacto

**Campos:**
- Nombre* (requerido)
- Email* (requerido, validado)
- Teléfono
- Empresa
- Cargo
- Categoría (dropdown)
- Notas (textarea)

**Validaciones:**
- Email válido (formato y dominio)
- Campos requeridos
- Email único (no duplicados)

---

## 🔐 Validación de Emails

El módulo usa `email-validator` para validar emails:

```python
from email_validator import validate_email, EmailNotValidError

try:
    valid = validate_email("usuario@ejemplo.com")
    email = valid.email  # Normalizado
except EmailNotValidError as e:
    print(f"Email inválido: {e}")
```

---

## 📊 Ejemplo Completo

```python
from src.modules.herramientas.email.email_data_manager import EmailDataManager

# Inicializar gestor
manager = EmailDataManager()

# Agregar varios contactos
contactos = [
    {"nombre": "Ana García", "email": "ana@empresa.com", "categoria": "Empleado"},
    {"nombre": "Carlos Ruiz", "email": "carlos@proveedor.com", "categoria": "Proveedor"},
    {"nombre": "Laura Martín", "email": "laura@cliente.com", "categoria": "Cliente"}
]

for contacto in contactos:
    exito, mensaje, id_contacto = manager.agregar_contacto(**contacto)
    if exito:
        print(f"✅ {mensaje} (ID: {id_contacto})")
    else:
        print(f"❌ {mensaje}")

# Buscar contactos
resultados = manager.buscar_contactos("García")
print(f"Encontrados: {len(resultados)} contactos")

# Listar grupos
grupos = manager.obtener_grupos()
for grupo in grupos:
    print(f"Grupo: {grupo['nombre']} ({grupo['total_contactos']} contactos)")

# Sincronizar empleados
exito, mensaje, cantidad = manager.sincronizar_empleados_como_contactos()
print(mensaje)
```

---

## 🐛 Debugging

### Ver logs
```bash
# Logs de la aplicación
cat logs/micurro.log | grep "email"
```

### Verificar tablas
```bash
python verificar_modulo_email.py
```

### Verificar esquema
```bash
python check_schema.py
```

---

## 🚀 Roadmap

### Fase 3: Configuración SMTP (Próxima)
- [ ] Formulario de configuración SMTP
- [ ] Encriptación de contraseñas
- [ ] Prueba de conexión
- [ ] Múltiples cuentas

### Fase 4: Envío de Emails
- [ ] Interfaz de composición
- [ ] Selección de destinatarios
- [ ] Archivos adjuntos
- [ ] CC y CCO

### Fase 5: Plantillas e Historial
- [ ] Editor de plantillas
- [ ] Variables dinámicas
- [ ] Visor de historial
- [ ] Estadísticas de envío

### Fase 6: Integración
- [ ] Enviar desde agenda
- [ ] Enviar desde personal
- [ ] Shortcuts y atajos
- [ ] Exportar/Importar contactos

---

## 📝 Notas de Desarrollo

### Convenciones de Código
- Docstrings en español
- Type hints en funciones públicas
- Manejo de excepciones completo
- Logging de todas las operaciones importantes

### Testing
- Validar emails antes de insertar
- Verificar existencia antes de actualizar/eliminar
- Soft delete por defecto
- Transacciones seguras

---

## 📞 Contacto y Soporte

**Desarrollador**: Equipo MiCurro  
**Versión**: 1.0 (Fase 2)  
**Fecha**: Diciembre 2025  
**Estado**: ✅ Fase 2 completamente funcional

---

## 📄 Licencia

Este módulo es parte de MiCurro v2.0 - Software de gestión empresarial.

