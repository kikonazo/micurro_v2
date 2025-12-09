"""
StatsPersonal - Estadísticas detalladas de Personal
Análisis de plantilla, distribución y métricas de empleados
"""

import customtkinter as ctk
from datetime import datetime
from typing import Dict, List
from src.database.db_manager import DatabaseManager
from src.modules.estadisticas.charts_generator import ChartsGenerator
from src.utils.logger import ModuleLogger

logger = ModuleLogger('stats_personal')


class StatsPersonal(ctk.CTkScrollableFrame):
    """Estadísticas detalladas de personal"""
    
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
        """Crea la interfaz de estadísticas de personal"""
        
        # ===== HEADER =====
        header = ctk.CTkFrame(self, fg_color="#2c3e50", corner_radius=15, height=70)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 5))
        header.grid_propagate(False)
        
        title = ctk.CTkLabel(
            header,
            text="👥 Estadísticas de Personal",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(side="left", padx=20)
        
        self.btn_refresh = ctk.CTkButton(
            header,
            text="🔄",
            command=self.refrescar_datos,
            width=50
        )
        self.btn_refresh.pack(side="right", padx=20)
        
        # ===== MÉTRICAS PRINCIPALES =====
        metricas_frame = ctk.CTkFrame(self, corner_radius=15)
        metricas_frame.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=5)
        metricas_frame.grid_columnconfigure((0, 1, 2), weight=1)
        metricas_frame.grid_rowconfigure((0, 1, 2), weight=1)
        
        # Título
        metricas_title = ctk.CTkLabel(
            metricas_frame,
            text="📊 Métricas Generales",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        metricas_title.grid(row=0, column=0, sticky="w", padx=15, pady=(15, 10))
        
        # Contenedor de métricas
        self.metricas_container = ctk.CTkFrame(metricas_frame, fg_color="transparent")
        self.metricas_container.grid(row=1, column=0, columnspan=3, sticky="nsew", padx=10, pady=10)
        self.metricas_container.grid_columnconfigure((0, 1, 2), weight=1)
        
        # ===== GRÁFICOS =====
        graficos_frame = ctk.CTkFrame(self, corner_radius=15)
        graficos_frame.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=5)
        graficos_frame.grid_columnconfigure(0, weight=1)
        graficos_frame.grid_rowconfigure((0, 1), weight=1)
        
        # Gráfico por departamento
        self.dept_frame = ctk.CTkFrame(graficos_frame, corner_radius=10)
        self.dept_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 5))
        
        dept_title = ctk.CTkLabel(
            self.dept_frame,
            text="🏢 Distribución por Departamento",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        dept_title.pack(pady=10)
        
        self.dept_chart_frame = ctk.CTkFrame(self.dept_frame, fg_color="transparent")
        self.dept_chart_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Gráfico por empresa
        self.empresa_frame = ctk.CTkFrame(graficos_frame, corner_radius=10)
        self.empresa_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        
        empresa_title = ctk.CTkLabel(
            self.empresa_frame,
            text="🏭 Distribución por Empresa",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        empresa_title.pack(pady=10)
        
        self.empresa_chart_frame = ctk.CTkFrame(self.empresa_frame, fg_color="transparent")
        self.empresa_chart_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # ===== TABLA DE DETALLES =====
        tabla_frame = ctk.CTkFrame(self, corner_radius=15)
        tabla_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=5)
        tabla_frame.grid_columnconfigure(0, weight=1)
        tabla_frame.grid_rowconfigure(1, weight=1)
        
        tabla_title = ctk.CTkLabel(
            tabla_frame,
            text="📋 Resumen por Departamento",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        tabla_title.grid(row=0, column=0, sticky="w", padx=15, pady=(15, 10))
        
        self.tabla_scroll = ctk.CTkScrollableFrame(tabla_frame, height=200)
        self.tabla_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.tabla_scroll.grid_columnconfigure((0, 1, 2, 3), weight=1)
    
    def refrescar_datos(self):
        """Refresca todos los datos"""
        try:
            logger.info("🔄 Refrescando estadísticas de personal...")
            
            self._cargar_metricas()
            self._cargar_grafico_departamentos()
            self._cargar_grafico_empresas()
            self._cargar_tabla_resumen()
            
            logger.info("✅ Estadísticas de personal actualizadas")
        
        except Exception as e:
            logger.error(f"Error al refrescar: {str(e)}")
    
    def _cargar_metricas(self):
        """Carga las métricas generales"""
        try:
            # Limpiar contenedor
            for widget in self.metricas_container.winfo_children():
                widget.destroy()
            
            # Total empleados
            total = self.db.execute_query("SELECT COUNT(*) FROM personal")
            total_empleados = total[0][0] if total else 0
            
            # Activos
            activos = self.db.execute_query("SELECT COUNT(*) FROM personal WHERE activo = 1")
            empleados_activos = activos[0][0] if activos else 0
            
            # Inactivos
            inactivos = total_empleados - empleados_activos
            
            # Departamentos únicos
            depts = self.db.execute_query("SELECT COUNT(DISTINCT departamento) FROM personal")
            total_depts = depts[0][0] if depts else 0
            
            # Empresas únicas
            empresas = self.db.execute_query("SELECT COUNT(DISTINCT empresa) FROM personal")
            total_empresas = empresas[0][0] if empresas else 0
            
            # Crear cards de métricas
            metricas = [
                ("👥 Total", total_empleados, "#3498db"),
                ("🟢 Activos", empleados_activos, "#2ecc71"),
                ("🔴 Inactivos", inactivos, "#e74c3c"),
                ("🏢 Departamentos", total_depts, "#9b59b6"),
                ("🏭 Empresas", total_empresas, "#f39c12")
            ]
            
            for i, (titulo, valor, color) in enumerate(metricas):
                row = i // 3
                col = i % 3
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
        
        except Exception as e:
            logger.error(f"Error en métricas: {str(e)}")
    
    def _cargar_grafico_departamentos(self):
        """Carga gráfico de distribución por departamento"""
        try:
            # Limpiar frame
            for widget in self.dept_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos
            query = """
                SELECT departamento, COUNT(*) as total
                FROM personal
                WHERE departamento IS NOT NULL AND departamento != ''
                GROUP BY departamento
                ORDER BY total DESC
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                datos = {row[0]: row[1] for row in resultados}
                
                # Crear gráfico
                self.charts.crear_grafico_barras(
                    self.dept_chart_frame,
                    datos,
                    "",
                    xlabel="Departamento",
                    ylabel="Empleados",
                    color="#3498db"
                )
            else:
                no_data = ctk.CTkLabel(
                    self.dept_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico departamentos: {str(e)}")
    
    def _cargar_grafico_empresas(self):
        """Carga gráfico de distribución por empresa"""
        try:
            # Limpiar frame
            for widget in self.empresa_chart_frame.winfo_children():
                widget.destroy()
            
            # Obtener datos
            query = """
                SELECT empresa, COUNT(*) as total
                FROM personal
                WHERE empresa IS NOT NULL AND empresa != ''
                GROUP BY empresa
                ORDER BY total DESC
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                datos = {row[0]: row[1] for row in resultados}
                
                # Crear gráfico de torta
                self.charts.crear_grafico_pie(
                    self.empresa_chart_frame,
                    datos,
                    ""
                )
            else:
                no_data = ctk.CTkLabel(
                    self.empresa_chart_frame,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error en gráfico empresas: {str(e)}")
    
    def _cargar_tabla_resumen(self):
        """Carga tabla de resumen por departamento"""
        try:
            # Limpiar tabla
            for widget in self.tabla_scroll.winfo_children():
                widget.destroy()
            
            # Header
            headers = ["Departamento", "Total", "Activos", "Inactivos"]
            for i, header in enumerate(headers):
                label = ctk.CTkLabel(
                    self.tabla_scroll,
                    text=header,
                    font=ctk.CTkFont(size=12, weight="bold"),
                    fg_color="#34495e",
                    corner_radius=5
                )
                label.grid(row=0, column=i, sticky="ew", padx=2, pady=2, ipady=8)
            
            # Obtener datos
            query = """
                SELECT 
                    departamento,
                    COUNT(*) as total,
                    SUM(CASE WHEN activo = 1 THEN 1 ELSE 0 END) as activos,
                    SUM(CASE WHEN activo = 0 THEN 1 ELSE 0 END) as inactivos
                FROM personal
                WHERE departamento IS NOT NULL AND departamento != ''
                GROUP BY departamento
                ORDER BY total DESC
            """
            resultados = self.db.execute_query(query)
            
            if resultados:
                for row_idx, row in enumerate(resultados, start=1):
                    for col_idx, valor in enumerate(row):
                        bg_color = "#2c3e50" if row_idx % 2 == 0 else "transparent"
                        
                        label = ctk.CTkLabel(
                            self.tabla_scroll,
                            text=str(valor),
                            font=ctk.CTkFont(size=11),
                            fg_color=bg_color
                        )
                        label.grid(row=row_idx, column=col_idx, sticky="ew", 
                                 padx=2, pady=1, ipady=6)
            else:
                no_data = ctk.CTkLabel(
                    self.tabla_scroll,
                    text="Sin datos disponibles",
                    text_color="gray"
                )
                no_data.grid(row=1, column=0, columnspan=4, pady=20)
        
        except Exception as e:
            logger.error(f"Error en tabla resumen: {str(e)}")
