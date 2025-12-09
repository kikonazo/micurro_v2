"""
📅 Widget de Calendario Visual - MiCurro v2.0
==============================================

Widget de calendario interactivo para selección de fechas con soporte para festivos.
Integrado con CalendarioManager para funcionalidad completa.
"""

import customtkinter as ctk
from tkinter import messagebox
import calendar
from datetime import date, datetime, timedelta
from typing import Optional, Callable, List, Dict, Any
from ..modules.calendario_module import CalendarioManager

class CalendarioWidget(ctk.CTkFrame):
    """Widget de calendario visual interactivo."""
    
    def __init__(self, parent, calendario_manager: CalendarioManager = None, 
                 on_date_selected: Callable = None, logger=None, **kwargs):
        """
        Inicializa el widget de calendario.
        
        Args:
            parent: Widget padre
            calendario_manager: Instancia de CalendarioManager
            on_date_selected: Callback cuando se selecciona una fecha
            logger: Logger para eventos
        """
        super().__init__(parent, **kwargs)
        
        self.logger = logger
        self.calendario_manager = calendario_manager or CalendarioManager(logger)
        self.on_date_selected = on_date_selected
        
        # Estado del calendario
        self.current_date = date.today()
        self.selected_date = None
        self.viewing_year = self.current_date.year
        self.viewing_month = self.current_date.month
        
        # Configuración visual
        self.day_button_size = 35
        self.colors = {
            'today': '#2563eb',
            'selected': '#059669', 
            'weekend': '#6b7280',
            'holiday': '#dc2626',
            'holiday_dutch': '#ea580c',  # Naranja para festivos holandeses
            'normal': '#374151',
            'outside_month': '#9ca3af',
            'hover': '#3b82f6'
        }
        
        self.create_calendar_interface()
        self.update_calendar_display()
        
        if self.logger:
            self.logger.info("📅 CalendarioWidget inicializado")
    
    def create_calendar_interface(self):
        """Crea la interfaz del calendario."""
        # Header con navegación
        self.create_header()
        
        # Días de la semana
        self.create_weekday_headers()
        
        # Grid de días
        self.create_days_grid()
        
        # Footer con información
        self.create_footer()
    
    def create_header(self):
        """Crea el header con navegación mes/año."""
        header_frame = ctk.CTkFrame(self, height=70, corner_radius=10)
        header_frame.pack(fill="x", padx=10, pady=(10, 5))
        header_frame.pack_propagate(False)
        
        # Frame superior para botón Hoy
        top_frame = ctk.CTkFrame(header_frame, height=25, fg_color="transparent")
        top_frame.pack(fill="x", pady=(5, 0))
        
        self.today_btn = ctk.CTkButton(
            top_frame,
            text="📍 Hoy",
            width=60,
            height=22,
            command=self.go_to_today,
            font=ctk.CTkFont(size=9, weight="bold"),
            fg_color="transparent",
            border_width=1,
            corner_radius=4
        )
        self.today_btn.pack(side="right", padx=10)
        
        # Frame principal de navegación
        nav_frame = ctk.CTkFrame(header_frame, height=40, fg_color="transparent")
        nav_frame.pack(fill="x", pady=(0, 5))
        nav_frame.pack_propagate(False)
        
        # Contenedor central para navegación
        center_nav = ctk.CTkFrame(nav_frame, fg_color="transparent")
        center_nav.pack(expand=True)
        
        # Frame horizontal para botones y título
        buttons_frame = ctk.CTkFrame(center_nav, fg_color="transparent")
        buttons_frame.pack(pady=5)
        
        # Botón mes anterior
        self.prev_btn = ctk.CTkButton(
            buttons_frame,
            text="◀ Anterior",
            width=80,
            height=30,
            command=self.previous_month,
            font=ctk.CTkFont(size=11, weight="bold"),
            corner_radius=6,
            fg_color="#1f538d",
            hover_color="#14375a"
        )
        self.prev_btn.pack(side="left", padx=5)
        
        # Título mes/año
        self.month_year_label = ctk.CTkLabel(
            buttons_frame,
            text="",
            font=ctk.CTkFont(size=14, weight="bold"),
            width=120,
            fg_color="#2d3748",
            corner_radius=6
        )
        self.month_year_label.pack(side="left", padx=8, pady=2)
        
        # Botón mes siguiente
        self.next_btn = ctk.CTkButton(
            buttons_frame,
            text="Siguiente ▶",
            width=80,
            height=30,
            command=self.next_month,
            font=ctk.CTkFont(size=11, weight="bold"),
            corner_radius=6,
            fg_color="#1f538d",
            hover_color="#14375a"
        )
        self.next_btn.pack(side="left", padx=5)
    
    def create_weekday_headers(self):
        """Crea los headers de días de la semana."""
        weekdays_frame = ctk.CTkFrame(self, fg_color="transparent")
        weekdays_frame.pack(fill="x", padx=10, pady=2)
        
        # Nombres de días (empezando por lunes)
        weekday_names = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        
        for i, day_name in enumerate(weekday_names):
            color = self.colors['weekend'] if i >= 5 else self.colors['normal']
            
            day_header = ctk.CTkLabel(
                weekdays_frame,
                text=day_name,
                width=self.day_button_size,
                height=25,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=color
            )
            day_header.grid(row=0, column=i, padx=1, pady=1)
    
    def create_days_grid(self):
        """Crea el grid de días del mes."""
        self.days_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.days_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Configurar grid para 6 filas x 7 columnas
        for i in range(7):
            self.days_frame.grid_columnconfigure(i, weight=1)
        for i in range(6):
            self.days_frame.grid_rowconfigure(i, weight=1)
        
        # Crear botones para días (se llenarán en update_calendar_display)
        self.day_buttons = []
        for row in range(6):
            button_row = []
            for col in range(7):
                btn = ctk.CTkButton(
                    self.days_frame,
                    text="",
                    width=self.day_button_size,
                    height=self.day_button_size,
                    font=ctk.CTkFont(size=11),
                    command=lambda r=row, c=col: self.on_day_clicked(r, c)
                )
                btn.grid(row=row, column=col, padx=1, pady=1, sticky="nsew")
                button_row.append(btn)
            self.day_buttons.append(button_row)
    
    def create_footer(self):
        """Crea el footer con información adicional."""
        footer_frame = ctk.CTkFrame(self, height=40, corner_radius=10)
        footer_frame.pack(fill="x", padx=10, pady=(5, 10))
        footer_frame.pack_propagate(False)
        
        # Información de fecha seleccionada
        self.info_label = ctk.CTkLabel(
            footer_frame,
            text="Seleccione una fecha",
            font=ctk.CTkFont(size=11),
            text_color="gray60"
        )
        self.info_label.pack(side="left", padx=15, pady=10)
        
        # Leyenda de colores
        legend_frame = ctk.CTkFrame(footer_frame, fg_color="transparent")
        legend_frame.pack(side="right", padx=15, pady=8)
        
        legend_items = [
            ("●", self.colors['today'], "Hoy"),
            ("●", self.colors['holiday'], "Festivo ESP"),
            ("●", self.colors['holiday_dutch'], "Festivo NL"),
            ("●", self.colors['selected'], "Seleccionado")
        ]
        
        for i, (symbol, color, text) in enumerate(legend_items):
            legend_label = ctk.CTkLabel(
                legend_frame,
                text=f"{symbol} {text}",
                font=ctk.CTkFont(size=9),
                text_color=color
            )
            legend_label.pack(side="left", padx=5)
    
    def update_calendar_display(self):
        """Actualiza la visualización del calendario."""
        try:
            # Actualizar título
            month_name = calendar.month_name[self.viewing_month]
            self.month_year_label.configure(text=f"{month_name} {self.viewing_year}")
            
            # Obtener información del mes
            cal_info = self.calendario_manager.get_calendar_month(self.viewing_year, self.viewing_month)
            cal_matrix = calendar.monthcalendar(self.viewing_year, self.viewing_month)
            
            # Obtener días del mes anterior y siguiente para completar la grid
            prev_month_year = self.viewing_year
            prev_month = self.viewing_month - 1
            if prev_month == 0:
                prev_month = 12
                prev_month_year -= 1
            
            next_month_year = self.viewing_year
            next_month = self.viewing_month + 1
            if next_month == 13:
                next_month = 1
                next_month_year += 1
            
            prev_month_days = calendar.monthrange(prev_month_year, prev_month)[1]
            
            # Actualizar botones de días
            for row_idx, week in enumerate(cal_matrix + [[0] * 7] * (6 - len(cal_matrix))):
                for col_idx, day in enumerate(week + [0] * (7 - len(week))):
                    btn = self.day_buttons[row_idx][col_idx]
                    
                    if row_idx < len(cal_matrix) and col_idx < len(cal_matrix[row_idx]):
                        # Día del mes actual
                        if day == 0:
                            # Días del mes anterior/siguiente para completar semana
                            if row_idx == 0:
                                # Primera semana - días del mes anterior
                                actual_day = prev_month_days - (6 - col_idx)
                                fecha = date(prev_month_year, prev_month, actual_day)
                                self._configure_day_button(btn, actual_day, fecha, outside_month=True)
                            else:
                                # Última semana - días del mes siguiente
                                actual_day = col_idx - cal_matrix[row_idx-1].count(0) + 1
                                try:
                                    fecha = date(next_month_year, next_month, actual_day)
                                    self._configure_day_button(btn, actual_day, fecha, outside_month=True)
                                except ValueError:
                                    btn.configure(text="", state="disabled", fg_color="transparent")
                        else:
                            # Día del mes actual
                            fecha = date(self.viewing_year, self.viewing_month, day)
                            self._configure_day_button(btn, day, fecha, outside_month=False)
                    else:
                        # Ocultar botones no necesarios
                        btn.configure(text="", state="disabled", fg_color="transparent")
            
            if self.logger:
                self.logger.debug(f"📅 Calendario actualizado: {month_name} {self.viewing_year}")
                
        except Exception as e:
            if self.logger:
                self.logger.error(f"❌ Error actualizando calendario: {e}")
    
    def _configure_day_button(self, btn: ctk.CTkButton, day: int, fecha: date, outside_month: bool = False):
        """Configura un botón de día específico."""
        # Texto del botón
        btn.configure(text=str(day), state="normal")
        
        # Determinar color basado en tipo de día
        if outside_month:
            color = self.colors['outside_month']
            text_color = "gray50"
        elif fecha == self.current_date:
            color = self.colors['today']
            text_color = "white"
        elif fecha == self.selected_date:
            color = self.colors['selected']  
            text_color = "white"
        elif self.calendario_manager.is_festivo_holandes(fecha):
            color = self.colors['holiday_dutch']  # Naranja para holandeses
            text_color = "white"
        elif self.calendario_manager.is_festivo(fecha):
            color = self.colors['holiday']  # Rojo para españoles/otros
            text_color = "white"
        elif fecha.weekday() >= 5:  # Fin de semana
            color = self.colors['weekend']
            text_color = "white"
        else:
            color = "transparent"
            text_color = self.colors['normal']
        
        # Aplicar estilo
        btn.configure(
            fg_color=color,
            text_color=text_color,
            hover_color=self.colors['hover'] if not outside_month else color
        )
        
        # Guardar fecha en el botón para el callback
        btn.fecha_asociada = fecha
    
    def on_day_clicked(self, row: int, col: int):
        """Maneja el clic en un día del calendario."""
        btn = self.day_buttons[row][col]
        
        if hasattr(btn, 'fecha_asociada') and btn.cget("state") == "normal":
            fecha_clicked = btn.fecha_asociada
            
            # Actualizar fecha seleccionada
            self.selected_date = fecha_clicked
            
            # Actualizar visualización
            self.update_calendar_display()
            
            # Actualizar información
            self._update_date_info(fecha_clicked)
            
            # Llamar callback si existe
            if self.on_date_selected:
                self.on_date_selected(fecha_clicked)
            
            if self.logger:
                self.logger.info(f"📅 Fecha seleccionada: {fecha_clicked}")
    
    def _update_date_info(self, fecha: date):
        """Actualiza la información de la fecha seleccionada."""
        try:
            info = self.calendario_manager.get_date_info(fecha)
            
            # Crear texto informativo
            fecha_str = fecha.strftime("%d de %B de %Y")
            day_name = info['nombre_dia']
            
            info_parts = [f"{fecha_str} ({day_name})"]
            
            if info['es_festivo']:
                info_parts.append("🎉 Festivo")
            elif info['es_weekend']:
                info_parts.append("🏖️ Fin de semana")
            elif info['es_laborable']:
                info_parts.append("💼 Día laborable")
            
            self.info_label.configure(text=" • ".join(info_parts))
            
        except Exception as e:
            self.info_label.configure(text=f"Error: {e}")
            if self.logger:
                self.logger.error(f"❌ Error actualizando info fecha: {e}")
    
    def previous_month(self):
        """Navega al mes anterior."""
        if self.viewing_month == 1:
            self.viewing_month = 12
            self.viewing_year -= 1
        else:
            self.viewing_month -= 1
        
        self.update_calendar_display()
    
    def next_month(self):
        """Navega al mes siguiente."""
        if self.viewing_month == 12:
            self.viewing_month = 1
            self.viewing_year += 1
        else:
            self.viewing_month += 1
        
        self.update_calendar_display()
    
    def go_to_today(self):
        """Navega a la fecha actual."""
        today = date.today()
        self.viewing_year = today.year
        self.viewing_month = today.month
        self.selected_date = today
        
        self.update_calendar_display()
        self._update_date_info(today)
        
        if self.on_date_selected:
            self.on_date_selected(today)
    
    def set_selected_date(self, fecha: date):
        """Establece la fecha seleccionada programáticamente."""
        self.selected_date = fecha
        self.viewing_year = fecha.year
        self.viewing_month = fecha.month
        
        self.update_calendar_display()
        self._update_date_info(fecha)
    
    def get_selected_date(self) -> Optional[date]:
        """Obtiene la fecha actualmente seleccionada."""
        return self.selected_date
    
    def get_selected_date_string(self, formato: str = "%d-%m-%Y") -> str:
        """Obtiene la fecha seleccionada como string."""
        if self.selected_date:
            return self.selected_date.strftime(formato)
        return ""


