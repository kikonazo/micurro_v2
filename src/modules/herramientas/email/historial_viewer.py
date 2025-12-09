"""
Visor de Historial de Emails
=============================

Interfaz para ver, buscar y gestionar el historial de emails enviados.
"""

import customtkinter as ctk
from tkinter import messagebox, scrolledtext
import json
from datetime import datetime
from typing import List, Dict, Optional
from .email_data_manager import EmailDataManager


class DetalleEmail(ctk.CTkToplevel):
    """Ventana para mostrar los detalles de un email enviado."""

    def __init__(self, parent, email_data: Dict):
        """
        Inicializa la ventana de detalles.

        Args:
            parent: Ventana padre
            email_data: Diccionario con los datos del email
        """
        super().__init__(parent)

        self.email_data = email_data

        # Configurar ventana
        self.title("Detalles del Email")

        # Calcular tamaño adaptativo (65% de la pantalla para modal)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = int(screen_width * 0.65)
        window_height = int(screen_height * 0.70)

        # Centrar ventana
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.geometry(f'{window_width}x{window_height}+{x}+{y}')

        # Hacer modal y traer al frente
        self.transient(parent)
        self.lift()
        self.focus_force()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))
        self.grab_set()

        self._crear_interfaz()

    def _crear_interfaz(self):
        """Crea la interfaz de detalles."""

        # Frame principal con scroll
        scroll_frame = ctk.CTkScrollableFrame(self)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Título
        titulo_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        titulo_frame.pack(fill="x", pady=(0, 20))

        # Estado del email
        estado = self.email_data.get('estado', 'enviado')
        if estado == 'enviado':
            emoji = "✅"
            color = "#2ECC71"
        elif estado == 'fallido':
            emoji = "❌"
            color = "#E74C3C"
        else:
            emoji = "⏳"
            color = "#F39C12"

        ctk.CTkLabel(
            titulo_frame,
            text=f"{emoji} Detalles del Email",
            font=("Segoe UI", 20, "bold"),
            text_color=color
        ).pack()

        # ========== INFORMACIÓN GENERAL ==========
        info_frame = ctk.CTkFrame(scroll_frame)
        info_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            info_frame,
            text="📊 Información General",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        self._agregar_campo(info_frame, "ID", f"#{self.email_data['id']}")
        self._agregar_campo(info_frame, "Estado", estado.upper(), color)

        # Fecha de envío
        fecha_envio = self.email_data.get('fecha_envio', '')
        try:
            fecha = datetime.strptime(fecha_envio, "%Y-%m-%d %H:%M:%S")
            fecha_formateada = fecha.strftime("%d/%m/%Y %H:%M:%S")
        except:
            fecha_formateada = fecha_envio

        self._agregar_campo(info_frame, "Fecha de Envío", fecha_formateada)

        # Cuenta SMTP
        cuenta = self.email_data.get('cuenta_smtp', 'No especificada')
        self._agregar_campo(info_frame, "Enviado desde", cuenta)

        # Error si existe
        if self.email_data.get('error'):
            self._agregar_campo(info_frame, "Error", self.email_data['error'], "#E74C3C")

        # Espacio
        ctk.CTkFrame(info_frame, height=10, fg_color="transparent").pack()

        # ========== DESTINATARIOS ==========
        dest_frame = ctk.CTkFrame(scroll_frame)
        dest_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            dest_frame,
            text="👥 Destinatarios",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        # Para
        destinatarios_data = self.email_data.get('destinatarios', [])
        # Si es string JSON, parsearlo; si ya es lista, usarla directamente
        if isinstance(destinatarios_data, str):
            destinatarios = json.loads(destinatarios_data) if destinatarios_data else []
        else:
            destinatarios = destinatarios_data
        self._agregar_lista_emails(dest_frame, "Para", destinatarios)

        # CC
        if self.email_data.get('cc'):
            cc_data = self.email_data['cc']
            if isinstance(cc_data, str):
                cc = json.loads(cc_data) if cc_data else []
            else:
                cc = cc_data
            if cc:
                self._agregar_lista_emails(dest_frame, "CC", cc)

        # CCO
        if self.email_data.get('cco'):
            cco_data = self.email_data['cco']
            if isinstance(cco_data, str):
                cco = json.loads(cco_data) if cco_data else []
            else:
                cco = cco_data
            if cco:
                self._agregar_lista_emails(dest_frame, "CCO", cco)

        # Espacio
        ctk.CTkFrame(dest_frame, height=10, fg_color="transparent").pack()

        # ========== CONTENIDO ==========
        contenido_frame = ctk.CTkFrame(scroll_frame)
        contenido_frame.pack(fill="both", expand=True, pady=(0, 15))

        ctk.CTkLabel(
            contenido_frame,
            text="✉️ Contenido del Email",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        # Asunto
        asunto_frame = ctk.CTkFrame(contenido_frame, fg_color="#2b2b2b")
        asunto_frame.pack(fill="x", padx=15, pady=(0, 10))

        ctk.CTkLabel(
            asunto_frame,
            text="Asunto:",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=10, pady=(10, 5))

        ctk.CTkLabel(
            asunto_frame,
            text=self.email_data.get('asunto', ''),
            font=("Segoe UI", 11),
            wraplength=700,
            justify="left"
        ).pack(anchor="w", padx=10, pady=(0, 10))

        # Cuerpo
        cuerpo_frame = ctk.CTkFrame(contenido_frame, fg_color="transparent")
        cuerpo_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        ctk.CTkLabel(
            cuerpo_frame,
            text="Cuerpo:",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(0, 5))

        text_cuerpo = scrolledtext.ScrolledText(
            cuerpo_frame,
            wrap="word",
            font=("Segoe UI", 10),
            height=12,
            bg="#2b2b2b",
            fg="white",
            relief="flat",
            padx=10,
            pady=10
        )
        text_cuerpo.pack(fill="both", expand=True)
        text_cuerpo.insert("1.0", self.email_data.get('cuerpo', ''))
        text_cuerpo.config(state="disabled")

        # Adjuntos
        if self.email_data.get('adjuntos'):
            adjuntos_data = self.email_data['adjuntos']
            # Si es string JSON, parsearlo; si ya es lista, usarla directamente
            if isinstance(adjuntos_data, str):
                adjuntos = json.loads(adjuntos_data) if adjuntos_data else []
            else:
                adjuntos = adjuntos_data
            if adjuntos:
                self._mostrar_adjuntos(contenido_frame, adjuntos)

        # Espacio
        ctk.CTkFrame(contenido_frame, height=10, fg_color="transparent").pack()

        # ========== BOTÓN CERRAR ==========
        ctk.CTkButton(
            scroll_frame,
            text="Cerrar",
            command=self.destroy,
            width=120,
            height=35,
            font=("Segoe UI", 12)
        ).pack(pady=(10, 0))

    def _agregar_campo(self, parent, label: str, valor: str, color: str = None):
        """Agrega un campo de información."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=15, pady=3)

        ctk.CTkLabel(
            frame,
            text=f"{label}:",
            font=("Segoe UI", 11, "bold"),
            width=150
        ).pack(side="left", anchor="w")

        ctk.CTkLabel(
            frame,
            text=valor,
            font=("Segoe UI", 11),
            text_color=color if color else "white"
        ).pack(side="left", anchor="w")

    def _agregar_lista_emails(self, parent, label: str, emails: List[str]):
        """Agrega una lista de emails."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            frame,
            text=f"{label}:",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(0, 3))

        emails_text = ", ".join(emails)
        ctk.CTkLabel(
            frame,
            text=emails_text,
            font=("Segoe UI", 10),
            wraplength=700,
            justify="left",
            text_color="lightblue"
        ).pack(anchor="w", padx=10)

    def _mostrar_adjuntos(self, parent, adjuntos: List[Dict]):
        """Muestra la lista de archivos adjuntos."""
        adjuntos_frame = ctk.CTkFrame(parent, fg_color="#2b2b2b")
        adjuntos_frame.pack(fill="x", padx=15, pady=(10, 0))

        ctk.CTkLabel(
            adjuntos_frame,
            text="📎 Archivos Adjuntos:",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=10, pady=(10, 5))

        for adjunto in adjuntos:
            nombre = adjunto.get('nombre', 'archivo')
            ctk.CTkLabel(
                adjuntos_frame,
                text=f"• {nombre}",
                font=("Segoe UI", 10),
                text_color="lightgray"
            ).pack(anchor="w", padx=20, pady=2)

        ctk.CTkFrame(adjuntos_frame, height=10, fg_color="transparent").pack()


