"""
⭐ Módulo de Performance - Interfaz Principal
============================================
Gestión de producción diaria de empleados
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import datetime, date, timedelta
from .performance_data_manager import PerformanceDataManager
from .performance_stats import PerformanceStats
from .performance_import import PerformanceImporter
from .performance_charts import PerformanceCharts

class PerformanceModule:
    """Módulo de gestión de performance de producción."""
    
    def __init__(self, parent_frame, db_manager, logger):
        """Inicializa el módulo de performance."""
        self.parent_frame = parent_frame
        self.db_manager = db_manager
        self.logger = logger
        
        # Inicializar managers
        self.data_manager = PerformanceDataManager(db_manager, logger)
        self.stats_manager = PerformanceStats(db_manager, logger)
        self.importer = PerformanceImporter(self.data_manager, logger)
        self.charts = PerformanceCharts(self.stats_manager, logger)
        
        self.current_record = None
        self.empleados_cache = []
        
        # Limpiar frame padre
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        self.create_interface()
        self.cargar_empleados()
        self.load_filter_options()  # Cargar después de tener empleados
        self.load_records()
        
        self.logger.info("⭐ Módulo de Performance inicializado")
    
    def create_interface(self):
        """Crea la interfaz del módulo."""
        # Header
        self.create_header()
        
        # Contenido principal
        main_content = ctk.CTkFrame(self.parent_frame, fg_color="transparent")
        main_content.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Panel superior - Filtros y estadísticas
        self.create_stats_panel(main_content)
        
        # Panel central dividido en dos
        central_panel = ctk.CTkFrame(main_content, fg_color="transparent")
        central_panel.pack(fill="both", expand=True, pady=(10, 0))
        
        # Panel izquierdo - Lista de registros
        self.create_records_list_panel(central_panel)
        
        # Panel derecho - Formulario
        self.create_form_panel(central_panel)
    
    def create_header(self):
        """Crea el header del módulo."""
        header_frame = ctk.CTkFrame(self.parent_frame, height=80, corner_radius=15)
        header_frame.pack(fill="x", padx=20, pady=20)
        header_frame.pack_propagate(False)
        
        # Título
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left", fill="y", padx=20, pady=15)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="⭐ Performance de Producción",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(anchor="w")
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Registros de producción diaria y KPIs",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        )
        subtitle_label.pack(anchor="w")
        
        # Botones de acción
        actions_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        actions_frame.pack(side="right", fill="y", padx=20, pady=15)
        
        # Botón nuevo registro
        new_btn = ctk.CTkButton(
            actions_frame,
            text="➕ Nuevo Registro",
            command=self.new_record,
            width=140,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#10b981",
            hover_color="#059669"
        )
        new_btn.pack(side="left", padx=5)
        
        # Botón importar CSV
        import_btn = ctk.CTkButton(
            actions_frame,
            text="📥 Importar CSV",
            command=self.import_csv,
            width=140,
            height=35,
            font=ctk.CTkFont(size=13),
            fg_color="#3b82f6",
            hover_color="#2563eb"
        )
        import_btn.pack(side="left", padx=5)
        
        # Botón estadísticas
        stats_btn = ctk.CTkButton(
            actions_frame,
            text="📊 Estadísticas",
            command=self.show_statistics,
            width=140,
            height=35,
            font=ctk.CTkFont(size=13),
            fg_color="#8b5cf6",
            hover_color="#7c3aed"
        )
        stats_btn.pack(side="left", padx=5)
    
    def create_stats_panel(self, parent):
        """Crea el panel de estadísticas resumidas."""
        stats_frame = ctk.CTkFrame(parent, corner_radius=15)
        stats_frame.pack(fill="x", pady=(0, 10))
        
        # Título del panel
        title_label = ctk.CTkLabel(
            stats_frame,
            text="📊 Resumen General",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(anchor="w", padx=20, pady=(15, 10))
        
        # Grid de estadísticas
        grid_frame = ctk.CTkFrame(stats_frame, fg_color="transparent")
        grid_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Crear tarjetas de estadísticas
        self.stat_registros = self.create_stat_card(grid_frame, "📋", "Registros", "0", 0)
        self.stat_empleados = self.create_stat_card(grid_frame, "👥", "Empleados", "0", 1)
        self.stat_contenedores = self.create_stat_card(grid_frame, "📦", "Contenedores", "0", 2)
        self.stat_lineas = self.create_stat_card(grid_frame, "📊", "Líneas", "0", 3)
        self.stat_cont_hora = self.create_stat_card(grid_frame, "⏱️", "Lín/Hora", "0", 4)
        self.stat_validados = self.create_stat_card(grid_frame, "✅", "Validados", "0%", 5)
        
        # ===== FILTROS COMPACTOS =====
        filters_frame = ctk.CTkFrame(stats_frame, fg_color="#2b2b2b", corner_radius=10)
        filters_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        # Configurar grid para layout compacto
        filters_frame.grid_columnconfigure((0, 2, 4, 6), weight=0)  # Labels
        filters_frame.grid_columnconfigure((1, 3, 5, 7), weight=1)  # Inputs
        
        # Título
        filter_title = ctk.CTkLabel(
            filters_frame,
            text="🔍 Filtros",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        filter_title.grid(row=0, column=0, columnspan=8, sticky="w", padx=15, pady=(8, 5))
        
        # FILA 1: Período rápido, Fechas personalizadas, Botones
        ctk.CTkLabel(filters_frame, text="Período:", font=ctk.CTkFont(size=11)).grid(
            row=1, column=0, padx=(15, 5), pady=5, sticky="e")
        
        self.quick_filter_var = ctk.StringVar(value="Todos")
        self.quick_filter_combo = ctk.CTkComboBox(
            filters_frame,
            variable=self.quick_filter_var,
            values=["Todos", "Hoy", "Ayer", "Esta semana", "Este mes", "Personalizado"],
            command=self.on_quick_filter_change,
            width=120,
            font=ctk.CTkFont(size=10)
        )
        self.quick_filter_combo.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        
        ctk.CTkLabel(filters_frame, text="Desde:", font=ctk.CTkFont(size=11)).grid(
            row=1, column=2, padx=(10, 5), pady=5, sticky="e")
        
        self.fecha_desde_entry = ctk.CTkEntry(
            filters_frame,
            placeholder_text="dd-mm-yyyy",
            width=95,
            font=ctk.CTkFont(size=10),
            state="disabled"
        )
        self.fecha_desde_entry.grid(row=1, column=3, padx=5, pady=5, sticky="ew")
        
        ctk.CTkLabel(filters_frame, text="Hasta:", font=ctk.CTkFont(size=11)).grid(
            row=1, column=4, padx=(10, 5), pady=5, sticky="e")
        
        self.fecha_hasta_entry = ctk.CTkEntry(
            filters_frame,
            placeholder_text="dd-mm-yyyy",
            width=95,
            font=ctk.CTkFont(size=10),
            state="disabled"
        )
        self.fecha_hasta_entry.grid(row=1, column=5, padx=5, pady=5, sticky="ew")
        
        # Botones en la misma fila
        ctk.CTkButton(
            filters_frame,
            text="🔍 Aplicar",
            command=self.apply_filters,
            width=90,
            height=28,
            font=ctk.CTkFont(size=10, weight="bold"),
            fg_color="#3b82f6",
            hover_color="#2563eb"
        ).grid(row=1, column=6, padx=(15, 5), pady=5)
        
        ctk.CTkButton(
            filters_frame,
            text="🔄 Limpiar",
            command=self.clear_filters,
            width=90,
            height=28,
            font=ctk.CTkFont(size=10),
            fg_color="gray50",
            hover_color="gray40"
        ).grid(row=1, column=7, padx=(5, 15), pady=5)
        
        # FILA 2: Empleado y Departamento
        ctk.CTkLabel(filters_frame, text="Empleado:", font=ctk.CTkFont(size=11)).grid(
            row=2, column=0, padx=(15, 5), pady=(5, 8), sticky="e")
        
        self.empleado_filter_var = ctk.StringVar(value="Todos")
        self.empleado_filter_combo = ctk.CTkComboBox(
            filters_frame,
            variable=self.empleado_filter_var,
            values=["Todos"],
            width=180,
            font=ctk.CTkFont(size=10)
        )
        self.empleado_filter_combo.grid(row=2, column=1, columnspan=3, padx=5, pady=(5, 8), sticky="ew")
        
        ctk.CTkLabel(filters_frame, text="Departamento:", font=ctk.CTkFont(size=11)).grid(
            row=2, column=4, padx=(10, 5), pady=(5, 8), sticky="e")
        
        self.dept_filter_var = ctk.StringVar(value="Todos")
        self.dept_filter_combo = ctk.CTkComboBox(
            filters_frame,
            variable=self.dept_filter_var,
            values=["Todos"],
            width=120,
            font=ctk.CTkFont(size=10)
        )
        self.dept_filter_combo.grid(row=2, column=5, columnspan=3, padx=5, pady=(5, 8), sticky="ew")
    
    def create_stat_card(self, parent, icon, label, value, column):
        """Crea una tarjeta de estadística."""
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=0, column=column, padx=5, pady=5, sticky="ew")
        parent.grid_columnconfigure(column, weight=1)
        
        icon_label = ctk.CTkLabel(card, text=icon, font=ctk.CTkFont(size=24))
        icon_label.pack(pady=(10, 0))
        
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=20, weight="bold")
        )
        value_label.pack()
        
        text_label = ctk.CTkLabel(
            card,
            text=label,
            font=ctk.CTkFont(size=10),
            text_color="gray60"
        )
        text_label.pack(pady=(0, 10))
        
        return value_label  # Retornar el label del valor para actualizarlo después
    
    def create_records_list_panel(self, parent):
        """Crea el panel de lista de registros."""
        list_panel = ctk.CTkFrame(parent, corner_radius=15)
        list_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Header de la lista
        list_header = ctk.CTkFrame(list_panel, fg_color="transparent")
        list_header.pack(fill="x", padx=15, pady=15)
        
        title_label = ctk.CTkLabel(
            list_header,
            text="📋 Registros de Producción",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(side="left")
        
        self.record_count_label = ctk.CTkLabel(
            list_header,
            text="(0)",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        )
        self.record_count_label.pack(side="left", padx=5)
        
        # Búsqueda
        search_frame = ctk.CTkFrame(list_panel, fg_color="transparent")
        search_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Buscar por empleado u observaciones...",
            height=35,
            font=ctk.CTkFont(size=12)
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind('<KeyRelease>', self.on_search)
        
        search_clear_btn = ctk.CTkButton(
            search_frame,
            text="✖",
            width=35,
            height=35,
            command=self.clear_search,
            fg_color="gray30",
            hover_color="gray40"
        )
        search_clear_btn.pack(side="right")
        
        # Scrollable frame para la lista
        self.records_list = ctk.CTkScrollableFrame(
            list_panel,
            fg_color="transparent"
        )
        self.records_list.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    
    def create_form_panel(self, parent):
        """Crea el panel del formulario."""
        form_panel = ctk.CTkFrame(parent, corner_radius=15, width=400)
        form_panel.pack(side="right", fill="both", padx=(10, 0))
        form_panel.pack_propagate(False)
        
        # Header del formulario
        form_header = ctk.CTkFrame(form_panel, fg_color="transparent")
        form_header.pack(fill="x", padx=20, pady=15)
        
        self.form_title_label = ctk.CTkLabel(
            form_header,
            text="📝 Información del Registro",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.form_title_label.pack(anchor="w")
        
        # Formulario scrollable
        form_scroll = ctk.CTkScrollableFrame(form_panel, fg_color="transparent")
        form_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        # Campos del formulario
        self.create_form_fields(form_scroll)
        
        # Botones del formulario
        self.create_form_buttons(form_panel)
        
        # Inicialmente deshabilitar campos
        self.toggle_form_fields(False)
    
    def create_form_fields(self, parent):
        """Crea los campos del formulario."""
        
        # Empleado (ComboBox)
        empleado_label = ctk.CTkLabel(parent, text="Empleado: *", font=ctk.CTkFont(size=12, weight="bold"))
        empleado_label.pack(anchor="w", pady=(10, 2))
        
        self.empleado_combobox = ctk.CTkComboBox(
            parent,
            values=["Cargando..."],
            font=ctk.CTkFont(size=11),
            state="readonly"
        )
        self.empleado_combobox.pack(fill="x", pady=(0, 10))
        
        # Fecha
        fecha_label = ctk.CTkLabel(parent, text="Fecha: *", font=ctk.CTkFont(size=12, weight="bold"))
        fecha_label.pack(anchor="w", pady=(0, 2))
        
        self.fecha_entry = ctk.CTkEntry(
            parent,
            placeholder_text="dd-mm-yyyy",
            font=ctk.CTkFont(size=11)
        )
        self.fecha_entry.pack(fill="x", pady=(0, 10))
        
        # Contenedores
        contenedores_label = ctk.CTkLabel(parent, text="Contenedores:", font=ctk.CTkFont(size=12, weight="bold"))
        contenedores_label.pack(anchor="w", pady=(0, 2))
        
        self.contenedores_entry = ctk.CTkEntry(
            parent,
            placeholder_text="0",
            font=ctk.CTkFont(size=11)
        )
        self.contenedores_entry.pack(fill="x", pady=(0, 10))
        
        # Líneas
        lineas_label = ctk.CTkLabel(parent, text="Líneas:", font=ctk.CTkFont(size=12, weight="bold"))
        lineas_label.pack(anchor="w", pady=(0, 2))
        
        self.lineas_entry = ctk.CTkEntry(
            parent,
            placeholder_text="0",
            font=ctk.CTkFont(size=11)
        )
        self.lineas_entry.pack(fill="x", pady=(0, 10))
        
        # Turno
        turno_label = ctk.CTkLabel(parent, text="Turno:", font=ctk.CTkFont(size=12, weight="bold"))
        turno_label.pack(anchor="w", pady=(0, 2))
        
        self.turno_combobox = ctk.CTkComboBox(
            parent,
            values=["Mañana", "Tarde", "Noche"],
            font=ctk.CTkFont(size=11),
            state="readonly"
        )
        self.turno_combobox.set("Mañana")
        self.turno_combobox.pack(fill="x", pady=(0, 10))
        
        # Horas trabajadas
        horas_label = ctk.CTkLabel(parent, text="Horas Trabajadas:", font=ctk.CTkFont(size=12, weight="bold"))
        horas_label.pack(anchor="w", pady=(0, 2))
        
        self.horas_entry = ctk.CTkEntry(
            parent,
            placeholder_text="8.0",
            font=ctk.CTkFont(size=11)
        )
        self.horas_entry.insert(0, "8.0")
        self.horas_entry.pack(fill="x", pady=(0, 10))
        
        # Departamento
        dept_label = ctk.CTkLabel(parent, text="Departamento:", font=ctk.CTkFont(size=12, weight="bold"))
        dept_label.pack(anchor="w", pady=(0, 2))
        
        self.departamento_combobox = ctk.CTkComboBox(
            parent,
            values=["", "LP", "MP", "RV", "SC", "SK", "RT", "LF", "WW", "RCY"],
            font=ctk.CTkFont(size=11),
            state="readonly"
        )
        self.departamento_combobox.set("")
        self.departamento_combobox.pack(fill="x", pady=(0, 10))
        
        # Observaciones
        obs_label = ctk.CTkLabel(parent, text="Observaciones:", font=ctk.CTkFont(size=12, weight="bold"))
        obs_label.pack(anchor="w", pady=(0, 2))
        
        self.observaciones_textbox = ctk.CTkTextbox(
            parent,
            height=80,
            font=ctk.CTkFont(size=11)
        )
        self.observaciones_textbox.pack(fill="x", pady=(0, 10))
        
        # Validado
        self.validado_var = ctk.BooleanVar(value=False)
        self.validado_checkbox = ctk.CTkCheckBox(
            parent,
            text="✅ Registro Validado",
            variable=self.validado_var,
            font=ctk.CTkFont(size=12)
        )
        self.validado_checkbox.pack(anchor="w", pady=(5, 10))
        
        # KPIs calculados (solo lectura)
        kpi_frame = ctk.CTkFrame(parent, corner_radius=10, fg_color="gray20")
        kpi_frame.pack(fill="x", pady=(10, 5))
        
        kpi_title = ctk.CTkLabel(
            kpi_frame,
            text="📊 KPIs Calculados",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        kpi_title.pack(anchor="w", padx=10, pady=(10, 5))
        
        self.kpi_cont_hora_label = ctk.CTkLabel(
            kpi_frame,
            text="Cont/Hora: 0.00",
            font=ctk.CTkFont(size=10),
            text_color="gray60"
        )
        self.kpi_cont_hora_label.pack(anchor="w", padx=10, pady=2)
        
        self.kpi_lin_hora_label = ctk.CTkLabel(
            kpi_frame,
            text="Lín/Hora: 0.00",
            font=ctk.CTkFont(size=10),
            text_color="gray60"
        )
        self.kpi_lin_hora_label.pack(anchor="w", padx=10, pady=2)
        
        self.kpi_lin_cont_label = ctk.CTkLabel(
            kpi_frame,
            text="Lín/Cont: 0.00",
            font=ctk.CTkFont(size=10),
            text_color="gray60"
        )
        self.kpi_lin_cont_label.pack(anchor="w", padx=10, pady=(2, 10))
        
        # Bind para actualizar KPIs al cambiar valores
        self.contenedores_entry.bind('<KeyRelease>', lambda e: self.update_kpis_preview())
        self.lineas_entry.bind('<KeyRelease>', lambda e: self.update_kpis_preview())
        self.horas_entry.bind('<KeyRelease>', lambda e: self.update_kpis_preview())
    
    def create_form_buttons(self, parent):
        """Crea los botones del formulario."""
        buttons_frame = ctk.CTkFrame(parent, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        self.save_btn = ctk.CTkButton(
            buttons_frame,
            text="💾 Guardar",
            command=self.save_record,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#10b981",
            hover_color="#059669"
        )
        self.save_btn.pack(fill="x", pady=(0, 5))
        
        self.cancel_btn = ctk.CTkButton(
            buttons_frame,
            text="✖ Cancelar",
            command=self.cancel_edit,
            height=35,
            font=ctk.CTkFont(size=13),
            fg_color="gray50",
            hover_color="gray40"
        )
        self.cancel_btn.pack(fill="x")
    
    # Continuará en la siguiente parte...
    def cargar_empleados(self):
        """Carga la lista de empleados activos."""
        try:
            empleados = self.db_manager.execute_query(
                "SELECT id, nombre, apellidos FROM personal WHERE activo = 1 ORDER BY apellidos, nombre"
            )
            
            self.empleados_cache = empleados
            nombres = [f"{emp[1]} {emp[2]}" for emp in empleados]
            
            self.empleado_combobox.configure(values=nombres if nombres else ["No hay empleados"])
            if nombres:
                self.empleado_combobox.set("")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando empleados: {e}")
    
    def load_records(self):
        """Carga los registros de producción."""
        try:
            records = self.data_manager.listar_registros(orden='fecha DESC', limite=100)
            
            # Limpiar lista
            for widget in self.records_list.winfo_children():
                widget.destroy()
            
            # Agregar registros
            for record in records:
                self.create_record_card(record)
            
            # Actualizar contador
            self.record_count_label.configure(text=f"({len(records)})")
            
            # Actualizar estadísticas
            self.update_stats()
            
            self.logger.info(f"📋 {len(records)} registros cargados")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando registros: {e}")
            messagebox.showerror("Error", f"Error cargando registros: {e}")
    
    def create_record_card(self, record):
        """Crea una tarjeta para un registro."""
        card = ctk.CTkFrame(self.records_list, height=90, corner_radius=8)
        card.pack(fill="x", pady=2)
        card.pack_propagate(False)
        
        # Indicador de validación
        validado_color = "#10b981" if record[10] else "#f59e0b"
        indicator = ctk.CTkFrame(card, width=4, fg_color=validado_color)
        indicator.pack(side="left", fill="y", padx=(5, 10))
        
        # Información
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, pady=10)
        
        # Nombre del empleado
        nombre_text = f"{record[16]} {record[17]}"  # nombre, apellidos del JOIN (índices correctos)
        fecha_text = record[2]  # fecha
        header_label = ctk.CTkLabel(
            info_frame,
            text=nombre_text,
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        header_label.pack(anchor="w")
        
        # Datos de producción
        turno = record[5]  # turno
        dept = record[8] if record[8] else "N/A"  # departamento
        details_text = f"📅 {fecha_text} • 🕐 {turno} • 🏢 {dept} • 📦 {record[3]} cont • 📊 {record[4]} lín"
        details_label = ctk.CTkLabel(
            info_frame,
            text=details_text,
            font=ctk.CTkFont(size=10),
            text_color="gray60",
            anchor="w"
        )
        details_label.pack(anchor="w")
        
        # KPIs
        horas = record[6]
        cont_hora = round(record[3] / horas, 2) if horas > 0 else 0
        lin_hora = round(record[4] / horas, 2) if horas > 0 else 0
        kpi_text = f"⚡ {cont_hora} cont/h • {lin_hora} lín/h • {horas}h trabajadas"
        kpi_label = ctk.CTkLabel(
            info_frame,
            text=kpi_text,
            font=ctk.CTkFont(size=9),
            text_color="#10b981",
            anchor="w"
        )
        kpi_label.pack(anchor="w")
        
        # Botones
        actions_frame = ctk.CTkFrame(card, fg_color="transparent", width=60)
        actions_frame.pack(side="right", fill="y", padx=5)
        actions_frame.pack_propagate(False)
        
        edit_btn = ctk.CTkButton(
            actions_frame,
            text="✏️",
            width=25,
            height=25,
            command=lambda: self.edit_record(record[0]),
            fg_color="#3b82f6",
            hover_color="#2563eb"
        )
        edit_btn.pack(pady=(5, 2))
        
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            width=25,
            height=25,
            command=lambda: self.delete_record(record[0], nombre_text),
            fg_color="#ef4444",
            hover_color="#dc2626"
        )
        delete_btn.pack(pady=2)
    
    def update_stats(self):
        """Actualiza las estadísticas generales."""
        try:
            stats = self.stats_manager.obtener_estadisticas_generales()
            
            if stats:
                self.stat_registros.configure(text=str(stats['total_registros']))
                self.stat_empleados.configure(text=str(stats['total_empleados']))
                self.stat_contenedores.configure(text=str(stats['total_contenedores']))
                self.stat_lineas.configure(text=str(stats['total_lineas']))
                self.stat_cont_hora.configure(text=f"{stats['lin_por_hora_global']:.2f}")
                
                porcentaje_validados = 0
                if stats['total_registros'] > 0:
                    porcentaje_validados = (stats['registros_validados'] / stats['total_registros']) * 100
                
                self.stat_validados.configure(text=f"{porcentaje_validados:.0f}%")
            
        except Exception as e:
            self.logger.error(f"❌ Error actualizando estadísticas: {e}")
    
    def load_filter_options(self):
        """Carga las opciones de empleados y departamentos para los filtros."""
        try:
            # Cargar empleados
            empleados_list = ["Todos"]
            for emp in self.empleados_cache:
                empleados_list.append(f"{emp[1]} {emp[2]}")
            self.empleado_filter_combo.configure(values=empleados_list)
            
            # Cargar departamentos
            query = "SELECT DISTINCT departamento FROM performance_produccion WHERE departamento IS NOT NULL ORDER BY departamento"
            departamentos = self.db_manager.execute_query(query)
            dept_list = ["Todos"] + [d[0] for d in departamentos if d[0]]
            self.dept_filter_combo.configure(values=dept_list)
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando opciones de filtro: {e}")
    
    def on_quick_filter_change(self, choice):
        """Maneja el cambio en el selector rápido de período."""
        from datetime import date, timedelta
        
        if choice == "Personalizado":
            # Habilitar campos de fecha personalizados
            self.fecha_desde_entry.configure(state="normal")
            self.fecha_hasta_entry.configure(state="normal")
        else:
            # Deshabilitar campos personalizados
            self.fecha_desde_entry.configure(state="disabled")
            self.fecha_hasta_entry.configure(state="disabled")
            
            # Calcular fechas según la selección
            hoy = date.today()
            
            if choice == "Hoy":
                fecha_desde = hoy
                fecha_hasta = hoy
            elif choice == "Ayer":
                ayer = hoy - timedelta(days=1)
                fecha_desde = ayer
                fecha_hasta = ayer
            elif choice == "Esta semana":
                # Lunes de esta semana
                inicio_semana = hoy - timedelta(days=hoy.weekday())
                fecha_desde = inicio_semana
                fecha_hasta = hoy
            elif choice == "Este mes":
                # Primer día del mes
                fecha_desde = hoy.replace(day=1)
                fecha_hasta = hoy
            else:  # "Todos"
                self.fecha_desde_entry.delete(0, 'end')
                self.fecha_hasta_entry.delete(0, 'end')
                return
            
            # Actualizar campos (aunque estén deshabilitados, para mostrar las fechas)
            self.fecha_desde_entry.configure(state="normal")
            self.fecha_hasta_entry.configure(state="normal")
            self.fecha_desde_entry.delete(0, 'end')
            self.fecha_hasta_entry.delete(0, 'end')
            self.fecha_desde_entry.insert(0, fecha_desde.strftime('%d-%m-%Y'))
            self.fecha_hasta_entry.insert(0, fecha_hasta.strftime('%d-%m-%Y'))
            self.fecha_desde_entry.configure(state="disabled")
            self.fecha_hasta_entry.configure(state="disabled")
    
    def toggle_form_fields(self, enabled):
        """Habilita o deshabilita los campos del formulario."""
        combo_state = "readonly" if enabled else "disabled"
        field_state = "normal" if enabled else "disabled"
        
        self.empleado_combobox.configure(state=combo_state)
        self.fecha_entry.configure(state=field_state)
        self.contenedores_entry.configure(state=field_state)
        self.lineas_entry.configure(state=field_state)
        self.turno_combobox.configure(state=combo_state)
        self.horas_entry.configure(state=field_state)
        self.departamento_combobox.configure(state=combo_state)
        self.observaciones_textbox.configure(state=field_state)
        self.validado_checkbox.configure(state=field_state)
        
        button_state = "normal" if enabled else "disabled"
        self.save_btn.configure(state=button_state)
        self.cancel_btn.configure(state=button_state)
    
    def new_record(self):
        """Prepara el formulario para un nuevo registro."""
        self.current_record = None
        self.clear_form()
        self.toggle_form_fields(True)
        self.form_title_label.configure(text="➕ Nuevo Registro de Producción")
        # Poner fecha de hoy por defecto
        self.fecha_entry.insert(0, datetime.now().strftime('%d-%m-%Y'))
        self.logger.info("📝 Preparando nuevo registro")
    
    def clear_form(self):
        """Limpia el formulario."""
        self.empleado_combobox.set("")
        self.fecha_entry.delete(0, 'end')
        self.contenedores_entry.delete(0, 'end')
        self.lineas_entry.delete(0, 'end')
        self.turno_combobox.set("Mañana")
        self.horas_entry.delete(0, 'end')
        self.horas_entry.insert(0, "8.0")
        self.departamento_combobox.set("")
        self.observaciones_textbox.delete("1.0", 'end')
        self.validado_var.set(False)
        self.update_kpis_preview()
    
    def update_kpis_preview(self):
        """Actualiza la vista previa de KPIs."""
        try:
            contenedores = float(self.contenedores_entry.get() or 0)
            lineas = float(self.lineas_entry.get() or 0)
            horas = float(self.horas_entry.get() or 8.0)
            
            cont_hora = round(contenedores / horas, 2) if horas > 0 else 0
            lin_hora = round(lineas / horas, 2) if horas > 0 else 0
            lin_cont = round(lineas / contenedores, 2) if contenedores > 0 else 0
            
            self.kpi_cont_hora_label.configure(text=f"Cont/Hora: {cont_hora}")
            self.kpi_lin_hora_label.configure(text=f"Lín/Hora: {lin_hora}")
            self.kpi_lin_cont_label.configure(text=f"Lín/Cont: {lin_cont}")
            
        except ValueError:
            pass
    
    def save_record(self):
        """Guarda el registro actual."""
        try:
            # Validar campos
            if not self.empleado_combobox.get():
                messagebox.showerror("Error", "Debe seleccionar un empleado")
                return
            
            if not self.fecha_entry.get():
                messagebox.showerror("Error", "La fecha es obligatoria")
                return
            
            # Obtener ID del empleado seleccionado
            empleado_selec = self.empleado_combobox.get()
            empleado_id = None
            for emp in self.empleados_cache:
                if f"{emp[1]} {emp[2]}" == empleado_selec:
                    empleado_id = emp[0]
                    break
            
            if not empleado_id:
                messagebox.showerror("Error", "Empleado no válido")
                return
            
            # Convertir fecha a formato BD
            try:
                fecha_obj = datetime.strptime(self.fecha_entry.get(), '%d-%m-%Y')
                fecha_bd = fecha_obj.strftime('%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Formato de fecha inválido (use dd-mm-yyyy)")
                return
            
            # Preparar datos
            datos = {
                'empleado_id': empleado_id,
                'fecha': fecha_bd,
                'contenedores': int(self.contenedores_entry.get() or 0),
                'lineas': int(self.lineas_entry.get() or 0),
                'turno': self.turno_combobox.get(),
                'horas_trabajadas': float(self.horas_entry.get() or 8.0),
                'observaciones': self.observaciones_textbox.get("1.0", 'end').strip() or None,
                'departamento': self.departamento_combobox.get() or None,
                'validado': self.validado_var.get()
            }
            
            if self.current_record:
                # Actualizar
                self.data_manager.actualizar_registro(self.current_record[0], datos)
                messagebox.showinfo("Éxito", f"Registro de {empleado_selec} actualizado correctamente")
                self.logger.info(f"✅ Registro {self.current_record[0]} actualizado")
            else:
                # Crear nuevo
                self.data_manager.crear_registro(datos)
                messagebox.showinfo("Éxito", f"Registro de {empleado_selec} creado correctamente")
                self.logger.info(f"✅ Nuevo registro creado para {empleado_selec}")
            
            # Recargar lista y forzar actualización visual
            self.cancel_edit()
            self.load_records()
            self.records_list.update_idletasks()  # Forzar actualización de la interfaz
            
        except ValueError as e:
            messagebox.showerror("Error de validación", str(e))
        except Exception as e:
            self.logger.error(f"❌ Error guardando registro: {e}")
            messagebox.showerror("Error", f"Error guardando registro: {e}")
    
    def edit_record(self, record_id):
        """Carga un registro para edición."""
        try:
            record = self.data_manager.obtener_registro(record_id)
            
            if record:
                self.current_record = record
                self.load_record_to_form(record)
                self.toggle_form_fields(True)
                self.form_title_label.configure(text=f"✏️ Editando Registro #{record_id}")
                self.logger.info(f"📝 Editando registro ID: {record_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando registro: {e}")
            messagebox.showerror("Error", f"Error cargando registro: {e}")
    
    def load_record_to_form(self, record):
        """Carga los datos de un registro en el formulario."""
        # Buscar y seleccionar empleado
        empleado_nombre = f"{record[16]} {record[17]}"  # índices correctos: 16=nombre, 17=apellidos
        self.empleado_combobox.set(empleado_nombre)
        
        # Fecha (convertir a dd-mm-yyyy)
        try:
            fecha_obj = datetime.strptime(record[2], '%Y-%m-%d')
            self.fecha_entry.delete(0, 'end')
            self.fecha_entry.insert(0, fecha_obj.strftime('%d-%m-%Y'))
        except:
            self.fecha_entry.delete(0, 'end')
            self.fecha_entry.insert(0, record[2])
        
        # Contenedores y líneas
        self.contenedores_entry.delete(0, 'end')
        self.contenedores_entry.insert(0, str(record[3]))
        
        self.lineas_entry.delete(0, 'end')
        self.lineas_entry.insert(0, str(record[4]))
        
        # Turno
        self.turno_combobox.set(record[5] or "Mañana")
        
        # Horas
        self.horas_entry.delete(0, 'end')
        self.horas_entry.insert(0, str(record[6]))
        
        # Departamento
        self.departamento_combobox.set(record[8] or "")
        
        # Observaciones
        self.observaciones_textbox.delete("1.0", 'end')
        if record[7]:
            self.observaciones_textbox.insert("1.0", record[7])
        
        # Validado
        self.validado_var.set(bool(record[10]))
        
        # Actualizar KPIs
        self.update_kpis_preview()
    
    def cancel_edit(self):
        """Cancela la edición actual."""
        self.current_record = None
        self.clear_form()
        self.toggle_form_fields(False)
        self.form_title_label.configure(text="📝 Información del Registro")
    
    def delete_record(self, record_id, empleado_nombre):
        """Elimina un registro."""
        respuesta = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar el registro de {empleado_nombre}?"
        )
        
        if respuesta:
            try:
                self.data_manager.eliminar_registro(record_id)
                messagebox.showinfo("Éxito", "Registro eliminado correctamente")
                self.load_records()
                
            except Exception as e:
                self.logger.error(f"❌ Error eliminando registro: {e}")
                messagebox.showerror("Error", f"Error eliminando registro: {e}")
    
    def on_search(self, event=None):
        """Maneja la búsqueda."""
        termino = self.search_entry.get().strip()
        
        if not termino:
            self.load_records()
            return
        
        try:
            records = self.data_manager.buscar_registros(termino)
            
            # Limpiar lista
            for widget in self.records_list.winfo_children():
                widget.destroy()
            
            # Mostrar resultados
            for record in records:
                self.create_record_card(record)
            
            self.record_count_label.configure(text=f"({len(records)})")
            
        except Exception as e:
            self.logger.error(f"❌ Error en búsqueda: {e}")
    
    def clear_search(self):
        """Limpia la búsqueda."""
        self.search_entry.delete(0, 'end')
        self.load_records()
    
    def apply_filters(self):
        """Aplica los filtros combinados."""
        try:
            filtros = {}
            
            # Filtro de fechas
            if self.fecha_desde_entry.get():
                fecha_desde = datetime.strptime(self.fecha_desde_entry.get(), '%d-%m-%Y')
                filtros['fecha_desde'] = fecha_desde.strftime('%Y-%m-%d')
            
            if self.fecha_hasta_entry.get():
                fecha_hasta = datetime.strptime(self.fecha_hasta_entry.get(), '%d-%m-%Y')
                filtros['fecha_hasta'] = fecha_hasta.strftime('%Y-%m-%d')
            
            # Filtro de empleado
            empleado_selec = self.empleado_filter_var.get()
            if empleado_selec != "Todos":
                for emp in self.empleados_cache:
                    if f"{emp[1]} {emp[2]}" == empleado_selec:
                        filtros['empleado_id'] = emp[0]
                        break
            
            # Filtro de departamento
            if self.dept_filter_var.get() != "Todos":
                filtros['departamento'] = self.dept_filter_var.get()
            
            # Obtener registros filtrados
            records = self.data_manager.listar_registros(filtros=filtros, orden='fecha DESC')
            
            # Limpiar y mostrar
            for widget in self.records_list.winfo_children():
                widget.destroy()
            
            for record in records:
                self.create_record_card(record)
            
            self.record_count_label.configure(text=f"({len(records)})")
            
            # Actualizar estadísticas con filtros
            stats = self.stats_manager.obtener_estadisticas_generales(filtros)
            if stats:
                self.stat_registros.configure(text=str(stats['total_registros']))
                self.stat_empleados.configure(text=str(stats['total_empleados']))
                self.stat_contenedores.configure(text=str(stats['total_contenedores']))
                self.stat_lineas.configure(text=str(stats['total_lineas']))
                self.stat_cont_hora.configure(text=f"{stats['lin_por_hora_global']:.2f}")
                
                porcentaje_validados = 0
                if stats['total_registros'] > 0:
                    porcentaje_validados = (stats['registros_validados'] / stats['total_registros']) * 100
                
                self.stat_validados.configure(text=f"{porcentaje_validados:.0f}%")
            
            self.logger.info(f"🔍 Filtros aplicados: {len(records)} registros encontrados")
            
        except ValueError:
            messagebox.showerror("Error", "Formato de fecha inválido (use dd-mm-yyyy)")
        except Exception as e:
            self.logger.error(f"❌ Error aplicando filtros: {e}")
            messagebox.showerror("Error", f"Error aplicando filtros: {e}")
    
    def clear_filters(self):
        """Limpia todos los filtros y recarga los datos."""
        # Resetear selector rápido
        self.quick_filter_var.set("Todos")
        
        # Limpiar campos de fecha
        self.fecha_desde_entry.configure(state="normal")
        self.fecha_hasta_entry.configure(state="normal")
        self.fecha_desde_entry.delete(0, 'end')
        self.fecha_hasta_entry.delete(0, 'end')
        self.fecha_desde_entry.configure(state="disabled")
        self.fecha_hasta_entry.configure(state="disabled")
        
        # Resetear filtros de empleado y departamento
        self.empleado_filter_var.set("Todos")
        self.dept_filter_var.set("Todos")
        
        # Recargar todos los registros
        self.load_records()
        self.update_stats()
        
        self.logger.info("🔄 Filtros limpiados")
    
    def import_csv(self):
        """Abre el diálogo de importación CSV."""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo CSV",
            filetypes=[("Archivos CSV", "*.csv"), ("Todos los archivos", "*.*")],
            initialdir="csv_excel"
        )
        
        if not archivo:
            return
        
        try:
            # Validar archivo primero
            self.logger.info(f"📋 Validando archivo: {archivo}")
            validacion = self.importer.validar_csv(archivo)
            
            if not validacion['valido']:
                errores = "\n".join(validacion['errores'])
                messagebox.showerror(
                    "Archivo inválido",
                    f"El archivo tiene errores:\n\n{errores}"
                )
                return
            
            # Mostrar advertencias si las hay
            if validacion['advertencias']:
                advertencias = "\n".join(validacion['advertencias'][:10])  # Primeras 10
                if len(validacion['advertencias']) > 10:
                    advertencias += f"\n... y {len(validacion['advertencias']) - 10} más"
                
                continuar = messagebox.askyesno(
                    "Advertencias encontradas",
                    f"Se encontraron advertencias:\n\n{advertencias}\n\n¿Desea continuar con la importación?"
                )
                
                if not continuar:
                    return
            
            # Confirmar importación
            confirmar = messagebox.askyesno(
                "Confirmar importación",
                f"Se importarán {validacion['total_lineas']} registros.\n\n¿Desea continuar?"
            )
            
            if not confirmar:
                return
            
            # Realizar importación
            self.logger.info("📥 Iniciando importación...")
            resultado = self.importer.importar_csv(archivo)
            
            # Mostrar resultado
            mensaje = (
                f"Importación completada:\n\n"
                f"✅ Exitosos: {resultado['exitosos']}\n"
                f"⚠️ Omitidos: {resultado['omitidos']}\n"
                f"❌ Errores: {resultado['errores']}"
            )
            
            if resultado['detalles_errores']:
                # Mostrar primeros 5 errores
                detalles = "\n".join(resultado['detalles_errores'][:5])
                if len(resultado['detalles_errores']) > 5:
                    detalles += f"\n... y {len(resultado['detalles_errores']) - 5} más"
                mensaje += f"\n\nDetalles:\n{detalles}"
            
            if resultado['exitosos'] > 0:
                messagebox.showinfo("Importación completada", mensaje)
                # Recargar registros
                self.load_records()
            else:
                messagebox.showwarning("Importación sin éxito", mensaje)
            
        except Exception as e:
            self.logger.error(f"❌ Error importando CSV: {e}")
            messagebox.showerror("Error", f"Error importando CSV:\n{str(e)}")
    
    def show_statistics(self):
        """Muestra ventana de estadísticas detalladas con gráficas."""
        # Crear ventana toplevel
        stats_window = ctk.CTkToplevel(self.parent_frame)
        stats_window.title("📊 Estadísticas y Gráficas de Performance")
        stats_window.geometry("1200x800")
        
        # Hacer que la ventana sea modal y se mantenga al frente
        stats_window.lift()
        stats_window.focus_force()
        stats_window.grab_set()  # Hacer modal
        
        # Crear notebook con pestañas
        tabview = ctk.CTkTabview(stats_window)
        tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Pestaña 1: Rankings
        tab_ranking = tabview.add("🏆 Rankings")
        
        # Selector de criterio
        criterio_frame = ctk.CTkFrame(tab_ranking)
        criterio_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(criterio_frame, text="Criterio:", font=ctk.CTkFont(size=12)).pack(side="left", padx=5)
        
        criterio_var = ctk.StringVar(value="contenedores")
        criterio_combo = ctk.CTkComboBox(
            criterio_frame,
            values=["contenedores", "lineas", "cont_por_hora", "lin_por_hora"],
            variable=criterio_var,
            state="readonly"
        )
        criterio_combo.pack(side="left", padx=5)
        
        grafica_frame_ranking = ctk.CTkFrame(tab_ranking)
        grafica_frame_ranking.pack(fill="both", expand=True, padx=10, pady=10)
        
        def actualizar_ranking():
            for widget in grafica_frame_ranking.winfo_children():
                widget.destroy()
            self.charts.crear_grafica_ranking(grafica_frame_ranking, criterio_var.get())
        
        ctk.CTkButton(
            criterio_frame,
            text="🔄 Actualizar",
            command=actualizar_ranking,
            width=100
        ).pack(side="left", padx=5)
        
        # Cargar gráfica inicial
        actualizar_ranking()
        
        # Pestaña 2: Por Turno
        tab_turno = tabview.add("🕐 Por Turno")
        grafica_frame_turno = ctk.CTkFrame(tab_turno)
        grafica_frame_turno.pack(fill="both", expand=True, padx=10, pady=10)
        self.charts.crear_grafica_por_turno(grafica_frame_turno)
        
        # Pestaña 3: Por Departamento
        tab_dept = tabview.add("🏢 Por Departamento")
        grafica_frame_dept = ctk.CTkFrame(tab_dept)
        grafica_frame_dept.pack(fill="both", expand=True, padx=10, pady=10)
        self.charts.crear_grafica_por_departamento(grafica_frame_dept)
        
        # Pestaña 4: Tendencias individuales
        tab_tendencia = tabview.add("📈 Tendencias")
        
        # Selector de empleado
        empleado_frame = ctk.CTkFrame(tab_tendencia)
        empleado_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(empleado_frame, text="Empleado:", font=ctk.CTkFont(size=12)).pack(side="left", padx=5)
        
        empleado_combo = ctk.CTkComboBox(
            empleado_frame,
            values=[f"{emp[1]} {emp[2]}" for emp in self.empleados_cache],
            state="readonly",
            width=200
        )
        empleado_combo.pack(side="left", padx=5)
        
        dias_label = ctk.CTkLabel(empleado_frame, text="Días:", font=ctk.CTkFont(size=12))
        dias_label.pack(side="left", padx=(20, 5))
        
        dias_entry = ctk.CTkEntry(empleado_frame, width=60)
        dias_entry.insert(0, "30")
        dias_entry.pack(side="left", padx=5)
        
        grafica_frame_tendencia = ctk.CTkFrame(tab_tendencia)
        grafica_frame_tendencia.pack(fill="both", expand=True, padx=10, pady=10)
        
        def actualizar_tendencia():
            empleado_sel = empleado_combo.get()
            if not empleado_sel:
                messagebox.showwarning("Advertencia", "Seleccione un empleado")
                return
            
            # Buscar ID del empleado
            empleado_id = None
            for emp in self.empleados_cache:
                if f"{emp[1]} {emp[2]}" == empleado_sel:
                    empleado_id = emp[0]
                    break
            
            if empleado_id:
                for widget in grafica_frame_tendencia.winfo_children():
                    widget.destroy()
                
                try:
                    dias = int(dias_entry.get() or 30)
                    self.charts.crear_grafica_tendencia_empleado(
                        grafica_frame_tendencia, 
                        empleado_id, 
                        empleado_sel, 
                        dias
                    )
                except ValueError:
                    messagebox.showerror("Error", "El número de días debe ser numérico")
        
        ctk.CTkButton(
            empleado_frame,
            text="📊 Ver Tendencia",
            command=actualizar_tendencia,
            width=120
        ).pack(side="left", padx=5)
