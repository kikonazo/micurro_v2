"""
🏥 Módulo de Enfermedad - MiCurro v2.0
=====================================

Sistema completo de gestión de bajas médicas: registro, seguimiento, historial y estadísticas.
Integrado con base de datos de personal y sistema de fechas robusto.
"""

import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime, timedelta, date
import calendar
from pathlib import Path
from .calendario_module import CalendarioManager
from ..ui.calendario_widget import CalendarioDialog
from .historial_enfermedad_module import HistorialEnfermedadModule
from .estadisticas_enfermedad_module import EstadisticasEnfermedadModule

class EnfermedadModule:
    """Módulo de gestión de bajas médicas."""
    
    def __init__(self, parent_frame, db_manager, logger, back_callback=None):
        """Inicializa el módulo de enfermedad."""
        self.parent_frame = parent_frame
        self.db_manager = db_manager
        self.logger = logger
        self.back_callback = back_callback
        self.current_tab = "nueva_baja"
        
        # Inicializar gestor de calendario
        self.calendario = CalendarioManager(logger)
        
        # Limpiar frame padre
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        # Crear tabla de enfermedades si no existe
        self.create_enfermedades_table()
        
        self.create_interface()
        
        self.logger.info("🏥 Módulo de Enfermedad inicializado")
    
    def create_enfermedades_table(self):
        """Verifica que la tabla de enfermedades existe (ya creada en db_manager)."""
        # La tabla 'enfermedades' ya se crea en db_manager.py con el esquema correcto
        # No es necesario crear una tabla adicional
        pass

    def create_interface(self):
        """Crea la interfaz del módulo de enfermedad."""
        # Header del módulo
        self.create_header()
        
        # Contenido principal con tabs
        self.create_main_content()
    
    def create_header(self):
        """Crea el header del módulo."""
        header_frame = ctk.CTkFrame(self.parent_frame, height=80, corner_radius=15)
        header_frame.pack(fill="x", padx=20, pady=20)
        header_frame.pack_propagate(False)
        
        # Contenedor para centrar contenido
        content_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        content_frame.pack(expand=True, fill="both")
        
        # Título principal
        title_label = ctk.CTkLabel(
            content_frame,
            text="🏥 Gestión de Bajas Médicas",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#e2e8f0"
        )
        title_label.pack(expand=True, pady=15)
        
        # Botón volver atrás
        back_btn = ctk.CTkButton(
            header_frame,
            text="← Volver",
            width=100,
            height=35,
            command=self.volver_atras,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#ef4444",
            hover_color="#dc2626",
            corner_radius=8
        )
        back_btn.place(relx=0.02, rely=0.5, anchor="w")
    
    def create_main_content(self):
        """Crea el contenido principal con sistema de pestañas."""
        # Frame contenedor principal
        main_container = ctk.CTkFrame(self.parent_frame, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Frame para los tabs
        tabs_frame = ctk.CTkFrame(main_container, height=50, corner_radius=10)
        tabs_frame.pack(fill="x", pady=(0, 15))
        tabs_frame.pack_propagate(False)
        
        # Crear botones de pestañas
        self.create_tab_buttons(tabs_frame)
        
        # Frame para el contenido de las pestañas
        self.content_frame = ctk.CTkFrame(main_container, corner_radius=15)
        self.content_frame.pack(fill="both", expand=True)
        
        # Mostrar pestaña inicial
        self.show_tab("nueva_baja")
    
    def create_tab_buttons(self, parent):
        """Crea los botones de las pestañas."""
        tabs = [
            ("nueva_baja", "🤒 Nueva Baja", "#3b82f6"),
            ("bajas_activas", "📋 Bajas Activas", "#ef4444"),
            ("historial", "📊 Historial", "#22c55e"),
            ("estadisticas", "📈 Estadísticas", "#f59e0b")
        ]
        
        # Frame centrado para los botones
        buttons_frame = ctk.CTkFrame(parent, fg_color="transparent")
        buttons_frame.pack(expand=True)
        
        self.tab_buttons = {}
        
        for i, (tab_id, text, color) in enumerate(tabs):
            btn = ctk.CTkButton(
                buttons_frame,
                text=text,
                width=180,
                height=35,
                command=lambda t=tab_id: self.show_tab(t),
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=color if tab_id == self.current_tab else "transparent",
                hover_color=color,
                border_width=2 if tab_id != self.current_tab else 0,
                corner_radius=8
            )
            btn.pack(side="left", padx=5, pady=7)
            self.tab_buttons[tab_id] = (btn, color)
    
    def show_tab(self, tab_id):
        """Muestra la pestaña especificada."""
        # Actualizar estado actual
        self.current_tab = tab_id
        
        # Actualizar apariencia de botones
        for btn_id, (btn, color) in self.tab_buttons.items():
            if btn_id == tab_id:
                btn.configure(fg_color=color, border_width=0)
            else:
                btn.configure(fg_color="transparent", border_width=2)
        
        # Limpiar contenido actual
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Mostrar contenido de la pestaña
        if tab_id == "nueva_baja":
            self.show_nueva_baja_tab()
        elif tab_id == "bajas_activas":
            self.show_bajas_activas_tab()
        elif tab_id == "historial":
            self.show_historial_tab()
        elif tab_id == "estadisticas":
            self.show_estadisticas_tab()
    
    def show_nueva_baja_tab(self):
        """Muestra la pestaña de nueva baja médica."""
        # Header de la pestaña
        header_frame = ctk.CTkFrame(self.content_frame)
        header_frame.pack(fill="x", padx=20, pady=20)
        
        header_label = ctk.CTkLabel(
            header_frame,
            text="🤒 Registrar Nueva Baja Médica",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        header_label.pack(pady=15)
        
        # Frame principal del formulario
        form_frame = ctk.CTkFrame(self.content_frame)
        form_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Scroll frame para el formulario
        scroll_frame = ctk.CTkScrollableFrame(form_frame, corner_radius=10)
        scroll_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Formulario de nueva baja
        self.create_nueva_baja_form(scroll_frame)
    
    def create_nueva_baja_form(self, parent):
        """Crea el formulario de nueva baja."""
        # Grid para organizar campos
        parent.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        # Empleado
        ctk.CTkLabel(parent, text="👤 Empleado:", font=ctk.CTkFont(weight="bold")).grid(
            row=row, column=0, sticky="w", padx=10, pady=10
        )
        
        self.empleado_var = ctk.StringVar()
        self.empleado_combo = ctk.CTkComboBox(
            parent,
            variable=self.empleado_var,
            values=self.get_empleados_list(),
            width=300,
            state="readonly"
        )
        self.empleado_combo.grid(row=row, column=1, sticky="ew", padx=(10, 20), pady=10)
        row += 1
        
        # Fecha de inicio
        ctk.CTkLabel(parent, text="📅 Fecha Inicio:", font=ctk.CTkFont(weight="bold")).grid(
            row=row, column=0, sticky="w", padx=10, pady=10
        )
        
        fecha_frame = ctk.CTkFrame(parent, fg_color="transparent")
        fecha_frame.grid(row=row, column=1, sticky="ew", padx=(10, 20), pady=10)
        fecha_frame.grid_columnconfigure(0, weight=1)
        
        self.fecha_inicio_var = ctk.StringVar(value=datetime.now().strftime("%d-%m-%Y"))
        self.fecha_inicio_entry = ctk.CTkEntry(
            fecha_frame,
            textvariable=self.fecha_inicio_var,
            width=150
        )
        self.fecha_inicio_entry.grid(row=0, column=0, sticky="w")
        
        # Botón calendario para fecha inicio
        cal_btn = ctk.CTkButton(
            fecha_frame,
            text="📅",
            width=30,
            height=30,
            command=lambda: self.open_calendar_selector(self.fecha_inicio_var)
        )
        cal_btn.grid(row=0, column=1, padx=(5, 0))
        row += 1
        
        # Fecha fin estimada (opcional)
        ctk.CTkLabel(parent, text="🎯 Fecha Fin Estimada:", font=ctk.CTkFont(weight="bold")).grid(
            row=row, column=0, sticky="w", padx=10, pady=10
        )
        
        fecha_fin_frame = ctk.CTkFrame(parent, fg_color="transparent")
        fecha_fin_frame.grid(row=row, column=1, sticky="ew", padx=(10, 20), pady=10)
        fecha_fin_frame.grid_columnconfigure(0, weight=1)
        
        self.fecha_fin_var = ctk.StringVar()
        self.fecha_fin_entry = ctk.CTkEntry(
            fecha_fin_frame,
            textvariable=self.fecha_fin_var,
            width=150
        )
        self.fecha_fin_entry.grid(row=0, column=0, sticky="w")
        
        # Botón calendario para fecha fin
        cal_btn2 = ctk.CTkButton(
            fecha_fin_frame,
            text="📅",
            width=30,
            height=30,
            command=lambda: self.open_calendar_selector(self.fecha_fin_var)
        )
        cal_btn2.grid(row=0, column=1, padx=(5, 0))
        row += 1
        
        # Tipo de enfermedad
        ctk.CTkLabel(parent, text="🏥 Tipo de Enfermedad:", font=ctk.CTkFont(weight="bold")).grid(
            row=row, column=0, sticky="w", padx=10, pady=10
        )
        
        self.tipo_var = ctk.StringVar(value="Común")
        tipo_combo = ctk.CTkComboBox(
            parent,
            variable=self.tipo_var,
            values=["Común", "Laboral", "Accidente"],
            width=200,
            state="readonly"
        )
        tipo_combo.grid(row=row, column=1, sticky="w", padx=(10, 20), pady=10)
        row += 1
        
        # Motivo
        ctk.CTkLabel(parent, text="📝 Motivo:", font=ctk.CTkFont(weight="bold")).grid(
            row=row, column=0, sticky="nw", padx=10, pady=10
        )
        
        self.motivo_var = ctk.StringVar()
        motivo_entry = ctk.CTkEntry(
            parent,
            textvariable=self.motivo_var,
            width=400
        )
        motivo_entry.grid(row=row, column=1, sticky="ew", padx=(10, 20), pady=10)
        row += 1
        
        # Descripción
        ctk.CTkLabel(parent, text="📄 Descripción:", font=ctk.CTkFont(weight="bold")).grid(
            row=row, column=0, sticky="nw", padx=10, pady=10
        )
        
        self.descripcion_text = ctk.CTkTextbox(
            parent,
            width=400,
            height=80
        )
        self.descripcion_text.grid(row=row, column=1, sticky="ew", padx=(10, 20), pady=10)
        row += 1
        
        # Botones de acción
        buttons_frame = ctk.CTkFrame(parent, fg_color="transparent")
        buttons_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        # Botón registrar
        register_btn = ctk.CTkButton(
            buttons_frame,
            text="✅ Registrar Baja",
            width=200,
            height=40,
            command=self.registrar_nueva_baja,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#22c55e",
            hover_color="#16a34a"
        )
        register_btn.pack(side="left", padx=10)
        
        # Botón limpiar
        clear_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️ Limpiar",
            width=150,
            height=40,
            command=self.limpiar_formulario,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#6b7280",
            hover_color="#4b5563"
        )
        clear_btn.pack(side="left", padx=10)
    
    def get_empleados_list(self):
        """Obtiene la lista de empleados de la base de datos."""
        try:
            query = "SELECT Nombre FROM Personal ORDER BY Nombre"
            result = self.db_manager.execute_query(query)
            if result:
                return [row[0] for row in result]
            return ["No hay empleados registrados"]
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo empleados: {e}")
            return ["Error cargando empleados"]
    
    def open_calendar_selector(self, fecha_var):
        """Abre el selector de calendario para una fecha."""
        try:
            def on_date_selected(fecha):
                fecha_display = self.convertir_fecha_db_a_display(fecha.strftime("%Y-%m-%d"))
                fecha_var.set(fecha_display)
            
            # Crear diálogo de calendario
            dialog = CalendarioDialog(
                parent=self.parent_frame.winfo_toplevel(),
                calendario_manager=self.calendario,
                on_date_selected=on_date_selected,
                title="📅 Seleccionar Fecha"
            )
            
        except Exception as e:
            self.logger.error(f"❌ Error abriendo calendario: {e}")
            messagebox.showinfo("Calendario", f"Ingrese la fecha manualmente en formato DD-MM-YYYY\n\nError: {e}")
    
    def registrar_nueva_baja(self):
        """Registra una nueva baja médica."""
        try:
            # Validar campos obligatorios
            if not self.empleado_var.get() or self.empleado_var.get() == "No hay empleados registrados":
                messagebox.showerror("Error", "Debe seleccionar un empleado")
                return
            
            if not self.fecha_inicio_var.get():
                messagebox.showerror("Error", "Debe especificar la fecha de inicio")
                return
            
            if not self.motivo_var.get():
                messagebox.showerror("Error", "Debe especificar el motivo de la baja")
                return
            
            # Validar formato de fechas
            fecha_inicio = self.convertir_fecha_display_a_db(self.fecha_inicio_var.get())
            if not fecha_inicio:
                messagebox.showerror("Error", "Formato de fecha de inicio inválido. Use DD-MM-YYYY")
                return
            
            fecha_fin_estimada = None
            if self.fecha_fin_var.get():
                fecha_fin_estimada = self.convertir_fecha_display_a_db(self.fecha_fin_var.get())
                if not fecha_fin_estimada:
                    messagebox.showerror("Error", "Formato de fecha fin estimada inválido. Use DD-MM-YYYY")
                    return
                
                # Validar que fecha fin sea posterior a fecha inicio
                if fecha_fin_estimada <= fecha_inicio:
                    messagebox.showerror("Error", "La fecha fin estimada debe ser posterior a la fecha de inicio")
                    return
            
            # Validar que no exista baja activa para el empleado
            if self.empleado_tiene_baja_activa(self.empleado_var.get()):
                messagebox.showerror("Error", f"El empleado {self.empleado_var.get()} ya tiene una baja médica activa")
                return
            
            # Calcular días estimados
            dias_estimados = None
            if fecha_fin_estimada:
                dias_estimados = self.calcular_dias_baja(fecha_inicio, fecha_fin_estimada)
            
            # Obtener empleado_id del nombre del empleado
            empleado_nombre = self.empleado_var.get()
            empleado_query = "SELECT id FROM personal WHERE (nombre || ' ' || apellidos) = ?"
            empleado_result = self.db_manager.execute_query(empleado_query, (empleado_nombre,))

            if not empleado_result:
                messagebox.showerror("Error", f"No se encontró el empleado: {empleado_nombre}")
                return

            empleado_id = empleado_result[0][0]

            # Insertar en base de datos usando el esquema correcto
            query = """
            INSERT INTO enfermedades 
            (empleado_id, fecha_inicio, fecha_fin, tipo_baja, diagnostico, estado)
            VALUES (?, ?, ?, ?, ?, 'activa')
            """
            
            params = (
                empleado_id,
                fecha_inicio,
                fecha_fin_estimada,
                self.tipo_var.get(),
                self.motivo_var.get() + "\n" + self.descripcion_text.get("1.0", "end-1c")
            )
            
            self.db_manager.execute_query(query, params)
            
            # Mensaje de éxito
            messagebox.showinfo(
                "Éxito", 
                f"Baja médica registrada correctamente para {self.empleado_var.get()}\n"
                f"Fecha inicio: {self.fecha_inicio_var.get()}\n"
                f"Tipo: {self.tipo_var.get()}"
            )
            
            # Limpiar formulario
            self.limpiar_formulario()
            
            self.logger.info(f"✅ Baja médica registrada para {self.empleado_var.get()}")
            
        except Exception as e:
            self.logger.error(f"❌ Error registrando baja: {e}")
            messagebox.showerror("Error", f"Error registrando baja médica: {e}")
    
    def empleado_tiene_baja_activa(self, empleado_nombre):
        """Verifica si un empleado tiene una baja activa."""
        try:
            query = """
            SELECT COUNT(*) 
            FROM enfermedades e
            JOIN personal p ON e.empleado_id = p.id
            WHERE (p.nombre || ' ' || p.apellidos) = ? AND e.estado = 'activa'
            """
            result = self.db_manager.execute_query(query, (empleado_nombre,))
            return result and result[0][0] > 0
        except Exception as e:
            self.logger.error(f"❌ Error verificando baja activa: {e}")
            return False
    
    def calcular_dias_baja(self, fecha_inicio, fecha_fin):
        """Calcula los días de baja entre dos fechas."""
        try:
            inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
            fin = datetime.strptime(fecha_fin, "%Y-%m-%d").date()
            return (fin - inicio).days + 1
        except Exception as e:
            self.logger.error(f"❌ Error calculando días: {e}")
            return None
    
    def convertir_fecha_display_a_db(self, fecha_display):
        """Convierte fecha de DD-MM-YYYY a YYYY-MM-DD."""
        try:
            if not fecha_display or not fecha_display.strip():
                return None
            
            # Si ya está en formato DB
            if len(fecha_display) == 10 and fecha_display[4] == '-' and fecha_display[7] == '-':
                return fecha_display
            
            # Convertir DD-MM-YYYY a YYYY-MM-DD
            partes = fecha_display.strip().split('-')
            if len(partes) == 3:
                dia, mes, anio = partes
                return f"{anio.zfill(4)}-{mes.zfill(2)}-{dia.zfill(2)}"
            
            return None
        except Exception as e:
            self.logger.error(f"❌ Error convirtiendo fecha: {e}")
            return None
    
    def convertir_fecha_db_a_display(self, fecha_db):
        """Convierte fecha de YYYY-MM-DD a DD-MM-YYYY."""
        try:
            if not fecha_db or not fecha_db.strip():
                return ""
            
            # Si ya está en formato display
            if len(fecha_db) == 10 and fecha_db[2] == '-' and fecha_db[5] == '-':
                return fecha_db
            
            # Convertir YYYY-MM-DD a DD-MM-YYYY
            partes = fecha_db.strip().split('-')
            if len(partes) == 3:
                anio, mes, dia = partes
                return f"{dia.zfill(2)}-{mes.zfill(2)}-{anio}"
            
            return fecha_db
        except Exception as e:
            self.logger.error(f"❌ Error convirtiendo fecha: {e}")
            return fecha_db
    
    def limpiar_formulario(self):
        """Limpia el formulario de nueva baja."""
        self.empleado_var.set("")
        self.fecha_inicio_var.set(datetime.now().strftime("%d-%m-%Y"))
        self.fecha_fin_var.set("")
        self.tipo_var.set("Común")
        self.motivo_var.set("")
        self.descripcion_text.delete("1.0", "end")
    
    def show_bajas_activas_tab(self):
        """Muestra la pestaña de bajas activas."""
        # Header de la pestaña
        header_frame = ctk.CTkFrame(self.content_frame)
        header_frame.pack(fill="x", padx=20, pady=20)
        
        header_label = ctk.CTkLabel(
            header_frame,
            text="📋 Bajas Médicas Activas",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        header_label.pack(side="left", pady=15, padx=15)
        
        # Botón refrescar
        refresh_btn = ctk.CTkButton(
            header_frame,
            text="� Refrescar",
            width=100,
            height=30,
            command=self.refresh_bajas_activas,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#3b82f6",
            hover_color="#2563eb"
        )
        refresh_btn.pack(side="right", pady=15, padx=15)
        
        # Frame principal para contenido
        main_frame = ctk.CTkFrame(self.content_frame)
        main_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Frame para filtros
        filter_frame = ctk.CTkFrame(main_frame)
        filter_frame.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(filter_frame, text="👤 Filtrar por empleado:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10)
        
        self.filter_empleado_var = ctk.StringVar(value="Todos")
        empleados_options = ["Todos"] + self.get_empleados_list()
        self.filter_combo = ctk.CTkComboBox(
            filter_frame,
            variable=self.filter_empleado_var,
            values=empleados_options,
            width=200,
            command=self.refresh_bajas_activas
        )
        self.filter_combo.pack(side="left", padx=10)
        
        # Scroll frame para la lista
        self.bajas_scroll_frame = ctk.CTkScrollableFrame(main_frame, corner_radius=10)
        self.bajas_scroll_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Cargar bajas activas
        self.refresh_bajas_activas()
    
    def show_historial_tab(self):
        """Muestra la pestaña de historial usando el submódulo."""
        try:
            # Inicializar submódulo de historial
            self.historial_submodule = HistorialEnfermedadModule(
                self.content_frame, 
                self.db_manager, 
                self.logger
            )
            self.logger.info("📋 Submódulo Historial cargado")
        except Exception as e:
            self.logger.error(f"❌ Error cargando historial: {e}")
            error_label = ctk.CTkLabel(
                self.content_frame,
                text=f"❌ Error cargando historial: {e}",
                font=ctk.CTkFont(size=14),
                text_color="red"
            )
            error_label.pack(expand=True)
    
    def show_estadisticas_tab(self):
        """Muestra la pestaña de estadísticas usando el submódulo."""
        try:
            # Inicializar submódulo de estadísticas
            self.estadisticas_submodule = EstadisticasEnfermedadModule(
                self.content_frame, 
                self.db_manager, 
                self.logger
            )
            self.logger.info("📈 Submódulo Estadísticas cargado")
        except Exception as e:
            self.logger.error(f"❌ Error cargando estadísticas: {e}")
            error_label = ctk.CTkLabel(
                self.content_frame,
                text=f"❌ Error cargando estadísticas: {e}",
                font=ctk.CTkFont(size=14),
                text_color="red"
            )
            error_label.pack(expand=True)
    
    def refresh_bajas_activas(self, *args):
        """Refresca la lista de bajas activas."""
        try:
            # Limpiar contenido actual
            for widget in self.bajas_scroll_frame.winfo_children():
                widget.destroy()
            
            # Obtener filtro de empleado
            filtro_empleado = self.filter_empleado_var.get() if hasattr(self, 'filter_empleado_var') else "Todos"
            
            # Query para obtener bajas activas
            if filtro_empleado == "Todos":
                query = """
                SELECT e.id, p.nombre, p.apellidos, e.fecha_inicio, e.fecha_fin, 
                       e.tipo_baja, e.diagnostico, JULIANDAY(e.fecha_fin) - JULIANDAY(e.fecha_inicio) as dias
                FROM enfermedades e
                JOIN personal p ON e.empleado_id = p.id
                WHERE e.estado = 'activa' 
                ORDER BY e.fecha_inicio DESC
                """
                params = ()
            else:
                query = """
                SELECT e.id, p.nombre, p.apellidos, e.fecha_inicio, e.fecha_fin, 
                       e.tipo_baja, e.diagnostico, JULIANDAY(e.fecha_fin) - JULIANDAY(e.fecha_inicio) as dias
                FROM enfermedades e
                JOIN personal p ON e.empleado_id = p.id
                WHERE e.estado = 'activa' AND (p.nombre || ' ' || p.apellidos) = ?
                ORDER BY e.fecha_inicio DESC
                """
                params = (filtro_empleado,)
            
            result = self.db_manager.execute_query(query, params)
            
            if not result:
                # No hay bajas activas
                no_data_label = ctk.CTkLabel(
                    self.bajas_scroll_frame,
                    text="✅ No hay bajas médicas activas" + (f" para {filtro_empleado}" if filtro_empleado != "Todos" else ""),
                    font=ctk.CTkFont(size=16),
                    text_color="green"
                )
                no_data_label.pack(pady=50)
                return
            
            # Mostrar bajas activas
            for i, baja in enumerate(result):
                self.create_baja_activa_card(baja, i)
            
            self.logger.info(f"📋 {len(result)} bajas activas cargadas")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando bajas activas: {e}")
            error_label = ctk.CTkLabel(
                self.bajas_scroll_frame,
                text=f"❌ Error cargando bajas: {e}",
                font=ctk.CTkFont(size=14),
                text_color="red"
            )
            error_label.pack(pady=20)
    
    def create_baja_activa_card(self, baja, index):
        """Crea una tarjeta para una baja activa."""
        id_baja, nombre, apellidos, fecha_inicio, fecha_fin_est, tipo, motivo, dias_est = baja
        empleado = f"{nombre} {apellidos}"
        
        # Frame principal de la tarjeta
        card_frame = ctk.CTkFrame(self.bajas_scroll_frame, corner_radius=10)
        card_frame.pack(fill="x", padx=10, pady=5)
        
        # Color alternado
        bg_color = "#2d3748" if index % 2 == 0 else "#374151"
        card_frame.configure(fg_color=bg_color)
        
        # Header de la tarjeta
        header_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=15, pady=10)
        
        # Nombre del empleado
        name_label = ctk.CTkLabel(
            header_frame,
            text=f"👤 {empleado}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#e2e8f0"
        )
        name_label.pack(side="left")
        
        # Estado (siempre activa en esta pestaña)
        status_label = ctk.CTkLabel(
            header_frame,
            text="🔴 ACTIVA",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ef4444"
        )
        status_label.pack(side="right")
        
        # Información principal
        info_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        # Fecha inicio
        fecha_inicio_display = self.convertir_fecha_db_a_display(fecha_inicio)
        inicio_label = ctk.CTkLabel(
            info_frame,
            text=f"📅 Inicio: {fecha_inicio_display}",
            font=ctk.CTkFont(size=12)
        )
        inicio_label.pack(side="left", padx=5)
        
        # Días transcurridos
        dias_transcurridos = self.calcular_dias_transcurridos(fecha_inicio)
        dias_label = ctk.CTkLabel(
            info_frame,
            text=f"📊 Días: {dias_transcurridos}",
            font=ctk.CTkFont(size=12),
            text_color="#f59e0b"
        )
        dias_label.pack(side="left", padx=15)
        
        # Tipo
        tipo_label = ctk.CTkLabel(
            info_frame,
            text=f"🏥 {tipo}",
            font=ctk.CTkFont(size=12),
            text_color="#64748b"
        )
        tipo_label.pack(side="left", padx=15)
        
        # Motivo (truncado)
        motivo_truncado = motivo[:50] + "..." if len(motivo) > 50 else motivo
        motivo_label = ctk.CTkLabel(
            info_frame,
            text=f"📝 {motivo_truncado}",
            font=ctk.CTkFont(size=11),
            text_color="#9ca3af"
        )
        motivo_label.pack(side="right", padx=5)
        
        # Botones de acción
        actions_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
        actions_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        # Botón marcar como recuperado
        recuperado_btn = ctk.CTkButton(
            actions_frame,
            text="✅ Recuperado",
            width=120,
            height=30,
            command=lambda: self.marcar_como_recuperado(id_baja, empleado),
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#22c55e",
            hover_color="#16a34a"
        )
        recuperado_btn.pack(side="left", padx=5)
        
        # Botón extender baja
        extender_btn = ctk.CTkButton(
            actions_frame,
            text="📈 Extender",
            width=100,
            height=30,
            command=lambda: self.extender_baja(id_baja, empleado),
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#f59e0b",
            hover_color="#d97706"
        )
        extender_btn.pack(side="left", padx=5)
        
        # Botón ver detalles
        detalles_btn = ctk.CTkButton(
            actions_frame,
            text="👁️ Detalles",
            width=90,
            height=30,
            command=lambda: self.ver_detalles_baja(id_baja),
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#6366f1",
            hover_color="#4f46e5"
        )
        detalles_btn.pack(side="right", padx=5)
    
    def calcular_dias_transcurridos(self, fecha_inicio):
        """Calcula los días transcurridos desde el inicio de la baja."""
        try:
            inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
            hoy = date.today()
            return (hoy - inicio).days + 1
        except Exception as e:
            self.logger.error(f"❌ Error calculando días transcurridos: {e}")
            return 0
    
    def marcar_como_recuperado(self, id_baja, empleado):
        """Marca una baja como recuperada."""
        # Crear ventana de diálogo
        dialog = ctk.CTkToplevel(self.parent_frame)
        dialog.title("✅ Marcar como Recuperado")
        dialog.geometry("400x250")
        dialog.transient(self.parent_frame.winfo_toplevel())
        dialog.grab_set()
        
        # Header
        header_label = ctk.CTkLabel(
            dialog,
            text=f"✅ Marcar Recuperado - {empleado}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        header_label.pack(pady=20)
        
        # Fecha de recuperación
        ctk.CTkLabel(dialog, text="📅 Fecha de Recuperación:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        
        fecha_var = ctk.StringVar(value=datetime.now().strftime("%d-%m-%Y"))
        fecha_entry = ctk.CTkEntry(dialog, textvariable=fecha_var, width=150)
        fecha_entry.pack(pady=5)
        
        # Botones
        buttons_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        buttons_frame.pack(pady=20)
        
        def confirmar_recuperado():
            try:
                fecha_fin = self.convertir_fecha_display_a_db(fecha_var.get())
                if not fecha_fin:
                    messagebox.showerror("Error", "Formato de fecha inválido. Use DD-MM-YYYY")
                    return
                
                # Calcular días reales
                query_inicio = "SELECT FechaInicio FROM Enfermedades WHERE ID = ?"
                result = self.db_manager.execute_query(query_inicio, (id_baja,))
                if result:
                    fecha_inicio = result[0][0]
                    dias_reales = self.calcular_dias_baja(fecha_inicio, fecha_fin)
                    
                    # Actualizar en BD
                    update_query = """
                    UPDATE Enfermedades 
                    SET FechaFinReal = ?, Estado = 'Recuperado', DiasReales = ?
                    WHERE ID = ?
                    """
                    self.db_manager.execute_query(update_query, (fecha_fin, dias_reales, id_baja))
                    
                    messagebox.showinfo("Éxito", f"Baja marcada como recuperada para {empleado}")
                    dialog.destroy()
                    self.refresh_bajas_activas()
                    
            except Exception as e:
                self.logger.error(f"❌ Error marcando como recuperado: {e}")
                messagebox.showerror("Error", f"Error marcando como recuperado: {e}")
        
        ctk.CTkButton(
            buttons_frame,
            text="✅ Confirmar",
            command=confirmar_recuperado,
            fg_color="#22c55e"
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="❌ Cancelar",
            command=dialog.destroy,
            fg_color="#ef4444"
        ).pack(side="left", padx=10)
    
    def extender_baja(self, id_baja, empleado):
        """Extiende una baja médica."""
        # Crear ventana de diálogo
        dialog = ctk.CTkToplevel(self.parent_frame)
        dialog.title("📈 Extender Baja")
        dialog.geometry("400x300")
        dialog.transient(self.parent_frame.winfo_toplevel())
        dialog.grab_set()
        
        # Header
        header_label = ctk.CTkLabel(
            dialog,
            text=f"📈 Extender Baja - {empleado}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        header_label.pack(pady=20)
        
        # Nueva fecha estimada
        ctk.CTkLabel(dialog, text="📅 Nueva Fecha Fin Estimada:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        
        nueva_fecha_var = ctk.StringVar()
        nueva_fecha_entry = ctk.CTkEntry(dialog, textvariable=nueva_fecha_var, width=150)
        nueva_fecha_entry.pack(pady=5)
        
        # Motivo de extensión
        ctk.CTkLabel(dialog, text="📝 Motivo de Extensión:", font=ctk.CTkFont(weight="bold")).pack(pady=(15, 5))
        
        motivo_text = ctk.CTkTextbox(dialog, width=300, height=60)
        motivo_text.pack(pady=5)
        
        # Botones
        buttons_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        buttons_frame.pack(pady=20)
        
        def confirmar_extension():
            try:
                nueva_fecha = self.convertir_fecha_display_a_db(nueva_fecha_var.get())
                if not nueva_fecha:
                    messagebox.showerror("Error", "Formato de fecha inválido. Use DD-MM-YYYY")
                    return
                
                motivo_extension = motivo_text.get("1.0", "end-1c")
                if not motivo_extension.strip():
                    messagebox.showerror("Error", "Debe especificar el motivo de la extensión")
                    return
                
                # Actualizar en BD
                update_query = """
                UPDATE Enfermedades 
                SET FechaFinEstimada = ?, Estado = 'Extendida', 
                    Descripcion = COALESCE(Descripcion, '') || '\n[EXTENSIÓN] ' || ?
                WHERE ID = ?
                """
                self.db_manager.execute_query(update_query, (nueva_fecha, motivo_extension, id_baja))
                
                messagebox.showinfo("Éxito", f"Baja extendida para {empleado}")
                dialog.destroy()
                self.refresh_bajas_activas()
                
            except Exception as e:
                self.logger.error(f"❌ Error extendiendo baja: {e}")
                messagebox.showerror("Error", f"Error extendiendo baja: {e}")
        
        ctk.CTkButton(
            buttons_frame,
            text="📈 Extender",
            command=confirmar_extension,
            fg_color="#f59e0b"
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="❌ Cancelar",
            command=dialog.destroy,
            fg_color="#ef4444"
        ).pack(side="left", padx=10)
    
    def ver_detalles_baja(self, id_baja):
        """Muestra los detalles completos de una baja."""
        try:
            query = """
            SELECT p.nombre || ' ' || p.apellidos as empleado, e.fecha_inicio, e.fecha_fin, e.tipo_baja, 
                   e.diagnostico, e.notas, 
                   CAST(JULIANDAY(e.fecha_fin) - JULIANDAY(e.fecha_inicio) AS INTEGER) as dias_estimados,
                   e.created_at
            FROM enfermedades e
            JOIN personal p ON e.empleado_id = p.id
            WHERE e.id = ?
            """
            result = self.db_manager.execute_query(query, (id_baja,))
            
            if not result:
                messagebox.showerror("Error", "No se encontró la baja médica")
                return
            
            empleado, fecha_inicio, fecha_fin_est, tipo, diagnostico, notas, dias_est, fecha_registro = result[0]
            
            # Crear ventana de detalles
            dialog = ctk.CTkToplevel(self.parent_frame)
            dialog.title("👁️ Detalles de Baja")
            dialog.geometry("500x400")
            dialog.transient(self.parent_frame.winfo_toplevel())
            dialog.grab_set()
            
            # Scroll frame para contenido
            scroll_frame = ctk.CTkScrollableFrame(dialog, corner_radius=10)
            scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
            
            # Título
            title_label = ctk.CTkLabel(
                scroll_frame,
                text=f"👁️ Detalles - {empleado}",
                font=ctk.CTkFont(size=18, weight="bold")
            )
            title_label.pack(pady=10)
            
            # Información detallada
            info_text = f"""📋 INFORMACIÓN DE LA BAJA MÉDICA
            
👤 Empleado: {empleado}
📅 Fecha Inicio: {self.convertir_fecha_db_a_display(fecha_inicio)}
🎯 Fecha Fin Estimada: {self.convertir_fecha_db_a_display(fecha_fin_est) if fecha_fin_est else 'No especificada'}
🏥 Tipo: {tipo}
📊 Días Estimados: {dias_est if dias_est else 'No calculados'}
📊 Días Transcurridos: {self.calcular_dias_transcurridos(fecha_inicio)}
📄 Diagnóstico: {diagnostico if diagnostico else 'Sin diagnóstico'}
📝 Notas: {notas if notas else 'Sin notas'}
🕐 Fecha Registro: {fecha_registro}"""
            
            info_label = ctk.CTkLabel(
                scroll_frame,
                text=info_text,
                font=ctk.CTkFont(size=12),
                justify="left"
            )
            info_label.pack(pady=10, padx=10)
            
            # Botón cerrar
            close_btn = ctk.CTkButton(
                dialog,
                text="Cerrar",
                command=dialog.destroy,
                width=100
            )
            close_btn.pack(pady=10)
            
        except Exception as e:
            self.logger.error(f"❌ Error mostrando detalles: {e}")
            messagebox.showerror("Error", f"Error mostrando detalles: {e}")
    
    def volver_atras(self):
        """Vuelve al menú principal."""
        try:
            # Limpiar el frame padre
            for widget in self.parent_frame.winfo_children():
                widget.destroy()
            
            self.logger.info("🔙 Volviendo del módulo de Enfermedad")
            
            # Ejecutar callback si está disponible
            if self.back_callback:
                self.back_callback()
            else:
                # Mostrar mensaje si no hay callback
                placeholder_label = ctk.CTkLabel(
                    self.parent_frame,
                    text="🏠 Volviendo al menú principal...",
                    font=ctk.CTkFont(size=16),
                    text_color="gray"
                )
                placeholder_label.pack(expand=True)
            
        except Exception as e:
            self.logger.error(f"❌ Error volviendo atrás: {e}")