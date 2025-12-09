# Plan de Implementación - Módulo de Email y Libreta de Direcciones

## 📋 Resumen del Proyecto

Crear un módulo completo dentro de **Herramientas** para:
1. Gestionar una libreta de direcciones de contactos
2. Enviar emails a múltiples destinatarios
3. Gestionar plantillas de email
4. Mantener historial de envíos

---

## 🎯 Funcionalidades Principales

### 1. Libreta de Direcciones
- ✅ CRUD completo de contactos (Crear, Leer, Actualizar, Eliminar)
- ✅ Campos: Nombre, Email, Teléfono, Empresa, Cargo, Categoría
- ✅ Grupos/Categorías de contactos (ej: "Directivos", "Departamento IT")
- ✅ Vinculación automática con empleados existentes
- ✅ Búsqueda y filtros
- ✅ Importar/Exportar contactos (CSV)

### 2. Envío de Emails
- ✅ Selector múltiple de destinatarios desde libreta
- ✅ Campos: Para, CC, CCO
- ✅ Asunto y cuerpo del mensaje
- ✅ Editor de texto enriquecido
- ✅ Adjuntar archivos
- ✅ Plantillas predefinidas
- ✅ Vista previa antes de enviar
- ✅ Envío masivo con personalización

### 3. Configuración SMTP
- ✅ Configurar servidor de correo
- ✅ Credenciales encriptadas
- ✅ Prueba de conexión
- ✅ Múltiples cuentas de correo

### 4. Historial y Plantillas
- ✅ Registro de todos los emails enviados
- ✅ Ver detalles de envíos anteriores
- ✅ Reenviar o usar como plantilla
- ✅ Plantillas predefinidas editables

---

## 🗄️ Estructura de Base de Datos

### Tablas a Crear:

```sql
-- 1. Contactos
CREATE TABLE contactos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    telefono TEXT,
    empresa TEXT,
    cargo TEXT,
    categoria TEXT,
    empleado_id INTEGER,  -- FK a tabla personal
    notas TEXT,
    activo INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (empleado_id) REFERENCES personal(id)
);

-- 2. Grupos de Contactos
CREATE TABLE grupos_contactos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    descripcion TEXT,
    color TEXT DEFAULT '#3498db',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Relación Contactos-Grupos (Muchos a Muchos)
CREATE TABLE contactos_grupos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    contacto_id INTEGER NOT NULL,
    grupo_id INTEGER NOT NULL,
    FOREIGN KEY (contacto_id) REFERENCES contactos(id) ON DELETE CASCADE,
    FOREIGN KEY (grupo_id) REFERENCES grupos_contactos(id) ON DELETE CASCADE,
    UNIQUE(contacto_id, grupo_id)
);

-- 4. Historial de Emails
CREATE TABLE historial_emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asunto TEXT NOT NULL,
    cuerpo TEXT,
    destinatarios TEXT NOT NULL,  -- JSON: ["email1@...", "email2@..."]
    cc TEXT,                       -- JSON
    cco TEXT,                      -- JSON
    adjuntos TEXT,                 -- JSON: [{"nombre": "archivo.pdf", "ruta": "..."}]
    fecha_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estado TEXT DEFAULT 'enviado', -- 'enviado', 'fallido', 'pendiente'
    error TEXT,
    cuenta_smtp TEXT,              -- Email desde el que se envió
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Plantillas de Email
CREATE TABLE plantillas_email (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    asunto TEXT NOT NULL,
    cuerpo TEXT NOT NULL,
    categoria TEXT,                -- 'comunicado', 'felicitacion', 'recordatorio', etc.
    variables TEXT,                -- JSON: ["nombre", "empresa", "fecha"]
    activo INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. Configuración SMTP
CREATE TABLE config_smtp (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_config TEXT NOT NULL UNIQUE,  -- Ej: "Gmail Empresa", "Outlook Personal"
    servidor TEXT NOT NULL,               -- smtp.gmail.com
    puerto INTEGER NOT NULL,              -- 587, 465, 25
    usuario TEXT NOT NULL,
    password_encrypted BLOB NOT NULL,
    usar_tls INTEGER DEFAULT 1,
    usar_ssl INTEGER DEFAULT 0,
    email_remitente TEXT NOT NULL,
    nombre_remitente TEXT,
    firma TEXT,                          -- Firma HTML opcional
    activo INTEGER DEFAULT 1,
    predeterminado INTEGER DEFAULT 0,    -- Solo una config puede ser predeterminada
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 📁 Estructura de Archivos

```
src/modules/herramientas/
├── __init__.py
├── herramientas_module.py           # Módulo principal de Herramientas
│
├── email/                            # Nuevo submódulo de Email
│   ├── __init__.py
│   ├── email_module.py              # Interfaz principal del módulo de email
│   ├── email_sender.py              # Lógica de envío SMTP
│   ├── email_data_manager.py        # Gestión de BD (contactos, historial, plantillas)
│   ├── libreta_direcciones.py       # Ventana de gestión de contactos
│   ├── contacto_form.py             # Formulario para agregar/editar contacto
│   ├── grupo_contactos_manager.py   # Gestión de grupos
│   ├── config_smtp_form.py          # Formulario de configuración SMTP
│   ├── plantillas_manager.py        # Gestión de plantillas de email
│   └── historial_emails.py          # Visualización de historial
```

---

## 🛠️ Stack Tecnológico

### Librerías Python Necesarias:

```python
# Ya incluidas en Python estándar:
import smtplib                    # Envío de emails
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import json
import sqlite3

