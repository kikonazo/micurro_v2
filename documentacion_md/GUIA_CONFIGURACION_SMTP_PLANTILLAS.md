# 📧 Guía Completa: Configuración SMTP y Plantillas

## 🎯 Objetivo

Configurar servidores SMTP para enviar emails y crear plantillas reutilizables.

---

## 📋 Parte 1: Configurar SMTP

### 🔐 Paso 1: Obtener Credenciales

#### Para Gmail:

1. **Activar verificación en 2 pasos**:
   - Ve a: https://myaccount.google.com/security
   - Activa "Verificación en 2 pasos"

2. **Crear App Password**:
   - Ve a: https://myaccount.google.com/apppasswords
   - Selecciona "Correo" y "Otro dispositivo personalizado"
   - Escribe "MiCurro"
   - Copia la contraseña generada (16 caracteres)

#### Para Outlook/Hotmail/Office 365:

⚠️ **IMPORTANTE**: Outlook tiene requisitos especiales:

**Opción 1: Cuenta Personal (Outlook.com/Hotmail.com)**
1. Ve a: https://account.microsoft.com/security
2. Habilita "Verificación en dos pasos"
3. Ve a "Opciones de seguridad avanzadas"
4. Busca "Contraseñas de aplicación"
5. Genera una nueva contraseña de aplicación
6. Copia los 16 caracteres generados

**Opción 2: Cuenta Empresarial (Office 365)**
1. **Verifica con tu administrador** que SMTP esté habilitado
2. Usa tu contraseña normal de Office 365
3. Si falla, tu empresa puede tener deshabilitado SMTP
4. Alternativa: Usa autenticación moderna OAuth2 (no soportado aún)

**Configuración recomendada:**
- Servidor: `smtp.office365.com`
- Puerto: `587`
- Seguridad: TLS/STARTTLS
- Usuario: tu_email_completo@outlook.com (o @empresa.com)
- Contraseña: App Password o contraseña normal

#### Para otros proveedores:

- Consulta la documentación de tu proveedor
- Generalmente requieren App Password o autenticación específica

---

### ⚙️ Paso 2: Configurar en MiCurro

1. **Abrir MiCurro v2.0**

2. **Ir a Herramientas**:
   ```
   Menú Principal → 🔧 Herramientas
   ```

3. **Abrir Configuración SMTP**:
   ```
   Sección "📧 Email y Comunicación" → ⚙️ Config. SMTP
   ```

4. **Click en "➕ Nueva Configuración"**

---

### 📝 Paso 3: Llenar el Formulario

#### Sección: Identificación

**Nombre de configuración:** *
```
Gmail Empresa
```
(Usa un nombre descriptivo)

---

#### Sección: Servidor SMTP

**Servidor SMTP:** *
```
Para Gmail:     smtp.gmail.com
Para Outlook:   smtp.office365.com
Para Yahoo:     smtp.mail.yahoo.com
Para SMTP2GO:   mail.smtp2go.com
```

**Puerto:** *
```
587   (para TLS/STARTTLS) ← Recomendado
465   (para SSL directo)
25    (sin encriptación, no recomendado)
```

**Seguridad:**
- ✅ Usar TLS/STARTTLS (recomendado para puerto 587)
- ☐ Usar SSL/TLS directo (para puerto 465)

---

#### Sección: Autenticación

**Usuario / Email:** *
```
tucuenta@gmail.com
```

**Contraseña:** *
```
[Pegar aquí la App Password de 16 caracteres]
Ejemplo: abcd efgh ijkl mnop
```

💡 **Importante**: 
- Para Gmail: DEBE ser App Password, no tu contraseña normal
- Click en 👁️ para ver la contraseña mientras la escribes

---

#### Sección: Información del Remitente

**Email remitente:**
```
(Opcional, si está vacío usa el usuario)
info@tuempresa.com
```

**Nombre del remitente:**
```
Empresa S.L.
o
Juan Pérez - Departamento IT
```

**Firma de email:**
```
--
Empresa S.L.
Departamento de IT
Tel: +34 900 123 456
www.tuempresa.com
```

---

#### Opciones

