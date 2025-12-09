"""
StatsPerformance - Estadísticas detalladas de Performance/Producción
Análisis de productividad, contenedores, líneas y tendencias
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from typing import Dict, List
from src.database.db_manager import DatabaseManager
from src.modules.estadisticas.charts_generator import ChartsGenerator
from src.utils.logger import ModuleLogger

logger = ModuleLogger('stats_performance')


class StatsPerformance(ctk.CTkScrollableFrame):
    """Estadísticas detalladas de performance/producción"""
    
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
        """Crea la interfaz de estadísticas de performance"""
        
        # ===== HEADER =====
        header = ctk.CTkFrame(self, fg_color="#f39c12", corner_radius=15, height=70)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 5))
        header.grid_propagate(False)
        
        title = ctk.CTkLabel(
            header,
            text="📈 Estadísticas de Performance",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="white"
        )
        title.pack(side="left", padx=20)
        
        self.btn_refresh = ctk.CTkButton(
            header,
            text="🔄",
            command=self.refrescar_datos,
            width=50,
            fg_color="#e67e22",
            hover_color="#d35400"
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
        # Panel izquierdo: Tendencia temporal
        tendencia_frame = ctk.CTkFrame(self, corner_radius=15)
        tendencia_frame.grid(row=2, column=0, sticky="nsew", padx=(10, 5), pady=5)
        tendencia_frame.grid_columnconfigure(0, weight=1)
        tendencia_frame.grid_rowconfigure(1, weight=1)
        
        tendencia_title = ctk.CTkLabel(
            tendencia_frame,
            text="📈 Tendencia Últimos 30 Días",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        tendencia_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.tendencia_chart_frame = ctk.CTkFrame(tendencia_frame, fg_color="transparent")
        self.tendencia_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # Panel derecho: Distribución por turno
        turno_frame = ctk.CTkFrame(self, corner_radius=15)
        turno_frame.grid(row=2, column=1, sticky="nsew", padx=(5, 10), pady=5)
        turno_frame.grid_columnconfigure(0, weight=1)
        turno_frame.grid_rowconfigure(1, weight=1)
        
        turno_title = ctk.CTkLabel(
            turno_frame,
            text="🕐 Distribución por Turno",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        turno_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.turno_chart_frame = ctk.CTkFrame(turno_frame, fg_color="transparent")
        self.turno_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # ===== GRÁFICOS INFERIORES =====
        # Panel izquierdo: Top empleados
        top_frame = ctk.CTkFrame(self, corner_radius=15)
        top_frame.grid(row=3, column=0, sticky="nsew", padx=(10, 5), pady=5)
        top_frame.grid_columnconfigure(0, weight=1)
        top_frame.grid_rowconfigure(1, weight=1)
        
        top_title = ctk.CTkLabel(
            top_frame,
            text="🏆 Top 10 Empleados (Contenedores)",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        top_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.top_chart_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        self.top_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # Panel derecho: Distribución por departamento
        dept_frame = ctk.CTkFrame(self, corner_radius=15)
        dept_frame.grid(row=3, column=1, sticky="nsew", padx=(5, 10), pady=5)
        dept_frame.grid_columnconfigure(0, weight=1)
        dept_frame.grid_rowconfigure(1, weight=1)
        
        dept_title = ctk.CTkLabel(
            dept_frame,
            text="🏢 Producción por Departamento",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        dept_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.dept_chart_frame = ctk.CTkFrame(dept_frame, fg_color="transparent")
        self.dept_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
    
    def refrescar_datos(self):
        """Refresca todos los datos"""
        try:
            logger.info("🔄 Refrescando estadísticas de performance...")
            
            self._cargar_metricas()
            self._cargar_grafico_tendencia()
            self._cargar_grafico_turno()
            self._cargar_grafico_top_empleados()
            self._cargar_grafico_departamento()
            
            logger.info("✅ Estadísticas de performance actualizadas")
        
        except Exception as e:
            logger.error(f"Error al refrescar: {str(e)}")
    
    def _cargar_metricas(self):
        """Carga las métricas generales"""
        try:
            # Limpiar contenedor
            for widget in self.metricas_container.winfo_children():
                widget.destroy()
            
            # Total registros
            total = self.db.execute_query("SELECT COUNT(*) FROM performance_produccion")
            total_registros = total[0][0] if total else 0
            
            # Total contenedores
            contenedores = self.db.execute_query(
                "SELECT SUM(contenedores) FROM performance_produccion"
            )
            total_contenedores = contenedores[0][0] if contenedores and contenedores[0][0] else 0
            
            # Total líneas
            lineas = self.db.execute_query(
                "SELECT SUM(lineas) FROM performance_produccion"
            )
            total_lineas = lineas[0][0] if lineas and lineas[0][0] else 0
            
            # Total horas trabajadas
            horas = self.db.execute_query(
                "SELECT SUM(horas_trabajadas) FROM performance_produccion"
            )
            total_horas = horas[0][0] if horas and horas[0][0] else 0
            
            # Promedio contenedores por hora
            promedio_cont_hora = total_contenedores / total_horas if total_horas > 0 else 0
            
            # Empleados activos (últimos 30 días)
            fecha_hace_30 = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
            empleados = self.db.execute_query(
                f"SELECT COUNT(DISTINCT empleado_id) FROM performance_produccion WHERE fecha >= '{fecha_hace_30}'"
            )
            empleados_activos = empleados[0][0] if empleados else 0
            
            # Registros validados
            validados = self.db.execute_query(
                "SELECT COUNT(*) FROM performance_produccion WHERE validado = 1"
            )
            total_validados = validados[0][0] if validados else 0
            tasa_validacion = (total_validados / total_registros * 100) if total_registros > 0 else 0
            
            # Crear cards de métricas
            metricas = [
                ("📋 Registros", total_registros, "#3498db"),
                ("📦 Contenedores", f"{total_contenedores:,.0f}", "#e67e22"),
                ("📏 Líneas", f"{total_lineas:,.0f}", "#9b59b6"),
                ("⏱️ Horas", f"{total_horas:,.0f}", "#1abc9c"),
                ("⚡ Cont/Hora", f"{promedio_cont_hora:.1f}", "#f39c12"),
                ("👥 Empleados", empleados_activos, "#27ae60"),
                ("✓ Validados", f"{tasa_validacion:.1f}%", "#2ecc71"),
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
    
    def _cargar_grafico_tendencia(self):
        """Carga gráfico de tendencia temporal"""
        try:
            # Limpiar frame
            for widget in self.tendencia_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos de últimos 30 días
            fecha_actual = datetime.now()
            fechas = []
            contenedores_datos = []
            lineas_datos = []
            
            for i in range(29, -1, -1):
                fecha = fecha_actual - timedelta(days=i)
                fecha_str = fecha.strftime('%Y-%m-%d')
                
                # Contenedores del día
                query_cont = f"""
                    SELECT SUM(contenedores) 
                    FROM performance_produccion 
                    WHERE DATE(fecha) = '{fecha_str}'
                """
                result_cont = self.db.execute_query(query_cont)
                contenedores = result_cont[0][0] if result_cont and result_cont[0][0] else 0
                
                # Líneas del día
                query_lineas = f"""
                    SELECT SUM(lineas) 
                    FROM performance_produccion 
                    WHERE DATE(fecha) = '{fecha_str}'
                """
                result_lineas = self.db.execute_query(query_lineas)
                lineas = result_lineas[0][0] if result_lineas and result_lineas[0][0] else 0
                
                fechas.append(fecha)
                contenedores_datos.append(contenedores)
                lineas_datos.append(lineas)
            
            if sum(contenedores_datos) > 0 or sum(lineas_datos) > 0:
                datos = {
                    "Contenedores": contenedores_datos,
                    "Líneas": lineas_datos
                }
                
                # Crear gráfico de líneas
                self.charts.crear_grafico_linea(
                    self.tendencia_chart_frame,
                    datos,
                    fechas,
                    "",
                    ylabel="Cantidad"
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
    
    def _cargar_grafico_turno(self):
        """Carga gráfico de distribución por turno"""
        try:
            # Limpiar frame
            for widget in self.turno_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos por turno
            query = """
                SELECT 
                    turno,
                    SUM(contenedores) as total_contenedores
                FROM performance_produccion
                GROUP BY turno
                ORDER BY total_contenedores DESC
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                datos = {row[0]: row[1] for row in resultados}
                
                # Crear gráfico de torta
                self.charts.crear_grafico_pie(
                    self.turno_chart_frame,
                    datos,
                    ""
                )
            else:
                no_data = ctk.CTkLabel(
                    self.turno_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico turno: {str(e)}")
    
    def _cargar_grafico_top_empleados(self):
        """Carga gráfico de top empleados"""
        try:
            # Limpiar frame
            for widget in self.top_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos
            query = """
                SELECT 
                    p.nombre || ' ' || p.apellidos as nombre_completo,
                    SUM(pp.contenedores) as total_contenedores
                FROM performance_produccion pp
                JOIN personal p ON pp.empleado_id = p.id
                GROUP BY pp.empleado_id, nombre_completo
                ORDER BY total_contenedores DESC
                LIMIT 10
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                datos = {row[0]: row[1] for row in resultados}
                
                # Crear gráfico horizontal
                self.charts.crear_grafico_horizontal_barras(
                    self.top_chart_frame,
                    datos,
                    "",
                    xlabel="Contenedores"
                )
            else:
                no_data = ctk.CTkLabel(
                    self.top_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico top empleados: {str(e)}")
    
    def _cargar_grafico_departamento(self):
        """Carga gráfico de producción por departamento"""
        try:
            # Limpiar frame
            for widget in self.dept_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos por departamento
            query = """
                SELECT 
                    COALESCE(departamento, 'Sin Departamento') as dept,
                    SUM(contenedores) as total_contenedores,
                    SUM(lineas) as total_lineas
                FROM performance_produccion
                GROUP BY dept
                ORDER BY total_lineas DESC
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                departamentos = [row[0] for row in resultados]
                contenedores = [row[1] for row in resultados]
                lineas = [row[2] for row in resultados]
                
                datos = {
                    "Líneas": lineas,
                    "Contenedores": contenedores
                }
                
                # Crear gráfico de barras agrupadas
                self.charts.crear_grafico_barras_agrupadas(
                    self.dept_chart_frame,
                    datos,
                    departamentos,
                    ""
                )
            else:
                no_data = ctk.CTkLabel(
                    self.dept_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico departamento: {str(e)}")
