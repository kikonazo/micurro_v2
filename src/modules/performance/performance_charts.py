"""
📊 Módulo de Performance - Gráficas
===================================
Visualización de datos de producción con gráficas
"""

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import customtkinter as ctk
from datetime import datetime, timedelta

class PerformanceCharts:
    """Genera gráficas de rendimiento."""
    
    def __init__(self, stats_manager, logger):
        """Inicializa el generador de gráficas."""
        self.stats = stats_manager
        self.logger = logger
        
        # Configurar estilo de matplotlib para tema oscuro
        plt.style.use('dark_background')
        
    def crear_grafica_tendencia_empleado(self, parent_frame, empleado_id, empleado_nombre, dias=30):
        """
        Crea una gráfica de tendencia de producción de un empleado.
        
        Args:
            parent_frame: Frame donde insertar la gráfica
            empleado_id: ID del empleado
            empleado_nombre: Nombre del empleado
            dias: Número de días a mostrar
        
        Returns:
            FigureCanvasTkAgg: Canvas con la gráfica
        """
        try:
            # Obtener datos
            datos = self.stats.obtener_tendencia_empleado(empleado_id, dias)
            
            if not datos:
                self.logger.warning(f"No hay datos para el empleado {empleado_id}")
                return None
            
            # Preparar datos para graficar
            fechas = [row[0] for row in datos]
            contenedores = [row[1] for row in datos]
            lineas = [row[2] for row in datos]
            cont_hora = [row[4] for row in datos]
            lin_hora = [row[5] for row in datos]
            
            # Crear figura con subplots
            fig = Figure(figsize=(12, 8), facecolor='#1e1e1e')
            
            # Subplot 1: Contenedores y Líneas
            ax1 = fig.add_subplot(2, 2, 1)
            ax1.plot(fechas, contenedores, marker='o', color='#3b82f6', linewidth=2, label='Contenedores')
            ax1.set_title(f'Producción - {empleado_nombre}', fontsize=12, fontweight='bold')
            ax1.set_xlabel('Fecha')
            ax1.set_ylabel('Contenedores')
            ax1.grid(True, alpha=0.3)
            ax1.legend(loc='upper left')
            ax1.tick_params(axis='x', rotation=45)
            
            # Subplot 2: Líneas
            ax2 = fig.add_subplot(2, 2, 2)
            ax2.plot(fechas, lineas, marker='s', color='#10b981', linewidth=2, label='Líneas')
            ax2.set_title('Líneas Procesadas', fontsize=12, fontweight='bold')
            ax2.set_xlabel('Fecha')
            ax2.set_ylabel('Líneas')
            ax2.grid(True, alpha=0.3)
            ax2.legend(loc='upper left')
            ax2.tick_params(axis='x', rotation=45)
            
            # Subplot 3: KPI Contenedores/Hora
            ax3 = fig.add_subplot(2, 2, 3)
            ax3.plot(fechas, cont_hora, marker='d', color='#f59e0b', linewidth=2, label='Cont/Hora')
            ax3.set_title('Eficiencia: Contenedores/Hora', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Fecha')
            ax3.set_ylabel('Cont/Hora')
            ax3.grid(True, alpha=0.3)
            ax3.legend(loc='upper left')
            ax3.tick_params(axis='x', rotation=45)
            
            # Subplot 4: KPI Líneas/Hora
            ax4 = fig.add_subplot(2, 2, 4)
            ax4.plot(fechas, lin_hora, marker='^', color='#8b5cf6', linewidth=2, label='Lín/Hora')
            ax4.set_title('Eficiencia: Líneas/Hora', fontsize=12, fontweight='bold')
            ax4.set_xlabel('Fecha')
            ax4.set_ylabel('Lín/Hora')
            ax4.grid(True, alpha=0.3)
            ax4.legend(loc='upper left')
            ax4.tick_params(axis='x', rotation=45)
            
            fig.tight_layout(pad=2.0)
            
            # Crear canvas
            canvas = FigureCanvasTkAgg(fig, master=parent_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
            return canvas
            
        except Exception as e:
            self.logger.error(f"❌ Error creando gráfica de tendencia: {e}")
            raise
    
    def crear_grafica_ranking(self, parent_frame, criterio='contenedores', limite=10):
        """
        Crea una gráfica de barras con el ranking de empleados.
        
        Args:
            parent_frame: Frame donde insertar la gráfica
            criterio: Criterio de ranking
            limite: Número de empleados a mostrar
        
        Returns:
            FigureCanvasTkAgg: Canvas con la gráfica
        """
        try:
            # Obtener ranking
            ranking = self.stats.obtener_ranking_empleados(criterio, limite)
            
            if not ranking:
                self.logger.warning("No hay datos para el ranking")
                return None
            
            # Preparar datos
            nombres = [f"{row[1]} {row[2]}" for row in ranking]
            valores = [row[10] for row in ranking]  # valor_ranking
            
            # Colores según posición
            colores = ['#10b981' if i < 3 else '#3b82f6' if i < 7 else '#6b7280' 
                      for i in range(len(valores))]
            
            # Crear figura
            fig = Figure(figsize=(10, 6), facecolor='#1e1e1e')
            ax = fig.add_subplot(111)
            
            # Crear barras horizontales
            y_pos = range(len(nombres))
            ax.barh(y_pos, valores, color=colores, alpha=0.8)
            ax.set_yticks(y_pos)
            ax.set_yticklabels(nombres)
            ax.invert_yaxis()  # El primero arriba
            
            # Títulos y etiquetas
            criterios_nombres = {
                'contenedores': 'Total de Contenedores',
                'lineas': 'Total de Líneas',
                'cont_por_hora': 'Contenedores por Hora',
                'lin_por_hora': 'Líneas por Hora'
            }
            ax.set_title(f'Ranking: {criterios_nombres.get(criterio, criterio)}', 
                        fontsize=14, fontweight='bold', pad=20)
            ax.set_xlabel('Valor')
            ax.grid(True, alpha=0.3, axis='x')
            
            # Agregar valores en las barras
            for i, v in enumerate(valores):
                ax.text(v + max(valores)*0.01, i, f'{v:.2f}', 
                       va='center', fontsize=9)
            
            fig.tight_layout()
            
            # Crear canvas
            canvas = FigureCanvasTkAgg(fig, master=parent_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
            return canvas
            
        except Exception as e:
            self.logger.error(f"❌ Error creando gráfica de ranking: {e}")
            raise
    
    def crear_grafica_por_turno(self, parent_frame):
        """
        Crea gráficas comparativas por turno.
        
        Returns:
            FigureCanvasTkAgg: Canvas con la gráfica
        """
        try:
            # Obtener estadísticas por turno
            stats_turno = self.stats.obtener_estadisticas_por_turno()
            
            if not stats_turno:
                self.logger.warning("No hay datos por turno")
                return None
            
            # Preparar datos
            turnos = [s['turno'] for s in stats_turno]
            total_cont = [s['total_contenedores'] for s in stats_turno]
            total_lin = [s['total_lineas'] for s in stats_turno]
            cont_hora = [s['cont_por_hora'] for s in stats_turno]
            lin_hora = [s['lin_por_hora'] for s in stats_turno]
            
            # Crear figura con subplots
            fig = Figure(figsize=(12, 6), facecolor='#1e1e1e')
            
            # Subplot 1: Producción total
            ax1 = fig.add_subplot(1, 2, 1)
            x = range(len(turnos))
            width = 0.35
            
            ax1.bar([i - width/2 for i in x], total_cont, width, 
                   label='Contenedores', color='#3b82f6', alpha=0.8)
            ax1.bar([i + width/2 for i in x], total_lin, width, 
                   label='Líneas', color='#10b981', alpha=0.8)
            
            ax1.set_xlabel('Turno')
            ax1.set_ylabel('Total')
            ax1.set_title('Producción Total por Turno', fontsize=12, fontweight='bold')
            ax1.set_xticks(x)
            ax1.set_xticklabels(turnos)
            ax1.legend()
            ax1.grid(True, alpha=0.3, axis='y')
            
            # Subplot 2: Eficiencia (por hora)
            ax2 = fig.add_subplot(1, 2, 2)
            
            ax2.bar([i - width/2 for i in x], cont_hora, width, 
                   label='Cont/Hora', color='#f59e0b', alpha=0.8)
            ax2.bar([i + width/2 for i in x], lin_hora, width, 
                   label='Lín/Hora', color='#8b5cf6', alpha=0.8)
            
            ax2.set_xlabel('Turno')
            ax2.set_ylabel('Por Hora')
            ax2.set_title('Eficiencia por Turno', fontsize=12, fontweight='bold')
            ax2.set_xticks(x)
            ax2.set_xticklabels(turnos)
            ax2.legend()
            ax2.grid(True, alpha=0.3, axis='y')
            
            fig.tight_layout()
            
            # Crear canvas
            canvas = FigureCanvasTkAgg(fig, master=parent_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
            return canvas
            
        except Exception as e:
            self.logger.error(f"❌ Error creando gráfica por turno: {e}")
            raise
    
    def crear_grafica_por_departamento(self, parent_frame):
        """
        Crea gráficas comparativas por departamento.
        
        Returns:
            FigureCanvasTkAgg: Canvas con la gráfica
        """
        try:
            # Obtener estadísticas por departamento
            stats_dept = self.stats.obtener_estadisticas_por_departamento()
            
            if not stats_dept:
                self.logger.warning("No hay datos por departamento")
                return None
            
            # Preparar datos (ordenar por total de líneas)
            stats_dept_sorted = sorted(stats_dept, key=lambda x: x['total_lineas'], reverse=True)
            
            departamentos = [s['departamento'] for s in stats_dept_sorted]
            total_lineas = [s['total_lineas'] for s in stats_dept_sorted]
            lin_hora = [s['lin_por_hora'] for s in stats_dept_sorted]
            num_empleados = [s['num_empleados'] for s in stats_dept_sorted]
            
            # Crear figura con subplots
            fig = Figure(figsize=(14, 6), facecolor='#1e1e1e')
            
            # Subplot 1: Producción por departamento
            ax1 = fig.add_subplot(1, 3, 1)
            colores = plt.cm.Set3(range(len(departamentos)))
            ax1.bar(departamentos, total_lineas, color=colores, alpha=0.8)
            ax1.set_xlabel('Departamento')
            ax1.set_ylabel('Total Líneas')
            ax1.set_title('Producción por Departamento', fontsize=12, fontweight='bold')
            ax1.grid(True, alpha=0.3, axis='y')
            
            # Subplot 2: Eficiencia por departamento
            ax2 = fig.add_subplot(1, 3, 2)
            ax2.bar(departamentos, lin_hora, color='#f59e0b', alpha=0.8)
            ax2.set_xlabel('Departamento')
            ax2.set_ylabel('Lín/Hora')
            ax2.set_title('Eficiencia por Departamento', fontsize=12, fontweight='bold')
            ax2.grid(True, alpha=0.3, axis='y')
            
            # Subplot 3: Empleados por departamento
            ax3 = fig.add_subplot(1, 3, 3)
            ax3.pie(num_empleados, labels=departamentos, autopct='%1.1f%%',
                   colors=colores, startangle=90)
            ax3.set_title('Distribución de Empleados', fontsize=12, fontweight='bold')
            
            fig.tight_layout()
            
            # Crear canvas
            canvas = FigureCanvasTkAgg(fig, master=parent_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
            return canvas
            
        except Exception as e:
            self.logger.error(f"❌ Error creando gráfica por departamento: {e}")
            raise
    
    def crear_grafica_comparativa(self, parent_frame, empleado_ids, empleado_nombres):
        """
        Crea una gráfica comparativa entre varios empleados.
        
        Args:
            parent_frame: Frame donde insertar la gráfica
            empleado_ids: Lista de IDs de empleados
            empleado_nombres: Lista de nombres de empleados
        
        Returns:
            FigureCanvasTkAgg: Canvas con la gráfica
        """
        try:
            if not empleado_ids:
                return None
            
            # Obtener comparativa
            comparativa = self.stats.comparar_empleados(empleado_ids)
            
            if not comparativa:
                self.logger.warning("No hay datos para la comparativa")
                return None
            
            # Preparar datos
            nombres = [comparativa[emp_id]['nombre'] for emp_id in empleado_ids if emp_id in comparativa]
            prom_cont = [comparativa[emp_id]['prom_contenedores'] for emp_id in empleado_ids if emp_id in comparativa]
            prom_lin = [comparativa[emp_id]['prom_lineas'] for emp_id in empleado_ids if emp_id in comparativa]
            cont_hora = [comparativa[emp_id]['cont_por_hora'] for emp_id in empleado_ids if emp_id in comparativa]
            lin_hora = [comparativa[emp_id]['lin_por_hora'] for emp_id in empleado_ids if emp_id in comparativa]
            
            # Crear figura
            fig = Figure(figsize=(12, 8), facecolor='#1e1e1e')
            
            x = range(len(nombres))
            width = 0.2
            
            # Subplot 1: Promedios
            ax1 = fig.add_subplot(2, 1, 1)
            ax1.bar([i - width*1.5 for i in x], prom_cont, width, 
                   label='Prom. Contenedores', color='#3b82f6', alpha=0.8)
            ax1.bar([i - width*0.5 for i in x], prom_lin, width, 
                   label='Prom. Líneas', color='#10b981', alpha=0.8)
            
            ax1.set_ylabel('Promedio')
            ax1.set_title('Comparativa de Empleados - Promedios', fontsize=14, fontweight='bold')
            ax1.set_xticks(x)
            ax1.set_xticklabels(nombres, rotation=15, ha='right')
            ax1.legend()
            ax1.grid(True, alpha=0.3, axis='y')
            
            # Subplot 2: KPIs
            ax2 = fig.add_subplot(2, 1, 2)
            ax2.bar([i - width*0.5 for i in x], cont_hora, width, 
                   label='Cont/Hora', color='#f59e0b', alpha=0.8)
            ax2.bar([i + width*0.5 for i in x], lin_hora, width, 
                   label='Lín/Hora', color='#8b5cf6', alpha=0.8)
            
            ax2.set_ylabel('Por Hora')
            ax2.set_title('Comparativa de Empleados - Eficiencia', fontsize=14, fontweight='bold')
            ax2.set_xticks(x)
            ax2.set_xticklabels(nombres, rotation=15, ha='right')
            ax2.legend()
            ax2.grid(True, alpha=0.3, axis='y')
            
            fig.tight_layout()
            
            # Crear canvas
            canvas = FigureCanvasTkAgg(fig, master=parent_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
            return canvas
            
        except Exception as e:
            self.logger.error(f"❌ Error creando gráfica comparativa: {e}")
            raise