☐ **Marcar como configuración predeterminada**
(Marca esto si quieres que sea la configuración por defecto)

---

### 🔍 Paso 4: Probar Conexión

1. **Click en "🔍 Probar Conexión"**
   - Espera unos segundos
   - Si funciona verás: ✅ "Conexión Exitosa"
   - Si falla, revisa los datos

2. **Errores comunes**:

   **❌ Error de autenticación:**
   - Gmail: Verifica que uses App Password
   - Outlook: Verifica usuario y contraseña
   - Solución: Regenera la App Password

   **❌ Servidor no encontrado:**
   - Verifica el nombre del servidor
   - Verifica tu conexión a internet

   **❌ Timeout:**
   - Verifica el puerto (587 para TLS)
   - Intenta con puerto 465 y SSL

---

### ✅ Paso 5: Guardar

1. **Click en "✅ Guardar"**
2. Verás el mensaje: "Configuración 'Gmail Empresa' agregada exitosamente"
3. La configuración aparecerá en la lista

---

## 📄 Parte 2: Crear Plantillas de Email

### 🎨 Paso 1: Acceder a la Base de Datos

Las plantillas se gestionan directamente en la base de datos. Voy a mostrarte cómo:

#### Opción A: Con Python (Recomendado)

Crea un archivo `agregar_plantilla.py`:

```python
import sqlite3

# Conectar a la base de datos
conn = sqlite3.connect('data/db/micurro.db')
cursor = conn.cursor()

# Insertar plantilla
cursor.execute("""
    INSERT INTO plantillas_email (nombre, asunto, cuerpo, categoria, variables)
    VALUES (?, ?, ?, ?, ?)
""", (
    'Bienvenida Nuevo Empleado',
    'Bienvenido a {{empresa}}',
    '''Estimado/a {{nombre}},

¡Bienvenido/a a {{empresa}}!

Estamos muy contentos de tenerte en nuestro equipo. Tu primer día será el {{fecha_inicio}}.

Información importante:
- Horario: {{horario}}
- Ubicación: {{ubicacion}}
- Contacto: {{contacto_rrhh}}

Si tienes alguna pregunta, no dudes en contactarnos.

¡Te esperamos!

Saludos cordiales,
Equipo de Recursos Humanos''',
    'comunicado',
    '["nombre", "empresa", "fecha_inicio", "horario", "ubicacion", "contacto_rrhh"]'
))

conn.commit()
conn.close()

print("✅ Plantilla agregada exitosamente")
```

Ejecutar:
```bash
cd D:\micurro_v2
python agregar_plantilla.py
```

---

#### Opción B: Con SQL Directo

Usa un cliente SQLite (DB Browser for SQLite) y ejecuta:

```sql
INSERT INTO plantillas_email (nombre, asunto, cuerpo, categoria, variables, activo)
VALUES (
    'Reunión Semanal',
    'Reunión semanal - {{fecha}}',
    'Estimado equipo,

Les recuerdo que tenemos reunión el {{fecha}} a las {{hora}}.

Temas a tratar:
- {{tema1}}
- {{tema2}}
- {{tema3}}

Ubicación: {{ubicacion}}

Saludos,
{{remitente}}',
    'recordatorio',
    '["fecha", "hora", "tema1", "tema2", "tema3", "ubicacion", "remitente"]',
    1
);
```

---

### 🎯 Paso 2: Usar Variables en Plantillas

Las variables usan el formato: `{{nombre_variable}}`

#### Variables Comunes:

- `{{nombre}}` - Nombre de la persona
- `{{empresa}}` - Nombre de la empresa
- `{{fecha}}` - Fecha
- `{{hora}}` - Hora
- `{{puesto}}` - Puesto de trabajo
- `{{departamento}}` - Departamento
- `{{email}}` - Email
- `{{telefono}}` - Teléfono

#### Ejemplo de Plantilla Completa:

