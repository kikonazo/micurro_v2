"""
Gestor de Configuraciones SMTP - Gestión de servidores de correo
=================================================================

Interfaz principal para gestionar configuraciones SMTP.
"""

import customtkinter as ctk
from tkinter import messagebox
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from src.modules.herramientas.email.email_data_manager import EmailDataManager
from src.modules.herramientas.email.config_smtp_form import ConfigSMTPForm
from src.modules.herramientas.email.smtp_encryptor import SMTPPasswordEncryptor


class GestorConfigSMTP(ctk.CTkToplevel):
    """Ventana de gestión de configuraciones SMTP."""

    def __init__(self, parent):
        """
        Inicializa el gestor de configuraciones SMTP.

        Args:
            parent: Ventana padre
        """
        super().__init__(parent)

        self.data_manager = EmailDataManager()
        self.encryptor = SMTPPasswordEncryptor()
        self.configs_actuales = []

        # Configurar ventana
        self.title("⚙️ Configuraciones SMTP")
        self.geometry("900x600")

        # Centrar ventana
        self.transient(parent)

        self._crear_interfaz()
        self._cargar_datos()

    def _crear_interfaz(self):
        """Crea la interfaz del gestor."""

        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # === BARRA SUPERIOR ===
        top_frame = ctk.CTkFrame(main_frame)
        top_frame.pack(fill="x", pady=(0, 10))

        # Título
        titulo_label = ctk.CTkLabel(
            top_frame,
            text="⚙️ Configuraciones SMTP",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo_label.pack(side="left", padx=10, pady=10)

        # Botón Nueva Configuración
        btn_nueva = ctk.CTkButton(
            top_frame,
            text="➕ Nueva Configuración",
            command=self._abrir_formulario_nueva,
            width=180,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#059669",
            hover_color="#047857"
        )
        btn_nueva.pack(side="right", padx=10, pady=10)

        # === CONTENIDO PRINCIPAL ===
        content_frame = ctk.CTkFrame(main_frame)
        content_frame.pack(fill="both", expand=True)

        # Barra de información
        info_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=10, pady=10)

        self.info_label = ctk.CTkLabel(
            info_frame,
            text="Total de configuraciones: 0",
            font=ctk.CTkFont(size=12)
        )
        self.info_label.pack(side="left")

        # Lista de configuraciones
        self.configs_scroll = ctk.CTkScrollableFrame(content_frame)
        self.configs_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Headers de la tabla
        self._crear_headers_tabla()

        # === BARRA INFERIOR ===
        bottom_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        bottom_frame.pack(fill="x", pady=(10, 0))

        # Información
        ctk.CTkLabel(
            bottom_frame,
            text="💡 La configuración predeterminada se usa al enviar emails",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack(side="left", padx=5)

        # Botón Cerrar
        btn_cerrar = ctk.CTkButton(
            bottom_frame,
            text="Cerrar",
            command=self.destroy,
            width=100,
            fg_color="gray",
            hover_color="#5a5a5a"
        )
        btn_cerrar.pack(side="right", padx=5)

    def _crear_headers_tabla(self):
        """Crea los encabezados de la tabla."""
        headers_frame = ctk.CTkFrame(self.configs_scroll, fg_color="#2b2b2b")
        headers_frame.pack(fill="x", pady=(0, 5))

        # Configurar grid
        headers_frame.grid_columnconfigure(0, weight=3)  # Nombre
        headers_frame.grid_columnconfigure(1, weight=3)  # Servidor
        headers_frame.grid_columnconfigure(2, weight=2)  # Usuario
        headers_frame.grid_columnconfigure(3, weight=1)  # Estado
        headers_frame.grid_columnconfigure(4, weight=2)  # Acciones

        headers = ["Nombre", "Servidor:Puerto", "Usuario", "Estado", "Acciones"]

        for i, header in enumerate(headers):
            label = ctk.CTkLabel(
                headers_frame,
                text=header,
                font=ctk.CTkFont(weight="bold"),
                anchor="w" if i < 4 else "center"
            )
            label.grid(row=0, column=i, padx=5, pady=5, sticky="ew")

    def _cargar_datos(self):
        """Carga todas las configuraciones."""
        self._cargar_configuraciones()

    def _cargar_configuraciones(self, configs=None):
        """
        Carga las configuraciones en la tabla.

        Args:
            configs: Lista de configuraciones a mostrar (None = todas)
        """
        # Limpiar tabla (excepto headers)
        for widget in self.configs_scroll.winfo_children()[1:]:
            widget.destroy()

        # Obtener configuraciones si no se proporcionaron
        if configs is None:
            configs = self.data_manager.obtener_todas_config_smtp()

        self.configs_actuales = configs

        # Actualizar contador
        self.info_label.configure(text=f"Total de configuraciones: {len(configs)}")

        # Mostrar mensaje si no hay configuraciones
        if not configs:
            mensaje_frame = ctk.CTkFrame(self.configs_scroll, fg_color="transparent")
            mensaje_frame.pack(fill="both", expand=True, pady=50)

            ctk.CTkLabel(
                mensaje_frame,
                text="📭 No hay configuraciones SMTP",
                font=ctk.CTkFont(size=16),
                text_color="gray"
            ).pack(pady=5)

            ctk.CTkLabel(
                mensaje_frame,
                text="Agrega una configuración para poder enviar emails",
                font=ctk.CTkFont(size=12),
                text_color="gray"
            ).pack()

            return

        # Mostrar configuraciones
        for i, config in enumerate(configs):
            bg_color = "#1f1f1f" if i % 2 == 0 else "#2b2b2b"

            config_frame = ctk.CTkFrame(self.configs_scroll, fg_color=bg_color)
            config_frame.pack(fill="x", pady=1)

            # Configurar grid
            config_frame.grid_columnconfigure(0, weight=3)
            config_frame.grid_columnconfigure(1, weight=3)
            config_frame.grid_columnconfigure(2, weight=2)
            config_frame.grid_columnconfigure(3, weight=1)
            config_frame.grid_columnconfigure(4, weight=2)

            # Nombre
            nombre_text = config['nombre_config']
            if config.get('predeterminado'):
                nombre_text = f"⭐ {nombre_text}"

            nombre_label = ctk.CTkLabel(
                config_frame,
                text=nombre_text,
                anchor="w",
                font=ctk.CTkFont(weight="bold" if config.get('predeterminado') else "normal")
            )
            nombre_label.grid(row=0, column=0, padx=5, pady=8, sticky="w")

            # Servidor:Puerto
            servidor_text = f"{config['servidor']}:{config['puerto']}"
            seguridad = []
            if config.get('usar_tls'):
                seguridad.append("TLS")
            if config.get('usar_ssl'):
                seguridad.append("SSL")
            if seguridad:
                servidor_text += f" ({'/'.join(seguridad)})"

            servidor_label = ctk.CTkLabel(
                config_frame,
                text=servidor_text,
                anchor="w",
                text_color="gray"
            )
            servidor_label.grid(row=0, column=1, padx=5, pady=8, sticky="w")

            # Usuario
            usuario_label = ctk.CTkLabel(
                config_frame,
                text=config['usuario'],
                anchor="w",
                text_color="gray"
            )
            usuario_label.grid(row=0, column=2, padx=5, pady=8, sticky="w")

            # Estado
            if config.get('activo'):
                estado_text = "✓ Activa"
                estado_color = "#059669"
            else:
                estado_text = "✗ Inactiva"
                estado_color = "gray"

            estado_label = ctk.CTkLabel(
                config_frame,
                text=estado_text,
                anchor="w",
                text_color=estado_color
            )
            estado_label.grid(row=0, column=3, padx=5, pady=8, sticky="w")

            # Botones de acción
            acciones_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
            acciones_frame.grid(row=0, column=4, padx=5, pady=5)

            # Botón Predeterminado
            if not config.get('predeterminado'):
                btn_predeterminado = ctk.CTkButton(
                    acciones_frame,
                    text="⭐",
                    command=lambda c=config: self._marcar_predeterminada(c),
                    width=35,
                    height=28,
                    fg_color="#f59e0b",
                    hover_color="#d97706"
                )
                btn_predeterminado.pack(side="left", padx=2)

            # Botón Editar
            btn_editar = ctk.CTkButton(
                acciones_frame,
                text="✏️",
                command=lambda c=config: self._editar_configuracion(c),
                width=35,
                height=28,
                fg_color="#3498db",
                hover_color="#2980b9"
            )
            btn_editar.pack(side="left", padx=2)

            # Botón Eliminar
            btn_eliminar = ctk.CTkButton(
                acciones_frame,
                text="🗑️",
                command=lambda c=config: self._eliminar_configuracion(c),
                width=35,
                height=28,
                fg_color="#e74c3c",
                hover_color="#c0392b"
            )
            btn_eliminar.pack(side="left", padx=2)

    def _abrir_formulario_nueva(self):
        """Abre el formulario para crear una nueva configuración."""
        ConfigSMTPForm(self, self.data_manager, callback=self._cargar_datos)

    def _editar_configuracion(self, config):
        """
        Abre el formulario para editar una configuración.

        Args:
            config: Diccionario con los datos de la configuración
        """
        ConfigSMTPForm(self, self.data_manager, config=config, callback=self._cargar_datos)

    def _eliminar_configuracion(self, config):
        """
        Elimina una configuración SMTP.

        Args:
            config: Diccionario con los datos de la configuración
        """
        respuesta = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Estás seguro de que deseas eliminar la configuración '{config['nombre_config']}'?\n\n"
            f"Esta acción se puede deshacer desde la base de datos.",
            parent=self
        )

        if respuesta:
            exito, mensaje = self.data_manager.eliminar_config_smtp(config['id'], soft_delete=True)

            if exito:
                messagebox.showinfo("✅ Éxito", mensaje, parent=self)
                self._cargar_datos()
            else:
                messagebox.showerror("❌ Error", mensaje, parent=self)

    def _marcar_predeterminada(self, config):
        """
        Marca una configuración como predeterminada.

        Args:
            config: Diccionario con los datos de la configuración
        """
        exito, mensaje = self.data_manager.marcar_config_smtp_predeterminada(config['id'])

        if exito:
            messagebox.showinfo("✅ Éxito", mensaje, parent=self)
            self._cargar_datos()
        else:
            messagebox.showerror("❌ Error", mensaje, parent=self)