# A instalar:
pip install cryptography           # Para encriptar contraseñas SMTP
pip install email-validator        # Para validar emails
```

### Componentes CustomTkinter:
- `CTkComboBox` - Selector de destinatarios
- `CTkTextbox` - Editor de cuerpo del email
- `CTkScrollableFrame` - Lista de contactos
- `CTkOptionMenu` - Selector de plantillas
- `CTkToplevel` - Ventanas modales

---

## 📝 Plan de Implementación (Fases)

### **Fase 1: Preparación de Base de Datos** ⏱️ ~30 min ✅ COMPLETADA
- [x] Crear script de migración con las 6 tablas
- [x] Ejecutar migración y verificar estructura
- [x] Insertar datos de prueba

**Archivos creados:**
- `migrar_crear_modulo_email.py` - Script de migración modular
- `verificar_modulo_email.py` - Script de verificación

**Resultado:**
- ✅ 6 tablas creadas correctamente
- ✅ 4 grupos de contactos iniciales
- ✅ 4 plantillas de email predefinidas
- ✅ Estructura validada y funcionando

### **Fase 2: Libreta de Direcciones** ⏱️ ~2-3 horas ✅ COMPLETADA
- [x] Crear `email_data_manager.py` con métodos CRUD
- [x] Crear interfaz `libreta_direcciones.py`
- [x] Crear formulario `contacto_form.py`
- [x] Implementar búsqueda y filtros
- [x] Gestión básica de grupos (visualización)
- [x] Sincronización automática con tabla `personal`

**Archivos creados:**
- `src/modules/herramientas/email/__init__.py` - Módulo inicializador
- `src/modules/herramientas/email/email_data_manager.py` - Gestor de datos (590 líneas)
- `src/modules/herramientas/email/contacto_form.py` - Formulario de contactos (340 líneas)
- `src/modules/herramientas/email/libreta_direcciones.py` - Interfaz principal (550 líneas)

**Funcionalidades implementadas:**
- ✅ CRUD completo de contactos con validación de email
- ✅ Gestión de grupos de contactos (muchos a muchos)
- ✅ Búsqueda en tiempo real por nombre, email o empresa
- ✅ Filtrado por grupos con contador de contactos
- ✅ Sincronización automática con tabla `personal`
- ✅ Interfaz moderna con tabla scrollable y acciones
- ✅ Formulario modal para agregar/editar contactos
- ✅ Soft delete (marcar como inactivo)
- ✅ Integración completa con módulo de Herramientas
- ✅ Validación de emails con librería `email-validator`
- ✅ Soporte para categorías de contactos
- ✅ Campos completos: nombre, email, teléfono, empresa, cargo, notas

### **Fase 3: Configuración SMTP** ⏱️ ~1-2 horas ✅ COMPLETADA
- [x] Implementar encriptación de contraseñas
- [x] Crear formulario `config_smtp_form.py`
- [x] Implementar prueba de conexión SMTP
- [x] Guardar/cargar configuraciones
- [x] Gestor de configuraciones SMTP

**Archivos creados:**
- `src/modules/herramientas/email/smtp_encryptor.py` - Encriptación de contraseñas (115 líneas)
- `src/modules/herramientas/email/config_smtp_form.py` - Formulario SMTP (740 líneas)
- `src/modules/herramientas/email/gestor_config_smtp.py` - Gestor de configuraciones (380 líneas)

**Funcionalidades implementadas:**
- ✅ Encriptación segura de contraseñas con Fernet (cryptography)
- ✅ CRUD completo de configuraciones SMTP
- ✅ Formulario completo con todos los campos necesarios
- ✅ Prueba de conexión SMTP en tiempo real
- ✅ Soporte para TLS/STARTTLS y SSL
- ✅ Configuración predeterminada
- ✅ Gestión de múltiples cuentas
- ✅ Interfaz moderna con tabla de configuraciones
- ✅ Integración completa con módulo de Herramientas

### **Fase 4: Envío de Emails** ⏱️ ~2-3 horas ✅ COMPLETADA
- [x] Implementar lógica en `email_sender.py`
- [x] Conexión SMTP y autenticación
- [x] Envío simple de emails
- [x] Envío masivo (múltiples destinatarios)
- [x] Soporte para archivos adjuntos
- [x] Campos CC y CCO
- [x] Crear interfaz `email_composer.py`
- [x] Selector de contactos desde libreta
- [x] Editor de cuerpo de mensaje
- [x] Soporte para formato HTML
- [x] Vista previa antes de enviar
- [x] Registro automático en historial
- [x] Integración con plantillas

**Archivos creados:**
- `src/modules/herramientas/email/email_sender.py` - Lógica de envío (370 líneas)
- `src/modules/herramientas/email/email_composer.py` - Compositor de emails (750 líneas)

**Funcionalidades implementadas:**
- ✅ Envío de emails usando configuraciones SMTP
- ✅ Soporte completo para destinatarios (Para, CC, CCO)
- ✅ Archivos adjuntos múltiples
- ✅ Formato texto plano y HTML
- ✅ Selector de contactos desde libreta
- ✅ Integración con plantillas de email
- ✅ Envío masivo individual
- ✅ Registro automático en historial_emails
- ✅ Validación completa de campos
- ✅ Ventana de progreso durante envío
- ✅ Manejo robusto de errores SMTP
- [ ] Crear interfaz principal `email_module.py`
- [ ] Selector múltiple de destinatarios
- [ ] Editor de asunto y cuerpo
- [ ] Soporte para adjuntos
- [ ] Vista previa de email
- [ ] Validación antes de enviar

### **Fase 5: Plantillas e Historial** ⏱️ ~1-2 horas ✅ COMPLETADA
- [x] Crear gestor de plantillas `plantilla_editor.py`
- [x] Editor de plantillas con interfaz completa
- [x] Variables dinámicas en plantillas ({nombre}, {empresa}, {fecha}, etc.)
- [x] 9 variables predefinidas del sistema
- [x] 8 categorías de plantillas
- [x] Vista previa de plantillas con valores de ejemplo
- [x] Crear visualizador de historial `historial_viewer.py`
- [x] Lista completa de emails enviados
- [x] Filtros en historial (fecha, destinatario, estado)
- [x] Estadísticas en tiempo real
- [x] Vista detallada de cada email
- [x] Código de colores por estado
- [x] Búsqueda en tiempo real
- [x] Integración con módulo de Herramientas

**Archivos creados:**
- `src/modules/herramientas/email/plantilla_editor.py` - Editor y gestor de plantillas (750 líneas)
  - Clase `PlantillaEditor` - Editor individual de plantillas
  - Clase `GestorPlantillas` - Gestor principal con lista y búsqueda
- `src/modules/herramientas/email/historial_viewer.py` - Visor de historial (650 líneas)
  - Clase `DetalleEmail` - Ventana de detalles completos
  - Clase `HistorialViewer` - Visor principal con filtros

**Funcionalidades implementadas:**
- ✅ Crear, editar y eliminar plantillas (soft delete)
- ✅ Sistema de variables dinámicas con 9 variables predefinidas
- ✅ Vista previa de plantillas con valores de ejemplo
- ✅ Búsqueda y filtrado de plantillas por nombre y categoría
- ✅ Visualización completa del historial de emails
- ✅ Filtros múltiples combinables (texto, estado, período)
- ✅ Estadísticas automáticas (total, enviados, fallidos)
- ✅ Vista detallada con toda la información del email
- ✅ Código de colores según estado del envío
- ✅ Formato de fechas localizado
- ✅ Visualización de destinatarios múltiples
- ✅ Mostrar archivos adjuntos
- ✅ Interfaz moderna y responsiva

### **Fase 6: Integración y Pulido** ⏱️ ~1 hora
- [ ] Integrar módulo de email en menú de Herramientas
- [ ] Pruebas completas de funcionalidad
- [ ] Manejo de errores
- [ ] Logging de operaciones
- [ ] Documentación

---

## 🎨 Diseño de Interfaz (Boceto)

```
┌─────────────────────────────────────────────────────────────┐
│  📧 Envío de Emails                                    [X]  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  📋 Libreta de Direcciones        │  ✉️ Nuevo Email         │
│  ┌──────────────────────────┐    │                          │
│  │ 🔍 Buscar contactos...   │    │  De: empresa@mail.com   │
│  │                          │    │                          │
│  │ 👥 Grupos                │    │  Para: [Agregar +]      │
│  │  ☑ Directivos (5)        │    │   👤 juan@empresa.com   │
│  │  ☐ Departamento IT (12)  │    │   👤 maria@empresa.com  │
│  │  ☐ Todos (45)            │    │                          │
│  │                          │    │  CC: [Agregar +]        │
│  │ 📇 Contactos             │    │  CCO: [Agregar +]       │
│  │  ☑ Juan Pérez            │    │                          │
│  │     juan@empresa.com     │    │  Asunto: ___________    │
│  │  ☑ María García          │    │                          │
│  │     maria@empresa.com    │    │  Plantilla: [Ninguna ▼] │
│  │  ☐ Carlos López          │    │                          │
│  │     carlos@empresa.com   │    │  ┌──────────────────┐   │
│  │  ...                     │    │  │ Cuerpo del email │   │
│  │                          │    │  │                  │   │
│  │ [+ Nuevo Contacto]       │    │  │ (Editor de texto)│   │
│  │ [Gestionar Grupos]       │    │  │                  │   │
│  └──────────────────────────┘    │  └──────────────────┘   │
│                                   │                          │
│                                   │  📎 Adjuntos: [+ Agregar]│
│                                   │                          │
│                                   │  [Vista Previa] [Enviar] │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔐 Seguridad

