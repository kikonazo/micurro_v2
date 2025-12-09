6K# 🔐 Cómo Generar App Password para Outlook/Office365

**Fecha:** 06/12/2025  
**Problema:** Error 535 5.7.3 Authentication unsuccessful

---

## ⚠️ El Problema

Microsoft Outlook/Office365 **bloquea** el acceso SMTP con contraseña normal por seguridad. Necesitas generar una **contraseña de aplicación (App Password)**.

---

## 📋 Pasos para Generar App Password

### **Método 1: Cuenta Personal (@outlook.com, @hotmail.com)**

1. **Activa la verificación en dos pasos (2FA)**
   - Ve a: https://account.microsoft.com/security
   - Clic en "Opciones de seguridad avanzadas"
   - Activa "Verificación en dos pasos"

2. **Genera la contraseña de aplicación**
   - En la misma página de seguridad
   - Busca "Contraseñas de aplicación"
   - Clic en "Crear una nueva contraseña de aplicación"
   - Dale un nombre (ej: "MiCurro Email")
   - **Copia todos los caracteres que aparecen** (pueden ser 16 o 29 caracteres)
   - Ejemplo: `xxxx xxxx xxxx xxxx` o más largo

3. **Usa esta contraseña en MiCurro**
   - En Herramientas → Email → Configuración SMTP
   - Usuario: `tu@outlook.com`
   - Contraseña: `todos los caracteres sin espacios`

---

### **Método 2: Cuenta Empresarial (@empresa.com con Office365)**

⚠️ **Las cuentas empresariales pueden tener restricciones de IT**

1. **Verifica con tu administrador de TI**
   - Es posible que SMTP esté bloqueado
   - Pueden necesitar habilitar "Authenticated SMTP" (SMTP AUTH)

2. **Si está permitido**
   - Sigue los mismos pasos que cuenta personal
   - O usa OAuth2 (más complejo)

---

## 🔧 Configuración SMTP Correcta

```
Servidor: smtp-mail.outlook.com
Puerto: 587
Seguridad: STARTTLS (TLS)
Usuario: tu@outlook.com
Contraseña: [App Password completo SIN ESPACIOS]
```

---

## ❌ Errores Comunes

### **Error 535 5.7.3 Authentication unsuccessful**
- ❌ No usaste App Password
- ❌ Copiaste el App Password con espacios
- ❌ No activaste 2FA antes
- ❌ Cuenta bloqueada por intentos fallidos

**Solución:**
1. Genera un nuevo App Password
2. Copia sin espacios todos los caracteres
3. Espera 5-10 minutos si hubo muchos intentos fallidos

### **Error 454 TLS not available**
- ❌ Puerto incorrecto (no uses 25 o 465)
- ✅ Usa puerto **587** con STARTTLS

### **Error Connection timeout**
- ❌ Firewall bloqueando puerto 587
- ❌ ISP bloqueando SMTP saliente
- ❌ Antivirus con protección de email activa

---

## ✅ Verificación Rápida

Ejecuta en PowerShell:

```powershell
Test-NetConnection -ComputerName smtp-mail.outlook.com -Port 587
```

**Resultado esperado:**
```
TcpTestSucceeded : True
```

---

## 🚀 Alternativas

### **Si nada funciona:**

1. **Gmail** (más fácil)
   - Genera App Password en Google
   - Configuración similar
   - Más permisivo

2. **SMTP Local** (solo red local)
   - Sin autenticación
   - Solo para pruebas

3. **SendGrid/Mailgun** (profesional)
   - API en lugar de SMTP
   - Más confiable
   - Requiere cuenta

---

## 📞 Recursos

- [Portal de Seguridad Microsoft](https://account.microsoft.com/security)
- [Documentación SMTP Office365](https://support.microsoft.com/es-es/office/configuraci%C3%B3n-de-servidor-pop-imap-y-smtp-para-outlook-com-d088b986-291d-42b8-9564-9c414e2aa040)

---

**Última actualización:** 06/12/2025