class HistorialViewer(ctk.CTkToplevel):
    """Ventana principal del visor de historial."""

    def __init__(self, parent, data_manager: EmailDataManager):
        """
        Inicializa el visor de historial.

        Args:
            parent: Ventana padre
            data_manager: Gestor de datos
        """
        super().__init__(parent)

        self.data_manager = data_manager
        self.historial_actual = []

        # Configurar ventana
        self.title("Historial de Emails Enviados")

        # Calcular tamaño (85% del ancho y alto de la pantalla)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = int(screen_width * 0.85)
        window_height = int(screen_height * 0.85)

        # Centrar ventana
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.geometry(f'{window_width}x{window_height}+{x}+{y}')

        # Traer al frente
        self.lift()
        self.focus_force()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))

        self._crear_interfaz()
        self._cargar_historial()

    def _crear_interfaz(self):
        """Crea la interfaz del visor."""

        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # ========== TÍTULO Y ESTADÍSTICAS ==========
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))

        # Título
        ctk.CTkLabel(
            header_frame,
            text="📧 Historial de Emails",
            font=("Segoe UI", 20, "bold")
        ).pack(side="left")

        # Estadísticas
        self.stats_frame = ctk.CTkFrame(header_frame, fg_color="#2b2b2b")
        self.stats_frame.pack(side="right", padx=10)

        self.label_stats = ctk.CTkLabel(
            self.stats_frame,
            text="Cargando...",
            font=("Segoe UI", 11),
            padx=15,
            pady=8
        )
        self.label_stats.pack()

        # ========== FILTROS ==========
        filtros_frame = ctk.CTkFrame(main_frame)
        filtros_frame.pack(fill="x", pady=(0, 15))

        # Búsqueda por asunto
        ctk.CTkLabel(
            filtros_frame,
            text="Buscar:",
            font=("Segoe UI", 12)
        ).pack(side="left", padx=(15, 5), pady=10)

        self.entry_buscar = ctk.CTkEntry(
            filtros_frame,
            placeholder_text="Asunto o destinatario...",
            width=250,
            height=32,
            font=("Segoe UI", 11)
        )
        self.entry_buscar.pack(side="left", padx=5, pady=10)
        self.entry_buscar.bind('<KeyRelease>', lambda e: self._filtrar_historial())

        # Filtro por estado
        ctk.CTkLabel(
            filtros_frame,
            text="Estado:",
            font=("Segoe UI", 12)
        ).pack(side="left", padx=(15, 5), pady=10)

        self.combo_estado = ctk.CTkComboBox(
            filtros_frame,
            values=["Todos", "Enviado", "Fallido", "Pendiente"],
            width=130,
            height=32,
            font=("Segoe UI", 11),
            command=lambda e: self._filtrar_historial()
        )
        self.combo_estado.pack(side="left", padx=5, pady=10)
        self.combo_estado.set("Todos")

        # Filtro por fecha
        ctk.CTkLabel(
            filtros_frame,
            text="Período:",
            font=("Segoe UI", 12)
        ).pack(side="left", padx=(15, 5), pady=10)

        self.combo_periodo = ctk.CTkComboBox(
            filtros_frame,
            values=["Todos", "Hoy", "Esta semana", "Este mes", "Últimos 3 meses"],
            width=150,
            height=32,
            font=("Segoe UI", 11),
            command=lambda e: self._filtrar_historial()
        )
        self.combo_periodo.pack(side="left", padx=5, pady=10)
        self.combo_periodo.set("Todos")

        # Botón actualizar
        ctk.CTkButton(
            filtros_frame,
            text="🔄",
            width=40,
            height=32,
            font=("Segoe UI", 16),
            command=self._cargar_historial
        ).pack(side="left", padx=(15, 5), pady=10)

        # ========== LISTA DE EMAILS ==========
        lista_frame = ctk.CTkFrame(main_frame)
        lista_frame.pack(fill="both", expand=True)

        # Headers
        headers_frame = ctk.CTkFrame(lista_frame, height=40)
        headers_frame.pack(fill="x", padx=2, pady=(2, 0))
        headers_frame.pack_propagate(False)

        headers = [
            ("Estado", 0.06),
            ("Fecha", 0.13),
            ("Asunto", 0.30),
            ("Para", 0.25),
            ("Cuenta", 0.18),
            ("Acciones", 0.08)
        ]

        for texto, peso in headers:
            ctk.CTkLabel(
                headers_frame,
                text=texto,
                font=("Segoe UI", 11, "bold")
            ).place(relx=sum([h[1] for h in headers[:headers.index((texto, peso))]]),
                   rely=0.5, anchor="w", relwidth=peso)

        # Frame scrollable para emails
        self.scroll_frame = ctk.CTkScrollableFrame(lista_frame)
        self.scroll_frame.pack(fill="both", expand=True, padx=2, pady=2)

    def _cargar_historial(self):
        """Carga el historial desde la base de datos."""
        self.historial_actual = self.data_manager.obtener_historial_emails(limite=200)
        self._actualizar_estadisticas()
        self._mostrar_emails(self.historial_actual)

    def _actualizar_estadisticas(self):
        """Actualiza las estadísticas mostradas."""
        total = len(self.historial_actual)
        enviados = sum(1 for e in self.historial_actual if e['estado'] == 'enviado')
        fallidos = sum(1 for e in self.historial_actual if e['estado'] == 'fallido')

        texto_stats = f"📊 Total: {total} | ✅ Enviados: {enviados} | ❌ Fallidos: {fallidos}"
        self.label_stats.configure(text=texto_stats)

    def _mostrar_emails(self, emails: List[Dict]):
        """Muestra los emails en la lista."""
        # Limpiar lista actual
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        if not emails:
            ctk.CTkLabel(
                self.scroll_frame,
                text="No hay emails en el historial",
                font=("Segoe UI", 12),
                text_color="gray"
            ).pack(pady=50)
            return

        # Mostrar cada email
        for email in emails:
            self._crear_fila_email(email)

    def _crear_fila_email(self, email: Dict):
        """Crea una fila para mostrar un email."""
        estado = email.get('estado', 'enviado')

        # Color según estado
        if estado == 'enviado':
            fg_color = "#1e3a1e"  # Verde oscuro
        elif estado == 'fallido':
            fg_color = "#3a1e1e"  # Rojo oscuro
        else:
            fg_color = "#3a2e1e"  # Naranja oscuro

        fila = ctk.CTkFrame(self.scroll_frame, height=55, fg_color=fg_color)
        fila.pack(fill="x", pady=2)
        fila.pack_propagate(False)

        # Estado (emoji)
        if estado == 'enviado':
            emoji = "✅"
        elif estado == 'fallido':
            emoji = "❌"
        else:
            emoji = "⏳"

        estado_label = ctk.CTkLabel(
            fila,
            text=emoji,
            font=("Segoe UI", 16)
        )
        estado_label.place(relx=0, rely=0.5, anchor="w", relwidth=0.06, x=15)

        # Fecha
        fecha_str = email.get('fecha_envio', '')
        try:
            fecha = datetime.strptime(fecha_str, "%Y-%m-%d %H:%M:%S")
            fecha_texto = fecha.strftime("%d/%m/%Y\n%H:%M")
        except:
            fecha_texto = "N/A"

        fecha_label = ctk.CTkLabel(
            fila,
            text=fecha_texto,
            font=("Segoe UI", 9),
            justify="center"
        )
        fecha_label.place(relx=0.06, rely=0.5, anchor="w", relwidth=0.13)

        # Asunto (truncado)
        asunto = email.get('asunto', 'Sin asunto')
        if len(asunto) > 50:
            asunto = asunto[:47] + "..."

        asunto_label = ctk.CTkLabel(
            fila,
            text=asunto,
            font=("Segoe UI", 11, "bold"),
            anchor="w"
        )
        asunto_label.place(relx=0.19, rely=0.5, anchor="w", relwidth=0.30)

        # Destinatarios (primeros 2)
        try:
            destinatarios_data = email.get('destinatarios', [])
            # Si es string JSON, parsearlo; si ya es lista, usarla directamente
            if isinstance(destinatarios_data, str):
                destinatarios = json.loads(destinatarios_data) if destinatarios_data else []
            else:
                destinatarios = destinatarios_data

            if len(destinatarios) > 2:
                dest_texto = f"{destinatarios[0]}, {destinatarios[1]}\n+{len(destinatarios)-2} más"
            elif len(destinatarios) == 2:
                dest_texto = f"{destinatarios[0]}\n{destinatarios[1]}"
            elif len(destinatarios) == 1:
                dest_texto = destinatarios[0]
            else:
                dest_texto = "Sin destinatarios"
        except:
            dest_texto = "Error al cargar"

        dest_label = ctk.CTkLabel(
            fila,
            text=dest_texto,
            font=("Segoe UI", 9),
            text_color="lightblue",
            anchor="w",
            justify="left"
        )
        dest_label.place(relx=0.49, rely=0.5, anchor="w", relwidth=0.25)

        # Cuenta SMTP
        cuenta = email.get('cuenta_smtp', 'N/A')
        if len(cuenta) > 25:
            cuenta = cuenta[:22] + "..."

        cuenta_label = ctk.CTkLabel(
            fila,
            text=cuenta,
            font=("Segoe UI", 9),
            text_color="gray",
            anchor="w"
        )
        cuenta_label.place(relx=0.74, rely=0.5, anchor="w", relwidth=0.18)

        # Botón ver detalles
        btn_ver = ctk.CTkButton(
            fila,
            text="👁️",
            width=35,
            height=35,
            font=("Segoe UI", 16),
            fg_color="#3498DB",
            hover_color="#2980B9",
            command=lambda email_dict=email: self._ver_detalles(email_dict)
        )
        btn_ver.place(relx=0.92, rely=0.5, anchor="w", relwidth=0.05)

    def _filtrar_historial(self):
        """Filtra el historial según los criterios seleccionados."""
        texto_buscar = self.entry_buscar.get().lower()
        estado_filtro = self.combo_estado.get()
        periodo_filtro = self.combo_periodo.get()

        emails_filtrados = []

        for email in self.historial_actual:
            # Filtro de texto
            if texto_buscar:
                asunto = email.get('asunto', '').lower()
                destinatarios = email.get('destinatarios', '[]').lower()

                if texto_buscar not in asunto and texto_buscar not in destinatarios:
                    continue

            # Filtro de estado
            if estado_filtro != "Todos":
                if email.get('estado', '').lower() != estado_filtro.lower():
                    continue

            # Filtro de período
            if periodo_filtro != "Todos":
                fecha_str = email.get('fecha_envio', '')
                try:
                    fecha_email = datetime.strptime(fecha_str, "%Y-%m-%d %H:%M:%S")
                    ahora = datetime.now()

                    if periodo_filtro == "Hoy":
                        if fecha_email.date() != ahora.date():
                            continue
                    elif periodo_filtro == "Esta semana":
                        dias_diff = (ahora - fecha_email).days
                        if dias_diff > 7:
                            continue
                    elif periodo_filtro == "Este mes":
                        if fecha_email.month != ahora.month or fecha_email.year != ahora.year:
                            continue
                    elif periodo_filtro == "Últimos 3 meses":
                        meses_diff = (ahora.year - fecha_email.year) * 12 + (ahora.month - fecha_email.month)
                        if meses_diff > 3:
                            continue
                except:
                    pass

            emails_filtrados.append(email)

        self._mostrar_emails(emails_filtrados)

    def _ver_detalles(self, email: Dict):
        """Muestra los detalles completos de un email."""
        DetalleEmail(self, email)