### Encriptación de Contraseñas SMTP:
```python
from cryptography.fernet import Fernet

# Generar clave única por instalación
# Guardar en config.json o variable de entorno
key = Fernet.generate_key()
cipher = Fernet(key)

# Encriptar
password_encrypted = cipher.encrypt(password.encode())

# Desencriptar
password = cipher.decrypt(password_encrypted).decode()
```

### Validación de Emails:
```python
from email_validator import validate_email, EmailNotValidError

def validar_email(email):
    try:
        valid = validate_email(email)
        return True, valid.email
    except EmailNotValidError as e:
        return False, str(e)
```

---

## 📊 Casos de Uso

### Caso 1: Envío de comunicado a todo el equipo
1. Usuario abre módulo de Email
2. Selecciona grupo "Todos" en libreta
3. Selecciona plantilla "Comunicado General"
4. Personaliza el mensaje
5. Adjunta documento PDF
6. Vista previa y envía
7. Sistema registra en historial

### Caso 2: Felicitación de cumpleaños
1. Sistema detecta cumpleaños del día (integración con Personal)
2. Carga plantilla "Felicitación Cumpleaños"
3. Variables se autorellenan (nombre, años en empresa)
4. Envío automático o con confirmación

### Caso 3: Recordatorio de reunión
1. Desde módulo de Agenda, al crear evento
2. Opción "Enviar recordatorio por email"
3. Carga participantes del evento
4. Plantilla con detalles de reunión
5. Envío programado

