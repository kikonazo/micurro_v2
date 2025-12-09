"""
EventoForm - Formulario modal para crear y editar eventos
Proporciona interfaz completa con validaciones para gestionar eventos
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from typing import Optional, Dict
from tkinter import messagebox
from src.modules.agenda.agenda_data_manager import AgendaDataManager
from src.database.db_manager import DatabaseManager
from src.utils.logger import ModuleLogger

logger = ModuleLogger('evento_form')


class EventoForm(ctk.CTkToplevel):
    """Formulario modal para crear y editar eventos"""
    
    def __init__(self, parent, evento: Optional[Dict] = None, fecha_inicio: Optional[datetime] = None):
        """
        Inicializa el formulario de evento
        
        Args:
            parent: Ventana padre
            evento: Diccionario con datos del evento a editar (None para crear nuevo)
            fecha_inicio: Fecha de inicio por defecto para nuevos eventos
        """
        super().__init__(parent)
        
        self.data_manager = AgendaDataManager()
        self.db = DatabaseManager()
        
        # Modo edición o creación
        self.evento = evento
        self.es_edicion = evento is not None
        self.evento_creado = False
        self.evento_actualizado = False
        
        # Fecha por defecto
        self.fecha_inicio_default = fecha_inicio or datetime.now()
        
        # Configurar ventana
        titulo = "Editar Evento" if self.es_edicion else "Crear Nuevo Evento"
        self.title(titulo)
        self.geometry("700x850")
        self.resizable(False, False)
        
        # Hacer modal
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (700 // 2)
        y = (self.winfo_screenheight() // 2) - (850 // 2)
        self.geometry(f"+{x}+{y}")
        
        # Crear interfaz
        self._crear_interfaz()
        
        # Si es edición, cargar datos
        if self.es_edicion:
            self._cargar_datos_evento()
    
    def _crear_interfaz(self):
        """Crea la interfaz del formulario"""
        
        # Frame principal con scroll
        main_frame = ctk.CTkScrollableFrame(self, corner_radius=0)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # ===== INFORMACIÓN BÁSICA =====
        section_basic = ctk.CTkLabel(
            main_frame,
            text="📋 Información Básica",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        section_basic.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # Título
        label_titulo = ctk.CTkLabel(main_frame, text="Título *", anchor="w")
        label_titulo.grid(row=1, column=0, sticky="w", pady=(0, 5))
        
        self.entry_titulo = ctk.CTkEntry(
            main_frame,
            placeholder_text="Ej: Reunión de equipo",
            height=40
        )
        self.entry_titulo.grid(row=2, column=0, sticky="ew", pady=(0, 15))
        
        # Descripción
        label_descripcion = ctk.CTkLabel(main_frame, text="Descripción", anchor="w")
        label_descripcion.grid(row=3, column=0, sticky="w", pady=(0, 5))
        
        self.text_descripcion = ctk.CTkTextbox(
            main_frame,
            height=80
        )
        self.text_descripcion.grid(row=4, column=0, sticky="ew", pady=(0, 15))
        
        # Tipo y Ubicación en la misma fila
        row_tipo_ubicacion = ctk.CTkFrame(main_frame, fg_color="transparent")
        row_tipo_ubicacion.grid(row=5, column=0, sticky="ew", pady=(0, 15))
        row_tipo_ubicacion.grid_columnconfigure((0, 1), weight=1)
        
        # Tipo
        tipo_frame = ctk.CTkFrame(row_tipo_ubicacion, fg_color="transparent")
        tipo_frame.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        label_tipo = ctk.CTkLabel(tipo_frame, text="Tipo *", anchor="w")
        label_tipo.pack(anchor="w", pady=(0, 5))
        
        self.combo_tipo = ctk.CTkComboBox(
            tipo_frame,
            values=["Reunión", "Entrevista", "Evaluación", "Formación", "Personal", "Otro"],
            height=40
        )
        self.combo_tipo.set("Otro")
        self.combo_tipo.pack(fill="x")
        
        # Ubicación
        ubicacion_frame = ctk.CTkFrame(row_tipo_ubicacion, fg_color="transparent")
        ubicacion_frame.grid(row=0, column=1, sticky="ew")
        
        label_ubicacion = ctk.CTkLabel(ubicacion_frame, text="Ubicación", anchor="w")
        label_ubicacion.pack(anchor="w", pady=(0, 5))
        
        self.entry_ubicacion = ctk.CTkEntry(
            ubicacion_frame,
            placeholder_text="Ej: Sala de juntas",
            height=40
        )
        self.entry_ubicacion.pack(fill="x")
        
        # ===== FECHA Y HORA =====
        section_fecha = ctk.CTkLabel(
            main_frame,
            text="⏰ Fecha y Hora",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        section_fecha.grid(row=6, column=0, sticky="w", pady=(10, 10))
        
        # Fecha y hora de inicio
        fecha_inicio_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        fecha_inicio_frame.grid(row=7, column=0, sticky="ew", pady=(0, 15))
        fecha_inicio_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        label_fecha_inicio = ctk.CTkLabel(fecha_inicio_frame, text="Fecha de inicio *", anchor="w")
        label_fecha_inicio.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 5))
        
        # Día
        self.entry_dia_inicio = ctk.CTkEntry(
            fecha_inicio_frame,
            placeholder_text="DD",
            width=60,
            height=40
        )
        self.entry_dia_inicio.grid(row=1, column=0, sticky="ew", padx=(0, 5))
        
        # Mes
        self.entry_mes_inicio = ctk.CTkEntry(
            fecha_inicio_frame,
            placeholder_text="MM",
            width=60,
            height=40
        )
        self.entry_mes_inicio.grid(row=1, column=1, sticky="ew", padx=5)
        
        # Año
        self.entry_año_inicio = ctk.CTkEntry(
            fecha_inicio_frame,
            placeholder_text="AAAA",
            width=80,
            height=40
        )
        self.entry_año_inicio.grid(row=1, column=2, sticky="ew", padx=(5, 0))
        
        # Hora de inicio
        hora_inicio_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        hora_inicio_frame.grid(row=8, column=0, sticky="ew", pady=(0, 15))
        hora_inicio_frame.grid_columnconfigure((0, 1), weight=1)
        
        label_hora_inicio = ctk.CTkLabel(hora_inicio_frame, text="Hora de inicio *", anchor="w")
        label_hora_inicio.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))
        
        self.entry_hora_inicio = ctk.CTkEntry(
            hora_inicio_frame,
            placeholder_text="HH",
            width=60,
            height=40
        )
        self.entry_hora_inicio.grid(row=1, column=0, sticky="ew", padx=(0, 5))
        
        self.entry_minuto_inicio = ctk.CTkEntry(
            hora_inicio_frame,
            placeholder_text="MM",
            width=60,
            height=40
        )
        self.entry_minuto_inicio.grid(row=1, column=1, sticky="ew", padx=(5, 0))
        
        # Fecha y hora de fin (opcional)
        fecha_fin_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        fecha_fin_frame.grid(row=9, column=0, sticky="ew", pady=(0, 15))
        fecha_fin_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        label_fecha_fin = ctk.CTkLabel(fecha_fin_frame, text="Fecha de fin (opcional)", anchor="w")
        label_fecha_fin.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 5))
        
        self.entry_dia_fin = ctk.CTkEntry(
            fecha_fin_frame,
            placeholder_text="DD",
            width=60,
            height=40
        )
        self.entry_dia_fin.grid(row=1, column=0, sticky="ew", padx=(0, 5))
        
        self.entry_mes_fin = ctk.CTkEntry(
            fecha_fin_frame,
            placeholder_text="MM",
            width=60,
            height=40
        )
        self.entry_mes_fin.grid(row=1, column=1, sticky="ew", padx=5)
        
        self.entry_año_fin = ctk.CTkEntry(
            fecha_fin_frame,
            placeholder_text="AAAA",
            width=80,
            height=40
        )
        self.entry_año_fin.grid(row=1, column=2, sticky="ew", padx=(5, 0))
        
        # Hora de fin
        hora_fin_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        hora_fin_frame.grid(row=10, column=0, sticky="ew", pady=(0, 15))
        hora_fin_frame.grid_columnconfigure((0, 1), weight=1)
        
        label_hora_fin = ctk.CTkLabel(hora_fin_frame, text="Hora de fin (opcional)", anchor="w")
        label_hora_fin.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))
        
        self.entry_hora_fin = ctk.CTkEntry(
            hora_fin_frame,
            placeholder_text="HH",
            width=60,
            height=40
        )
        self.entry_hora_fin.grid(row=1, column=0, sticky="ew", padx=(0, 5))
        
        self.entry_minuto_fin = ctk.CTkEntry(
            hora_fin_frame,
            placeholder_text="MM",
            width=60,
            height=40
        )
        self.entry_minuto_fin.grid(row=1, column=1, sticky="ew", padx=(5, 0))
        
        # ===== PROPIEDADES =====
        section_props = ctk.CTkLabel(
            main_frame,
            text="⚙️ Propiedades",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        section_props.grid(row=11, column=0, sticky="w", pady=(10, 10))
        
        # Estado, Prioridad y Color en la misma fila
        row_props = ctk.CTkFrame(main_frame, fg_color="transparent")
        row_props.grid(row=12, column=0, sticky="ew", pady=(0, 15))
        row_props.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Estado
        estado_frame = ctk.CTkFrame(row_props, fg_color="transparent")
        estado_frame.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        label_estado = ctk.CTkLabel(estado_frame, text="Estado *", anchor="w")
        label_estado.pack(anchor="w", pady=(0, 5))
        
        self.combo_estado = ctk.CTkComboBox(
            estado_frame,
            values=["Pendiente", "Confirmado", "Cancelado", "Completado"],
            height=40
        )
        self.combo_estado.set("Pendiente")
        self.combo_estado.pack(fill="x")
        
        # Prioridad
        prioridad_frame = ctk.CTkFrame(row_props, fg_color="transparent")
        prioridad_frame.grid(row=0, column=1, sticky="ew", padx=5)
        
        label_prioridad = ctk.CTkLabel(prioridad_frame, text="Prioridad *", anchor="w")
        label_prioridad.pack(anchor="w", pady=(0, 5))
        
        self.combo_prioridad = ctk.CTkComboBox(
            prioridad_frame,
            values=["Alta", "Media", "Baja"],
            height=40
        )
        self.combo_prioridad.set("Media")
        self.combo_prioridad.pack(fill="x")
        
        # Color
        color_frame = ctk.CTkFrame(row_props, fg_color="transparent")
        color_frame.grid(row=0, column=2, sticky="ew", padx=(5, 0))
        
        label_color = ctk.CTkLabel(color_frame, text="Color", anchor="w")
        label_color.pack(anchor="w", pady=(0, 5))
        
        self.combo_color = ctk.CTkComboBox(
            color_frame,
            values=["Azul", "Verde", "Rojo", "Naranja", "Morado", "Rosa", "Gris"],
            height=40,
            command=self._actualizar_preview_color
        )
        self.combo_color.set("Azul")
        self.combo_color.pack(fill="x")
        
        # Preview del color
        self.color_preview = ctk.CTkFrame(
            main_frame,
            height=30,
            corner_radius=5,
            fg_color="#3498db"
        )
        self.color_preview.grid(row=13, column=0, sticky="ew", pady=(0, 15))
        
        # Recordatorio
        label_recordatorio = ctk.CTkLabel(main_frame, text="Recordatorio (minutos antes)", anchor="w")
        label_recordatorio.grid(row=14, column=0, sticky="w", pady=(0, 5))
        
        self.combo_recordatorio = ctk.CTkComboBox(
            main_frame,
            values=["0 (Sin recordatorio)", "5", "10", "15", "30", "60", "120", "1440 (1 día)"],
            height=40
        )
        self.combo_recordatorio.set("15")
        self.combo_recordatorio.grid(row=15, column=0, sticky="ew", pady=(0, 15))
        
        # Notas
        label_notas = ctk.CTkLabel(main_frame, text="Notas adicionales", anchor="w")
        label_notas.grid(row=16, column=0, sticky="w", pady=(0, 5))
        
        self.text_notas = ctk.CTkTextbox(
            main_frame,
            height=80
        )
        self.text_notas.grid(row=17, column=0, sticky="ew", pady=(0, 15))
        
        # ===== PARTICIPANTES =====
        section_participantes = ctk.CTkLabel(
            main_frame,
            text="👥 Participantes",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        section_participantes.grid(row=18, column=0, sticky="w", pady=(10, 10))
        
        # Selector de participantes
        label_participantes = ctk.CTkLabel(main_frame, text="Seleccionar empleados", anchor="w")
        label_participantes.grid(row=19, column=0, sticky="w", pady=(0, 5))
        
        # Frame con scroll para lista de empleados
        self.participantes_frame = ctk.CTkScrollableFrame(
            main_frame,
            height=150,
            corner_radius=10
        )
        self.participantes_frame.grid(row=20, column=0, sticky="ew", pady=(0, 15))
        
        # Cargar empleados
        self._cargar_empleados()
        
        # ===== BOTONES =====
        botones_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        botones_frame.grid(row=21, column=0, sticky="ew", pady=(10, 0))
        botones_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Botón cancelar
        btn_cancelar = ctk.CTkButton(
            botones_frame,
            text="Cancelar",
            command=self.destroy,
            fg_color="#95a5a6",
            hover_color="#7f8c8d",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        btn_cancelar.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        # Botón guardar
        texto_boton = "Actualizar Evento" if self.es_edicion else "Crear Evento"
        btn_guardar = ctk.CTkButton(
            botones_frame,
            text=texto_boton,
            command=self._guardar_evento,
            fg_color="#27ae60",
            hover_color="#229954",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        btn_guardar.grid(row=0, column=1, sticky="ew", padx=(10, 0))
        
        # Establecer valores por defecto para nuevo evento
        if not self.es_edicion:
            self._establecer_valores_default()
    
    def _cargar_empleados(self):
        """Carga la lista de empleados para seleccionar participantes"""
        try:
            query = "SELECT id, nombre, apellidos, departamento FROM personal ORDER BY nombre, apellidos"
            empleados = self.db.fetch_all(query)
            
            self.participantes_checkboxes = {}
            
            for empleado in empleados:
                empleado_id = empleado['id']
                nombre_completo = f"{empleado['nombre']} {empleado['apellidos']}"
                departamento = empleado['departamento'] or "Sin departamento"
                
                # Frame para cada empleado
                emp_frame = ctk.CTkFrame(self.participantes_frame, fg_color="transparent")
                emp_frame.pack(fill="x", pady=2)
                
                # Checkbox
                checkbox = ctk.CTkCheckBox(
                    emp_frame,
                    text=f"{nombre_completo} ({departamento})",
                    font=ctk.CTkFont(size=12)
                )
                checkbox.pack(anchor="w", padx=5, pady=2)
                
                self.participantes_checkboxes[empleado_id] = checkbox
        
        except Exception as e:
            logger.error(f"Error al cargar empleados: {str(e)}")
            messagebox.showerror("Error", "No se pudieron cargar los empleados")
    
    def _establecer_valores_default(self):
        """Establece valores por defecto para un nuevo evento"""
        fecha = self.fecha_inicio_default
        
        self.entry_dia_inicio.insert(0, str(fecha.day).zfill(2))
        self.entry_mes_inicio.insert(0, str(fecha.month).zfill(2))
        self.entry_año_inicio.insert(0, str(fecha.year))
        self.entry_hora_inicio.insert(0, str(fecha.hour).zfill(2))
        self.entry_minuto_inicio.insert(0, str(fecha.minute).zfill(2))
    
    def _cargar_datos_evento(self):
        """Carga los datos del evento a editar en el formulario"""
        if not self.evento:
            return
        
        # Información básica
        self.entry_titulo.insert(0, self.evento['titulo'])
        
        if self.evento.get('descripcion'):
            self.text_descripcion.insert("1.0", self.evento['descripcion'])
        
        # Tipo - mapeo directo, los valores en BD ya están en español
        self.combo_tipo.set(self.evento.get('tipo', 'Otro'))

        if self.evento.get('ubicacion'):
            self.entry_ubicacion.insert(0, self.evento['ubicacion'])
        
        # Fecha y hora de inicio
        fecha_inicio = datetime.fromisoformat(self.evento['fecha_inicio'])
        self.entry_dia_inicio.insert(0, str(fecha_inicio.day).zfill(2))
        self.entry_mes_inicio.insert(0, str(fecha_inicio.month).zfill(2))
        self.entry_año_inicio.insert(0, str(fecha_inicio.year))
        self.entry_hora_inicio.insert(0, str(fecha_inicio.hour).zfill(2))
        self.entry_minuto_inicio.insert(0, str(fecha_inicio.minute).zfill(2))
        
        # Fecha y hora de fin (si existe)
        if self.evento.get('fecha_fin'):
            fecha_fin = datetime.fromisoformat(self.evento['fecha_fin'])
            self.entry_dia_fin.insert(0, str(fecha_fin.day).zfill(2))
            self.entry_mes_fin.insert(0, str(fecha_fin.month).zfill(2))
            self.entry_año_fin.insert(0, str(fecha_fin.year))
            self.entry_hora_fin.insert(0, str(fecha_fin.hour).zfill(2))
            self.entry_minuto_fin.insert(0, str(fecha_fin.minute).zfill(2))
        
        # Propiedades - los valores en BD ya están en español con mayúsculas
        self.combo_estado.set(self.evento.get('estado', 'Pendiente'))

        self.combo_prioridad.set(self.evento.get('prioridad', 'Media'))

        # Color
        color_map = {
            '#3498db': 'Azul',
            '#27ae60': 'Verde',
            '#e74c3c': 'Rojo',
            '#f39c12': 'Naranja',
            '#9b59b6': 'Morado',
            '#e91e63': 'Rosa',
            '#95a5a6': 'Gris'
        }
        self.combo_color.set(color_map.get(self.evento.get('color', '#3498db'), 'Azul'))
        self._actualizar_preview_color()
        
        # Recordatorio
        recordatorio = self.evento.get('recordatorio_minutos', 15)
        self.combo_recordatorio.set(str(recordatorio))
        
        # Notas
        if self.evento.get('notas'):
            self.text_notas.insert("1.0", self.evento['notas'])
        
        # Participantes
        participantes_ids = [p['empleado_id'] for p in self.evento.get('participantes', [])]
        for empleado_id, checkbox in self.participantes_checkboxes.items():
            if empleado_id in participantes_ids:
                checkbox.select()
    
    def _actualizar_preview_color(self, *args):
        """Actualiza el preview del color seleccionado"""
        color_map = {
            'Azul': '#3498db',
            'Verde': '#27ae60',
            'Rojo': '#e74c3c',
            'Naranja': '#f39c12',
            'Morado': '#9b59b6',
            'Rosa': '#e91e63',
            'Gris': '#95a5a6'
        }
        color_seleccionado = self.combo_color.get()
        color_hex = color_map.get(color_seleccionado, '#3498db')
        self.color_preview.configure(fg_color=color_hex)
    
    def _validar_campos(self) -> bool:
        """Valida los campos del formulario"""
        # Título obligatorio
        if not self.entry_titulo.get().strip():
            messagebox.showerror("Error", "El título del evento es obligatorio")
            return False
        
        # Validar fecha de inicio
        try:
            dia = int(self.entry_dia_inicio.get())
            mes = int(self.entry_mes_inicio.get())
            año = int(self.entry_año_inicio.get())
            hora = int(self.entry_hora_inicio.get())
            minuto = int(self.entry_minuto_inicio.get())
            
            if not (1 <= dia <= 31):
                raise ValueError("Día inválido")
            if not (1 <= mes <= 12):
                raise ValueError("Mes inválido")
            if not (2000 <= año <= 2100):
                raise ValueError("Año inválido")
            if not (0 <= hora <= 23):
                raise ValueError("Hora inválida")
            if not (0 <= minuto <= 59):
                raise ValueError("Minuto inválido")
            
            fecha_inicio = datetime(año, mes, dia, hora, minuto)
            
        except ValueError as e:
            messagebox.showerror("Error", f"Fecha de inicio inválida: {str(e)}")
            return False
        
        # Validar fecha de fin si se especificó
        if self.entry_dia_fin.get().strip():
            try:
                dia_fin = int(self.entry_dia_fin.get())
                mes_fin = int(self.entry_mes_fin.get())
                año_fin = int(self.entry_año_fin.get())
                hora_fin = int(self.entry_hora_fin.get() or "0")
                minuto_fin = int(self.entry_minuto_fin.get() or "0")
                
                fecha_fin = datetime(año_fin, mes_fin, dia_fin, hora_fin, minuto_fin)
                
                if fecha_fin < fecha_inicio:
                    messagebox.showerror("Error", "La fecha de fin debe ser posterior a la fecha de inicio")
                    return False
                
            except ValueError as e:
                messagebox.showerror("Error", f"Fecha de fin inválida: {str(e)}")
                return False
        
        return True
    
    def _guardar_evento(self):
        """Guarda o actualiza el evento"""
        if not self._validar_campos():
            return
        
        # Mapeo de colores UI a hex
        color_map = {
            'Azul': '#3498db',
            'Verde': '#27ae60',
            'Rojo': '#e74c3c',
            'Naranja': '#f39c12',
            'Morado': '#9b59b6',
            'Rosa': '#e91e63',
            'Gris': '#95a5a6'
        }
        
        # Construir fecha de inicio
        fecha_inicio = datetime(
            int(self.entry_año_inicio.get()),
            int(self.entry_mes_inicio.get()),
            int(self.entry_dia_inicio.get()),
            int(self.entry_hora_inicio.get()),
            int(self.entry_minuto_inicio.get())
        )
        
        # Construir fecha de fin si existe
        fecha_fin = None
        if self.entry_dia_fin.get().strip():
            fecha_fin = datetime(
                int(self.entry_año_fin.get()),
                int(self.entry_mes_fin.get()),
                int(self.entry_dia_fin.get()),
                int(self.entry_hora_fin.get() or "0"),
                int(self.entry_minuto_fin.get() or "0")
            )
        
        # Obtener participantes seleccionados
        participantes = [
            empleado_id 
            for empleado_id, checkbox in self.participantes_checkboxes.items()
            if checkbox.get()
        ]
        
        # Obtener recordatorio
        recordatorio_str = self.combo_recordatorio.get().split()[0]
        recordatorio = int(recordatorio_str) if recordatorio_str.isdigit() else 15
        
        # Usar directamente los valores de la UI (ya están en el formato correcto para la BD)
        datos_evento = {
            'titulo': self.entry_titulo.get().strip(),
            'descripcion': self.text_descripcion.get("1.0", "end-1c").strip(),
            'tipo': self.combo_tipo.get(),  # Ya está en español: 'Reunión', 'Entrevista', etc.
            'fecha_inicio': fecha_inicio,
            'fecha_fin': fecha_fin,
            'ubicacion': self.entry_ubicacion.get().strip(),
            'estado': self.combo_estado.get(),  # Ya está en español: 'Pendiente', 'Confirmado', etc.
            'prioridad': self.combo_prioridad.get(),  # Ya está en español: 'Alta', 'Media', 'Baja'
            'color': color_map.get(self.combo_color.get(), '#3498db'),
            'recordatorio_minutos': recordatorio,
            'notas': self.text_notas.get("1.0", "end-1c").strip(),
            'participantes': participantes
        }
        
        # Crear o actualizar evento
        if self.es_edicion:
            exito, mensaje = self.data_manager.actualizar_evento(self.evento['id'], datos_evento)
            if exito:
                self.evento_actualizado = True
                messagebox.showinfo("Éxito", mensaje)
                self.destroy()
            else:
                messagebox.showerror("Error", mensaje)
        else:
            exito, mensaje, evento_id = self.data_manager.crear_evento(datos_evento)
            if exito:
                self.evento_creado = True
                messagebox.showinfo("Éxito", mensaje)
                self.destroy()
            else:
                messagebox.showerror("Error", mensaje)
