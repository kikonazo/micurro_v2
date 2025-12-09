"""
Formulario de Configuración SMTP - Gestión de servidores de correo
===================================================================

Ventana modal para crear o editar configuraciones de servidores SMTP.
"""

import customtkinter as ctk
from tkinter import messagebox
import smtplib
from typing import Optional, Dict, Callable
import socket

from src.modules.herramientas.email.smtp_encryptor import SMTPPasswordEncryptor


class ConfigSMTPForm(ctk.CTkToplevel):
    """Formulario para agregar o editar configuración SMTP."""

    def __init__(self, parent, data_manager, config: Optional[Dict] = None,
                 callback: Optional[Callable] = None):
        """
        Inicializa el formulario de configuración SMTP.

        Args:
            parent: Ventana padre
            data_manager: Instancia de EmailDataManager
            config: Diccionario con datos de la configuración (None para nueva)
            callback: Función a llamar después de guardar
        """
        super().__init__(parent)

        self.data_manager = data_manager
        self.config = config
        self.callback = callback
        self.es_edicion = config is not None
        self.encryptor = SMTPPasswordEncryptor()

        # Configurar ventana
        titulo = "Editar Configuración SMTP" if self.es_edicion else "Nueva Configuración SMTP"
        self.title(titulo)
        self.geometry("600x750")
        self.resizable(False, False)

        # Centrar ventana
        self.transient(parent)
        self.grab_set()

        self._crear_interfaz()

        # Cargar datos si es edición
        if self.es_edicion:
            self._cargar_datos()

        # Atajos de teclado
        self.bind('<Escape>', lambda e: self._cancelar())

    def _crear_interfaz(self):
        """Crea la interfaz del formulario."""

        # Frame principal con padding
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Título
        titulo = "⚙️ Editar Configuración SMTP" if self.es_edicion else "➕ Nueva Configuración SMTP"
        titulo_label = ctk.CTkLabel(
            main_frame,
            text=titulo,
            font=ctk.CTkFont(size=20, weight="bold")
        )
        titulo_label.pack(pady=(0, 15))

        # Frame scrollable para campos
        campos_scroll = ctk.CTkScrollableFrame(main_frame, height=500)
        campos_scroll.pack(fill="both", expand=False, pady=(0, 10))

        campos_frame = campos_scroll

        # === SECCIÓN: IDENTIFICACIÓN ===
        seccion_label = ctk.CTkLabel(
            campos_frame,
            text="📋 Identificación",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        seccion_label.pack(fill="x", pady=(0, 10))

        # Campo: Nombre de configuración *
        ctk.CTkLabel(
            campos_frame,
            text="Nombre de configuración: *",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.nombre_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Ej: Gmail Empresa, Outlook Personal"
        )
        self.nombre_entry.pack(fill="x", pady=(0, 15))

        # === SECCIÓN: SERVIDOR ===
        seccion_label2 = ctk.CTkLabel(
            campos_frame,
            text="🌐 Servidor SMTP",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        seccion_label2.pack(fill="x", pady=(5, 10))

        # Campo: Servidor *
        ctk.CTkLabel(
            campos_frame,
            text="Servidor SMTP: *",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.servidor_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Ej: smtp.gmail.com, smtp.office365.com"
        )
        self.servidor_entry.pack(fill="x", pady=(0, 15))

        # Campo: Puerto *
        ctk.CTkLabel(
            campos_frame,
            text="Puerto: *",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        puerto_frame = ctk.CTkFrame(campos_frame, fg_color="transparent")
        puerto_frame.pack(fill="x", pady=(0, 15))

        self.puerto_entry = ctk.CTkEntry(
            puerto_frame,
            placeholder_text="587",
            width=100
        )
        self.puerto_entry.pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            puerto_frame,
            text="(587 para TLS, 465 para SSL, 25 sin encriptación)",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        ).pack(side="left")

        # Checkboxes de seguridad
        seguridad_frame = ctk.CTkFrame(campos_frame, fg_color="transparent")
        seguridad_frame.pack(fill="x", pady=(0, 15))

        self.usar_tls_var = ctk.BooleanVar(value=True)
        self.usar_tls_check = ctk.CTkCheckBox(
            seguridad_frame,
            text="Usar TLS/STARTTLS (recomendado)",
            variable=self.usar_tls_var,
            command=self._toggle_ssl_tls
        )
        self.usar_tls_check.pack(side="left", padx=(0, 20))

        self.usar_ssl_var = ctk.BooleanVar(value=False)
        self.usar_ssl_check = ctk.CTkCheckBox(
            seguridad_frame,
            text="Usar SSL/TLS directo",
            variable=self.usar_ssl_var,
            command=self._toggle_ssl_tls
        )
        self.usar_ssl_check.pack(side="left")

        # === SECCIÓN: AUTENTICACIÓN ===
        seccion_label3 = ctk.CTkLabel(
            campos_frame,
            text="🔐 Autenticación",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        seccion_label3.pack(fill="x", pady=(5, 10))

        # Campo: Usuario *
        ctk.CTkLabel(
            campos_frame,
            text="Usuario / Email: *",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.usuario_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Ej: tucuenta@gmail.com"
        )
        self.usuario_entry.pack(fill="x", pady=(0, 15))

        # Campo: Contraseña *
        ctk.CTkLabel(
            campos_frame,
            text="Contraseña: *",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        password_frame = ctk.CTkFrame(campos_frame, fg_color="transparent")
        password_frame.pack(fill="x", pady=(0, 5))

        self.password_entry = ctk.CTkEntry(
            password_frame,
            placeholder_text="Contraseña o App Password",
            show="•"
        )
        self.password_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.mostrar_password_var = ctk.BooleanVar(value=False)
        self.mostrar_password_check = ctk.CTkCheckBox(
            password_frame,
            text="👁️",
            variable=self.mostrar_password_var,
            command=self._toggle_mostrar_password,
            width=30
        )
        self.mostrar_password_check.pack(side="left")

        # Nota sobre App Password
        ctk.CTkLabel(
            campos_frame,
            text="💡 Para Gmail: Usa una contraseña de aplicación (App Password)",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        ).pack(anchor="w", pady=(0, 15))

        # === SECCIÓN: REMITENTE ===
        seccion_label4 = ctk.CTkLabel(
            campos_frame,
            text="✉️ Información del Remitente",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        seccion_label4.pack(fill="x", pady=(5, 10))

        # Campo: Email remitente
        ctk.CTkLabel(
            campos_frame,
            text="Email remitente:",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.email_remitente_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="(Opcional, usa el usuario si está vacío)"
        )
        self.email_remitente_entry.pack(fill="x", pady=(0, 15))

        # Campo: Nombre remitente
        ctk.CTkLabel(
            campos_frame,
            text="Nombre del remitente:",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.nombre_remitente_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Ej: Empresa S.L., Juan Pérez"
        )
        self.nombre_remitente_entry.pack(fill="x", pady=(0, 15))

        # Campo: Firma
        ctk.CTkLabel(
            campos_frame,
            text="Firma de email:",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.firma_text = ctk.CTkTextbox(
            campos_frame,
            height=60
        )
        self.firma_text.pack(fill="x", pady=(0, 15))

        # Checkbox predeterminado
        self.predeterminado_var = ctk.BooleanVar(value=False)
        self.predeterminado_check = ctk.CTkCheckBox(
            campos_frame,
            text="⭐ Marcar como configuración predeterminada",
            variable=self.predeterminado_var
        )
        self.predeterminado_check.pack(anchor="w", pady=(5, 10))

        # Nota de campos requeridos
        ctk.CTkLabel(
            campos_frame,
            text="* Campos requeridos",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack(anchor="w", pady=(5, 0))

        # === SECCIÓN DE BOTONES ===
        botones_container = ctk.CTkFrame(main_frame, fg_color="transparent")
        botones_container.pack(fill="x", pady=(5, 0))

        botones_frame = ctk.CTkFrame(botones_container, fg_color="transparent")
        botones_frame.pack(fill="x")

        # Botón Probar Conexión
        btn_probar = ctk.CTkButton(
            botones_frame,
            text="🔍 Probar Conexión",
            command=self._probar_conexion,
            width=150,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#0891b2",
            hover_color="#0e7490"
        )
        btn_probar.pack(side="left", padx=(0, 10))

        # Botón Cancelar
        btn_cancelar = ctk.CTkButton(
            botones_frame,
            text="❌ Cancelar",
            command=self._cancelar,
            width=120,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="gray",
            hover_color="#5a5a5a"
        )
        btn_cancelar.pack(side="left", padx=(0, 10))

        # Botón Guardar
        texto_guardar = "💾 Actualizar" if self.es_edicion else "✅ Guardar"
        btn_guardar = ctk.CTkButton(
            botones_frame,
            text=texto_guardar,
            command=self._guardar,
            width=150,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#059669",
            hover_color="#047857"
        )
        btn_guardar.pack(side="right")

        # Instrucción
        ctk.CTkLabel(
            botones_container,
            text="💡 Prueba la conexión antes de guardar para verificar que funciona",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        ).pack(pady=(8, 0))

        # Focus en el primer campo
        self.nombre_entry.focus()

    def _toggle_ssl_tls(self):
        """Asegura que solo TLS o SSL esté activo, no ambos."""
        if self.usar_tls_var.get() and self.usar_ssl_var.get():
            # Si ambos están activos, desactivar el otro
            caller = self.focus_get()
            if caller == self.usar_tls_check:
                self.usar_ssl_var.set(False)
            else:
                self.usar_tls_var.set(False)

    def _toggle_mostrar_password(self):
        """Muestra u oculta la contraseña."""
        if self.mostrar_password_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="•")

    def _cargar_datos(self):
        """Carga los datos de la configuración en el formulario."""
        if not self.config:
            return

        self.nombre_entry.insert(0, self.config.get('nombre_config', ''))
        self.servidor_entry.insert(0, self.config.get('servidor', ''))
        self.puerto_entry.insert(0, str(self.config.get('puerto', '')))
        self.usuario_entry.insert(0, self.config.get('usuario', ''))

        # Desencriptar contraseña
        try:
            password_encrypted = self.config.get('password_encrypted', b'')
            if password_encrypted:
                password = self.encryptor.decrypt_password(password_encrypted)
                self.password_entry.insert(0, password)
        except Exception as e:
            print(f"Error al desencriptar contraseña: {e}")

        self.usar_tls_var.set(bool(self.config.get('usar_tls', 1)))
        self.usar_ssl_var.set(bool(self.config.get('usar_ssl', 0)))

        if self.config.get('email_remitente'):
            self.email_remitente_entry.insert(0, self.config['email_remitente'])

        if self.config.get('nombre_remitente'):
            self.nombre_remitente_entry.insert(0, self.config['nombre_remitente'])

        if self.config.get('firma'):
            self.firma_text.insert("1.0", self.config['firma'])

        self.predeterminado_var.set(bool(self.config.get('predeterminado', 0)))

    def _validar_campos(self) -> bool:
        """Valida que los campos requeridos estén completos."""
        nombre = self.nombre_entry.get().strip()
        servidor = self.servidor_entry.get().strip()
        puerto_str = self.puerto_entry.get().strip()
        usuario = self.usuario_entry.get().strip()
        password = self.password_entry.get().strip()

        if not nombre:
            messagebox.showerror("Error", "El nombre de configuración es requerido", parent=self)
            self.nombre_entry.focus()
            return False

        if not servidor:
            messagebox.showerror("Error", "El servidor SMTP es requerido", parent=self)
            self.servidor_entry.focus()
            return False

        if not puerto_str:
            messagebox.showerror("Error", "El puerto es requerido", parent=self)
            self.puerto_entry.focus()
            return False

        try:
            puerto = int(puerto_str)
            if puerto < 1 or puerto > 65535:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "El puerto debe ser un número entre 1 y 65535", parent=self)
            self.puerto_entry.focus()
            return False

        if not usuario:
            messagebox.showerror("Error", "El usuario es requerido", parent=self)
            self.usuario_entry.focus()
            return False

        if not password and not self.es_edicion:
            messagebox.showerror("Error", "La contraseña es requerida", parent=self)
            self.password_entry.focus()
            return False

        return True

    def _probar_conexion(self):
        """Prueba la conexión SMTP con los datos proporcionados."""

        if not self._validar_campos():
            return

        servidor = self.servidor_entry.get().strip()
        puerto = int(self.puerto_entry.get().strip())
        usuario = self.usuario_entry.get().strip()
        password = self.password_entry.get().strip()
        usar_tls = self.usar_tls_var.get()
        usar_ssl = self.usar_ssl_var.get()

        # Crear ventana de progreso
        progress = ctk.CTkToplevel(self)
        progress.title("Probando conexión...")
        progress.geometry("400x150")
        progress.transient(self)
        progress.grab_set()

        progress_frame = ctk.CTkFrame(progress)
        progress_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            progress_frame,
            text="🔄 Probando conexión SMTP...",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=20)

        status_label = ctk.CTkLabel(
            progress_frame,
            text="Conectando al servidor...",
            font=ctk.CTkFont(size=12)
        )
        status_label.pack(pady=10)

        progress.update()

        try:
            # Intentar conexión
            if usar_ssl:
                status_label.configure(text=f"Conectando a {servidor}:{puerto} con SSL...")
                progress.update()
                smtp = smtplib.SMTP_SSL(servidor, puerto, timeout=10)
            else:
                status_label.configure(text=f"Conectando a {servidor}:{puerto}...")
                progress.update()
                smtp = smtplib.SMTP(servidor, puerto, timeout=10)
                smtp.ehlo()

                if usar_tls:
                    status_label.configure(text="Iniciando TLS...")
                    progress.update()
                    smtp.starttls()
                    smtp.ehlo()

            # Autenticar
            status_label.configure(text="Autenticando...")
            progress.update()
            smtp.login(usuario, password)

            # Cerrar conexión
            smtp.quit()

            progress.destroy()

            messagebox.showinfo(
                "✅ Conexión Exitosa",
                f"La conexión a {servidor}:{puerto} fue exitosa.\n\n"
                f"Usuario: {usuario}\n"
                f"Encriptación: {'SSL' if usar_ssl else 'TLS' if usar_tls else 'Ninguna'}\n\n"
                f"La configuración funciona correctamente.",
                parent=self
            )

        except smtplib.SMTPAuthenticationError:
            progress.destroy()
            messagebox.showerror(
                "❌ Error de Autenticación",
                "Usuario o contraseña incorrectos.\n\n"
                "Para Gmail, asegúrate de usar una contraseña de aplicación (App Password).",
                parent=self
            )
        except smtplib.SMTPException as e:
            progress.destroy()
            messagebox.showerror(
                "❌ Error SMTP",
                f"Error del servidor SMTP:\n\n{str(e)}",
                parent=self
            )
        except socket.gaierror:
            progress.destroy()
            messagebox.showerror(
                "❌ Error de Conexión",
                f"No se pudo resolver el servidor: {servidor}\n\n"
                f"Verifica que el nombre del servidor sea correcto.",
                parent=self
            )
        except socket.timeout:
            progress.destroy()
            messagebox.showerror(
                "❌ Timeout",
                f"La conexión a {servidor}:{puerto} excedió el tiempo de espera.\n\n"
                f"Verifica el servidor y puerto.",
                parent=self
            )
        except Exception as e:
            progress.destroy()
            messagebox.showerror(
                "❌ Error",
                f"Error al probar la conexión:\n\n{str(e)}",
                parent=self
            )

    def _guardar(self):
        """Guarda la configuración SMTP en la base de datos."""

        if not self._validar_campos():
            return

        # Recopilar datos
        nombre = self.nombre_entry.get().strip()
        servidor = self.servidor_entry.get().strip()
        puerto = int(self.puerto_entry.get().strip())
        usuario = self.usuario_entry.get().strip()
        password = self.password_entry.get().strip()
        usar_tls = self.usar_tls_var.get()
        usar_ssl = self.usar_ssl_var.get()
        email_remitente = self.email_remitente_entry.get().strip() or None
        nombre_remitente = self.nombre_remitente_entry.get().strip() or None
        firma = self.firma_text.get("1.0", "end-1c").strip() or None
        predeterminado = self.predeterminado_var.get()

        try:
            # Encriptar contraseña
            if password:
                password_encrypted = self.encryptor.encrypt_password(password)
            elif self.es_edicion:
                # Mantener la contraseña existente si no se cambió
                password_encrypted = self.config.get('password_encrypted')
            else:
                messagebox.showerror("Error", "La contraseña es requerida", parent=self)
                return

            if self.es_edicion:
                # Actualizar configuración existente
                campos = {
                    'nombre_config': nombre,
                    'servidor': servidor,
                    'puerto': puerto,
                    'usuario': usuario,
                    'usar_tls': 1 if usar_tls else 0,
                    'usar_ssl': 1 if usar_ssl else 0,
                    'email_remitente': email_remitente or usuario,
                    'nombre_remitente': nombre_remitente,
                    'firma': firma,
                    'predeterminado': 1 if predeterminado else 0
                }

                if password:
                    campos['password_encrypted'] = password_encrypted

                exito, mensaje = self.data_manager.actualizar_config_smtp(
                    self.config['id'],
                    **campos
                )
            else:
                # Agregar nueva configuración
                exito, mensaje, _ = self.data_manager.agregar_config_smtp(
                    nombre_config=nombre,
                    servidor=servidor,
                    puerto=puerto,
                    usuario=usuario,
                    password_encrypted=password_encrypted,
                    usar_tls=usar_tls,
                    usar_ssl=usar_ssl,
                    email_remitente=email_remitente,
                    nombre_remitente=nombre_remitente,
                    firma=firma,
                    predeterminado=predeterminado
                )

            if exito:
                messagebox.showinfo("✅ Éxito", mensaje, parent=self)

                # Llamar callback si existe
                if self.callback:
                    self.callback()

                self.destroy()
            else:
                messagebox.showerror("❌ Error", mensaje, parent=self)

        except Exception as e:
            messagebox.showerror(
                "❌ Error",
                f"Error inesperado al guardar:\n\n{str(e)}",
                parent=self
            )

    def _cancelar(self):
        """Cancela y cierra el formulario."""
        self.destroy()