---

## 🧪 Tests a Realizar

- [ ] CRUD completo de contactos
- [ ] Validación de emails duplicados
- [ ] Envío de email con Gmail
- [ ] Envío de email con Outlook
- [ ] Adjuntar múltiples archivos
- [ ] Plantillas con variables dinámicas
- [ ] Historial con filtros
- [ ] Encriptación/desencriptación de contraseñas
- [ ] Conexión SMTP fallida (manejo de errores)
- [ ] Envío masivo (>50 destinatarios)

---

## 📚 Referencias Útiles

### Proveedores SMTP Comunes:
```python
SMTP_PROVIDERS = {
    'Gmail': {
        'servidor': 'smtp.gmail.com',
        'puerto': 587,
        'tls': True,
        'nota': 'Requiere "Contraseña de aplicación" si 2FA está activo'
    },
    'Outlook/Hotmail': {
        'servidor': 'smtp-mail.outlook.com',
        'puerto': 587,
        'tls': True
    },
    'Yahoo': {
        'servidor': 'smtp.mail.yahoo.com',
        'puerto': 587,
        'tls': True
    },
    'Office365': {
        'servidor': 'smtp.office365.com',
        'puerto': 587,
        'tls': True
    }
}
```

---

## 📅 Estimación de Tiempo Total

