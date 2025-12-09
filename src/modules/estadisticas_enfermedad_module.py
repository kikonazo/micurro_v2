"""
📈 Submódulo de Estadísticas - Enfermedad
========================================

Análisis avanzado y estadísticas de bajas médicas: tendencias, rankings y métricas.
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, date, timedelta
import calendar

class EstadisticasEnfermedadModule:
    """Submódulo para estadísticas y análisis de bajas médicas."""
    
    def __init__(self, parent_frame, db_manager, logger):
        """Inicializa el submódulo de estadísticas."""
        self.parent_frame = parent_frame
        self.db_manager = db_manager
        self.logger = logger
        
        # Crear tabla de enfermedades si no existe
        self.create_enfermedades_table()
        
        # Limpiar frame padre
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        self.create_interface()
        self.load_statistics()
        
        self.logger.info("📈 Submódulo de Estadísticas inicializado")
    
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
            self.logger.info("🗄️ Tabla Enfermedades verificada/creada en estadísticas")
        except Exception as e:
            self.logger.error(f"❌ Error creando tabla Enfermedades en estadísticas: {e}")
    
    def create_interface(self):
        """Crea la interfaz de estadísticas."""
        # Panel superior - Métricas principales
        self.create_main_metrics()
        
        # Panel medio - Análisis por categorías
        self.create_analysis_panels()
        
        # Panel inferior - Tendencias temporales
        self.create_trends_panel()
    
    def create_main_metrics(self):
        """Crea las métricas principales."""
        metrics_frame = ctk.CTkFrame(self.parent_frame, height=120, corner_radius=10)
        metrics_frame.pack(fill="x", padx=15, pady=15)
        metrics_frame.pack_propagate(False)
        
        # Título
        title_label = ctk.CTkLabel(
            metrics_frame,
            text="📈 Métricas Principales",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(10, 5))
        
        # Frame para las métricas
        metrics_container = ctk.CTkFrame(metrics_frame, fg_color="transparent")
        metrics_container.pack(fill="x", expand=True, padx=10, pady=(0, 10))
        metrics_container.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        
        # Placeholder para métricas (se llenarán dinámicamente)
        self.metrics_widgets = {}
    
    def create_analysis_panels(self):
        """Crea los paneles de análisis."""
        analysis_frame = ctk.CTkFrame(self.parent_frame, corner_radius=10)
        analysis_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        # Frame contenedor horizontal
        horizontal_frame = ctk.CTkFrame(analysis_frame, fg_color="transparent")
        horizontal_frame.pack(fill="x", padx=10, pady=10)
        horizontal_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Panel izquierdo - Top empleados
        self.create_top_empleados_panel(horizontal_frame, 0)
        
        # Panel derecho - Distribución por tipo
        self.create_tipo_distribution_panel(horizontal_frame, 1)
    
    def create_top_empleados_panel(self, parent, column):
        """Crea el panel de top empleados."""
        top_frame = ctk.CTkFrame(parent, corner_radius=8)
        top_frame.grid(row=0, column=column, padx=5, sticky="nsew")
        
        # Título
        title_label = ctk.CTkLabel(
            top_frame,
            text="👑 Top Empleados - Más Bajas",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(pady=(15, 10))
        
        # Scroll frame para la lista
        self.top_empleados_scroll = ctk.CTkScrollableFrame(top_frame, height=200)
        self.top_empleados_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 15))
    
    def create_tipo_distribution_panel(self, parent, column):
        """Crea el panel de distribución por tipo."""
        tipo_frame = ctk.CTkFrame(parent, corner_radius=8)
        tipo_frame.grid(row=0, column=column, padx=5, sticky="nsew")
        
        # Título
        title_label = ctk.CTkLabel(
            tipo_frame,
            text="🏥 Distribución por Tipo",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(pady=(15, 10))
        
        # Frame para las barras de distribución
        self.distribution_frame = ctk.CTkFrame(tipo_frame, fg_color="transparent", height=200)
        self.distribution_frame.pack(fill="both", expand=True, padx=10, pady=(0, 15))
    
    def create_trends_panel(self):
        """Crea el panel de tendencias temporales."""
        trends_frame = ctk.CTkFrame(self.parent_frame, corner_radius=10)
        trends_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Título
        title_label = ctk.CTkLabel(
            trends_frame,
            text="📊 Tendencias Mensuales (Últimos 6 meses)",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(pady=(15, 10))
        
        # Frame para el gráfico de tendencias
        self.trends_chart_frame = ctk.CTkScrollableFrame(trends_frame, corner_radius=8)
        self.trends_chart_frame.pack(fill="both", expand=True, padx=10, pady=(0, 15))
    
    def load_statistics(self):
        """Carga todas las estadísticas."""
        try:
            # Cargar métricas principales
            self.load_main_metrics()
            
            # Cargar top empleados
            self.load_top_empleados()
            
            # Cargar distribución por tipo
            self.load_tipo_distribution()
            
            # Cargar tendencias mensuales
            self.load_monthly_trends()
            
            self.logger.info("📈 Estadísticas cargadas completamente")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando estadísticas: {e}")
            self.show_error_message(f"Error cargando estadísticas: {e}")
    
    def load_main_metrics(self):
        """Carga las métricas principales."""
        try:
            metrics = self.get_main_metrics_data()
            
            # Limpiar contenedor anterior
            for widget in self.metrics_widgets.values():
                widget.destroy()
            
            # Crear nuevas métricas
            metrics_container = self.parent_frame.winfo_children()[0].winfo_children()[1]  # Acceso al container
            
            metrics_data = [
                ("📋 Total Bajas", str(metrics['total_bajas']), "#3b82f6"),
                ("⏱️ Días Promedio", f"{metrics['promedio_dias']}", "#f59e0b"),
                ("🏆 Empleado Top", metrics['empleado_top'], "#ef4444"),
                ("📈 Este Mes", str(metrics['bajas_mes_actual']), "#22c55e"),
                ("📊 Tasa Recup.", f"{metrics['tasa_recuperacion']}%", "#8b5cf6")
            ]
            
            for i, (title, value, color) in enumerate(metrics_data):
                self.create_metric_card(metrics_container, title, value, color, i)
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando métricas principales: {e}")
    
    def create_metric_card(self, parent, title, value, color, column):
        """Crea una tarjeta de métrica."""
        card_frame = ctk.CTkFrame(parent, fg_color=color, corner_radius=6, height=60)
        card_frame.grid(row=0, column=column, padx=3, pady=5, sticky="ew")
        card_frame.grid_propagate(False)
        
        title_label = ctk.CTkLabel(
            card_frame,
            text=title,
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color="white"
        )
        title_label.pack(pady=(8, 2))
        
        value_label = ctk.CTkLabel(
            card_frame,
            text=value,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="white"
        )
        value_label.pack(pady=(0, 8))
        
        self.metrics_widgets[column] = card_frame
    
    def get_main_metrics_data(self):
        """Obtiene los datos de las métricas principales."""
        try:
            # Total de bajas
            total_query = "SELECT COUNT(*) FROM enfermedades"
            total_result = self.db_manager.execute_query(total_query)
            total_bajas = total_result[0][0] if total_result else 0
            
            # Promedio de días (solo completadas)
            promedio_query = """
            SELECT AVG(CAST(JULIANDAY(fecha_fin) - JULIANDAY(fecha_inicio) AS INTEGER)) 
            FROM enfermedades 
            WHERE fecha_fin IS NOT NULL AND fecha_inicio IS NOT NULL
            """
            promedio_result = self.db_manager.execute_query(promedio_query)
            promedio_dias = round(promedio_result[0][0] if promedio_result and promedio_result[0][0] else 0, 1)
            
            # Empleado con más bajas
            top_empleado_query = """
            SELECT p.nombre || ' ' || p.apellidos as empleado, COUNT(*) as total 
            FROM enfermedades e
            JOIN personal p ON e.empleado_id = p.id
            GROUP BY p.id, p.nombre, p.apellidos
            ORDER BY total DESC 
            LIMIT 1
            """
            top_result = self.db_manager.execute_query(top_empleado_query)
            empleado_top = top_result[0][0] if top_result else "N/A"
            
            # Bajas del mes actual
            mes_actual = date.today().strftime("%Y-%m")
            mes_query = "SELECT COUNT(*) FROM enfermedades WHERE fecha_inicio LIKE ?"
            mes_result = self.db_manager.execute_query(mes_query, (f"{mes_actual}%",))
            bajas_mes_actual = mes_result[0][0] if mes_result else 0
            
            # Tasa de recuperación
            recuperados_query = "SELECT COUNT(*) FROM enfermedades WHERE LOWER(estado) = 'recuperado'"
            recuperados_result = self.db_manager.execute_query(recuperados_query)
            recuperados = recuperados_result[0][0] if recuperados_result else 0
            
            tasa_recuperacion = round((recuperados / total_bajas * 100) if total_bajas > 0 else 0, 1)
            
            return {
                'total_bajas': total_bajas,
                'promedio_dias': promedio_dias,
                'empleado_top': empleado_top,
                'bajas_mes_actual': bajas_mes_actual,
                'tasa_recuperacion': tasa_recuperacion
            }
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo métricas: {e}")
            return {
                'total_bajas': 0,
                'promedio_dias': 0,
                'empleado_top': "N/A",
                'bajas_mes_actual': 0,
                'tasa_recuperacion': 0
            }
    
    def load_top_empleados(self):
        """Carga el ranking de empleados."""
        try:
            query = """
            SELECT p.nombre || ' ' || p.apellidos as empleado, 
                   COUNT(*) as total_bajas,
                   AVG(CAST(JULIANDAY(COALESCE(e.fecha_fin, DATE('now'))) - JULIANDAY(e.fecha_inicio) AS INTEGER)) as promedio_dias
            FROM enfermedades e
            JOIN personal p ON e.empleado_id = p.id
            GROUP BY p.id, p.nombre, p.apellidos
            ORDER BY total_bajas DESC, promedio_dias DESC
            LIMIT 10
            """
            result = self.db_manager.execute_query(query)
            
            # Limpiar contenido anterior
            for widget in self.top_empleados_scroll.winfo_children():
                widget.destroy()
            
            if not result:
                no_data_label = ctk.CTkLabel(
                    self.top_empleados_scroll,
                    text="📊 No hay datos disponibles",
                    font=ctk.CTkFont(size=12),
                    text_color="gray"
                )
                no_data_label.pack(pady=20)
                return
            
            # Crear lista de empleados
            for i, (empleado, total_bajas, promedio_dias) in enumerate(result):
                self.create_empleado_rank_card(i + 1, empleado, total_bajas, promedio_dias or 0)
                
        except Exception as e:
            self.logger.error(f"❌ Error cargando top empleados: {e}")
    
    def create_empleado_rank_card(self, rank, empleado, total_bajas, promedio_dias):
        """Crea una tarjeta de ranking de empleado."""
        card_frame = ctk.CTkFrame(self.top_empleados_scroll, corner_radius=6)
        card_frame.pack(fill="x", padx=5, pady=2)
        
        # Frame horizontal para la información
        info_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=10, pady=8)
        
        # Ranking
        rank_colors = {1: "#ffd700", 2: "#c0c0c0", 3: "#cd7f32"}
        rank_color = rank_colors.get(rank, "#64748b")
        
        rank_label = ctk.CTkLabel(
            info_frame,
            text=f"#{rank}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=rank_color,
            width=30
        )
        rank_label.pack(side="left")
        
        # Nombre del empleado
        name_label = ctk.CTkLabel(
            info_frame,
            text=f"👤 {empleado}",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#e2e8f0"
        )
        name_label.pack(side="left", padx=(10, 0))
        
        # Estadísticas
        stats_label = ctk.CTkLabel(
            info_frame,
            text=f"📊 {total_bajas} bajas • {promedio_dias:.1f} días prom.",
            font=ctk.CTkFont(size=10),
            text_color="#94a3b8"
        )
        stats_label.pack(side="right")
    
    def load_tipo_distribution(self):
        """Carga la distribución por tipo de enfermedad."""
        try:
            query = """
            SELECT tipo_baja, COUNT(*) as cantidad
            FROM enfermedades 
            GROUP BY tipo_baja 
            ORDER BY cantidad DESC
            """
            result = self.db_manager.execute_query(query)
            
            # Limpiar contenido anterior
            for widget in self.distribution_frame.winfo_children():
                widget.destroy()
            
            if not result:
                no_data_label = ctk.CTkLabel(
                    self.distribution_frame,
                    text="📊 No hay datos disponibles",
                    font=ctk.CTkFont(size=12),
                    text_color="gray"
                )
                no_data_label.pack(expand=True)
                return
            
            # Calcular total para porcentajes
            total = sum(row[1] for row in result)
            
            # Crear barras de distribución
            tipo_colors = {
                "Común": "#3b82f6",
                "Laboral": "#ef4444", 
                "Accidente": "#f59e0b"
            }
            
            for tipo, cantidad in result:
                porcentaje = (cantidad / total * 100) if total > 0 else 0
                color = tipo_colors.get(tipo, "#6b7280")
                
                self.create_distribution_bar(tipo, cantidad, porcentaje, color)
                
        except Exception as e:
            self.logger.error(f"❌ Error cargando distribución por tipo: {e}")
    
    def create_distribution_bar(self, tipo, cantidad, porcentaje, color):
        """Crea una barra de distribución."""
        bar_frame = ctk.CTkFrame(self.distribution_frame, fg_color="transparent")
        bar_frame.pack(fill="x", padx=10, pady=5)
        
        # Label del tipo
        tipo_label = ctk.CTkLabel(
            bar_frame,
            text=f"🏥 {tipo}",
            font=ctk.CTkFont(size=11, weight="bold"),
            width=80
        )
        tipo_label.pack(side="left")
        
        # Barra de progreso (simulada)
        progress_frame = ctk.CTkFrame(bar_frame, height=20, corner_radius=10)
        progress_frame.pack(side="left", fill="x", expand=True, padx=(10, 5))
        
        # Barra interior (proporcional)
        if porcentaje > 0:
            inner_width = max(20, int(porcentaje * 2))  # Mínimo 20px
            inner_bar = ctk.CTkFrame(
                progress_frame, 
                width=inner_width, 
                height=16, 
                corner_radius=8,
                fg_color=color
            )
            inner_bar.pack(side="left", padx=2, pady=2)
        
        # Label de estadísticas
        stats_label = ctk.CTkLabel(
            bar_frame,
            text=f"{cantidad} ({porcentaje:.1f}%)",
            font=ctk.CTkFont(size=10),
            text_color="#94a3b8",
            width=80
        )
        stats_label.pack(side="right")
    
    def load_monthly_trends(self):
        """Carga las tendencias mensuales."""
        try:
            # Obtener últimos 6 meses
            meses = []
            fecha_actual = date.today()
            
            for i in range(6):
                if fecha_actual.month - i <= 0:
                    mes = fecha_actual.month - i + 12
                    año = fecha_actual.year - 1
                else:
                    mes = fecha_actual.month - i
                    año = fecha_actual.year
                
                meses.append(f"{año}-{mes:02d}")
            
            meses.reverse()  # Orden cronológico
            
            # Limpiar contenido anterior
            for widget in self.trends_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos para cada mes
            trends_data = []
            for mes in meses:
                query = "SELECT COUNT(*) FROM enfermedades WHERE fecha_inicio LIKE ?"
                result = self.db_manager.execute_query(query, (f"{mes}%",))
                cantidad = result[0][0] if result else 0
                
                # Nombre del mes
                año, mes_num = mes.split('-')
                nombre_mes = calendar.month_name[int(mes_num)][:3]
                trends_data.append((f"{nombre_mes} {año[-2:]}", cantidad))
            
            # Crear gráfico de barras simple
            max_value = max(data[1] for data in trends_data) if trends_data else 1
            
            for mes_nombre, cantidad in trends_data:
                self.create_trend_bar(mes_nombre, cantidad, max_value)
                
        except Exception as e:
            self.logger.error(f"❌ Error cargando tendencias mensuales: {e}")
    
    def create_trend_bar(self, mes, cantidad, max_value):
        """Crea una barra de tendencia mensual."""
        bar_frame = ctk.CTkFrame(self.trends_chart_frame, fg_color="transparent")
        bar_frame.pack(fill="x", padx=10, pady=3)
        
        # Label del mes
        mes_label = ctk.CTkLabel(
            bar_frame,
            text=mes,
            font=ctk.CTkFont(size=10, weight="bold"),
            width=60
        )
        mes_label.pack(side="left")
        
        # Barra de cantidad
        bar_container = ctk.CTkFrame(bar_frame, height=25, corner_radius=12)
        bar_container.pack(side="left", fill="x", expand=True, padx=(10, 5))
        
        # Barra proporcional
        if cantidad > 0 and max_value > 0:
            bar_width = max(15, int((cantidad / max_value) * 200))
            bar_color = "#22c55e" if cantidad <= max_value * 0.5 else "#f59e0b" if cantidad <= max_value * 0.8 else "#ef4444"
            
            inner_bar = ctk.CTkFrame(
                bar_container,
                width=bar_width,
                height=21,
                corner_radius=10,
                fg_color=bar_color
            )
            inner_bar.pack(side="left", padx=2, pady=2)
        
        # Label de cantidad
        cantidad_label = ctk.CTkLabel(
            bar_frame,
            text=str(cantidad),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#e2e8f0",
            width=40
        )
        cantidad_label.pack(side="right")
    
    def show_error_message(self, message):
        """Muestra un mensaje de error."""
        error_frame = ctk.CTkFrame(self.parent_frame, corner_radius=10)
        error_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        error_label = ctk.CTkLabel(
            error_frame,
            text=f"❌ {message}",
            font=ctk.CTkFont(size=14),
            text_color="red"
        )
        error_label.pack(expand=True)