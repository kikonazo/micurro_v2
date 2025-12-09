"""
StatsVacaciones - Estadísticas detalladas de Vacaciones
Análisis de solicitudes, consumo y tendencias
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from typing import Dict, List
from src.database.db_manager import DatabaseManager
from src.modules.estadisticas.charts_generator import ChartsGenerator
from src.utils.logger import ModuleLogger

logger = ModuleLogger('stats_vacaciones')


class StatsVacaciones(ctk.CTkScrollableFrame):
    """Estadísticas detalladas de vacaciones"""
    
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
        """Crea la interfaz de estadísticas de vacaciones"""
        
        # ===== HEADER =====
        header = ctk.CTkFrame(self, fg_color="#059669", corner_radius=15, height=70)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 5))
        header.grid_propagate(False)
        
        title = ctk.CTkLabel(
            header,
            text="🏖️ Estadísticas de Vacaciones",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="white"
        )
        title.pack(side="left", padx=20)
        
        self.btn_refresh = ctk.CTkButton(
            header,
            text="🔄",
            command=self.refrescar_datos,
            width=50,
            fg_color="#047857",
            hover_color="#065f46"
        )
        self.btn_refresh.pack(side="right", padx=20)
        
        # ===== MÉTRICAS PRINCIPALES =====
        metricas_frame = ctk.CTkFrame(self, corner_radius=15)
        metricas_frame.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=5)
        metricas_frame.grid_columnconfigure((0, 1, 2), weight=1)
        metricas_frame.grid_rowconfigure((0, 1, 2, 3), weight=1)
        
        # Título
        metricas_title = ctk.CTkLabel(
            metricas_frame,
            text="📊 Métricas Generales",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        metricas_title.grid(row=0, column=0, columnspan=3, sticky="w", padx=15, pady=(15, 10))
        
        # Contenedor de métricas
        self.metricas_container = ctk.CTkFrame(metricas_frame, fg_color="transparent")
        self.metricas_container.grid(row=1, column=0, columnspan=3, sticky="nsew", padx=10, pady=10)
        self.metricas_container.grid_columnconfigure((0, 1, 2), weight=1)
        
        # ===== GRÁFICOS =====
        # Panel izquierdo: Estado de solicitudes
        estado_frame = ctk.CTkFrame(self, corner_radius=15)
        estado_frame.grid(row=1, column=1, rowspan=1, sticky="nsew", padx=(5, 10), pady=5)
        estado_frame.grid_columnconfigure(0, weight=1)
        estado_frame.grid_rowconfigure(1, weight=1)
        
        estado_title = ctk.CTkLabel(
            estado_frame,
            text="📋 Estado de Solicitudes",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        estado_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.estado_chart_frame = ctk.CTkFrame(estado_frame, fg_color="transparent")
        self.estado_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # ===== TENDENCIAS TEMPORALES =====
        tendencias_frame = ctk.CTkFrame(self, corner_radius=15)
        tendencias_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=5)
        tendencias_frame.grid_columnconfigure(0, weight=1)
        tendencias_frame.grid_rowconfigure(1, weight=1)
        
        tendencias_title = ctk.CTkLabel(
            tendencias_frame,
            text="📈 Tendencia Últimos 12 Meses",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        tendencias_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.tendencias_chart_frame = ctk.CTkFrame(tendencias_frame, fg_color="transparent")
        self.tendencias_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # ===== TOP EMPLEADOS =====
        top_frame = ctk.CTkFrame(self, corner_radius=15)
        top_frame.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=10, pady=5)
        top_frame.grid_columnconfigure(0, weight=1)
        top_frame.grid_rowconfigure(1, weight=1)
        
        top_title = ctk.CTkLabel(
            top_frame,
            text="🏆 Top 10 Empleados (Días Solicitados)",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        top_title.grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.top_chart_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        self.top_chart_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
    
    def refrescar_datos(self):
        """Refresca todos los datos"""
        try:
            logger.info("🔄 Refrescando estadísticas de vacaciones...")
            
            self._cargar_metricas()
            self._cargar_grafico_estado()
            self._cargar_grafico_tendencias()
            self._cargar_grafico_top_empleados()
            
            logger.info("✅ Estadísticas de vacaciones actualizadas")
        
        except Exception as e:
            logger.error(f"Error al refrescar: {str(e)}")
    
    def _cargar_metricas(self):
        """Carga las métricas generales"""
        try:
            # Limpiar contenedor
            for widget in self.metricas_container.winfo_children():
                widget.destroy()
            
            # Total solicitudes
            total = self.db.execute_query("SELECT COUNT(*) FROM vacaciones")
            total_solicitudes = total[0][0] if total else 0
            
            # Por estado
            pendientes = self.db.execute_query(
                "SELECT COUNT(*) FROM vacaciones WHERE estado = 'pendiente'"
            )
            aprobadas = self.db.execute_query(
                "SELECT COUNT(*) FROM vacaciones WHERE estado = 'aprobada'"
            )
            rechazadas = self.db.execute_query(
                "SELECT COUNT(*) FROM vacaciones WHERE estado = 'rechazada'"
            )
            
            total_pendientes = pendientes[0][0] if pendientes else 0
            total_aprobadas = aprobadas[0][0] if aprobadas else 0
            total_rechazadas = rechazadas[0][0] if rechazadas else 0
            
            # Total días solicitados
            dias = self.db.execute_query(
                "SELECT SUM(dias_solicitados) FROM vacaciones WHERE estado = 'aprobada'"
            )
            total_dias = dias[0][0] if dias and dias[0][0] else 0
            
            # Promedio días por solicitud
            promedio = total_dias / total_aprobadas if total_aprobadas > 0 else 0
            
            # Tasa de aprobación
            tasa_aprobacion = (total_aprobadas / total_solicitudes * 100) if total_solicitudes > 0 else 0
            
            # Crear cards de métricas (3 por fila)
            metricas = [
                ("📋 Total", total_solicitudes, "#3498db"),
                ("⏳ Pendientes", total_pendientes, "#f39c12"),
                ("✅ Aprobadas", total_aprobadas, "#2ecc71"),
                ("❌ Rechazadas", total_rechazadas, "#e74c3c"),
                ("📅 Días Total", f"{total_dias:.0f}", "#9b59b6"),
                ("📊 Promedio", f"{promedio:.1f}", "#1abc9c"),
                ("✓ Tasa Apr.", f"{tasa_aprobacion:.1f}%", "#27ae60"),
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
        """Carga gráfico de estado de solicitudes"""
        try:
            # Limpiar frame
            for widget in self.estado_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos
            estados = ['pendiente', 'aprobada', 'rechazada']
            datos = {}
            
            for estado in estados:
                result = self.db.execute_query(
                    f"SELECT COUNT(*) FROM vacaciones WHERE estado = '{estado}'"
                )
                datos[estado.capitalize()] = result[0][0] if result else 0
            
            if sum(datos.values()) > 0:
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
    
    def _cargar_grafico_tendencias(self):
        """Carga gráfico de tendencias mensuales"""
        try:
            # Limpiar frame
            for widget in self.tendencias_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos de últimos 12 meses
            fecha_actual = datetime.now()
            meses_datos = []
            fechas = []
            
            for i in range(11, -1, -1):
                fecha_mes = fecha_actual - timedelta(days=30*i)
                mes_str = fecha_mes.strftime('%Y-%m')
                
                # Solicitudes del mes
                query = f"""
                    SELECT COUNT(*) 
                    FROM vacaciones 
                    WHERE strftime('%Y-%m', fecha_inicio) = '{mes_str}'
                """
                result = self.db.execute_query(query)
                count = result[0][0] if result else 0
                
                meses_datos.append(count)
                fechas.append(fecha_mes)
            
            if sum(meses_datos) > 0:
                datos = {"Solicitudes": meses_datos}
                
                # Crear gráfico de líneas
                self.charts.crear_grafico_linea(
                    self.tendencias_chart_frame,
                    datos,
                    fechas,
                    "",
                    ylabel="Número de Solicitudes"
                )
            else:
                no_data = ctk.CTkLabel(
                    self.tendencias_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico tendencias: {str(e)}")
    
    def _cargar_grafico_top_empleados(self):
        """Carga gráfico de top empleados"""
        try:
            # Limpiar frame
            for widget in self.top_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos
            query = """
                SELECT 
                    v.empleado_id,
                    p.nombre || ' ' || p.apellidos as nombre_completo,
                    SUM(v.dias_solicitados) as total_dias
                FROM vacaciones v
                JOIN personal p ON v.empleado_id = p.id
                WHERE v.estado = 'aprobada'
                GROUP BY v.empleado_id, nombre_completo
                ORDER BY total_dias DESC
                LIMIT 10
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                datos = {row[1]: row[2] for row in resultados}
                
                # Crear gráfico horizontal
                self.charts.crear_grafico_horizontal_barras(
                    self.top_chart_frame,
                    datos,
                    "",
                    xlabel="Días de Vacaciones"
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
