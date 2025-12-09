"""
StatsEnfermedad - Estadísticas detalladas de Enfermedades/Bajas
Análisis de bajas médicas, duración y tendencias
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from typing import Dict, List
from src.database.db_manager import DatabaseManager
from src.modules.estadisticas.charts_generator import ChartsGenerator
from src.utils.logger import ModuleLogger

logger = ModuleLogger('stats_enfermedad')


class StatsEnfermedad(ctk.CTkScrollableFrame):
    """Estadísticas detalladas de enfermedades/bajas médicas"""
    
    def __init__(self, parent, db_manager: DatabaseManager):
        super().__init__(parent, fg_color="transparent")
        
        self.db = db_manager
        self.charts = ChartsGenerator()
        
        # Configurar grid
        self.grid_columnconfigure((0, 1), weight=1)
        
        # Crear interfaz
        self._crear_interfaz()
        
        # Cargar datos
        self.refrescar_datos()
    
    def _crear_interfaz(self):
        """Crea la interfaz de estadísticas de enfermedad"""
        
        # ===== HEADER =====
        header = ctk.CTkFrame(self, fg_color="#e74c3c", corner_radius=15, height=70)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 5))
        header.grid_propagate(False)
        
        title = ctk.CTkLabel(
            header,
            text="🏥 Estadísticas de Bajas Médicas",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="white"
        )
        title.pack(side="left", padx=20)
        
        self.btn_refresh = ctk.CTkButton(
            header,
            text="🔄",
            command=self.refrescar_datos,
            width=50,
            fg_color="#c0392b",
            hover_color="#a93226"
        )
        self.btn_refresh.pack(side="right", padx=20)
        
        # ===== MÉTRICAS PRINCIPALES =====
        metricas_frame = ctk.CTkFrame(self, corner_radius=15)
        metricas_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=5)
        metricas_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Título
        metricas_title = ctk.CTkLabel(
            metricas_frame,
            text="📊 Métricas Generales",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        metricas_title.grid(row=0, column=0, columnspan=5, sticky="w", padx=15, pady=(15, 10))
        
        # Contenedor de métricas
        self.metricas_container = ctk.CTkFrame(metricas_frame, fg_color="transparent")
        self.metricas_container.grid(row=1, column=0, columnspan=3, sticky="nsew", padx=10, pady=10)
        self.metricas_container.grid_columnconfigure((0, 1, 2), weight=1)
        
        # ===== GRÁFICOS SUPERIORES =====
        # Panel izquierdo: Estado de bajas
        estado_frame = ctk.CTkFrame(self, corner_radius=15)
        estado_frame.grid(row=2, column=0, sticky="nsew", padx=(10, 5), pady=5)
        estado_frame.grid_columnconfigure(0, weight=1)
        estado_frame.grid_rowconfigure(1, weight=1)
        
        estado_title = ctk.CTkLabel(
            estado_frame,
            text="📋 Estado de Bajas",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        estado_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.estado_chart_frame = ctk.CTkFrame(estado_frame, fg_color="transparent")
        self.estado_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # Panel derecho: Tipos de enfermedad
        tipo_frame = ctk.CTkFrame(self, corner_radius=15)
        tipo_frame.grid(row=2, column=1, sticky="nsew", padx=(5, 10), pady=5)
        tipo_frame.grid_columnconfigure(0, weight=1)
        tipo_frame.grid_rowconfigure(1, weight=1)
        
        tipo_title = ctk.CTkLabel(
            tipo_frame,
            text="🏥 Tipos de Enfermedad",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        tipo_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.tipo_chart_frame = ctk.CTkFrame(tipo_frame, fg_color="transparent")
        self.tipo_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # ===== TENDENCIA TEMPORAL =====
        tendencia_frame = ctk.CTkFrame(self, corner_radius=15)
        tendencia_frame.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=10, pady=5)
        tendencia_frame.grid_columnconfigure(0, weight=1)
        tendencia_frame.grid_rowconfigure(1, weight=1)
        
        tendencia_title = ctk.CTkLabel(
            tendencia_frame,
            text="📈 Tendencia Últimos 12 Meses",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        tendencia_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.tendencia_chart_frame = ctk.CTkFrame(tendencia_frame, fg_color="transparent")
        self.tendencia_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # ===== DURACIÓN DE BAJAS =====
        duracion_frame = ctk.CTkFrame(self, corner_radius=15)
        duracion_frame.grid(row=4, column=0, columnspan=2, sticky="nsew", padx=10, pady=5)
        duracion_frame.grid_columnconfigure(0, weight=1)
        duracion_frame.grid_rowconfigure(1, weight=1)
        
        duracion_title = ctk.CTkLabel(
            duracion_frame,
            text="⏱️ Duración Promedio por Tipo",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        duracion_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.duracion_chart_frame = ctk.CTkFrame(duracion_frame, fg_color="transparent")
        self.duracion_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
    
    def refrescar_datos(self):
        """Refresca todos los datos"""
        try:
            logger.info("🔄 Refrescando estadísticas de enfermedad...")
            
            self._cargar_metricas()
            self._cargar_grafico_estado()
            self._cargar_grafico_tipo()
            self._cargar_grafico_tendencia()
            self._cargar_grafico_duracion()
            
            logger.info("✅ Estadísticas de enfermedad actualizadas")
        
        except Exception as e:
            logger.error(f"Error al refrescar: {str(e)}")
    
    def _cargar_metricas(self):
        """Carga las métricas generales"""
        try:
            # Limpiar contenedor
            for widget in self.metricas_container.winfo_children():
                widget.destroy()
            
            # Total bajas
            total = self.db.execute_query("SELECT COUNT(*) FROM enfermedades")
            total_bajas = total[0][0] if total else 0
            
            # Bajas activas
            activas = self.db.execute_query(
                "SELECT COUNT(*) FROM enfermedades WHERE Estado = 'Activa'"
            )
            bajas_activas = activas[0][0] if activas else 0
            
            # Bajas finalizadas
            finalizadas = self.db.execute_query(
                "SELECT COUNT(*) FROM enfermedades WHERE Estado = 'Finalizada'"
            )
            bajas_finalizadas = finalizadas[0][0] if finalizadas else 0
            
            # Total días estimados
            dias_est = self.db.execute_query(
                "SELECT SUM(DiasEstimados) FROM enfermedades WHERE DiasEstimados IS NOT NULL"
            )
            total_dias_estimados = dias_est[0][0] if dias_est and dias_est[0][0] else 0
            
            # Total días reales
            dias_real = self.db.execute_query(
                "SELECT SUM(DiasReales) FROM enfermedades WHERE DiasReales IS NOT NULL"
            )
            total_dias_reales = dias_real[0][0] if dias_real and dias_real[0][0] else 0
            
            # Promedio días por baja
            promedio_dias = total_dias_reales / bajas_finalizadas if bajas_finalizadas > 0 else 0
            
            # Empleados afectados
            empleados = self.db.execute_query(
                "SELECT COUNT(DISTINCT Empleado) FROM enfermedades"
            )
            empleados_afectados = empleados[0][0] if empleados else 0
            
            # Crear cards de métricas
            metricas = [
                ("📋 Total Bajas", total_bajas, "#e74c3c"),
                ("🔴 Activas", bajas_activas, "#c0392b"),
                ("✅ Finalizadas", bajas_finalizadas, "#27ae60"),
                ("📅 Días Estim.", f"{total_dias_estimados:.0f}", "#3498db"),
                ("📊 Días Reales", f"{total_dias_reales:.0f}", "#9b59b6"),
                ("⏱️ Promedio", f"{promedio_dias:.1f}", "#f39c12"),
                ("👥 Empleados", empleados_afectados, "#1abc9c"),
            ]
            
            row = 0
            col = 0
            for titulo, valor, color in metricas:
                card = ctk.CTkFrame(
                    self.metricas_container,
                    fg_color=color,
                    corner_radius=10,
                    height=80
                )
                card.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)
                card.grid_propagate(False)
                
                titulo_label = ctk.CTkLabel(
                    card,
                    text=titulo,
                    font=ctk.CTkFont(size=12, weight="bold"),
                    text_color="white"
                )
                titulo_label.pack(pady=(12, 0))
                
                valor_label = ctk.CTkLabel(
                    card,
                    text=str(valor),
                    font=ctk.CTkFont(size=20, weight="bold"),
                    text_color="white"
                )
                valor_label.pack(pady=(0, 12))
                
                col += 1
                if col >= 3:
                    col = 0
                    row += 1
        
        except Exception as e:
            logger.error(f"Error en métricas: {str(e)}")
    
    def _cargar_grafico_estado(self):
        """Carga gráfico de estado de bajas"""
        try:
            # Limpiar frame
            for widget in self.estado_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos
            query = """
                SELECT 
                    Estado,
                    COUNT(*) as total
                FROM enfermedades
                GROUP BY Estado
                ORDER BY total DESC
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                datos = {row[0]: row[1] for row in resultados}
                
                # Crear gráfico de torta
                self.charts.crear_grafico_pie(
                    self.estado_chart_frame,
                    datos,
                    ""
                )
            else:
                no_data = ctk.CTkLabel(
                    self.estado_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico estado: {str(e)}")
    
    def _cargar_grafico_tipo(self):
        """Carga gráfico de tipos de enfermedad"""
        try:
            # Limpiar frame
            for widget in self.tipo_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos
            query = """
                SELECT 
                    COALESCE(TipoEnfermedad, 'Sin Especificar') as tipo,
                    COUNT(*) as total
                FROM enfermedades
                GROUP BY tipo
                ORDER BY total DESC
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                datos = {row[0]: row[1] for row in resultados}
                
                # Crear gráfico de torta
                self.charts.crear_grafico_pie(
                    self.tipo_chart_frame,
                    datos,
                    ""
                )
            else:
                no_data = ctk.CTkLabel(
                    self.tipo_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico tipo: {str(e)}")
    
    def _cargar_grafico_tendencia(self):
        """Carga gráfico de tendencia temporal"""
        try:
            # Limpiar frame
            for widget in self.tendencia_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos de últimos 12 meses
            fecha_actual = datetime.now()
            fechas = []
            bajas_datos = []
            
            for i in range(11, -1, -1):
                fecha = fecha_actual - timedelta(days=30*i)
                mes_str = fecha.strftime('%Y-%m')
                
                # Bajas del mes
                query = f"""
                    SELECT COUNT(*) 
                    FROM enfermedades 
                    WHERE strftime('%Y-%m', FechaInicio) = '{mes_str}'
                """
                result = self.db.execute_query(query)
                count = result[0][0] if result else 0
                
                fechas.append(fecha)
                bajas_datos.append(count)
            
            if sum(bajas_datos) > 0:
                datos = {"Bajas Médicas": bajas_datos}
                
                # Crear gráfico de líneas
                self.charts.crear_grafico_linea(
                    self.tendencia_chart_frame,
                    datos,
                    fechas,
                    "",
                    ylabel="Número de Bajas"
                )
            else:
                no_data = ctk.CTkLabel(
                    self.tendencia_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico tendencia: {str(e)}")
    
    def _cargar_grafico_duracion(self):
        """Carga gráfico de duración promedio por tipo"""
        try:
            # Limpiar frame
            for widget in self.duracion_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos
            query = """
                SELECT 
                    COALESCE(TipoEnfermedad, 'Sin Especificar') as tipo,
                    AVG(COALESCE(DiasReales, DiasEstimados)) as promedio_dias
                FROM enfermedades
                WHERE DiasReales IS NOT NULL OR DiasEstimados IS NOT NULL
                GROUP BY tipo
                HAVING promedio_dias IS NOT NULL
                ORDER BY promedio_dias DESC
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                datos = {row[0]: round(row[1], 1) for row in resultados}
                
                # Crear gráfico de barras
                self.charts.crear_grafico_barras(
                    self.duracion_chart_frame,
                    datos,
                    "",
                    ylabel="Días Promedio"
                )
            else:
                no_data = ctk.CTkLabel(
                    self.duracion_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico duración: {str(e)}")
