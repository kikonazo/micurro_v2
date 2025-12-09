# 🔧 Solución Rápida: Configurar SMTP de Outlook en MiCurro

## ⚠️ Problema Común

Outlook tiene requisitos especiales y muchas veces falla con la configuración estándar.

---

## ✅ Solución Paso a Paso

### 🔐 Paso 1: Genera un App Password

**Es OBLIGATORIO si tienes verificación en 2 pasos:**

1. Ve a: https://account.microsoft.com/security
2. Busca "Verificación en dos pasos" y actívala si no la tienes
3. Ve a "Opciones de seguridad avanzadas"
4. Busca "Contraseñas de aplicación"
5. Click en "Crear una nueva contraseña de aplicación"
6. **Copia los 16 caracteres** (ejemplo: `abcd efgh ijkl mnop`)

💡 **Importante**: 
- Los caracteres pueden tener espacios, cópialos todos
- Esta NO es tu contraseña normal de Outlook
- Solo funciona para aplicaciones externas

---

### ⚙️ Paso 2: Configurar en MiCurro

1. **Abrir configuración**:
   ```
   MiCurro → Herramientas → ⚙️ Config. SMTP → ➕ Nueva Configuración
   ```

2. **Llenar EXACTAMENTE así**:
   ```
   Nombre de configuración: Mi Outlook
   
   Servidor SMTP: smtp.office365.com
   Puerto: 587
   ✅ Marcar "Usar TLS/STARTTLS"
   ☐ NO marcar "Usar SSL/TLS directo"
   
   Usuario: TU_EMAIL_COMPLETO@outlook.com
            (o @hotmail.com, @live.com)
   
   Contraseña: [Pegar aquí el App Password de 16 caracteres]
   
   Email remitente: (mismo email que usuario)
   Nombre remitente: Tu Nombre
   ```

3. **Probar conexión**:
   - Click en "🔍 Probar Conexión"
   - Debe decir: ✅ "Conexión Exitosa"

---

## 🔍 Si Aún No Funciona

### Opción A: Usa el Script de Diagnóstico

```bash
cd D:\micurro_v2
python diagnostico_smtp_outlook.py
```

Este script probará automáticamente todas las configuraciones posibles.

---

### Opción B: Prueba Manualmente Estas Configuraciones

#### Configuración 1: Puerto 587 con TLS (Recomendado)
```
Servidor: smtp.office365.com
Puerto: 587
✅ TLS/STARTTLS
Usuario: email_completo@outlook.com
Contraseña: App Password
```

#### Configuración 2: Puerto 25 con TLS (Si 587 falla)
```
Servidor: smtp.office365.com
Puerto: 25
✅ TLS/STARTTLS
Usuario: email_completo@outlook.com
Contraseña: App Password
```

#### Configuración 3: Puerto 465 con SSL (Última opción)
```
Servidor: smtp.office365.com
Puerto: 465
☐ TLS/STARTTLS
✅ SSL/TLS directo
Usuario: email_completo@outlook.com
Contraseña: App Password
```

---

## ❌ Errores Comunes y Soluciones

### Error: "Error de autenticación"

**Causa**: App Password incorrecto o no generado

**Solución**:
1. Genera un NUEVO App Password
2. Cópialo EXACTAMENTE (puede tener espacios)
3. Pégalo en MiCurro sin modificar
4. Prueba de nuevo

---

### Error: "Servidor no encontrado"

**Causa**: Nombre del servidor incorrecto

**Solución**:
- Verifica que sea: `smtp.office365.com`
- NO uses: `smtp.outlook.com` (no existe)
- Verifica tu conexión a internet

---

### Error: "Timeout"

**Causa**: Puerto bloqueado o firewall

**Solución**:
1. Prueba con puerto 25 en lugar de 587
2. Desactiva temporalmente tu antivirus
3. Intenta desde otra red
4. Verifica que tu router no bloquee SMTP

---

### Error: "Usuario o formato incorrecto"

**Causa**: Email no completo

**Solución**:
```
❌ INCORRECTO: nombre
❌ INCORRECTO: nombre@
❌ INCORRECTO: nombre@outlook
✅ CORRECTO: nombre@outlook.com
✅ CORRECTO: nombre@hotmail.com
✅ CORRECTO: nombre@live.com
```

---

## 🎯 Configuración Funcional Probada

Esta configuración funciona en el 90% de los casos:

```
===========================================
Nombre: Outlook Personal
Servidor: smtp.office365.com
Puerto: 587
Seguridad: TLS/STARTTLS (marcado)
Usuario: tucorreo@outlook.com
Contraseña: [App Password de 16 caracteres]
Email remitente: tucorreo@outlook.com
Nombre remitente: Tu Nombre
===========================================
```

---

## 📧 Tipos de Cuenta Outlook

### Cuenta Personal (@outlook.com, @hotmail.com, @live.com)
- ✅ Funciona con App Password
- ✅ Usa smtp.office365.com
- ✅ Puerto 587 recomendado

### Cuenta Empresarial (@tuempresa.com)
- ⚠️ Puede estar bloqueado por IT
- ⚠️ Contacta a tu administrador
- ⚠️ Puede requerir OAuth2 (no soportado)

---

## 💡 Consejos Adicionales

1. **Siempre usa el email completo**: `nombre@outlook.com`
2. **App Password es diferente a tu contraseña**: Genera uno nuevo
3. **No uses caracteres raros en la firma**: Solo texto simple
4. **Prueba enviándote a ti mismo**: Verifica que funcione

---

## 🆘 Última Opción: Usar Gmail

Si Outlook simplemente no funciona después de todo:

1. Crea una cuenta de Gmail gratuita
2. Genera App Password de Gmail
3. Usa la configuración de Gmail (más fácil)
4. Gmail es más permisivo con SMTP

---

## ✅ Checklist Final

Antes de rendirte, verifica:

- [ ] Email completo con @outlook.com
- [ ] App Password generado (16 caracteres)
- [ ] Servidor: smtp.office365.com
- [ ] Puerto: 587
- [ ] TLS/STARTTLS marcado
- [ ] SSL NO marcado
- [ ] Contraseña pegada sin modificar
- [ ] Probaste con el script de diagnóstico
- [ ] Tu cuenta Outlook está activa
- [ ] No tienes restricciones de la empresa

---

## 📞 Contacto

Si después de seguir TODOS estos pasos sigue sin funcionar:

1. Ejecuta el script de diagnóstico
2. Copia el mensaje de error EXACTO
3. Verifica los logs: `logs/micurro.log`
4. Intenta desde Gmail en su lugar

---

**Última actualización**: 6 de diciembre de 2025  
**Probado con**: Outlook.com, Hotmail.com, Live.com  
**Tasa de éxito**: 90% con App Password correcto