```
Asunto: Felicitaciones - Aniversario en {{empresa}}

Cuerpo:
Estimado/a {{nombre}},

¡Felicidades por cumplir {{años}} años en {{empresa}}!

Agradecemos tu dedicación y compromiso con el equipo de {{departamento}}.

Como reconocimiento, hemos preparado un pequeño obsequio que podrás recoger 
en Recursos Humanos el {{fecha_evento}}.

¡Muchas felicidades!

Saludos cordiales,
{{remitente}}
{{puesto_remitente}}
```

---

### 📝 Paso 3: Usar Plantillas al Enviar

1. **Abrir compositor**:
   ```
   Herramientas → ✉️ Enviar Email
   ```

2. **Seleccionar plantilla**:
   - En el campo "Plantilla" selecciona la que creaste
   - El asunto y cuerpo se cargarán automáticamente

3. **Reemplazar variables**:
   ```
   Antes:  Estimado/a {{nombre}},
   Después: Estimado/a Juan Pérez,
   ```

4. **Enviar normalmente**

---

## 📚 Plantillas Pre-definidas Disponibles

Tu sistema ya incluye 4 plantillas:

### 1. Comunicado General
```
Categoría: comunicado
Variables: empresa, asunto, departamento, remitente
Uso: Comunicados oficiales de la empresa
```

### 2. Felicitación Cumpleaños
```
Categoría: felicitacion
Variables: nombre, empresa, fecha, departamento, remitente
Uso: Felicitar empleados en su cumpleaños
```

### 3. Recordatorio Reunión
```
Categoría: recordatorio
Variables: nombre, fecha, hora, lugar, agenda, remitente
Uso: Recordar reuniones importantes
```

### 4. Notificación Sistema
```
Categoría: notificacion
Variables: sistema, descripcion, fecha, estado, contacto
Uso: Notificaciones técnicas o del sistema
```

---

## 🎨 Ejemplos de Configuración Completos

### Ejemplo 1: Gmail Empresa

```
Nombre: Gmail Empresa
Servidor: smtp.gmail.com
Puerto: 587
✅ TLS/STARTTLS
Usuario: info@miempresa.com
Contraseña: [App Password 16 chars]
Email remitente: info@miempresa.com
Nombre remitente: Mi Empresa S.L.
Firma:
--
Mi Empresa S.L.
Departamento de IT
Tel: +34 900 123 456
info@miempresa.com
www.miempresa.com

⭐ Predeterminada
```

---

### Ejemplo 2: Outlook Personal

```
Nombre: Outlook Personal
Servidor: smtp.office365.com
Puerto: 587
✅ TLS/STARTTLS
Usuario: nombre@outlook.com (email completo)
Contraseña: [App Password de 16 caracteres]
Email remitente: nombre@outlook.com
Nombre remitente: Nombre Apellido
Firma:
Saludos cordiales,
Nombre Apellido
```

⚠️ **Notas importantes para Outlook:**
- SIEMPRE usa el email completo como usuario
- Si usas @hotmail.com, el servidor es el mismo: smtp.office365.com
- Si tienes verificación en 2 pasos, DEBES usar App Password
- Si no funciona con puerto 587, prueba puerto 25

---

### Ejemplo 3: Outlook Empresarial (Office 365)

```
Nombre: Office 365 Empresa
Servidor: smtp.office365.com
Puerto: 587
✅ TLS/STARTTLS
Usuario: nombre@tuempresa.com (email completo)
Contraseña: [Contraseña de Office 365]
Email remitente: nombre@tuempresa.com
Nombre remitente: Nombre Apellido - Departamento
Firma:
--
Nombre Apellido
Departamento
Empresa S.L.
```

⚠️ **Importante para Office 365:**
- Verifica con IT que SMTP esté habilitado
- Algunas empresas bloquean SMTP por seguridad
- Puede requerir autenticación moderna (OAuth2)

---

## 🔧 Solución de Problemas

### Error: "Error de autenticación"

**Gmail:**
1. Verifica que tengas verificación en 2 pasos activada
2. Genera una nueva App Password
3. Copia EXACTAMENTE los 16 caracteres (sin espacios extra)
4. Prueba de nuevo

**Outlook:**
1. Verifica tu contraseña
2. Asegúrate que la cuenta esté activa
3. Intenta con autenticación moderna

---

### ⚠️ Problemas Específicos de Outlook