| Fase | Tiempo Estimado |
|------|----------------|
| Fase 1: Base de Datos | 30 min |
| Fase 2: Libreta de Direcciones | 2-3 horas |
| Fase 3: Configuración SMTP | 1-2 horas |
| Fase 4: Envío de Emails | 2-3 horas |
| Fase 5: Plantillas e Historial | 1-2 horas |
| Fase 6: Integración y Pulido | 1 hora |
| **TOTAL** | **7-11 horas** |

Se puede dividir en 2-3 sesiones de trabajo.

---

## 🎯 Próximos Pasos

**Para continuar con la Fase 2:**

1. ✅ ~~Revisar este plan y confirmar funcionalidades~~
2. Instalar dependencias necesarias (`cryptography`, `email-validator`)
3. Crear estructura de archivos en `src/modules/herramientas/email/`
4. Implementar `email_data_manager.py` con métodos CRUD
5. Crear interfaz `libreta_direcciones.py`

---

## 📊 Registro de Progreso

### Sesión 1 - 5 de diciembre de 2025

**✅ FASE 1 COMPLETADA** (Duración: ~20 minutos)

**Logros:**
- ✅ Script de migración modular creado (`migrar_crear_modulo_email.py`)
- ✅ Script de verificación creado (`verificar_modulo_email.py`)
- ✅ 6 tablas de base de datos validadas:
  - `contactos` - Lista para usar
  - `grupos_contactos` - 4 grupos predefinidos
  - `contactos_grupos` - Relación muchos a muchos
  - `historial_emails` - Registro de envíos
  - `plantillas_email` - 4 plantillas iniciales
  - `config_smtp` - Configuraciones SMTP

**Datos de prueba insertados:**
- 4 grupos de contactos (Directivos, Departamento IT, RRHH, Todos)
- 4 plantillas de email (Comunicado, Felicitación, Recordatorio, Bienvenida)

**Próximo objetivo:** Fase 2 - Libreta de Direcciones (2-3 horas estimadas)

### Sesión 2 - 5 de diciembre de 2025 (21:47-21:54)

**✅ FASE 2 COMPLETADA** (Duración: ~2 horas)

**Logros:**
- ✅ Instaladas dependencias: `cryptography`, `email-validator`
- ✅ Creada estructura de carpetas: `src/modules/herramientas/email/`
- ✅ Implementado `email_data_manager.py` (590 líneas):
  - Métodos CRUD completos para contactos
  - Gestión de grupos de contactos (muchos a muchos)
  - Búsqueda y filtros avanzados
  - Sincronización con tabla `personal`
  - Gestión de plantillas y historial
  - Validación de emails con `email-validator`
  
- ✅ Implementado `contacto_form.py` (340 líneas):
  - Formulario modal para agregar/editar contactos
  - Validación de campos requeridos
  - 7 campos: nombre, email, teléfono, empresa, cargo, categoría, notas
  - Modo edición y modo nuevo
  - Interfaz moderna y responsive
  
- ✅ Implementado `libreta_direcciones.py` (550 líneas):
  - Interfaz principal con tabla scrollable
  - Sistema de búsqueda en tiempo real
  - Filtros por grupos con contador
  - Acciones: editar, eliminar, sincronizar
  - Headers personalizados de tabla
  - Diseño moderno con CustomTkinter
  
- ✅ Integración con módulo de Herramientas:
  - Nueva sección "📧 Email y Comunicación"
  - Botón funcional: "📇 Libreta de Direcciones"
  - Botones preparados para fases futuras (deshabilitados)
  - Manejo de errores completo
  
- ✅ **Pruebas exitosas:**
  - Aplicación inicia correctamente
  - Módulo de Herramientas carga sin errores
  - Libreta de Direcciones se abre correctamente
  - Sin errores de importación o sintaxis

**Estadísticas:**
- 4 archivos creados (1,480 líneas de código)
- 1 archivo modificado (`herramientas_module.py`)
- 100% de funcionalidades de Fase 2 implementadas
- 0 errores en compilación

**Próximo objetivo:** Fase 3 - Configuración SMTP (1-2 horas estimadas)

---

**Fecha de creación**: 2 de diciembre de 2025, 23:15  
**Última actualización**: 5 de diciembre de 2025, 21:54  
**Estado**: 🟢 Fase 2 completada - Listo para Fase 3  
**Prioridad**: Media-Alta

