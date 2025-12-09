"""
AgendaCalendarWidget - Widget de calendario interactivo mensual
Proporciona visualización de calendario con eventos y navegación
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from calendar import monthrange, day_name, month_name
from typing import List, Dict, Callable, Optional
from src.modules.agenda.agenda_data_manager import AgendaDataManager


class AgendaCalendarWidget(ctk.CTkFrame):
    """Widget de calendario mensual interactivo con eventos"""
    
    def __init__(self, parent, on_day_click: Optional[Callable] = None, on_event_click: Optional[Callable] = None):
        """
        Inicializa el widget de calendario
        
        Args:
            parent: Widget padre
            on_day_click: Callback cuando se hace clic en un día (recibe datetime)
            on_event_click: Callback cuando se hace clic en un evento (recibe dict evento)
        """
        super().__init__(parent)
        
        self.data_manager = AgendaDataManager()
        self.on_day_click = on_day_click
        self.on_event_click = on_event_click
        
        # Estado actual del calendario
        self.current_date = datetime.now()
        self.selected_date = datetime.now()
        self.eventos_mes = []
        
        # Colores
        self.color_header = "#2c3e50"
        self.color_today = "#3498db"
        self.color_selected = "#2ecc71"
        self.color_weekend = "#34495e"
        self.color_other_month = "#7f8c8d"
        self.color_has_events = "#e74c3c"
        
        # Configurar grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Crear interfaz
        self._crear_interfaz()
        
        # Cargar datos iniciales
        self.cargar_mes()
    
    def _crear_interfaz(self):
        """Crea la interfaz del calendario"""
        
        # ===== HEADER CON NAVEGACIÓN =====
        header_frame = ctk.CTkFrame(self, fg_color=self.color_header, corner_radius=10)
        header_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Botón mes anterior
        self.btn_prev = ctk.CTkButton(
            header_frame,
            text="◀",
            width=40,
            command=self._mes_anterior,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.btn_prev.grid(row=0, column=0, padx=5, pady=10)
        
        # Label del mes y año
        self.label_mes_año = ctk.CTkLabel(
            header_frame,
            text="",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.label_mes_año.grid(row=0, column=1, padx=10, pady=10)
        
        # Botón mes siguiente
        self.btn_next = ctk.CTkButton(
            header_frame,
            text="▶",
            width=40,
            command=self._mes_siguiente,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.btn_next.grid(row=0, column=2, padx=5, pady=10)
        
        # Botón hoy
        self.btn_today = ctk.CTkButton(
            header_frame,
            text="Hoy",
            width=60,
            command=self._ir_a_hoy
        )
        self.btn_today.grid(row=0, column=3, padx=5, pady=10)
        
        # ===== CALENDARIO =====
        self.calendar_frame = ctk.CTkFrame(self, corner_radius=10)
        self.calendar_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        # Configurar grid del calendario (7 columnas para días de la semana)
        for i in range(7):
            self.calendar_frame.grid_columnconfigure(i, weight=1, uniform="day")
        
        # Headers de días de la semana
        dias_semana = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
        for i, dia in enumerate(dias_semana):
            label = ctk.CTkLabel(
                self.calendar_frame,
                text=dia,
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=self.color_header,
                corner_radius=5
            )
            label.grid(row=0, column=i, sticky="ew", padx=2, pady=2, ipady=5)
        
        # Crear grid de días (6 semanas máximo)
        self.day_buttons = []
        for semana in range(6):
            fila_botones = []
            for dia in range(7):
                # Frame contenedor para cada día
                day_frame = ctk.CTkFrame(
                    self.calendar_frame,
                    corner_radius=5,
                    fg_color="transparent"
                )
                day_frame.grid(row=semana+1, column=dia, sticky="nsew", padx=2, pady=2)
                day_frame.grid_rowconfigure(0, weight=1)
                day_frame.grid_columnconfigure(0, weight=1)
                
                # Botón del día
                btn = ctk.CTkButton(
                    day_frame,
                    text="",
                    width=50,
                    height=50,
                    corner_radius=5,
                    font=ctk.CTkFont(size=12),
                    fg_color="transparent",
                    hover_color="#34495e"
                )
                btn.grid(row=0, column=0, sticky="nsew")
                
                # Indicador de eventos (pequeño círculo)
                event_indicator = ctk.CTkLabel(
                    day_frame,
                    text="●",
                    font=ctk.CTkFont(size=8),
                    text_color=self.color_has_events
                )
                event_indicator.grid(row=0, column=0, sticky="se", padx=5, pady=5)
                event_indicator.grid_remove()  # Ocultar por defecto
                
                fila_botones.append({
                    'button': btn,
                    'frame': day_frame,
                    'indicator': event_indicator,
                    'date': None
                })
            
            self.day_buttons.append(fila_botones)
    
    def _mes_anterior(self):
        """Navega al mes anterior"""
        if self.current_date.month == 1:
            self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month - 1)
        
        self.cargar_mes()
    
    def _mes_siguiente(self):
        """Navega al mes siguiente"""
        if self.current_date.month == 12:
            self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month + 1)
        
        self.cargar_mes()
    
    def _ir_a_hoy(self):
        """Navega al día de hoy"""
        self.current_date = datetime.now()
        self.selected_date = datetime.now()
        self.cargar_mes()
    
    def cargar_mes(self):
        """Carga y muestra el mes actual"""
        año = self.current_date.year
        mes = self.current_date.month
        
        # Actualizar label del header
        meses_español = [
            'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
            'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'
        ]
        self.label_mes_año.configure(text=f"{meses_español[mes-1]} {año}")
        
        # Cargar eventos del mes
        self.eventos_mes = self.data_manager.obtener_eventos_del_mes(año, mes)
        
        # Crear diccionario de eventos por día para acceso rápido
        self.eventos_por_dia = {}
        for evento in self.eventos_mes:
            fecha_evento = datetime.fromisoformat(evento['fecha_inicio'])
            dia = fecha_evento.day
            if dia not in self.eventos_por_dia:
                self.eventos_por_dia[dia] = []
            self.eventos_por_dia[dia].append(evento)
        
        # Calcular primer día del mes y total de días
        primer_dia = datetime(año, mes, 1)
        dias_mes = monthrange(año, mes)[1]
        
        # Calcular día de la semana del primer día (0=Lunes, 6=Domingo)
        primer_dia_semana = primer_dia.weekday()
        
        # Calcular días del mes anterior a mostrar
        if mes == 1:
            mes_anterior = 12
            año_anterior = año - 1
        else:
            mes_anterior = mes - 1
            año_anterior = año
        dias_mes_anterior = monthrange(año_anterior, mes_anterior)[1]
        
        # Llenar el calendario
        dia_actual = 1
        mes_actual = mes
        año_actual = año
        
        # Si el mes no empieza en lunes, mostrar días del mes anterior
        if primer_dia_semana > 0:
            dia_inicio_anterior = dias_mes_anterior - primer_dia_semana + 1
        else:
            dia_inicio_anterior = dias_mes_anterior + 1  # No mostrar mes anterior
        
        for semana_idx, semana in enumerate(self.day_buttons):
            for dia_idx, day_data in enumerate(semana):
                # Calcular qué fecha corresponde a esta celda
                posicion_global = semana_idx * 7 + dia_idx
                
                if posicion_global < primer_dia_semana:
                    # Días del mes anterior
                    dia_mostrar = dia_inicio_anterior + posicion_global
                    fecha_celda = datetime(año_anterior, mes_anterior, dia_mostrar)
                    es_otro_mes = True
                elif dia_actual <= dias_mes:
                    # Días del mes actual
                    dia_mostrar = dia_actual
                    fecha_celda = datetime(año, mes, dia_actual)
                    es_otro_mes = False
                    dia_actual += 1
                else:
                    # Días del mes siguiente
                    dia_siguiente = dia_actual - dias_mes
                    if mes == 12:
                        fecha_celda = datetime(año + 1, 1, dia_siguiente)
                    else:
                        fecha_celda = datetime(año, mes + 1, dia_siguiente)
                    dia_mostrar = dia_siguiente
                    es_otro_mes = True
                    dia_actual += 1
                
                # Guardar fecha en el botón
                day_data['date'] = fecha_celda
                
                # Configurar texto del botón
                day_data['button'].configure(text=str(dia_mostrar))
                
                # Determinar colores
                es_hoy = (fecha_celda.date() == datetime.now().date())
                es_seleccionado = (fecha_celda.date() == self.selected_date.date())
                es_fin_semana = (dia_idx >= 5)  # Sábado y Domingo
                tiene_eventos = (not es_otro_mes and dia_mostrar in self.eventos_por_dia)
                
                # Aplicar estilos
                if es_seleccionado:
                    fg_color = self.color_selected
                    text_color = "white"
                elif es_hoy:
                    fg_color = self.color_today
                    text_color = "white"
                elif es_otro_mes:
                    fg_color = "transparent"
                    text_color = self.color_other_month
                elif es_fin_semana:
                    fg_color = "transparent"
                    text_color = self.color_weekend
                else:
                    fg_color = "transparent"
                    text_color = "white"
                
                day_data['button'].configure(
                    fg_color=fg_color,
                    text_color=text_color,
                    hover_color="#34495e" if not es_otro_mes else "#2c3e50"
                )
                
                # Mostrar/ocultar indicador de eventos
                if tiene_eventos:
                    day_data['indicator'].grid()
                else:
                    day_data['indicator'].grid_remove()
                
                # Configurar comando del botón
                day_data['button'].configure(
                    command=lambda f=fecha_celda: self._on_day_clicked(f)
                )
    
    def _on_day_clicked(self, fecha: datetime):
        """
        Maneja el clic en un día del calendario
        
        Args:
            fecha: Fecha del día clickeado
        """
        self.selected_date = fecha
        self.cargar_mes()  # Recargar para actualizar estilos
        
        # Llamar al callback si existe
        if self.on_day_click:
            self.on_day_click(fecha)
    
    def ir_a_fecha(self, fecha: datetime):
        """
        Navega a una fecha específica
        
        Args:
            fecha: Fecha a la que navegar
        """
        self.current_date = fecha
        self.selected_date = fecha
        self.cargar_mes()
    
    def refrescar(self):
        """Refresca el calendario con datos actualizados"""
        self.cargar_mes()
    
    def obtener_fecha_seleccionada(self) -> datetime:
        """
        Obtiene la fecha actualmente seleccionada
        
        Returns:
            datetime: Fecha seleccionada
        """
        return self.selected_date
    
    def obtener_eventos_dia_seleccionado(self) -> List[Dict]:
        """
        Obtiene los eventos del día seleccionado
        
        Returns:
            List[Dict]: Lista de eventos del día
        """
        return self.data_manager.obtener_eventos_del_dia(self.selected_date)
