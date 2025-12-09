# 📇 Libreta de Direcciones - Guía de Uso Rápido

## ✅ Estado: COMPLETADO Y FUNCIONANDO

---

## 🚀 Cómo Acceder

1. Abrir **MiCurro v2.0**
2. Click en el menú **"🔧 Herramientas"**
3. En la sección **"📧 Email y Comunicación"**
4. Click en **"📇 Libreta de Direcciones"**

---

## 🎯 Funcionalidades Disponibles

### ➕ Agregar Contacto
- Click en **"➕ Nuevo Contacto"**
- Llenar formulario:
  - **Nombre*** (requerido)
  - **Email*** (requerido, con validación)
  - Teléfono
  - Empresa
  - Cargo
  - Categoría (Cliente, Proveedor, Empleado, etc.)
  - Notas
- Click en **"Guardar"**

### ✏️ Editar Contacto
- Click en el botón **✏️** junto al contacto
- Modificar campos deseados
- Click en **"Actualizar"**

### 🗑️ Eliminar Contacto
- Click en el botón **🗑️** junto al contacto
- Confirmar eliminación
- ⚠️ Nota: Es eliminación suave (se marca como inactivo, no se borra de BD)

### 🔍 Buscar Contactos
- Escribir en el campo de búsqueda
- La búsqueda es en tiempo real
- Busca en: nombre, email y empresa
- Click en **"Limpiar"** para restablecer

### 👥 Filtrar por Grupos
- Click en cualquier grupo del panel izquierdo:
  - 📋 Todos los contactos
  - ⚫ Directivos
  - ⚫ Departamento IT
  - ⚫ Recursos Humanos
  - ⚫ Todos
- El contador muestra cuántos contactos hay en cada grupo

### 🔄 Sincronizar Empleados
- Click en **"🔄 Sincronizar Empleados"**
- Importa automáticamente empleados de la tabla Personal
- Solo agrega empleados que aún no estén en la libreta
- Requiere que el empleado tenga email válido

---

## 📊 Grupos Predefinidos

La libreta viene con 4 grupos iniciales:

| Grupo | Color | Descripción |
|-------|-------|-------------|
| **Directivos** | 🔴 Rojo | Personal directivo de la empresa |
| **Departamento IT** | 🔵 Azul | Equipo de tecnología |
| **Recursos Humanos** | 🟢 Verde | Equipo de RRHH |
| **Todos** | ⚪ Gris | Todos los contactos |

---

## 🎨 Categorías Disponibles

Al crear/editar un contacto, puedes elegir entre:
- Cliente
- Proveedor
- Empleado
- Candidato
- Socio
- Contacto Personal
- Otro

---

## 💡 Consejos de Uso

### ✅ Mejores Prácticas
1. **Usa nombres completos** - Facilita la búsqueda
2. **Verifica los emails** - El sistema valida pero es mejor prevenir
3. **Agrega notas** - Información útil para recordar detalles
4. **Categoriza correctamente** - Ayuda a organizar y filtrar
5. **Sincroniza regularmente** - Mantén actualizada la lista con empleados

### ⚠️ Limitaciones Actuales
- El gestor avanzado de grupos estará en fase futura
- No se pueden crear nuevos grupos desde la interfaz (solo desde BD)
- No se pueden agregar contactos a grupos desde la interfaz (próximamente)

---

## 🔧 Campos de la Tabla

| Campo | Tipo | Descripción |
|-------|------|-------------|
| **id** | INTEGER | Identificador único |
| **nombre** | TEXT | Nombre completo del contacto |
| **email** | TEXT | Email (único, validado) |
| **telefono** | TEXT | Número de teléfono |
| **empresa** | TEXT | Empresa donde trabaja |
| **cargo** | TEXT | Puesto o cargo |
| **categoria** | TEXT | Categoría del contacto |
| **empleado_id** | INTEGER | ID del empleado (si aplica) |
| **notas** | TEXT | Notas adicionales |
| **activo** | INTEGER | 1=activo, 0=inactivo |
| **created_at** | TIMESTAMP | Fecha de creación |
| **updated_at** | TIMESTAMP | Última actualización |

---

## 🐛 Solución de Problemas

### Error: "Email inválido"
- Verifica el formato: usuario@dominio.com
- No uses espacios en blanco
- Asegúrate que tenga @ y un dominio válido

### Error: "El email ya existe"
- Ese email ya está registrado en la libreta
- Usa el buscador para encontrarlo
- Edita el contacto existente en lugar de crear uno nuevo

### No se pueden ver los contactos
- Verifica que existan contactos en la BD
- Intenta sincronizar empleados primero
- Limpia los filtros de búsqueda

### La búsqueda no funciona
- Asegúrate de tener contactos cargados
- Verifica que no haya un grupo seleccionado que limite resultados
- Intenta limpiar la búsqueda y volver a escribir

---

## 📚 Archivos Relacionados

- **Gestor de Datos**: `src/modules/herramientas/email/email_data_manager.py`
- **Interfaz Principal**: `src/modules/herramientas/email/libreta_direcciones.py`
- **Formulario**: `src/modules/herramientas/email/contacto_form.py`
- **Base de Datos**: `data/db/micurro.db` (tabla: `contactos`)

---

## 🔮 Próximamente (Fases Futuras)

- ⏳ Gestor avanzado de grupos
- ⏳ Asignar contactos a grupos desde interfaz
- ⏳ Enviar emails directamente desde la libreta
- ⏳ Exportar contactos a CSV/Excel
- ⏳ Importar contactos desde archivos
- ⏳ Ver historial de emails enviados a cada contacto
- ⏳ Campos personalizados
- ⏳ Etiquetas y tags
- ⏳ Fotografías de contactos

---

## 📞 Soporte

Si encuentras algún problema:
1. Revisa los logs: `logs/micurro.log`
2. Verifica la base de datos con: `python check_schema.py`
3. Verifica el módulo con: `python verificar_modulo_email.py`

---

**Versión**: 1.0 (Fase 2 completada)  
**Fecha**: 5 de diciembre de 2025  
**Estado**: ✅ Completamente funcional