class CalendarioDialog(ctk.CTkToplevel):
    """Diálogo modal para selección de fecha."""
    
    def __init__(self, parent, titulo: str = "Seleccionar Fecha", 
                 fecha_inicial: date = None, calendario_manager: CalendarioManager = None,
                 logger=None):
        """
        Inicializa el diálogo de calendario.
        
        Args:
            parent: Ventana padre
            titulo: Título del diálogo
            fecha_inicial: Fecha inicialmente seleccionada
            calendario_manager: Instancia de CalendarioManager
            logger: Logger para eventos
        """
        super().__init__(parent)
        
        self.logger = logger
        self.selected_date = None
        self.result = None
        
        # Configurar ventana
        self.title(titulo)
        self.geometry("400x500")
        self.resizable(False, False)
        
        # Centrar en pantalla
        self.center_window()
        
        # Hacer modal
        self.transient(parent)
        self.grab_set()
        
        # Crear contenido
        self.create_dialog_content(fecha_inicial, calendario_manager)
        
        # Focus
        self.focus()
    
    def center_window(self):
        """Centra la ventana en la pantalla."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def create_dialog_content(self, fecha_inicial: date, calendario_manager: CalendarioManager):
        """Crea el contenido del diálogo."""
        # Widget de calendario
        self.calendario_widget = CalendarioWidget(
            self,
            calendario_manager=calendario_manager,
            on_date_selected=self.on_calendar_date_selected,
            logger=self.logger
        )
        self.calendario_widget.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Establecer fecha inicial si se proporciona
        if fecha_inicial:
            self.calendario_widget.set_selected_date(fecha_inicial)
        
        # Botones
        buttons_frame = ctk.CTkFrame(self, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Botón cancelar
        cancel_btn = ctk.CTkButton(
            buttons_frame,
            text="Cancelar",
            command=self.on_cancel,
            height=35,
            font=ctk.CTkFont(size=12),
            fg_color="gray50",
            hover_color="gray40"
        )
        cancel_btn.pack(side="right", padx=(10, 0))
        
        # Botón aceptar
        self.accept_btn = ctk.CTkButton(
            buttons_frame,
            text="Aceptar",
            command=self.on_accept,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#059669",
            hover_color="#047857"
        )
        self.accept_btn.pack(side="right")
        
        # Inicialmente deshabilitar aceptar si no hay fecha
        if not fecha_inicial:
            self.accept_btn.configure(state="disabled")
    
    def on_calendar_date_selected(self, fecha: date):
        """Maneja la selección de fecha en el calendario."""
        self.selected_date = fecha
        self.accept_btn.configure(state="normal")
    
    def on_accept(self):
        """Acepta la selección."""
        self.result = self.selected_date
        self.destroy()
    
    def on_cancel(self):
        """Cancela la selección."""
        self.result = None
        self.destroy()
    
    def get_result(self) -> Optional[date]:
        """Obtiene el resultado de la selección."""
        return self.result