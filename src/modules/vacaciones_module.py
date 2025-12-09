"""
🏖️ Módulo de Vacaciones - MiCurro v2.0
=====================================

Sistema completo de gestión de vacaciones: solicitudes, aprobaciones, calendario y control.
Integrado con CalendarioManager para manejo robusto de fechas y días laborables.
"""

import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime, timedelta, date
import calendar
from pathlib import Path
from .calendario_module import CalendarioManager, CalendarioError
from ..ui.calendario_widget import CalendarioDialog

class VacacionesModule:
    """Módulo de gestión de vacaciones."""
    
    def __init__(self, parent_frame, db_manager, logger):
        """Inicializa el módulo de vacaciones."""
        self.parent_frame = parent_frame
        self.db_manager = db_manager
        self.logger = logger
        self.current_solicitud = None
        self.selected_employee = None
        
        # Inicializar gestor de calendario
        self.calendario = CalendarioManager(logger)
        
        # Limpiar frame padre
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        self.create_interface()
        self.load_solicitudes()
        
        self.logger.info("🏖️ Módulo de Vacaciones inicializado con CalendarioManager")
    
    def create_interface(self):
        """Crea la interfaz del módulo de vacaciones."""
        # Header del módulo
        self.create_header()
        
        # Contenido principal
        main_content = ctk.CTkFrame(self.parent_frame, fg_color="transparent")
        main_content.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Panel izquierdo - Lista de solicitudes
        self.create_solicitudes_panel(main_content)
        
        # Panel derecho - Formulario/Detalles
        self.create_details_panel(main_content)
    
    def create_header(self):
        """Crea el header del módulo."""
        header_frame = ctk.CTkFrame(self.parent_frame, height=80, corner_radius=15)
        header_frame.pack(fill="x", padx=20, pady=20)
        header_frame.pack_propagate(False)
        
        # Título con icono
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left", fill="y", padx=20, pady=15)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="🏖️ Gestión de Vacaciones",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(anchor="w")
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Solicitudes, aprobaciones y control de períodos vacacionales",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        )
        subtitle_label.pack(anchor="w")
        
        # Botones de acción
        actions_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        actions_frame.pack(side="right", fill="y", padx=20, pady=15)
        
        # Botón nueva solicitud
        new_btn = ctk.CTkButton(
            actions_frame,
            text="➕ Nueva Solicitud",
            command=self.nueva_solicitud,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#059669",
            hover_color="#047857"
        )
        new_btn.pack(side="right", padx=(10, 0))
        
        # Botón calendario
        calendar_btn = ctk.CTkButton(
            actions_frame,
            text="📅 Calendario",
            command=self.show_calendar,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#7c3aed",
            hover_color="#6d28d9"
        )
        calendar_btn.pack(side="right", padx=(10, 0))
        
        # Botón estadísticas
        stats_btn = ctk.CTkButton(
            actions_frame,
            text="📊 Estadísticas",
            command=self.show_statistics,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#ea580c",
            hover_color="#c2410c"
        )
        stats_btn.pack(side="right")
    
    def create_solicitudes_panel(self, parent):
        """Crea el panel de lista de solicitudes."""
        list_frame = ctk.CTkFrame(parent, width=400)
        list_frame.pack(side="left", fill="y", padx=(0, 10))
        list_frame.pack_propagate(False)
        
        # Header de la lista
        list_header = ctk.CTkFrame(list_frame, height=50, corner_radius=10)
        list_header.pack(fill="x", padx=10, pady=10)
        list_header.pack_propagate(False)
        
        # Título de la lista
        list_title = ctk.CTkLabel(
            list_header,
            text="📋 Solicitudes de Vacaciones",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        list_title.pack(side="left", padx=15, pady=15)
        
        # Contador de solicitudes
        self.solicitudes_count_label = ctk.CTkLabel(
            list_header,
            text="(0)",
            font=ctk.CTkFont(size=14),
            text_color="gray60"
        )
        self.solicitudes_count_label.pack(side="right", padx=15, pady=15)
        
        # Filtros
        filters_frame = ctk.CTkFrame(list_frame, fg_color="transparent")
        filters_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        # Filtro por estado
        self.estado_filter = ctk.CTkOptionMenu(
            filters_frame,
            values=["Todos", "Pendiente", "Aprobada", "Rechazada"],
            command=self.filter_solicitudes,
            height=30,
            font=ctk.CTkFont(size=11)
        )
        self.estado_filter.pack(side="left", padx=(0, 5))
        
        # Filtro por empleado
        self.employee_filter = ctk.CTkOptionMenu(
            filters_frame,
            values=["Todos los empleados"],
            command=self.filter_solicitudes,
            height=30,
            font=ctk.CTkFont(size=11),
            width=200
        )
        self.employee_filter.pack(side="right", padx=(5, 0))
        
        # Lista scrollable de solicitudes
        self.solicitudes_list = ctk.CTkScrollableFrame(list_frame)
        self.solicitudes_list.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Cargar empleados para filtro
        self.load_employees_filter()
    
    def create_details_panel(self, parent):
        """Crea el panel de detalles/formulario."""
        details_frame = ctk.CTkFrame(parent)
        details_frame.pack(side="right", fill="both", expand=True)
        
        # Header del panel
        details_header = ctk.CTkFrame(details_frame, height=50, corner_radius=10)
        details_header.pack(fill="x", padx=15, pady=15)
        details_header.pack_propagate(False)
        
        self.details_title_label = ctk.CTkLabel(
            details_header,
            text="📝 Detalles de Solicitud",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.details_title_label.pack(side="left", padx=15, pady=15)
        
        # Botones del panel
        details_buttons_frame = ctk.CTkFrame(details_header, fg_color="transparent")
        details_buttons_frame.pack(side="right", padx=15, pady=10)
        
        self.approve_btn = ctk.CTkButton(
            details_buttons_frame,
            text="✅ Aprobar",
            command=self.aprobar_solicitud,
            height=30,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#059669",
            hover_color="#047857",
            state="disabled"
        )
        self.approve_btn.pack(side="right", padx=(5, 0))
        
        self.reject_btn = ctk.CTkButton(
            details_buttons_frame,
            text="❌ Rechazar",
            command=self.rechazar_solicitud,
            height=30,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#dc2626",
            hover_color="#b91c1c",
            state="disabled"
        )
        self.reject_btn.pack(side="right", padx=(5, 0))
        
        self.save_btn = ctk.CTkButton(
            details_buttons_frame,
            text="💾 Guardar",
            command=self.save_solicitud,
            height=30,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            state="disabled"
        )
        self.save_btn.pack(side="right")
        
        # Contenido scrollable
        self.details_scroll = ctk.CTkScrollableFrame(details_frame)
        self.details_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        self.create_form_fields()
    
    def create_form_fields(self):
        """Crea los campos del formulario."""
        # Información del empleado
        self.create_section_title("👤 Información del Empleado")
        
        # Selector de empleado
        self.empleado_frame = ctk.CTkFrame(self.details_scroll, fg_color="transparent")
        self.empleado_frame.pack(fill="x", pady=5)
        
        empleado_label = ctk.CTkLabel(
            self.empleado_frame,
            text="Empleado:",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        empleado_label.pack(anchor="w", pady=(5, 2))
        
        self.empleado_combo = ctk.CTkOptionMenu(
            self.empleado_frame,
            values=["Seleccionar empleado..."],
            height=30,
            font=ctk.CTkFont(size=11),
            command=self.on_employee_selected
        )
        self.empleado_combo.pack(fill="x", pady=(0, 5))
        
        # Información de días disponibles
        self.dias_info_frame = ctk.CTkFrame(self.empleado_frame, fg_color="gray20", corner_radius=8)
        self.dias_info_frame.pack(fill="x", pady=5)
        
        self.dias_info_label = ctk.CTkLabel(
            self.dias_info_frame,
            text="ℹ️ Seleccione un empleado para ver días disponibles",
            font=ctk.CTkFont(size=11),
            text_color="gray60"
        )
        self.dias_info_label.pack(pady=10)
        
        # Período de vacaciones
        self.create_section_title("📅 Período de Vacaciones")
        
        # Fechas con selectores de calendario
        dates_frame = ctk.CTkFrame(self.details_scroll, fg_color="transparent")
        dates_frame.pack(fill="x", pady=5)
        
        # Fecha inicio
        fecha_inicio_frame = ctk.CTkFrame(dates_frame, fg_color="transparent")
        fecha_inicio_frame.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        fecha_inicio_label = ctk.CTkLabel(
            fecha_inicio_frame,
            text="Fecha Inicio:",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        fecha_inicio_label.pack(anchor="w", pady=(5, 2))
        
        # Frame para entry y botón calendario
        inicio_input_frame = ctk.CTkFrame(fecha_inicio_frame, fg_color="transparent")
        inicio_input_frame.pack(fill="x", pady=(0, 5))
        
        self.fecha_inicio_entry = ctk.CTkEntry(
            inicio_input_frame,
            placeholder_text="dd-mm-yyyy",
            height=30,
            font=ctk.CTkFont(size=11)
        )
        self.fecha_inicio_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.fecha_inicio_entry.bind("<KeyRelease>", self.calculate_days)
        
        self.fecha_inicio_btn = ctk.CTkButton(
            inicio_input_frame,
            text="📅",
            width=30,
            height=30,
            command=lambda: self.open_calendar_selector("inicio"),
            font=ctk.CTkFont(size=14)
        )
        self.fecha_inicio_btn.pack(side="right")
        
        # Fecha fin
        fecha_fin_frame = ctk.CTkFrame(dates_frame, fg_color="transparent")
        fecha_fin_frame.pack(side="right", fill="x", expand=True, padx=(5, 0))
        
        fecha_fin_label = ctk.CTkLabel(
            fecha_fin_frame,
            text="Fecha Fin:",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        fecha_fin_label.pack(anchor="w", pady=(5, 2))
        
        # Frame para entry y botón calendario
        fin_input_frame = ctk.CTkFrame(fecha_fin_frame, fg_color="transparent")
        fin_input_frame.pack(fill="x", pady=(0, 5))
        
        self.fecha_fin_entry = ctk.CTkEntry(
            fin_input_frame,
            placeholder_text="dd-mm-yyyy",
            height=30,
            font=ctk.CTkFont(size=11)
        )
        self.fecha_fin_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.fecha_fin_entry.bind("<KeyRelease>", self.calculate_days)
        
        self.fecha_fin_btn = ctk.CTkButton(
            fin_input_frame,
            text="📅",
            width=30,
            height=30,
            command=lambda: self.open_calendar_selector("fin"),
            font=ctk.CTkFont(size=14)
        )
        self.fecha_fin_btn.pack(side="right")
        
        # Días calculados
        self.dias_calculados_frame = ctk.CTkFrame(self.details_scroll, fg_color="gray20", corner_radius=8)
        self.dias_calculados_frame.pack(fill="x", pady=5)
        
        self.dias_calculados_label = ctk.CTkLabel(
            self.dias_calculados_frame,
            text="📊 Días solicitados: 0",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#2563eb"
        )
        self.dias_calculados_label.pack(pady=10)
        
        # Tipo de vacaciones
        self.create_section_title("🏷️ Tipo de Vacaciones")
        
        self.tipo_var = ctk.StringVar(value="Anuales")
        tipos_frame = ctk.CTkFrame(self.details_scroll, fg_color="transparent")
        tipos_frame.pack(fill="x", pady=5)
        
        tipos = ["Anuales", "Personales", "Médicas", "Compensatorias"]
        
        for i, tipo in enumerate(tipos):
            radio = ctk.CTkRadioButton(
                tipos_frame,
                text=tipo,
                variable=self.tipo_var,
                value=tipo,
                font=ctk.CTkFont(size=11)
            )
            if i < 2:
                radio.pack(side="left", padx=(0, 20))
            else:
                if i == 2:
                    # Nueva fila
                    tipos_frame2 = ctk.CTkFrame(self.details_scroll, fg_color="transparent")
                    tipos_frame2.pack(fill="x", pady=(5, 5))
                radio = ctk.CTkRadioButton(
                    tipos_frame2,
                    text=tipo,
                    variable=self.tipo_var,
                    value=tipo,
                    font=ctk.CTkFont(size=11)
                )
                if i == 2:
                    radio.pack(side="left", padx=(0, 20))
                else:
                    radio.pack(side="left")
        
        # Motivo/Observaciones
        self.create_section_title("📝 Motivo y Observaciones")
        
        self.motivo_textbox = ctk.CTkTextbox(
            self.details_scroll,
            height=80,
            font=ctk.CTkFont(size=11)
        )
        self.motivo_textbox.pack(fill="x", pady=5)
        
        # Estado (solo lectura para solicitudes existentes)
        self.create_section_title("📊 Estado de la Solicitud")
        
        self.estado_frame = ctk.CTkFrame(self.details_scroll, fg_color="transparent")
        self.estado_frame.pack(fill="x", pady=5)
        
        self.estado_label = ctk.CTkLabel(
            self.estado_frame,
            text="🔄 Pendiente",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#ea580c"
        )
        self.estado_label.pack(side="left")
        
        # Información adicional (fechas de creación, etc.)
        self.info_adicional_frame = ctk.CTkFrame(self.details_scroll, fg_color="gray20", corner_radius=8)
        self.info_adicional_frame.pack(fill="x", pady=(10, 5))
        
        self.info_adicional_label = ctk.CTkLabel(
            self.info_adicional_frame,
            text="ℹ️ Nueva solicitud",
            font=ctk.CTkFont(size=10),
            text_color="gray60"
        )
        self.info_adicional_label.pack(pady=8)
        
        # Inicialmente deshabilitar campos
        self.toggle_form_fields(False)
        
        # Cargar empleados
        self.load_employees_combo()
    
    def create_section_title(self, title):
        """Crea un título de sección."""
        title_label = ctk.CTkLabel(
            self.details_scroll,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#4A90E2",
            anchor="w"
        )
        title_label.pack(anchor="w", pady=(15, 5))
        
        # Línea separadora
        separator = ctk.CTkFrame(self.details_scroll, height=2, fg_color="gray30")
        separator.pack(fill="x", pady=(0, 10))
    
    def load_employees_filter(self):
        """Carga los empleados para el filtro."""
        try:
            employees = self.db_manager.execute_query(
                "SELECT nombre, apellidos FROM personal WHERE activo = 1 ORDER BY apellidos, nombre"
            )
            
            employee_names = ["Todos los empleados"]
            for emp in employees:
                employee_names.append(f"{emp[0]} {emp[1]}")
            
            self.employee_filter.configure(values=employee_names)
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando empleados para filtro: {e}")
    
    def load_employees_combo(self):
        """Carga los empleados para el combo de selección."""
        try:
            employees = self.db_manager.execute_query(
                "SELECT id, nombre, apellidos FROM personal WHERE activo = 1 ORDER BY apellidos, nombre"
            )
            
            self.employees_data = {}
            employee_names = ["Seleccionar empleado..."]
            
            for emp in employees:
                full_name = f"{emp[1]} {emp[2]}"
                employee_names.append(full_name)
                self.employees_data[full_name] = emp[0]  # Guardar ID
            
            self.empleado_combo.configure(values=employee_names)
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando empleados: {e}")
    
    def load_solicitudes(self):
        """Carga las solicitudes de vacaciones."""
        try:
            solicitudes = self.db_manager.execute_query(
                """SELECT v.id, p.nombre, p.apellidos, v.fecha_inicio, v.fecha_fin, 
                          v.dias_solicitados, v.tipo_vacacion, v.estado, v.fecha_solicitud
                   FROM vacaciones v
                   JOIN personal p ON v.empleado_id = p.id
                   ORDER BY v.fecha_solicitud DESC"""
            )
            
            # Limpiar lista actual
            for widget in self.solicitudes_list.winfo_children():
                widget.destroy()
            
            if solicitudes:
                # Agregar solicitudes a la lista
                for solicitud in solicitudes:
                    self.create_solicitud_card(solicitud)
                
                # Actualizar contador
                self.solicitudes_count_label.configure(text=f"({len(solicitudes)})")
                
                self.logger.info(f"📋 {len(solicitudes)} solicitudes cargadas")
            else:
                # Mostrar estado vacío
                self.show_empty_state()
                self.solicitudes_count_label.configure(text="(0)")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando solicitudes: {e}")
            # Si la tabla no existe, mostrar mensaje informativo
            self.show_empty_state()
            self.solicitudes_count_label.configure(text="(0)")
    
    def create_solicitud_card(self, solicitud):
        """Crea una tarjeta para una solicitud en la lista."""
        card = ctk.CTkFrame(self.solicitudes_list, height=90, corner_radius=8)
        card.pack(fill="x", pady=3)
        card.pack_propagate(False)
        
        # Color del estado
        estado_colors = {
            "pendiente": "#ea580c",
            "aprobada": "#059669", 
            "rechazada": "#dc2626"
        }
        
        estado_color = estado_colors.get(solicitud[7].lower(), "#6b7280")
        
        # Indicador de estado
        status_indicator = ctk.CTkFrame(card, width=4, fg_color=estado_color)
        status_indicator.pack(side="left", fill="y", padx=(5, 10))
        
        # Información de la solicitud
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, pady=8)
        
        # Nombre del empleado
        nombre_label = ctk.CTkLabel(
            info_frame,
            text=f"{solicitud[1]} {solicitud[2]}",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        nombre_label.pack(anchor="w")
        
        # Fechas y días
        fechas_text = f"📅 {solicitud[3]} - {solicitud[4]} ({solicitud[5]} días)"
        fechas_label = ctk.CTkLabel(
            info_frame,
            text=fechas_text,
            font=ctk.CTkFont(size=10),
            text_color="gray60",
            anchor="w"
        )
        fechas_label.pack(anchor="w")
        
        # Tipo y estado
        tipo_estado_text = f"🏷️ {solicitud[6]} • {solicitud[7].upper()}"
        tipo_estado_label = ctk.CTkLabel(
            info_frame,
            text=tipo_estado_text,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=estado_color,
            anchor="w"
        )
        tipo_estado_label.pack(anchor="w")
        
        # Botón de selección
        select_btn = ctk.CTkButton(
            card,
            text="👁️",
            width=30,
            height=30,
            command=lambda: self.select_solicitud(solicitud[0]),
            fg_color="#2563eb",
            hover_color="#1d4ed8"
        )
        select_btn.pack(side="right", padx=8, pady=8)
    
    def show_empty_state(self):
        """Muestra estado vacío cuando no hay solicitudes."""
        empty_frame = ctk.CTkFrame(self.solicitudes_list, fg_color="transparent")
        empty_frame.pack(expand=True, fill="both", pady=50)
        
        empty_icon = ctk.CTkLabel(
            empty_frame,
            text="🏖️",
            font=ctk.CTkFont(size=48)
        )
        empty_icon.pack(pady=(20, 10))
        
        empty_text = ctk.CTkLabel(
            empty_frame,
            text="No hay solicitudes de vacaciones",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="gray60"
        )
        empty_text.pack(pady=(0, 5))
        
        empty_subtitle = ctk.CTkLabel(
            empty_frame,
            text="Cree la primera solicitud usando el botón 'Nueva Solicitud'",
            font=ctk.CTkFont(size=12),
            text_color="gray50"
        )
        empty_subtitle.pack()
    
    def show_filtered_empty_state(self, estado_filter, empleado_filter):
        """Muestra estado vacío cuando los filtros no devuelven resultados."""
        empty_frame = ctk.CTkFrame(self.solicitudes_list, fg_color="transparent")
        empty_frame.pack(expand=True, fill="both", pady=50)
        
        empty_icon = ctk.CTkLabel(
            empty_frame,
            text="🔍",
            font=ctk.CTkFont(size=48)
        )
        empty_icon.pack(pady=(20, 10))
        
        # Mensaje específico según filtros
        if estado_filter != "Todos" and empleado_filter != "Todos los empleados":
            mensaje = f"No hay solicitudes {estado_filter.lower()}\npara {empleado_filter}"
        elif estado_filter != "Todos":
            mensaje = f"No hay solicitudes con estado '{estado_filter}'"
        elif empleado_filter != "Todos los empleados":
            mensaje = f"No hay solicitudes para {empleado_filter}"
        else:
            mensaje = "No hay solicitudes que coincidan con los filtros"
        
        empty_text = ctk.CTkLabel(
            empty_frame,
            text=mensaje,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="gray60",
            justify="center"
        )
        empty_text.pack(pady=(0, 5))
        
        empty_subtitle = ctk.CTkLabel(
            empty_frame,
            text="Modifique los filtros para ver más resultados",
            font=ctk.CTkFont(size=12),
            text_color="gray50"
        )
        empty_subtitle.pack()
    
    def nueva_solicitud(self):
        """Prepara el formulario para una nueva solicitud."""
        self.current_solicitud = None
        self.clear_form()
        self.toggle_form_fields(True)
        self.details_title_label.configure(text="➕ Nueva Solicitud de Vacaciones")
        
        # Habilitar botón guardar, deshabilitar aprobar/rechazar
        self.save_btn.configure(state="normal")
        self.approve_btn.configure(state="disabled")
        self.reject_btn.configure(state="disabled")
        
        self.logger.info("📝 Preparando nueva solicitud de vacaciones")
    
    def select_solicitud(self, solicitud_id):
        """Selecciona una solicitud para ver/editar."""
        try:
            solicitud = self.db_manager.execute_query(
                """SELECT v.*, p.nombre, p.apellidos 
                   FROM vacaciones v
                   JOIN personal p ON v.empleado_id = p.id
                   WHERE v.id = ?""",
                (solicitud_id,)
            )
            
            if solicitud:
                self.current_solicitud = solicitud[0]
                self.load_solicitud_to_form(solicitud[0])
                self.toggle_form_fields(True)
                
                # Configurar botones según estado
                estado = solicitud[0][7].lower()
                if estado == "pendiente":
                    self.save_btn.configure(state="normal")
                    self.approve_btn.configure(state="normal")
                    self.reject_btn.configure(state="normal")
                else:
                    self.save_btn.configure(state="disabled")
                    self.approve_btn.configure(state="disabled")
                    self.reject_btn.configure(state="disabled")
                
                self.details_title_label.configure(
                    text=f"👁️ Solicitud: {solicitud[0][11]} {solicitud[0][12]}"
                )
                
                self.logger.info(f"👁️ Solicitud seleccionada ID: {solicitud_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando solicitud: {e}")
            messagebox.showerror("Error", f"Error cargando solicitud: {e}")
    
    def load_solicitud_to_form(self, solicitud):
        """Carga los datos de una solicitud en el formulario."""
        # Seleccionar empleado
        empleado_name = f"{solicitud[11]} {solicitud[12]}"
        self.empleado_combo.set(empleado_name)
        self.on_employee_selected(empleado_name)
        
        # Fechas
        self.fecha_inicio_entry.delete(0, 'end')
        self.fecha_inicio_entry.insert(0, solicitud[2] or "")
        
        self.fecha_fin_entry.delete(0, 'end')
        self.fecha_fin_entry.insert(0, solicitud[3] or "")
        
        # Tipo (ajustar índice para tipo_vacacion)
        self.tipo_var.set(solicitud[6] or "Anuales")
        
        # Motivo (ajustar índice)
        self.motivo_textbox.delete("1.0", 'end')
        self.motivo_textbox.insert("1.0", solicitud[8] or "")
        
        # Estado (ajustar índice)
        estado = solicitud[7]
        estado_colors = {
            "pendiente": "#ea580c",
            "aprobada": "#059669",
            "aprobado": "#059669",  # Variante
            "rechazada": "#dc2626",
            "rechazado": "#dc2626"  # Variante
        }
        
        estado_emojis = {
            "pendiente": "🔄",
            "aprobada": "✅",
            "aprobado": "✅",
            "rechazada": "❌",
            "rechazado": "❌"
        }
        
        color = estado_colors.get(estado.lower(), "#6b7280")
        emoji = estado_emojis.get(estado.lower(), "📋")
        
        self.estado_label.configure(
            text=f"{emoji} {estado.upper()}",
            text_color=color
        )
        
        # Información adicional (ajustar índices)
        created_at = solicitud[10] if len(solicitud) > 10 else None  # fecha_solicitud
        updated_at = solicitud[11] if len(solicitud) > 11 else None  # fecha_aprobacion
        
        info_text = f"📅 Creada: {created_at or 'N/A'}"
        if updated_at and updated_at != created_at:
            info_text += f"\n🔄 Actualizada: {updated_at}"
        
        self.info_adicional_label.configure(text=info_text)
        
        # Calcular días
        self.calculate_days()
    
    def on_employee_selected(self, selected_name):
        """Maneja la selección de un empleado."""
        if selected_name == "Seleccionar empleado...":
            self.dias_info_label.configure(text="ℹ️ Seleccione un empleado para ver días disponibles")
            return
        
        try:
            # Obtener información del empleado
            employee_id = self.employees_data.get(selected_name)
            if not employee_id:
                return
            
            # Calcular días disponibles (ejemplo: 30 días anuales)
            # En un sistema real, esto vendría de la configuración del empleado
            dias_totales = 30
            
            # Calcular días ya tomados este año
            year = datetime.now().year
            dias_tomados = self.db_manager.execute_query(
                """SELECT COALESCE(SUM(dias_solicitados), 0) 
                   FROM vacaciones 
                   WHERE empleado_id = ? 
                   AND estado = 'aprobada'
                   AND strftime('%Y', fecha_inicio) = ?""",
                (employee_id, str(year))
            )
            
            dias_usados = dias_tomados[0][0] if dias_tomados else 0
            dias_disponibles = dias_totales - dias_usados
            
            # Actualizar información
            info_text = f"📊 Días disponibles: {dias_disponibles} de {dias_totales}\n"
            info_text += f"💼 Días usados este año: {dias_usados}"
            
            color = "#059669" if dias_disponibles > 5 else "#ea580c" if dias_disponibles > 0 else "#dc2626"
            
            self.dias_info_label.configure(
                text=info_text,
                text_color=color
            )
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo info empleado: {e}")
            self.dias_info_label.configure(
                text="⚠️ Error obteniendo información del empleado",
                text_color="#dc2626"
            )
    
    def calculate_days(self, event=None):
        """Calcula los días entre las fechas seleccionadas usando CalendarioManager."""
        try:
            fecha_inicio_str = self.fecha_inicio_entry.get().strip()
            fecha_fin_str = self.fecha_fin_entry.get().strip()
            
            if not fecha_inicio_str or not fecha_fin_str:
                self.dias_calculados_label.configure(text="📊 Días solicitados: 0")
                return
            
            # Validar rango de fechas usando CalendarioManager
            valid, msg, fechas_obj = self.calendario.validate_date_range(fecha_inicio_str, fecha_fin_str)
            
            if not valid:
                self.dias_calculados_label.configure(
                    text=f"⚠️ {msg}",
                    text_color="#dc2626"
                )
                return
            
            fecha_inicio, fecha_fin = fechas_obj
            
            # Calcular días usando CalendarioManager
            resultado = self.calendario.calculate_working_days(fecha_inicio, fecha_fin, incluir_festivos=True)
            
            # Mostrar información detallada
            text = f"📊 Días solicitados: {resultado['dias_laborables']} laborables"
            
            detalles = []
            if resultado['dias_totales'] != resultado['dias_laborables']:
                detalles.append(f"{resultado['dias_totales']} totales")
            if resultado['dias_weekend'] > 0:
                detalles.append(f"{resultado['dias_weekend']} weekend")
            if resultado['dias_festivos'] > 0:
                detalles.append(f"{resultado['dias_festivos']} festivos")
            
            if detalles:
                text += f" ({', '.join(detalles)})"
            
            color = "#2563eb"
            
            # Advertencias para períodos largos o con muchos días no laborables
            if resultado['dias_laborables'] > 20:
                text += "\n⚠️ Período muy extenso"
                color = "#ea580c"
            elif resultado['porcentaje_laborables'] < 50:
                text += f"\n⚠️ Solo {resultado['porcentaje_laborables']}% laborables"
                color = "#ea580c"
            
            self.dias_calculados_label.configure(
                text=text,
                text_color=color
            )
            
        except CalendarioError as e:
            self.dias_calculados_label.configure(
                text=f"⚠️ {str(e)}",
                text_color="#dc2626"
            )
        except Exception as e:
            self.logger.error(f"❌ Error calculando días: {e}")
            self.dias_calculados_label.configure(
                text="⚠️ Error calculando días",
                text_color="#dc2626"
            )
    
    def validate_form(self):
        """Valida los datos del formulario usando CalendarioManager."""
        errors = []
        warnings = []
        
        # Empleado seleccionado
        if self.empleado_combo.get() == "Seleccionar empleado...":
            errors.append("• Debe seleccionar un empleado")
        
        # Obtener fechas
        fecha_inicio_str = self.fecha_inicio_entry.get().strip()
        fecha_fin_str = self.fecha_fin_entry.get().strip()
        
        if not fecha_inicio_str:
            errors.append("• La fecha de inicio es obligatoria")
        if not fecha_fin_str:
            errors.append("• La fecha de fin es obligatoria")
        
        # Si tenemos fechas, validar con CalendarioManager
        if fecha_inicio_str and fecha_fin_str:
            empleado_name = self.empleado_combo.get()
            empleado_id = self.employees_data.get(empleado_name) if empleado_name != "Seleccionar empleado..." else None
            
            # Validación completa de período de vacaciones
            valid, msg, info = self.calendario.validate_vacation_period(
                fecha_inicio_str, fecha_fin_str, empleado_id, self.db_manager
            )
            
            if not valid:
                errors.append(f"• {msg}")
            elif 'warnings' in info and info['warnings']:
                # Agregar advertencias como información adicional
                for warning in info['warnings']:
                    warnings.append(f"⚠️ {warning}")
        
        # Combinar errores y advertencias para mostrar
        all_messages = errors.copy()
        if warnings:
            all_messages.extend(warnings)
        
        return all_messages
    
    def save_solicitud(self):
        """Guarda o actualiza una solicitud."""
        # Validar formulario
        errors = self.validate_form()
        if errors:
            messagebox.showerror("Errores de validación", "\n".join(errors))
            return
        
        try:
            # Preparar datos
            empleado_name = self.empleado_combo.get()
            empleado_id = self.employees_data.get(empleado_name)
            
            # Calcular días laborables usando CalendarioManager
            fecha_inicio_str = self.fecha_inicio_entry.get().strip()
            fecha_fin_str = self.fecha_fin_entry.get().strip()
            
            # Validar y parsear fechas
            valid, msg, fechas_obj = self.calendario.validate_date_range(fecha_inicio_str, fecha_fin_str)
            if not valid:
                raise ValueError(f"Fechas inválidas: {msg}")
            
            fecha_inicio, fecha_fin = fechas_obj
            
            # Calcular días laborables
            resultado_dias = self.calendario.calculate_working_days(fecha_inicio, fecha_fin, incluir_festivos=True)
            dias_laborables = resultado_dias['dias_laborables']
            
            data = {
                'empleado_id': empleado_id,
                'fecha_inicio': self.fecha_inicio_entry.get().strip(),
                'fecha_fin': self.fecha_fin_entry.get().strip(),
                'dias_solicitados': dias_laborables,
                'motivo': self.motivo_textbox.get("1.0", 'end').strip() or None,
                'tipo_vacacion': self.tipo_var.get(),
                'estado': 'pendiente'
            }
            
            if self.current_solicitud:
                # Actualizar solicitud existente
                self.db_manager.execute_query(
                    """UPDATE vacaciones SET 
                       empleado_id=?, fecha_inicio=?, fecha_fin=?, dias_solicitados=?,
                       motivo=?, tipo_vacacion=?
                       WHERE id=?""",
                    (empleado_id, fecha_inicio_str, fecha_fin_str, 
                     dias_laborables, data['motivo'], data['tipo_vacacion'], 
                     self.current_solicitud[0]),
                    fetch=False
                )
                self.logger.info(f"✅ Solicitud actualizada ID: {self.current_solicitud[0]}")
                messagebox.showinfo("Éxito", "Solicitud actualizada correctamente")
                
            else:
                # Crear nueva solicitud
                self.db_manager.execute_query(
                    """INSERT INTO vacaciones 
                       (empleado_id, fecha_inicio, fecha_fin, dias_solicitados, motivo, tipo_vacacion, estado, fecha_solicitud)
                       VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)""",
                    (empleado_id, fecha_inicio_str, fecha_fin_str, 
                     dias_laborables, data['motivo'], data['tipo_vacacion'], data['estado']),
                    fetch=False
                )
                self.logger.info(f"✅ Nueva solicitud creada para: {empleado_name}")
                messagebox.showinfo("Éxito", "Solicitud creada correctamente")
            
            # Recargar lista
            self.load_solicitudes()
            self.clear_form()
            self.toggle_form_fields(False)
            
        except Exception as e:
            self.logger.error(f"❌ Error guardando solicitud: {e}")
            messagebox.showerror("Error", f"Error guardando solicitud: {e}")
    
    def aprobar_solicitud(self):
        """Aprueba una solicitud."""
        if not self.current_solicitud:
            return
        
        result = messagebox.askyesno(
            "Confirmar Aprobación",
            f"¿Está seguro de que desea aprobar esta solicitud de vacaciones?\n\n"
            f"Empleado: {self.current_solicitud[11]} {self.current_solicitud[12]}\n"
            f"Período: {self.current_solicitud[2]} - {self.current_solicitud[3]}\n"
            f"Días: {self.current_solicitud[4]}"
        )
        
        if result:
            try:
                self.db_manager.execute_query(
                    "UPDATE vacaciones SET estado = 'aprobada', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    (self.current_solicitud[0],),
                    fetch=False
                )
                
                self.logger.info(f"✅ Solicitud aprobada ID: {self.current_solicitud[0]}")
                messagebox.showinfo("Éxito", "Solicitud aprobada correctamente")
                
                # Recargar datos
                self.load_solicitudes()
                self.select_solicitud(self.current_solicitud[0])
                
            except Exception as e:
                self.logger.error(f"❌ Error aprobando solicitud: {e}")
                messagebox.showerror("Error", f"Error aprobando solicitud: {e}")
    
    def rechazar_solicitud(self):
        """Rechaza una solicitud."""
        if not self.current_solicitud:
            return
        
        # Solicitar motivo del rechazo
        from tkinter import simpledialog
        motivo = simpledialog.askstring(
            "Motivo del Rechazo",
            "Ingrese el motivo del rechazo (opcional):",
            parent=self.parent_frame
        )
        
        result = messagebox.askyesno(
            "Confirmar Rechazo",
            f"¿Está seguro de que desea rechazar esta solicitud?\n\n"
            f"Empleado: {self.current_solicitud[11]} {self.current_solicitud[12]}\n"
            f"Período: {self.current_solicitud[2]} - {self.current_solicitud[3]}"
        )
        
        if result:
            try:
                # Actualizar estado y motivo de rechazo si se proporcionó
                if motivo:
                    self.db_manager.execute_query(
                        """UPDATE vacaciones SET 
                           estado = 'rechazada', 
                           motivo_rechazo = ?, 
                           updated_at = CURRENT_TIMESTAMP 
                           WHERE id = ?""",
                        (motivo, self.current_solicitud[0]),
                        fetch=False
                    )
                else:
                    self.db_manager.execute_query(
                        "UPDATE vacaciones SET estado = 'rechazada', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (self.current_solicitud[0],),
                        fetch=False
                    )
                
                self.logger.info(f"❌ Solicitud rechazada ID: {self.current_solicitud[0]}")
                messagebox.showinfo("Éxito", "Solicitud rechazada correctamente")
                
                # Recargar datos
                self.load_solicitudes()
                self.select_solicitud(self.current_solicitud[0])
                
            except Exception as e:
                self.logger.error(f"❌ Error rechazando solicitud: {e}")
                messagebox.showerror("Error", f"Error rechazando solicitud: {e}")
    
    def filter_solicitudes(self, value=None):
        """Filtra las solicitudes según los criterios seleccionados."""
        try:
            # Obtener valores de filtros
            estado_filter = self.estado_filter.get()
            empleado_filter = self.employee_filter.get()
            
            self.logger.info(f"🔍 Aplicando filtros - Estado: {estado_filter}, Empleado: {empleado_filter}")

            # Construir consulta base
            query = """SELECT v.id, p.nombre, p.apellidos, v.fecha_inicio, v.fecha_fin, 
                              v.dias_solicitados, v.tipo_vacacion, v.estado, v.fecha_solicitud
                       FROM vacaciones v
                       JOIN personal p ON v.empleado_id = p.id"""
            
            conditions = []
            params = []
            
            # Filtro por estado
            if estado_filter != "Todos":
                conditions.append("v.estado = ?")
                params.append(estado_filter.lower())
            
            # Filtro por empleado
            if empleado_filter != "Todos los empleados":
                # Separar nombre y apellidos
                nombre_completo = empleado_filter.split(' ')
                if len(nombre_completo) >= 2:
                    nombre = nombre_completo[0]
                    apellidos = ' '.join(nombre_completo[1:])
                    conditions.append("(p.nombre = ? AND p.apellidos = ?)")
                    params.extend([nombre, apellidos])
            
            # Agregar condiciones WHERE si existen
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            # Ordenar por fecha de solicitud
            query += " ORDER BY v.fecha_solicitud DESC"
            
            # Log de la consulta para debug
            self.logger.info(f"   Query: {query}")
            self.logger.info(f"   Params: {params}")

            # Ejecutar consulta
            solicitudes = self.db_manager.execute_query(query, tuple(params) if params else None)

            # Log del resultado
            self.logger.info(f"   Resultados: {len(solicitudes) if solicitudes else 0}")

            # Limpiar lista actual
            for widget in self.solicitudes_list.winfo_children():
                widget.destroy()
            
            # Mostrar solicitudes filtradas
            if solicitudes and len(solicitudes) > 0:
                for solicitud in solicitudes:
                    self.create_solicitud_card(solicitud)
                
                # Actualizar contador
                self.solicitudes_count_label.configure(text=f"({len(solicitudes)})")
                
                self.logger.info(f"✅ Filtro aplicado: {len(solicitudes)} solicitudes mostradas")
            else:
                # Mostrar estado vacío con mensaje de filtro
                self.show_filtered_empty_state(estado_filter, empleado_filter)
                self.solicitudes_count_label.configure(text="(0)")
            
        except Exception as e:
            self.logger.error(f"❌ Error aplicando filtros: {e}")
            # En caso de error, cargar todas las solicitudes
            self.load_solicitudes()
    
    def show_calendar(self):
        """Muestra el calendario visual de vacaciones."""
        try:
            # Crear ventana de calendario
            calendar_window = ctk.CTkToplevel(self.parent_frame)
            calendar_window.title("📅 Calendario de Vacaciones - MiCurro")
            calendar_window.geometry("600x750")
            
            # Configurar ventana
            calendar_window.transient(self.parent_frame.winfo_toplevel())
            calendar_window.grab_set()
            
            # Header
            header_frame = ctk.CTkFrame(calendar_window)
            header_frame.pack(fill="x", padx=20, pady=20)
            
            header_label = ctk.CTkLabel(
                header_frame,
                text="📅 Calendario de Vacaciones",
                font=ctk.CTkFont(size=18, weight="bold")
            )
            header_label.pack(pady=15)
            
            # Info de colores
            info_frame = ctk.CTkFrame(calendar_window, fg_color="transparent")
            info_frame.pack(pady=10)
            
            info_text = """🔴 Rojo: Festivos Españoles • 🟠 Naranja: Festivos Holandeses • 🔵 Azul: Hoy • ⚫ Gris: Fines de semana"""
            
            info_label = ctk.CTkLabel(
                info_frame,
                text=info_text,
                font=ctk.CTkFont(size=10),
                text_color="gray60"
            )
            info_label.pack()
            
            # Importar CalendarioWidget
            from ..ui.calendario_widget import CalendarioWidget
            
            def on_date_selected(fecha):
                """Callback cuando se selecciona una fecha."""
                info = self.calendario.get_date_info(fecha)
                es_holandes = self.calendario.is_festivo_holandes(fecha)
                
                status_parts = []
                if es_holandes:
                    status_parts.append("🇳🇱 Festivo Holandés")
                elif info['es_festivo']:
                    status_parts.append("🇪🇸 Festivo Español")
                elif info['es_weekend']:
                    status_parts.append("🏖️ Fin de semana")
                elif info['es_laborable']:
                    status_parts.append("💼 Día laborable")
                
                mensaje = f"📅 {fecha.strftime('%d de %B %Y')}\n\n"
                if status_parts:
                    mensaje += f"📋 {' • '.join(status_parts)}"
                else:
                    mensaje += "📋 Día normal"
                
                # Mostrar info de la fecha
                messagebox.showinfo("Información de Fecha", mensaje)
                
                self.logger.info(f"📅 Fecha seleccionada en calendario: {fecha}")
            
            # Widget de calendario
            calendario_widget = CalendarioWidget(
                calendar_window,
                calendario_manager=self.calendario,
                on_date_selected=on_date_selected
            )
            calendario_widget.pack(fill="both", expand=True, padx=20, pady=20)
            
            # Botón cerrar
            close_btn = ctk.CTkButton(
                calendar_window,
                text="Cerrar",
                command=calendar_window.destroy,
                width=100
            )
            close_btn.pack(pady=(0, 20))
            
            self.logger.info("📅 Calendario visual mostrado")
            
        except Exception as e:
            self.logger.error(f"❌ Error mostrando calendario: {e}")
            messagebox.showerror("Error", f"Error mostrando calendario: {e}")
    
    def show_statistics(self):
        """Muestra estadísticas de vacaciones."""
        try:
            # Estadísticas básicas
            total = self.db_manager.execute_query("SELECT COUNT(*) FROM vacaciones")
            pendientes = self.db_manager.execute_query("SELECT COUNT(*) FROM vacaciones WHERE estado = 'pendiente'")
            aprobadas = self.db_manager.execute_query("SELECT COUNT(*) FROM vacaciones WHERE estado = 'aprobada'")
            rechazadas = self.db_manager.execute_query("SELECT COUNT(*) FROM vacaciones WHERE estado = 'rechazada'")
            
            total_count = total[0][0] if total else 0
            pendientes_count = pendientes[0][0] if pendientes else 0
            aprobadas_count = aprobadas[0][0] if aprobadas else 0
            rechazadas_count = rechazadas[0][0] if rechazadas else 0
            
            message = f"""📊 Estadísticas de Vacaciones
            
📋 Total de solicitudes: {total_count}
🔄 Pendientes: {pendientes_count}
✅ Aprobadas: {aprobadas_count}
❌ Rechazadas: {rechazadas_count}
            """
            
            messagebox.showinfo("Estadísticas", message)
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo estadísticas: {e}")
            messagebox.showerror("Error", f"Error obteniendo estadísticas: {e}")
    
    def open_calendar_selector(self, campo: str):
        """Abre el selector de calendario para un campo específico."""
        try:
            # Determinar fecha inicial
            fecha_inicial = None
            if campo == "inicio":
                fecha_str = self.fecha_inicio_entry.get().strip()
                titulo = "Seleccionar Fecha de Inicio"
            else:  # fin
                fecha_str = self.fecha_fin_entry.get().strip()
                titulo = "Seleccionar Fecha de Fin"
            
            # Intentar parsear fecha existente
            if fecha_str:
                try:
                    fecha_inicial = datetime.strptime(fecha_str, '%d-%m-%Y').date()
                except ValueError:
                    fecha_inicial = None
            
            # Si no hay fecha inicial, usar hoy o fecha de inicio (para fecha fin)
            if not fecha_inicial:
                if campo == "fin":
                    # Para fecha fin, intentar usar fecha inicio como base
                    inicio_str = self.fecha_inicio_entry.get().strip()
                    if inicio_str:
                        try:
                            fecha_inicial = datetime.strptime(inicio_str, '%d-%m-%Y').date()
                        except ValueError:
                            fecha_inicial = date.today()
                    else:
                        fecha_inicial = date.today()
                else:
                    fecha_inicial = date.today()
            
            # Abrir diálogo de calendario
            dialog = CalendarioDialog(
                parent=self.parent_frame.winfo_toplevel(),
                titulo=titulo,
                fecha_inicial=fecha_inicial,
                calendario_manager=self.calendario,
                logger=self.logger
            )
            
            # Esperar resultado
            self.parent_frame.wait_window(dialog)
            resultado = dialog.get_result()
            
            if resultado:
                # Actualizar campo correspondiente
                fecha_formateada = resultado.strftime('%d-%m-%Y')
                
                if campo == "inicio":
                    self.fecha_inicio_entry.delete(0, 'end')
                    self.fecha_inicio_entry.insert(0, fecha_formateada)
                else:  # fin
                    self.fecha_fin_entry.delete(0, 'end')
                    self.fecha_fin_entry.insert(0, fecha_formateada)
                
                # Recalcular días
                self.calculate_days()
                
                self.logger.info(f"📅 Fecha {campo} seleccionada: {fecha_formateada}")
            
        except Exception as e:
            self.logger.error(f"❌ Error abriendo selector de calendario: {e}")
            messagebox.showerror("Error", f"Error abriendo calendario: {e}")
    
    def clear_form(self):
        """Limpia todos los campos del formulario."""
        self.empleado_combo.set("Seleccionar empleado...")
        self.fecha_inicio_entry.delete(0, 'end')
        self.fecha_fin_entry.delete(0, 'end')
        self.tipo_var.set("Anuales")
        self.motivo_textbox.delete("1.0", 'end')
        
        # Resetear información
        self.dias_info_label.configure(
            text="ℹ️ Seleccione un empleado para ver días disponibles",
            text_color="gray60"
        )
        self.dias_calculados_label.configure(
            text="📊 Días solicitados: 0",
            text_color="#2563eb"
        )
        self.estado_label.configure(
            text="🔄 Pendiente",
            text_color="#ea580c"
        )
        self.info_adicional_label.configure(text="ℹ️ Nueva solicitud")
        
        self.details_title_label.configure(text="📝 Detalles de Solicitud")
    
    def toggle_form_fields(self, enabled):
        """Habilita o deshabilita los campos del formulario."""
        state = "normal" if enabled else "disabled"
        
        self.empleado_combo.configure(state=state)
        self.fecha_inicio_entry.configure(state=state)
        self.fecha_fin_entry.configure(state=state)
        self.motivo_textbox.configure(state=state)
        
        # Botones de calendario
        self.fecha_inicio_btn.configure(state=state)
        self.fecha_fin_btn.configure(state=state)
        
        # Los radio buttons no tienen estado, se manejan diferente
        # Por simplicidad, no los deshabilitamos
        
        # Botones
        if not enabled:
            self.save_btn.configure(state="disabled")
            self.approve_btn.configure(state="disabled")
            self.reject_btn.configure(state="disabled")