#### Error: "Error de autenticación" con Outlook

**Solución 1: Usa App Password (Cuentas Personales)**
```
1. Ve a: https://account.microsoft.com/security
2. Click en "Opciones de seguridad avanzadas"
3. En "Contraseñas de aplicación", click "Crear una nueva contraseña de aplicación"
4. Copia la contraseña generada (16 caracteres sin espacios)
5. Úsala en lugar de tu contraseña normal
```

**Solución 2: Habilita "Permitir aplicaciones menos seguras"**
```
1. Ve a: https://account.microsoft.com/security
2. Busca "Aplicaciones menos seguras" o "SMTP"
3. Habilita el acceso SMTP
```

**Solución 3: Verifica el formato del usuario**
```
❌ INCORRECTO: nombre
❌ INCORRECTO: nombre@
✅ CORRECTO: nombre@outlook.com
✅ CORRECTO: nombre@hotmail.com
```

**Solución 4: Prueba diferentes puertos**
```
Puerto 587 (TLS) ← Prueba primero
Puerto 25 (TLS)  ← Si 587 falla
Puerto 465 (SSL) ← Última opción
```

#### Error: "Outlook bloqueado por política empresarial"

Si usas Office 365 empresarial:
```
1. Contacta a tu administrador de IT
2. Solicita que habiliten SMTP para tu cuenta
3. Alternativa: Usa una cuenta personal de Outlook/Gmail
4. Verifica si tu empresa tiene restricciones de seguridad
```

#### Error: "Timeout" o "No se puede conectar"

```
1. Verifica tu conexión a internet
2. Intenta desde otra red (puede estar bloqueado)
3. Desactiva temporalmente antivirus/firewall para probar
4. Prueba con puerto 25 en lugar de 587
5. Verifica que Outlook.com esté funcionando (status.office.com)
```

#### El email se envía pero llega a spam

```
1. Agrega un nombre de remitente profesional
2. Incluye una firma válida
3. No uses palabras como "promoción", "gratis", etc.
4. Pide a los destinatarios que te agreguen a contactos
5. Verifica que el email remitente sea válido
```

---

### Error: "No se pudo resolver el servidor"

1. Verifica el nombre del servidor:
   - Gmail: `smtp.gmail.com`
   - Outlook: `smtp.office365.com`
2. Verifica tu conexión a internet
3. Intenta hacer ping al servidor

---

### Error: "Timeout"

1. Cambia el puerto:
   - De 587 (TLS) a 465 (SSL)
2. Verifica tu firewall
3. Verifica que tu antivirus no bloquee

---

### El email se envía pero no llega

1. **Revisa spam/correo no deseado**
2. **Verifica el remitente**:
   - Usa un email válido
   - Agrega un nombre de remitente
3. **Verifica la firma**:
   - No uses caracteres especiales raros

---

## 📊 Script Completo: Agregar Múltiples Plantillas

Guarda este archivo como `crear_plantillas.py`:

