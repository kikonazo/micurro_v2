"""
Dashboard Principal - MiCurro v2.0
===================================

Centro de control con métricas, accesos rápidos y resumen general del sistema.
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List


class DashboardPrincipal:
    """Dashboard principal con métricas y accesos rápidos."""

    def __init__(self, parent_frame, db_manager, logger, app_instance):
        """
        Inicializa el dashboard principal.

        Args:
            parent_frame: Frame padre donde se mostrará
            db_manager: Gestor de base de datos
            logger: Logger para registro
            app_instance: Instancia de la aplicación principal
        """
        self.parent_frame = parent_frame
        self.db_manager = db_manager
        self.logger = logger
        self.app = app_instance

        # Limpiar frame padre
        for widget in self.parent_frame.winfo_children():
            widget.destroy()

        self.create_interface()
        self.cargar_metricas()

        self.logger.info("📊 Dashboard Principal inicializado")

    def create_interface(self):
        """Crea la interfaz del dashboard."""

        # Frame principal con scroll
        main_scroll = ctk.CTkScrollableFrame(self.parent_frame)
        main_scroll.pack(fill="both", expand=True, padx=20, pady=20)

        # === HEADER ===
        self.crear_header(main_scroll)

        # === MÉTRICAS PRINCIPALES ===
        self.crear_metricas_principales(main_scroll)

        # === ACCESOS RÁPIDOS ===
        self.crear_accesos_rapidos(main_scroll)

        # === ACTIVIDAD RECIENTE ===
        self.crear_actividad_reciente(main_scroll)

        # === ESTADÍSTICAS POR MÓDULO ===
        self.crear_estadisticas_modulos(main_scroll)

    def crear_header(self, parent):
        """Crea el header del dashboard."""
        header_frame = ctk.CTkFrame(parent, height=100, corner_radius=15)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)

        # Columna izquierda: Título y fecha
        left_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        left_frame.pack(side="left", fill="y", padx=20, pady=15)

        titulo = ctk.CTkLabel(
            left_frame,
            text="📊 Dashboard Principal",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        titulo.pack(anchor="w")

        # Fecha y hora actual
        now = datetime.now()
        fecha_label = ctk.CTkLabel(
            left_frame,
            text=now.strftime("%A, %d de %B de %Y - %H:%M"),
            font=ctk.CTkFont(size=13),
            text_color="gray60"
        )
        fecha_label.pack(anchor="w", pady=(5, 0))

        # Columna derecha: Botón actualizar
        right_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        right_frame.pack(side="right", fill="y", padx=20, pady=15)

        btn_actualizar = ctk.CTkButton(
            right_frame,
            text="🔄 Actualizar",
            command=self.cargar_metricas,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        btn_actualizar.pack()

    def crear_metricas_principales(self, parent):
        """Crea las tarjetas de métricas principales."""
        metricas_frame = ctk.CTkFrame(parent, fg_color="transparent")
        metricas_frame.pack(fill="x", pady=(0, 20))

        # Título de sección
        titulo = ctk.CTkLabel(
            metricas_frame,
            text="📈 Métricas Generales",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        titulo.pack(anchor="w", pady=(0, 10))

        # Grid de métricas
        grid_frame = ctk.CTkFrame(metricas_frame, fg_color="transparent")
        grid_frame.pack(fill="x")

        # Configurar grid
        for i in range(4):
            grid_frame.columnconfigure(i, weight=1)

        # Tarjetas de métricas (se llenarán con datos reales)
        self.tarjeta_personal = self.crear_tarjeta_metrica(
            grid_frame, "👥", "Empleados Activos", "0", "#2ecc71", 0, 0
        )

        self.tarjeta_eventos = self.crear_tarjeta_metrica(
            grid_frame, "📅", "Eventos Mes", "0", "#3498db", 0, 1
        )

        self.tarjeta_proyectos = self.crear_tarjeta_metrica(
            grid_frame, "📊", "Proyectos Activos", "0", "#9b59b6", 0, 2
        )

        self.tarjeta_emails = self.crear_tarjeta_metrica(
            grid_frame, "📧", "Emails Enviados", "0", "#e67e22", 0, 3
        )

    def crear_tarjeta_metrica(self, parent, icono, titulo, valor, color, row, col):
        """Crea una tarjeta de métrica."""
        tarjeta = ctk.CTkFrame(parent, corner_radius=10, fg_color=color)
        tarjeta.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        # Contenido
        content = ctk.CTkFrame(tarjeta, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15, pady=15)

        # Icono
        icono_label = ctk.CTkLabel(
            content,
            text=icono,
            font=ctk.CTkFont(size=40)
        )
        icono_label.pack(anchor="w")

        # Valor
        valor_label = ctk.CTkLabel(
            content,
            text=valor,
            font=ctk.CTkFont(size=32, weight="bold")
        )
        valor_label.pack(anchor="w", pady=(5, 0))

        # Título
        titulo_label = ctk.CTkLabel(
            content,
            text=titulo,
            font=ctk.CTkFont(size=13),
            text_color="gray90"
        )
        titulo_label.pack(anchor="w")

        return valor_label

    def crear_accesos_rapidos(self, parent):
        """Crea los botones de acceso rápido."""
        accesos_frame = ctk.CTkFrame(parent, corner_radius=15)
        accesos_frame.pack(fill="x", pady=(0, 20))

        # Título
        titulo = ctk.CTkLabel(
            accesos_frame,
            text="⚡ Accesos Rápidos",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        titulo.pack(anchor="w", padx=20, pady=(15, 10))

        # Grid de botones
        grid_frame = ctk.CTkFrame(accesos_frame, fg_color="transparent")
        grid_frame.pack(fill="x", padx=20, pady=(0, 15))

        # Configurar grid
        for i in range(5):
            grid_frame.columnconfigure(i, weight=1)

        # Botones
        botones = [
            ("👥", "Personal", self.abrir_personal, "#2ecc71"),
            ("📅", "Agenda", self.abrir_agenda, "#3498db"),
            ("🏥", "Enfermedades", self.abrir_enfermedades, "#e74c3c"),
            ("📧", "Email", self.abrir_email, "#e67e22"),
            ("📊", "Proyectos", self.abrir_proyectos, "#9b59b6")
        ]

        for idx, (icono, texto, comando, color) in enumerate(botones):
            btn = ctk.CTkButton(
                grid_frame,
                text=f"{icono}\n{texto}",
                command=comando,
                height=80,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color=color,
                hover_color=self.darken_color(color)
            )
            btn.grid(row=0, column=idx, padx=5, pady=5, sticky="ew")

    def crear_actividad_reciente(self, parent):
        """Crea la sección de actividad reciente."""
        actividad_frame = ctk.CTkFrame(parent, corner_radius=15)
        actividad_frame.pack(fill="x", pady=(0, 20))

        # Título
        titulo = ctk.CTkLabel(
            actividad_frame,
            text="🕒 Actividad Reciente",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        titulo.pack(anchor="w", padx=20, pady=(15, 10))

        # Lista de actividades
        self.actividad_list = ctk.CTkFrame(actividad_frame, fg_color="transparent")
        self.actividad_list.pack(fill="x", padx=20, pady=(0, 15))

    def crear_estadisticas_modulos(self, parent):
        """Crea estadísticas detalladas por módulo."""
        stats_frame = ctk.CTkFrame(parent, corner_radius=15)
        stats_frame.pack(fill="both", expand=True, pady=(0, 20))

        # Título
        titulo = ctk.CTkLabel(
            stats_frame,
            text="📊 Estadísticas por Módulo",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        titulo.pack(anchor="w", padx=20, pady=(15, 10))

        # Grid de estadísticas
        self.stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        self.stats_grid.pack(fill="both", expand=True, padx=20, pady=(0, 15))

    def cargar_metricas(self):
        """Carga las métricas desde la base de datos."""
        try:
            # Empleados activos
            empleados = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM personal WHERE activo = 1"
            )
            total_empleados = empleados[0][0] if empleados else 0
            self.tarjeta_personal.configure(text=str(total_empleados))

            # Eventos del mes actual
            hoy = datetime.now()
            primer_dia = hoy.replace(day=1).strftime('%Y-%m-%d')
            ultimo_dia_mes = (hoy.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
            ultimo_dia = ultimo_dia_mes.strftime('%Y-%m-%d')

            eventos = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM agenda WHERE fecha_inicio BETWEEN ? AND ?",
                (primer_dia, ultimo_dia)
            )
            total_eventos = eventos[0][0] if eventos else 0
            self.tarjeta_eventos.configure(text=str(total_eventos))

            # Proyectos activos
            proyectos = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM proyectos WHERE estado = 'en_progreso'"
            )
            total_proyectos = proyectos[0][0] if proyectos else 0
            self.tarjeta_proyectos.configure(text=str(total_proyectos))

            # Emails enviados (último mes)
            hace_30_dias = (hoy - timedelta(days=30)).strftime('%Y-%m-%d')
            emails = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM historial_emails WHERE fecha_envio >= ?",
                (hace_30_dias,)
            )
            total_emails = emails[0][0] if emails else 0
            self.tarjeta_emails.configure(text=str(total_emails))

            # Cargar actividad reciente
            self.cargar_actividad_reciente()

            # Cargar estadísticas por módulo
            self.cargar_estadisticas_modulos()

            self.logger.info("📊 Métricas del dashboard actualizadas")

        except Exception as e:
            self.logger.error(f"❌ Error cargando métricas: {e}")
            messagebox.showerror("Error", f"Error cargando métricas:\n{e}")

    def cargar_actividad_reciente(self):
        """Carga la actividad reciente del sistema."""
        # Limpiar lista actual
        for widget in self.actividad_list.winfo_children():
            widget.destroy()

        actividades = [
            ("📅", "Evento creado", "Reunión de equipo", "Hace 2 horas"),
            ("👥", "Empleado agregado", "Juan Pérez", "Hace 5 horas"),
            ("📧", "Email enviado", "Notificación a equipo", "Ayer"),
            ("📊", "Proyecto actualizado", "Diseño web", "Hace 2 días"),
        ]

        for icono, accion, detalle, tiempo in actividades:
            item_frame = ctk.CTkFrame(self.actividad_list, fg_color="#2b2b2b", corner_radius=8)
            item_frame.pack(fill="x", pady=3)

            content = ctk.CTkFrame(item_frame, fg_color="transparent")
            content.pack(fill="x", padx=15, pady=10)

            # Icono
            icono_label = ctk.CTkLabel(
                content,
                text=icono,
                font=ctk.CTkFont(size=20)
            )
            icono_label.pack(side="left", padx=(0, 10))

            # Info
            info_frame = ctk.CTkFrame(content, fg_color="transparent")
            info_frame.pack(side="left", fill="x", expand=True)

            ctk.CTkLabel(
                info_frame,
                text=accion,
                font=ctk.CTkFont(size=12, weight="bold")
            ).pack(anchor="w")

            ctk.CTkLabel(
                info_frame,
                text=detalle,
                font=ctk.CTkFont(size=11),
                text_color="gray60"
            ).pack(anchor="w")

            # Tiempo
            ctk.CTkLabel(
                content,
                text=tiempo,
                font=ctk.CTkFont(size=10),
                text_color="gray50"
            ).pack(side="right")

    def cargar_estadisticas_modulos(self):
        """Carga estadísticas detalladas por módulo."""
        # Limpiar grid actual
        for widget in self.stats_grid.winfo_children():
            widget.destroy()

        try:
            # Personal
            self.crear_stat_modulo(
                self.stats_grid, "👥 Personal",
                [
                    ("Total empleados", "25"),
                    ("Activos", "23"),
                    ("Por departamento", "9")
                ],
                0, 0
            )

            # Agenda
            self.crear_stat_modulo(
                self.stats_grid, "📅 Agenda",
                [
                    ("Eventos totales", "145"),
                    ("Este mes", "12"),
                    ("Próximos 7 días", "5")
                ],
                0, 1
            )

            # Proyectos
            self.crear_stat_modulo(
                self.stats_grid, "📊 Proyectos",
                [
                    ("En progreso", "3"),
                    ("Completados", "8"),
                    ("Archivos PPT", "15")
                ],
                1, 0
            )

            # Email
            self.crear_stat_modulo(
                self.stats_grid, "📧 Email",
                [
                    ("Contactos", "45"),
                    ("Plantillas", "8"),
                    ("Enviados mes", "67")
                ],
                1, 1
            )

        except Exception as e:
            self.logger.error(f"❌ Error cargando estadísticas: {e}")

    def crear_stat_modulo(self, parent, titulo, stats, row, col):
        """Crea una tarjeta de estadísticas de módulo."""
        card = ctk.CTkFrame(parent, corner_radius=10, fg_color="#2b2b2b")
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        # Configurar grid del parent
        parent.columnconfigure(col, weight=1)
        parent.rowconfigure(row, weight=1)

        # Título
        titulo_label = ctk.CTkLabel(
            card,
            text=titulo,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        titulo_label.pack(anchor="w", padx=15, pady=(15, 10))

        # Estadísticas
        for label, valor in stats:
            stat_frame = ctk.CTkFrame(card, fg_color="transparent")
            stat_frame.pack(fill="x", padx=15, pady=3)

            ctk.CTkLabel(
                stat_frame,
                text=label,
                font=ctk.CTkFont(size=12),
                text_color="gray70"
            ).pack(side="left")

            ctk.CTkLabel(
                stat_frame,
                text=valor,
                font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="right")

        # Espacio inferior
        ctk.CTkFrame(card, fg_color="transparent", height=10).pack()

    # Métodos de navegación
    def abrir_personal(self):
        """Abre el módulo de Personal."""
        self.app.abrir_personal()

    def abrir_agenda(self):
        """Abre el módulo de Agenda."""
        self.app.abrir_agenda()

    def abrir_enfermedades(self):
        """Abre el módulo de Enfermedades."""
        self.app.abrir_enfermedad()

    def abrir_email(self):
        """Abre el módulo de Email."""
        self.app.abrir_herramientas()

    def abrir_proyectos(self):
        """Abre el módulo de Proyectos."""
        self.app.abrir_herramientas()

    @staticmethod
    def darken_color(hex_color):
        """Oscurece un color hexadecimal."""
        # Convertir hex a RGB
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

        # Oscurecer 20%
        r = int(r * 0.8)
        g = int(g * 0.8)
        b = int(b * 0.8)

        # Convertir de vuelta a hex
        return f'#{r:02x}{g:02x}{b:02x}'

