"""
📊 Submódulo de Historial - Enfermedad
=====================================

Gestión completa del historial de bajas médicas: visualización, filtrado y análisis.
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, date

class HistorialEnfermedadModule:
    """Submódulo para gestión del historial de bajas médicas."""
    
    def __init__(self, parent_frame, db_manager, logger):
        """Inicializa el submódulo de historial."""
        self.parent_frame = parent_frame
        self.db_manager = db_manager
        self.logger = logger
        self.current_filter_empleado = "Todos"
        self.current_filter_estado = "Todos"
        
        # Crear tabla de enfermedades si no existe
        self.create_enfermedades_table()
        
        # Limpiar frame padre
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        self.create_interface()
        self.load_historial()
        
        self.logger.info("📊 Submódulo de Historial inicializado")
    
    def create_enfermedades_table(self):
        """Crea la tabla de enfermedades si no existe."""
        try:
            query = """
            CREATE TABLE IF NOT EXISTS Enfermedades (
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                Empleado TEXT NOT NULL,
                FechaInicio DATE NOT NULL,
                FechaFinEstimada DATE,
                FechaFinReal DATE,
                TipoEnfermedad TEXT DEFAULT 'Común',
                Motivo TEXT,
                Descripcion TEXT,
                Estado TEXT DEFAULT 'Activa',
                DiasEstimados INTEGER,
                DiasReales INTEGER,
                FechaRegistro DATETIME DEFAULT CURRENT_TIMESTAMP,
                DocumentoMedico TEXT
            )
            """
            self.db_manager.execute_query(query)
            self.logger.info("🗄️ Tabla Enfermedades verificada/creada en historial")
        except Exception as e:
            self.logger.error(f"❌ Error creando tabla Enfermedades en historial: {e}")
    
    def create_interface(self):
        """Crea la interfaz del historial."""
        # Header con estadísticas rápidas
        self.create_stats_header()
        
        # Panel de filtros
        self.create_filters_panel()
        
        # Lista del historial
        self.create_historial_list()
    
    def create_stats_header(self):
        """Crea el header con estadísticas rápidas."""
        stats_frame = ctk.CTkFrame(self.parent_frame, height=80, corner_radius=10)
        stats_frame.pack(fill="x", padx=15, pady=15)
        stats_frame.pack_propagate(False)
        
        # Obtener estadísticas
        stats = self.get_quick_stats()
        
        # Grid para estadísticas
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Total de bajas
        self.create_stat_card(stats_frame, "📋 Total", str(stats['total']), "#3b82f6", 0)
        
        # Activas
        self.create_stat_card(stats_frame, "🔴 Activas", str(stats['activas']), "#ef4444", 1)
        
        # Recuperadas
        self.create_stat_card(stats_frame, "✅ Recuperadas", str(stats['recuperadas']), "#22c55e", 2)
        
        # Promedio días
        self.create_stat_card(stats_frame, "📊 Promedio", f"{stats['promedio_dias']} días", "#f59e0b", 3)
    
    def create_stat_card(self, parent, title, value, color, column):
        """Crea una tarjeta de estadística."""
        card_frame = ctk.CTkFrame(parent, fg_color=color, corner_radius=8)
        card_frame.grid(row=0, column=column, padx=8, pady=15, sticky="ew")
        
        title_label = ctk.CTkLabel(
            card_frame,
            text=title,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="white"
        )
        title_label.pack(pady=(8, 2))
        
        value_label = ctk.CTkLabel(
            card_frame,
            text=value,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="white"
        )
        value_label.pack(pady=(0, 8))
    
    def create_filters_panel(self):
        """Crea el panel de filtros."""
        filters_frame = ctk.CTkFrame(self.parent_frame, height=60, corner_radius=10)
        filters_frame.pack(fill="x", padx=15, pady=(0, 15))
        filters_frame.pack_propagate(False)
        
        # Frame interno para centrar filtros
        inner_frame = ctk.CTkFrame(filters_frame, fg_color="transparent")
        inner_frame.pack(expand=True, fill="both")
        
        # Filtro por empleado
        ctk.CTkLabel(inner_frame, text="👤 Empleado:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(15, 5), pady=15)
        
        self.empleado_filter_var = ctk.StringVar(value="Todos")
        empleados_options = ["Todos"] + self.get_empleados_list()
        self.empleado_filter_combo = ctk.CTkComboBox(
            inner_frame,
            variable=self.empleado_filter_var,
            values=empleados_options,
            width=180,
            command=self.apply_filters
        )
        self.empleado_filter_combo.pack(side="left", padx=5, pady=15)
        
        # Filtro por estado
        ctk.CTkLabel(inner_frame, text="📋 Estado:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(20, 5), pady=15)
        
        self.estado_filter_var = ctk.StringVar(value="Todos")
        self.estado_filter_combo = ctk.CTkComboBox(
            inner_frame,
            variable=self.estado_filter_var,
            values=["Todos", "Activa", "Recuperado", "Extendida"],
            width=150,
            command=self.apply_filters
        )
        self.estado_filter_combo.pack(side="left", padx=5, pady=15)
        
        # Botón limpiar filtros
        clear_btn = ctk.CTkButton(
            inner_frame,
            text="🗑️ Limpiar",
            width=80,
            height=30,
            command=self.clear_filters,
            fg_color="#6b7280",
            hover_color="#4b5563"
        )
        clear_btn.pack(side="left", padx=(20, 5), pady=15)
        
        # Botón refrescar
        refresh_btn = ctk.CTkButton(
            inner_frame,
            text="🔄 Refrescar",
            width=90,
            height=30,
            command=self.load_historial,
            fg_color="#3b82f6",
            hover_color="#2563eb"
        )
        refresh_btn.pack(side="left", padx=5, pady=15)
    
    def create_historial_list(self):
        """Crea la lista del historial."""
        # Frame contenedor
        list_frame = ctk.CTkFrame(self.parent_frame, corner_radius=10)
        list_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Header de la lista
        header_frame = ctk.CTkFrame(list_frame, height=40, corner_radius=8)
        header_frame.pack(fill="x", padx=10, pady=10)
        header_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            header_frame,
            text="📊 Historial Completo de Bajas Médicas",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(expand=True, pady=10)
        
        # Scroll frame para el contenido
        self.historial_scroll_frame = ctk.CTkScrollableFrame(list_frame, corner_radius=8)
        self.historial_scroll_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    
    def get_quick_stats(self):
        """Obtiene estadísticas rápidas."""
        try:
            # Total de bajas
            total_query = "SELECT COUNT(*) FROM enfermedades"
            total_result = self.db_manager.execute_query(total_query)
            total = total_result[0][0] if total_result else 0
            
            # Bajas activas
            activas_query = "SELECT COUNT(*) FROM enfermedades WHERE estado IN ('activa', 'extendida')"
            activas_result = self.db_manager.execute_query(activas_query)
            activas = activas_result[0][0] if activas_result else 0
            
            # Bajas recuperadas
            recuperadas_query = "SELECT COUNT(*) FROM enfermedades WHERE estado = 'recuperado'"
            recuperadas_result = self.db_manager.execute_query(recuperadas_query)
            recuperadas = recuperadas_result[0][0] if recuperadas_result else 0
            
            # Promedio de días (solo bajas completadas)
            promedio_query = """
                SELECT AVG(CAST(JULIANDAY(fecha_fin) - JULIANDAY(fecha_inicio) as INTEGER))
                FROM enfermedades 
                WHERE fecha_fin IS NOT NULL AND estado = 'recuperado'
            """
            promedio_result = self.db_manager.execute_query(promedio_query)
            promedio_dias = round(promedio_result[0][0] if promedio_result and promedio_result[0][0] else 0, 1)
            
            return {
                'total': total,
                'activas': activas,
                'recuperadas': recuperadas,
                'promedio_dias': promedio_dias
            }
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo estadísticas rápidas: {e}")
            return {'total': 0, 'activas': 0, 'recuperadas': 0, 'promedio_dias': 0}
    
    def get_empleados_list(self):
        """Obtiene la lista de empleados."""
        try:
            query = """
                SELECT DISTINCT p.nombre || ' ' || p.apellidos as nombre_completo
                FROM enfermedades e
                JOIN personal p ON e.empleado_id = p.id
                ORDER BY nombre_completo
            """
            result = self.db_manager.execute_query(query)
            return [row[0] for row in result] if result else []
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo empleados: {e}")
            return []
    
    def apply_filters(self, *args):
        """Aplica los filtros seleccionados."""
        self.current_filter_empleado = self.empleado_filter_var.get()
        self.current_filter_estado = self.estado_filter_var.get()
        self.load_historial()
    
    def clear_filters(self):
        """Limpia todos los filtros."""
        self.empleado_filter_var.set("Todos")
        self.estado_filter_var.set("Todos")
        self.apply_filters()
    
    def load_historial(self):
        """Carga el historial de bajas médicas."""
        try:
            # Limpiar contenido actual
            for widget in self.historial_scroll_frame.winfo_children():
                widget.destroy()
            
            # Construir query con filtros
            query = """
            SELECT e.id, 
                   p.nombre || ' ' || p.apellidos as empleado,
                   e.fecha_inicio, 
                   e.fecha_fin as fecha_fin_estimada, 
                   e.fecha_fin as fecha_fin_real,
                   e.tipo_baja as tipo_enfermedad, 
                   e.diagnostico as motivo, 
                   e.estado, 
                   CAST(JULIANDAY(e.fecha_fin) - JULIANDAY(e.fecha_inicio) as INTEGER) as dias_estimados,
                   CAST(JULIANDAY(COALESCE(e.fecha_fin, DATE('now'))) - JULIANDAY(e.fecha_inicio) as INTEGER) as dias_reales,
                   e.created_at as fecha_registro
            FROM enfermedades e
            JOIN personal p ON e.empleado_id = p.id
            WHERE 1=1
            """
            params = []
            
            if self.current_filter_empleado != "Todos":
                query += " AND (p.nombre || ' ' || p.apellidos) = ?"
                params.append(self.current_filter_empleado)
            
            if self.current_filter_estado != "Todos":
                query += " AND e.estado = ?"
                params.append(self.current_filter_estado)
            
            query += " ORDER BY e.created_at DESC"
            
            result = self.db_manager.execute_query(query, params)
            
            if not result:
                # No hay datos
                no_data_label = ctk.CTkLabel(
                    self.historial_scroll_frame,
                    text="📋 No se encontraron registros con los filtros aplicados",
                    font=ctk.CTkFont(size=16),
                    text_color="gray"
                )
                no_data_label.pack(pady=50)
                return
            
            # Mostrar registros
            for i, registro in enumerate(result):
                self.create_historial_card(registro, i)
            
            self.logger.info(f"📊 {len(result)} registros cargados en historial")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando historial: {e}")
            error_label = ctk.CTkLabel(
                self.historial_scroll_frame,
                text=f"❌ Error cargando historial: {e}",
                font=ctk.CTkFont(size=14),
                text_color="red"
            )
            error_label.pack(pady=20)
    
    def create_historial_card(self, registro, index):
        """Crea una tarjeta para un registro del historial."""
        id_baja, empleado, fecha_inicio, fecha_fin_est, fecha_fin_real, tipo, motivo, estado, dias_est, dias_reales, fecha_registro = registro
        
        # Frame principal de la tarjeta
        card_frame = ctk.CTkFrame(self.historial_scroll_frame, corner_radius=8)
        card_frame.pack(fill="x", padx=5, pady=3)
        
        # Color según estado y alternado
        base_color = "#2d3748" if index % 2 == 0 else "#374151"
        card_frame.configure(fg_color=base_color)
        
        # Frame principal con layout horizontal
        main_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
        main_frame.pack(fill="x", padx=10, pady=8)
        
        # Columna izquierda - Información principal
        left_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        left_frame.pack(side="left", fill="x", expand=True)
        
        # Nombre y estado
        name_state_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        name_state_frame.pack(fill="x", pady=(0, 5))
        
        name_label = ctk.CTkLabel(
            name_state_frame,
            text=f"👤 {empleado}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#e2e8f0"
        )
        name_label.pack(side="left")
        
        # Color del estado
        estado_colors = {
            "Activa": "#ef4444",
            "Recuperado": "#22c55e", 
            "Extendida": "#f59e0b"
        }
        estado_color = estado_colors.get(estado, "#6b7280")
        
        estado_label = ctk.CTkLabel(
            name_state_frame,
            text=f"● {estado.upper()}",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=estado_color
        )
        estado_label.pack(side="right")
        
        # Información de fechas y días
        info_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        info_frame.pack(fill="x")
        
        # Fecha inicio
        fecha_inicio_display = self.convertir_fecha_db_a_display(fecha_inicio)
        inicio_label = ctk.CTkLabel(
            info_frame,
            text=f"📅 Inicio: {fecha_inicio_display}",
            font=ctk.CTkFont(size=11),
            text_color="#cbd5e1"
        )
        inicio_label.pack(side="left", padx=(0, 15))
        
        # Días
        if estado == "Recuperado" and dias_reales:
            dias_text = f"📊 {dias_reales} días reales"
            dias_color = "#22c55e"
        elif dias_est:
            dias_transcurridos = self.calcular_dias_transcurridos(fecha_inicio) if estado in ["Activa", "Extendida"] else ""
            dias_text = f"📊 {dias_est} est." + (f" ({dias_transcurridos} actual)" if dias_transcurridos else "")
            dias_color = "#f59e0b"
        else:
            dias_text = "📊 Sin calcular"
            dias_color = "#6b7280"
        
        dias_label = ctk.CTkLabel(
            info_frame,
            text=dias_text,
            font=ctk.CTkFont(size=11),
            text_color=dias_color
        )
        dias_label.pack(side="left", padx=(0, 15))
        
        # Tipo
        tipo_label = ctk.CTkLabel(
            info_frame,
            text=f"🏥 {tipo}",
            font=ctk.CTkFont(size=11),
            text_color="#94a3b8"
        )
        tipo_label.pack(side="left", padx=(0, 15))
        
        # Motivo (truncado)
        motivo_truncado = motivo[:40] + "..." if len(motivo) > 40 else motivo
        motivo_label = ctk.CTkLabel(
            info_frame,
            text=f"📝 {motivo_truncado}",
            font=ctk.CTkFont(size=10),
            text_color="#94a3b8"
        )
        motivo_label.pack(side="right")
        
        # Columna derecha - Botón ver detalles
        right_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        right_frame.pack(side="right", padx=(10, 0))
        
        detalles_btn = ctk.CTkButton(
            right_frame,
            text="👁️",
            width=30,
            height=30,
            command=lambda: self.ver_detalles_completos(id_baja),
            font=ctk.CTkFont(size=12),
            fg_color="#6366f1",
            hover_color="#4f46e5"
        )
        detalles_btn.pack()
    
    def calcular_dias_transcurridos(self, fecha_inicio):
        """Calcula los días transcurridos desde el inicio."""
        try:
            inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
            hoy = date.today()
            return (hoy - inicio).days + 1
        except Exception:
            return 0
    
    def convertir_fecha_db_a_display(self, fecha_db):
        """Convierte fecha de YYYY-MM-DD a DD-MM-YYYY."""
        try:
            if not fecha_db:
                return ""
            partes = fecha_db.split('-')
            if len(partes) == 3:
                return f"{partes[2]}-{partes[1]}-{partes[0]}"
            return fecha_db
        except Exception:
            return fecha_db or ""
    
    def ver_detalles_completos(self, id_baja):
        """Muestra los detalles completos de una baja."""
        try:
            query = """
            SELECT p.nombre || ' ' || p.apellidos as empleado,
                   e.fecha_inicio, 
                   e.fecha_fin as fecha_fin_estimada, 
                   e.fecha_fin as fecha_fin_real, 
                   e.tipo_baja as tipo_enfermedad,
                   e.diagnostico as motivo, 
                   e.notas as descripcion, 
                   e.estado, 
                   CAST(JULIANDAY(e.fecha_fin) - JULIANDAY(e.fecha_inicio) as INTEGER) as dias_estimados,
                   CAST(JULIANDAY(COALESCE(e.fecha_fin, DATE('now'))) - JULIANDAY(e.fecha_inicio) as INTEGER) as dias_reales,
                   e.created_at as fecha_registro
            FROM enfermedades e
            JOIN personal p ON e.empleado_id = p.id
            WHERE e.id = ?
            """
            result = self.db_manager.execute_query(query, (id_baja,))
            
            if not result:
                messagebox.showerror("Error", "No se encontró el registro")
                return
            
            empleado, fecha_inicio, fecha_fin_est, fecha_fin_real, tipo, motivo, descripcion, estado, dias_est, dias_reales, fecha_registro = result[0]
            
            # Crear ventana de detalles
            dialog = ctk.CTkToplevel(self.parent_frame)
            dialog.title(f"👁️ Detalles - {empleado}")
            dialog.geometry("600x500")
            dialog.transient(self.parent_frame.winfo_toplevel())
            dialog.grab_set()
            
            # Scroll frame para contenido
            scroll_frame = ctk.CTkScrollableFrame(dialog, corner_radius=10)
            scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
            
            # Título
            title_label = ctk.CTkLabel(
                scroll_frame,
                text=f"👁️ Detalles Completos - {empleado}",
                font=ctk.CTkFont(size=18, weight="bold")
            )
            title_label.pack(pady=(0, 20))
            
            # Información detallada
            detalles = [
                ("👤 Empleado", empleado),
                ("📅 Fecha Inicio", self.convertir_fecha_db_a_display(fecha_inicio)),
                ("🎯 Fecha Fin Estimada", self.convertir_fecha_db_a_display(fecha_fin_est) if fecha_fin_est else "No especificada"),
                ("✅ Fecha Fin Real", self.convertir_fecha_db_a_display(fecha_fin_real) if fecha_fin_real else "Aún activa"),
                ("🏥 Tipo", tipo),
                ("📊 Estado", estado),
                ("📊 Días Estimados", str(dias_est) if dias_est else "No calculados"),
                ("📊 Días Reales", str(dias_reales) if dias_reales else "No completada"),
                ("📝 Motivo", motivo),
                ("📄 Descripción", descripcion if descripcion else "Sin descripción"),
                ("🕐 Fecha Registro", fecha_registro)
            ]
            
            for label, value in detalles:
                detail_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
                detail_frame.pack(fill="x", pady=2)
                
                label_widget = ctk.CTkLabel(
                    detail_frame,
                    text=f"{label}:",
                    font=ctk.CTkFont(size=12, weight="bold"),
                    width=150
                )
                label_widget.pack(side="left", anchor="nw")
                
                value_widget = ctk.CTkLabel(
                    detail_frame,
                    text=str(value),
                    font=ctk.CTkFont(size=12),
                    text_color="#cbd5e1",
                    wraplength=400,
                    justify="left"
                )
                value_widget.pack(side="left", fill="x", expand=True, padx=(10, 0))
            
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