```python
import sqlite3

plantillas = [
    {
        'nombre': 'Bienvenida Empleado',
        'asunto': '¡Bienvenido a {{empresa}}!',
        'cuerpo': '''Estimado/a {{nombre}},

¡Te damos la bienvenida a {{empresa}}!

Información de inicio:
- Fecha: {{fecha_inicio}}
- Horario: {{horario}}
- Ubicación: {{ubicacion}}
- Contacto RRHH: {{contacto}}

¡Esperamos que disfrutes tu tiempo con nosotros!

Saludos,
Equipo de Recursos Humanos''',
        'categoria': 'comunicado'
    },
    {
        'nombre': 'Recordatorio Vacaciones',
        'asunto': 'Solicitud de vacaciones - {{fecha}}',
        'cuerpo': '''Hola {{nombre}},

Te recordamos que has solicitado vacaciones para:

Período: {{fecha_inicio}} - {{fecha_fin}}
Días: {{dias}}

Estado: {{estado}}

Si necesitas hacer cambios, contacta con RRHH.

Saludos,
{{remitente}}''',
        'categoria': 'recordatorio'
    },
    {
        'nombre': 'Felicitación Aniversario',
        'asunto': '¡{{años}} años en {{empresa}}!',
        'cuerpo': '''Querido/a {{nombre}},

¡Felicidades por cumplir {{años}} años con nosotros!

Tu dedicación y compromiso han sido fundamentales.

Como reconocimiento, tienes:
- Bono especial: {{bono}}
- Día libre adicional

¡Muchas gracias por ser parte de {{empresa}}!

Saludos,
{{remitente}}''',
        'categoria': 'felicitacion'
    },
    {
        'nombre': 'Evaluación Desempeño',
        'asunto': 'Evaluación de desempeño - {{periodo}}',
        'cuerpo': '''Estimado/a {{nombre}},

Es momento de tu evaluación de desempeño del período {{periodo}}.

Fecha de evaluación: {{fecha}}
Hora: {{hora}}
Lugar: {{lugar}}
Evaluador: {{evaluador}}

Por favor, prepara:
- Autoevaluación
- Objetivos cumplidos
- Propuestas de mejora

Saludos,
Departamento de RRHH''',
        'categoria': 'comunicado'
    },
    {
        'nombre': 'Cambio de Horario',
        'asunto': 'Notificación: Cambio de horario',
        'cuerpo': '''Hola {{nombre}},

Te informamos sobre un cambio en tu horario de trabajo:

Anterior: {{horario_anterior}}
Nuevo: {{horario_nuevo}}
Fecha de inicio: {{fecha_inicio}}
Motivo: {{motivo}}

Si tienes dudas, contacta con tu supervisor.

Saludos,
{{remitente}}''',
        'categoria': 'notificacion'
    }
]

# Conectar a BD
conn = sqlite3.connect('data/db/micurro.db')
cursor = conn.cursor()

# Insertar plantillas
for p in plantillas:
    cursor.execute("""
        INSERT INTO plantillas_email (nombre, asunto, cuerpo, categoria, activo)
        VALUES (?, ?, ?, ?, 1)
    """, (p['nombre'], p['asunto'], p['cuerpo'], p['categoria']))
    print(f"✅ Plantilla '{p['nombre']}' agregada")

conn.commit()
conn.close()

print(f"\n🎉 {len(plantillas)} plantillas agregadas exitosamente!")
```

Ejecutar:
```bash
cd D:\micurro_v2
python crear_plantillas.py
```

---

## ✅ Checklist de Configuración

### SMTP
- [ ] Obtener App Password (Gmail) o credenciales
- [ ] Abrir Config. SMTP en MiCurro
- [ ] Llenar formulario completo
- [ ] Probar conexión (debe ser exitosa)
- [ ] Guardar configuración
- [ ] Marcar como predeterminada

### Plantillas
- [ ] Decidir qué plantillas necesitas
- [ ] Crear script con plantillas
- [ ] Ejecutar script
- [ ] Verificar en el compositor que aparecen
- [ ] Probar cada plantilla

---

## 🎯 Próximos Pasos

Una vez configurado:

1. **Prueba enviando un email de prueba**:
   ```
   Herramientas → ✉️ Enviar Email
   Para: tu_email@gmail.com
   Asunto: Prueba
   Mensaje: Este es un email de prueba
   → Enviar
   ```

2. **Prueba con una plantilla**:
   ```
   Selecciona plantilla
   Reemplaza variables
   Envía a ti mismo
   ```

3. **Configura múltiples cuentas** si necesitas:
   - Una para notificaciones
   - Una para RRHH
   - Una personal

---

## 📞 Ayuda Adicional

Si tienes problemas:

1. **Revisa logs**: `logs/micurro.log`
2. **Verifica la base de datos**: `data/db/micurro.db`
3. **Prueba desde Gmail/Outlook web** para verificar credenciales

---

## 🎉 ¡Listo!

Siguiendo esta guía deberías tener:
- ✅ SMTP configurado y funcionando
- ✅ Plantillas creadas y disponibles
- ✅ Sistema de email completamente operativo

¡Ahora puedes enviar emails profesionales desde MiCurro! 🚀

---

**Última actualización**: 5 de diciembre de 2025  
**Versión**: 1.0

