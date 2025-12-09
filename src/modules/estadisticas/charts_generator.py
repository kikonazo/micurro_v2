"""
ChartsGenerator - Generador de gráficos con matplotlib
Proporciona funciones para crear visualizaciones de datos
"""

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import numpy as np


class ChartsGenerator:
    """Generador de gráficos para estadísticas"""
    
    def __init__(self):
        # Configurar estilo de matplotlib
        plt.style.use('dark_background')
        self.colors = {
            'primary': '#3498db',
            'success': '#2ecc71',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'info': '#9b59b6',
            'secondary': '#95a5a6'
        }
    
    def crear_grafico_barras(self, parent_frame, datos: Dict, titulo: str, 
                            xlabel: str = "", ylabel: str = "", color: str = None):
        """
        Crea un gráfico de barras simple
        
        Args:
            parent_frame: Frame donde insertar el gráfico
            datos: Dict con etiquetas y valores {etiqueta: valor}
            titulo: Título del gráfico
            xlabel: Etiqueta eje X
            ylabel: Etiqueta eje Y
            color: Color de las barras
        """
        fig = Figure(figsize=(8, 5), facecolor='#1e1e1e')
        ax = fig.add_subplot(111)
        
        etiquetas = list(datos.keys())
        valores = list(datos.values())
        
        color_bars = color or self.colors['primary']
        bars = ax.bar(etiquetas, valores, color=color_bars, alpha=0.8)
        
        # Añadir valores sobre las barras
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel(xlabel, fontsize=11)
        ax.set_ylabel(ylabel, fontsize=11)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Rotar etiquetas si son largas
        if max(len(str(e)) for e in etiquetas) > 8:
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        fig.tight_layout()
        
        # Insertar en el frame
        canvas = FigureCanvasTkAgg(fig, parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        return canvas
    
    def crear_grafico_barras_agrupadas(self, parent_frame, datos: Dict[str, List], 
                                       labels: List[str], titulo: str,
                                       xlabel: str = "", ylabel: str = ""):
        """
        Crea un gráfico de barras agrupadas
        
        Args:
            parent_frame: Frame donde insertar
            datos: Dict con series {nombre_serie: [valores]}
            labels: Etiquetas del eje X
            titulo: Título del gráfico
        """
        fig = Figure(figsize=(10, 5), facecolor='#1e1e1e')
        ax = fig.add_subplot(111)
        
        x = np.arange(len(labels))
        width = 0.8 / len(datos)  # Ancho de cada barra
        
        colors_list = [self.colors['primary'], self.colors['success'], 
                      self.colors['warning'], self.colors['danger']]
        
        for i, (serie, valores) in enumerate(datos.items()):
            offset = (i - len(datos)/2 + 0.5) * width
            bars = ax.bar(x + offset, valores, width, label=serie, 
                         color=colors_list[i % len(colors_list)], alpha=0.8)
            
            # Añadir valores sobre barras
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{int(height)}',
                           ha='center', va='bottom', fontsize=8)
        
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel(xlabel, fontsize=11)
        ax.set_ylabel(ylabel, fontsize=11)
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3, axis='y')
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        return canvas
    
    def crear_grafico_linea(self, parent_frame, datos: Dict[str, List], 
                           fechas: List, titulo: str,
                           ylabel: str = ""):
        """
        Crea un gráfico de líneas temporal
        
        Args:
            parent_frame: Frame donde insertar
            datos: Dict con series {nombre: [valores]}
            fechas: Lista de fechas (datetime)
            titulo: Título del gráfico
        """
        fig = Figure(figsize=(10, 5), facecolor='#1e1e1e')
        ax = fig.add_subplot(111)
        
        colors_list = [self.colors['primary'], self.colors['success'], 
                      self.colors['warning'], self.colors['danger']]
        
        for i, (serie, valores) in enumerate(datos.items()):
            ax.plot(fechas, valores, marker='o', linewidth=2, 
                   label=serie, color=colors_list[i % len(colors_list)],
                   markersize=6)
        
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        ax.set_ylabel(ylabel, fontsize=11)
        ax.legend(loc='upper left')
        ax.grid(True, alpha=0.3)
        
        # Formatear eje X con fechas
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(fechas)//10)))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        return canvas
    
    def crear_grafico_pie(self, parent_frame, datos: Dict, titulo: str):
        """
        Crea un gráfico de torta/pie
        
        Args:
            parent_frame: Frame donde insertar
            datos: Dict con {etiqueta: valor}
            titulo: Título del gráfico
        """
        fig = Figure(figsize=(6, 6), facecolor='#1e1e1e')
        ax = fig.add_subplot(111)
        
        etiquetas = list(datos.keys())
        valores = list(datos.values())
        
        colors = [self.colors['primary'], self.colors['success'], 
                 self.colors['warning'], self.colors['danger'],
                 self.colors['info'], self.colors['secondary']]
        
        wedges, texts, autotexts = ax.pie(
            valores, labels=etiquetas, autopct='%1.1f%%',
            colors=colors[:len(valores)], startangle=90,
            textprops={'fontsize': 10, 'fontweight': 'bold'}
        )
        
        # Mejorar contraste del texto
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        return canvas
    
    def crear_grafico_horizontal_barras(self, parent_frame, datos: Dict, 
                                       titulo: str, xlabel: str = ""):
        """
        Crea un gráfico de barras horizontales (útil para rankings)
        
        Args:
            parent_frame: Frame donde insertar
            datos: Dict con {etiqueta: valor}
            titulo: Título del gráfico
        """
        fig = Figure(figsize=(8, 6), facecolor='#1e1e1e')
        ax = fig.add_subplot(111)
        
        # Ordenar por valor descendente
        datos_ordenados = dict(sorted(datos.items(), key=lambda x: x[1], reverse=True))
        etiquetas = list(datos_ordenados.keys())
        valores = list(datos_ordenados.values())
        
        # Colores degradados
        colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(etiquetas)))
        
        bars = ax.barh(etiquetas, valores, color=colors, alpha=0.8)
        
        # Añadir valores al final de las barras
        for i, (bar, valor) in enumerate(zip(bars, valores)):
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2.,
                   f' {int(valor)}',
                   ha='left', va='center', fontsize=10, fontweight='bold')
        
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel(xlabel, fontsize=11)
        ax.grid(True, alpha=0.3, axis='x')
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        return canvas
    
    def crear_heatmap_calendario(self, parent_frame, datos: Dict[str, int], 
                                 titulo: str, mes: int, año: int):
        """
        Crea un heatmap de calendario mensual
        
        Args:
            parent_frame: Frame donde insertar
            datos: Dict con {fecha_str: valor}
            titulo: Título del gráfico
            mes: Mes a mostrar
            año: Año a mostrar
        """
        from calendar import monthrange
        
        fig = Figure(figsize=(10, 3), facecolor='#1e1e1e')
        ax = fig.add_subplot(111)
        
        dias_mes = monthrange(año, mes)[1]
        
        # Crear matriz para el heatmap
        semanas = 6
        dias_semana = 7
        matriz = np.zeros((semanas, dias_semana))
        
        primer_dia = datetime(año, mes, 1).weekday()
        
        for dia in range(1, dias_mes + 1):
            fecha_str = f"{año}-{mes:02d}-{dia:02d}"
            valor = datos.get(fecha_str, 0)
            
            posicion = primer_dia + dia - 1
            semana = posicion // 7
            dia_semana = posicion % 7
            
            if semana < semanas:
                matriz[semana, dia_semana] = valor
        
        # Crear heatmap
        im = ax.imshow(matriz, cmap='YlOrRd', aspect='auto')
        
        # Configurar ejes
        ax.set_xticks(np.arange(7))
        ax.set_xticklabels(['L', 'M', 'X', 'J', 'V', 'S', 'D'])
        ax.set_yticks(np.arange(semanas))
        ax.set_yticklabels([f'S{i+1}' for i in range(semanas)])
        
        # Añadir números de día
        for i in range(semanas):
            for j in range(dias_semana):
                posicion_dia = i * 7 + j - primer_dia + 1
                if 1 <= posicion_dia <= dias_mes:
                    valor = matriz[i, j]
                    color = 'white' if valor > np.max(matriz) * 0.5 else 'black'
                    ax.text(j, i, f'{posicion_dia}\n{int(valor)}',
                           ha='center', va='center', color=color, fontsize=8)
        
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        fig.colorbar(im, ax=ax, label='Cantidad')
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        return canvas
    
    def crear_grafico_gauge(self, parent_frame, valor: float, maximo: float,
                           titulo: str, color: str = None):
        """
        Crea un gráfico tipo gauge/velocímetro
        
        Args:
            parent_frame: Frame donde insertar
            valor: Valor actual
            maximo: Valor máximo
            titulo: Título del gráfico
        """
        fig = Figure(figsize=(5, 3), facecolor='#1e1e1e')
        ax = fig.add_subplot(111, projection='polar')
        
        # Calcular porcentaje
        porcentaje = (valor / maximo) * 100 if maximo > 0 else 0
        angulo = (porcentaje / 100) * np.pi
        
        # Determinar color según porcentaje
        if color:
            gauge_color = color
        elif porcentaje < 33:
            gauge_color = self.colors['danger']
        elif porcentaje < 66:
            gauge_color = self.colors['warning']
        else:
            gauge_color = self.colors['success']
        
        # Dibujar gauge
        theta = np.linspace(0, np.pi, 100)
        r = np.ones(100)
        ax.plot(theta, r, color='gray', linewidth=20, alpha=0.3)
        
        theta_filled = np.linspace(0, angulo, 100)
        ax.plot(theta_filled, r[:len(theta_filled)], color=gauge_color, 
               linewidth=20, alpha=0.8)
        
        # Configurar ejes
        ax.set_ylim(0, 1.5)
        ax.set_theta_direction(-1)
        ax.set_theta_zero_location('W')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines['polar'].set_visible(False)
        
        # Añadir texto central
        ax.text(np.pi/2, 0.5, f'{porcentaje:.1f}%\n{int(valor)}/{int(maximo)}',
               ha='center', va='center', fontsize=14, fontweight='bold')
        
        ax.set_title(titulo, fontsize=12, fontweight='bold', pad=20)
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        return canvas
