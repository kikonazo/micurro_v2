"""
AgendaModule - Módulo principal de gestión de agenda y calendario
Proporciona interfaz completa para gestionar eventos y calendario
"""

import customtkinter as ctk
from datetime import datetime
from typing import Optional
from tkinter import messagebox
from src.modules.agenda.agenda_data_manager import AgendaDataManager
from src.modules.agenda.agenda_calendar_widget import AgendaCalendarWidget
from src.modules.agenda.evento_form import EventoForm
from src.utils.logger import ModuleLogger

logger = ModuleLogger('agenda_module')


class AgendaModule(ctk.CTkFrame):
    """Módulo de Agenda - Gestión de eventos y calendario"""
    
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.data_manager = AgendaDataManager()
        self.logger = logger  # Añadir referencia al logger

        # Configurar grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Crear interfaz
        self._crear_interfaz()
        
        # Cargar datos iniciales
        self.refrescar_eventos()
    
    def _crear_interfaz(self):
        """Crea la interfaz del módulo de agenda"""
        
        # ===== PANEL IZQUIERDO: CALENDARIO =====
        left_panel = ctk.CTkFrame(self, corner_radius=15)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        left_panel.grid_rowconfigure(1, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)
        
        # Header del panel izquierdo
        header_left = ctk.CTkLabel(
            left_panel,
            text="📅 Calendario",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        header_left.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        # Widget de calendario
        self.calendar_widget = AgendaCalendarWidget(
            left_panel,
            on_day_click=self._on_calendar_day_click
        )
        self.calendar_widget.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        # Botón para crear evento
        self.btn_crear_evento = ctk.CTkButton(
            left_panel,
            text="➕ Crear Evento",
            command=self._crear_evento,
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            corner_radius=10
        )
        self.btn_crear_evento.grid(row=2, column=0, sticky="ew", padx=20, pady=20)
        
        # ===== PANEL DERECHO: LISTA DE EVENTOS =====
        right_panel = ctk.CTkFrame(self, corner_radius=15)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        right_panel.grid_rowconfigure(2, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)
        
        # Header del panel derecho
        header_right = ctk.CTkLabel(
            right_panel,
            text="📋 Eventos",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        header_right.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        # ===== FILTROS =====
        filtros_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        filtros_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        filtros_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Filtro por tipo
        self.combo_tipo = ctk.CTkComboBox(
            filtros_frame,
            values=["Todos", "Reunión", "Entrevista", "Evaluación", "Formación", "Personal", "Otro"],
            command=self._aplicar_filtros,
            width=150
        )
        self.combo_tipo.set("Todos")
        self.combo_tipo.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        # Filtro por estado
        self.combo_estado = ctk.CTkComboBox(
            filtros_frame,
            values=["Todos", "Pendiente", "Confirmado", "Completado", "Cancelado"],
            command=self._aplicar_filtros,
            width=150
        )
        self.combo_estado.set("Todos")
        self.combo_estado.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        # Filtro por prioridad
        self.combo_prioridad = ctk.CTkComboBox(
            filtros_frame,
            values=["Todas", "Alta", "Media", "Baja"],
            command=self._aplicar_filtros,
            width=150
        )
        self.combo_prioridad.set("Todas")
        self.combo_prioridad.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        
        # Búsqueda
        self.entry_buscar = ctk.CTkEntry(
            filtros_frame,
            placeholder_text="🔍 Buscar eventos...",
            width=200
        )
        self.entry_buscar.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        self.entry_buscar.bind("<KeyRelease>", lambda e: self._aplicar_filtros())
        
        # ===== LISTA DE EVENTOS =====
        self.scrollable_frame = ctk.CTkScrollableFrame(
            right_panel,
            corner_radius=10,
            fg_color="transparent"
        )
        self.scrollable_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        self.scrollable_frame.grid_columnconfigure(0, weight=1)
        
        # Label para cuando no hay eventos
        self.label_sin_eventos = ctk.CTkLabel(
            self.scrollable_frame,
            text="No hay eventos para mostrar",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
    
    def _on_calendar_day_click(self, fecha: datetime):
        """
        Maneja el clic en un día del calendario
        
        Args:
            fecha: Fecha clickeada
        """
        logger.info(f"Día seleccionado: {fecha.strftime('%Y-%m-%d')}")
        self.refrescar_eventos()
    
    def _crear_evento(self):
        """Abre el formulario para crear un nuevo evento"""
        # Obtener fecha seleccionada del calendario
        fecha_seleccionada = self.calendar_widget.obtener_fecha_seleccionada()
        
        # Abrir formulario modal
        form = EventoForm(self, fecha_inicio=fecha_seleccionada)
        self.wait_window(form)
        
        # Si se creó el evento, refrescar
        if hasattr(form, 'evento_creado') and form.evento_creado:
            self.calendar_widget.refrescar()
            self.refrescar_eventos()
    
    def _editar_evento(self, evento_id: int):
        """
        Abre el formulario para editar un evento
        
        Args:
            evento_id: ID del evento a editar
        """
        # Obtener datos del evento
        evento = self.data_manager.obtener_evento_por_id(evento_id)
        if not evento:
            messagebox.showerror("Error", "No se encontró el evento")
            return
        
        # Abrir formulario modal en modo edición
        form = EventoForm(self, evento=evento)
        self.wait_window(form)
        
        # Si se actualizó el evento, refrescar
        if hasattr(form, 'evento_actualizado') and form.evento_actualizado:
            self.calendar_widget.refrescar()
            self.refrescar_eventos()
    
    def _eliminar_evento(self, evento_id: int, titulo: str):
        """
        Elimina un evento con confirmación
        
        Args:
            evento_id: ID del evento
            titulo: Título del evento
        """
        # Confirmar eliminación
        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar el evento '{titulo}'?\n\nEsta acción no se puede deshacer."
        )
        
        if not confirmar:
            return
        
        # Eliminar evento
        exito, mensaje = self.data_manager.eliminar_evento(evento_id)
        
        if exito:
            messagebox.showinfo("Éxito", mensaje)
            self.calendar_widget.refrescar()
            self.refrescar_eventos()
        else:
            messagebox.showerror("Error", mensaje)
    
    def _enviar_email_evento(self, evento: dict):
        """
        Abre el compositor de email con datos pre-llenados del evento.

        Args:
            evento: Diccionario con los datos del evento
        """
        try:
            from src.modules.herramientas.email.email_composer import EmailComposer
            from src.modules.herramientas.email.email_data_manager import EmailDataManager

            # Obtener asistentes del evento si los hay
            asistentes = evento.get('asistentes', '')
            destinatarios = []

            if asistentes:
                # Los asistentes están separados por comas
                asistentes_lista = [a.strip() for a in asistentes.split(',') if a.strip()]

                # Verificar si son emails válidos o nombres de empleados
                data_manager = EmailDataManager()

                for asistente in asistentes_lista:
                    if '@' in asistente:
                        # Ya es un email
                        destinatarios.append(asistente)
                    else:
                        # Buscar en la libreta de contactos por nombre
                        contactos = data_manager.buscar_contactos(asistente)
                        if contactos:
                            destinatarios.append(contactos[0]['email'])

            # Preparar asunto predefinido
            asunto = f"Evento: {evento['titulo']}"
            if evento.get('fecha_hora_inicio'):
                fecha_str = evento['fecha_hora_inicio'][:10]  # YYYY-MM-DD
                asunto += f" - {fecha_str}"

            # Preparar cuerpo predefinido
            cuerpo = f"Información del evento:\n\n"
            cuerpo += f"📅 Título: {evento['titulo']}\n"
            if evento.get('descripcion'):
                cuerpo += f"📝 Descripción: {evento['descripcion']}\n"
            if evento.get('ubicacion'):
                cuerpo += f"📍 Ubicación: {evento['ubicacion']}\n"
            if evento.get('fecha_hora_inicio'):
                cuerpo += f"🕐 Inicio: {evento['fecha_hora_inicio']}\n"
            if evento.get('fecha_hora_fin'):
                cuerpo += f"🕐 Fin: {evento['fecha_hora_fin']}\n"

            # Abrir compositor con datos pre-llenados
            composer = EmailComposer(
                self.winfo_toplevel(),
                destinatarios_predefinidos=destinatarios,
                asunto_predefinido=asunto,
                cuerpo_predefinido=cuerpo
            )

            self.logger.info(f"📧 Compositor abierto desde evento: {evento['titulo']}")

        except Exception as e:
            self.logger.error(f"❌ Error abriendo compositor desde evento: {e}")
            messagebox.showerror(
                "Error",
                f"Error al abrir el compositor de email:\n\n{e}"
            )

    def _aplicar_filtros(self, *args):
        """Aplica los filtros seleccionados"""
        self.refrescar_eventos()
    
    def refrescar_eventos(self):
        """Refresca la lista de eventos con los filtros aplicados"""
        # Limpiar lista actual
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Construir filtros
        filtros = {}
        
        # Filtro de fecha: eventos del día seleccionado
        fecha_seleccionada = self.calendar_widget.obtener_fecha_seleccionada()
        fecha_inicio = fecha_seleccionada.replace(hour=0, minute=0, second=0, microsecond=0)
        fecha_fin = fecha_seleccionada.replace(hour=23, minute=59, second=59, microsecond=999999)
        filtros['fecha_inicio'] = fecha_inicio
        filtros['fecha_fin'] = fecha_fin
        
        # Filtro por tipo
        tipo = self.combo_tipo.get()
        if tipo != "Todos":
            filtros['tipo'] = tipo

        # Filtro por estado
        estado = self.combo_estado.get()
        if estado != "Todos":
            filtros['estado'] = estado

        # Filtro por prioridad
        prioridad = self.combo_prioridad.get()
        if prioridad != "Todas":
            filtros['prioridad'] = prioridad

        # Filtro de búsqueda
        buscar = self.entry_buscar.get().strip()
        if buscar:
            filtros['buscar'] = buscar
        
        # Obtener eventos filtrados
        eventos = self.data_manager.listar_eventos(filtros)
        
        if not eventos:
            # Recrear label si fue destruido
            if not self.label_sin_eventos.winfo_exists():
                self.label_sin_eventos = ctk.CTkLabel(
                    self.scrollable_frame,
                    text="No hay eventos para mostrar",
                    font=ctk.CTkFont(size=14),
                    text_color="gray"
                )
            self.label_sin_eventos.grid(row=0, column=0, pady=20)
            return
        else:
            # Ocultar label si existe
            if self.label_sin_eventos.winfo_exists():
                self.label_sin_eventos.grid_forget()
        
        # Crear cards de eventos
        for idx, evento in enumerate(eventos):
            self._crear_evento_card(idx, evento)
    
    def _crear_evento_card(self, index: int, evento: dict):
        """
        Crea una card para un evento
        
        Args:
            index: Índice del evento en la lista
            evento: Diccionario con datos del evento
        """
        # Frame principal de la card
        card = ctk.CTkFrame(
            self.scrollable_frame,
            corner_radius=10,
            fg_color=evento.get('color', '#3498db'),
            border_width=2,
            border_color="#2c3e50"
        )
        card.grid(row=index, column=0, sticky="ew", pady=5)
        card.grid_columnconfigure(0, weight=1)
        
        # Frame interior con fondo semitransparente
        inner_frame = ctk.CTkFrame(
            card,
            corner_radius=8,
            fg_color=("gray90", "gray10")
        )
        inner_frame.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        inner_frame.grid_columnconfigure(1, weight=1)
        
        # Barra de color lateral
        color_bar = ctk.CTkFrame(
            inner_frame,
            width=8,
            corner_radius=0,
            fg_color=evento.get('color', '#3498db')
        )
        color_bar.grid(row=0, column=0, rowspan=4, sticky="ns", padx=(0, 10))
        
        # Título del evento
        titulo_label = ctk.CTkLabel(
            inner_frame,
            text=evento['titulo'],
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        titulo_label.grid(row=0, column=1, sticky="w", padx=10, pady=(10, 5))
        
        # Información adicional
        fecha_inicio = datetime.fromisoformat(evento['fecha_inicio'])
        hora_inicio = fecha_inicio.strftime('%H:%M')
        
        info_text = f"⏰ {hora_inicio}"
        
        if evento.get('ubicacion'):
            info_text += f" | 📍 {evento['ubicacion']}"
        
        info_label = ctk.CTkLabel(
            inner_frame,
            text=info_text,
            font=ctk.CTkFont(size=12),
            text_color="gray",
            anchor="w"
        )
        info_label.grid(row=1, column=1, sticky="w", padx=10, pady=2)
        
        # Tipo, Estado y Prioridad
        badges_frame = ctk.CTkFrame(inner_frame, fg_color="transparent")
        badges_frame.grid(row=2, column=1, sticky="w", padx=10, pady=5)
        
        # Badge de tipo
        tipo_badge = ctk.CTkLabel(
            badges_frame,
            text=evento['tipo'].upper(),
            font=ctk.CTkFont(size=10, weight="bold"),
            fg_color=self._get_tipo_color(evento['tipo']),
            corner_radius=5,
            padx=8,
            pady=2
        )
        tipo_badge.pack(side="left", padx=(0, 5))
        
        # Badge de estado
        estado_badge = ctk.CTkLabel(
            badges_frame,
            text=evento['estado'].replace('_', ' ').upper(),
            font=ctk.CTkFont(size=10, weight="bold"),
            fg_color=self._get_estado_color(evento['estado']),
            corner_radius=5,
            padx=8,
            pady=2
        )
        estado_badge.pack(side="left", padx=(0, 5))
        
        # Badge de prioridad
        prioridad_badge = ctk.CTkLabel(
            badges_frame,
            text=evento['prioridad'].upper(),
            font=ctk.CTkFont(size=10, weight="bold"),
            fg_color=self._get_prioridad_color(evento['prioridad']),
            corner_radius=5,
            padx=8,
            pady=2
        )
        prioridad_badge.pack(side="left")
        
        # Botones de acción
        botones_frame = ctk.CTkFrame(inner_frame, fg_color="transparent")
        botones_frame.grid(row=0, column=2, rowspan=3, padx=10, pady=10)
        
        # Botón enviar email
        btn_email = ctk.CTkButton(
            botones_frame,
            text="📧",
            width=40,
            height=30,
            command=lambda: self._enviar_email_evento(evento),
            fg_color="#0891b2",
            hover_color="#0e7490"
        )
        btn_email.pack(side="top", pady=(0, 5))

        # Botón editar
        btn_editar = ctk.CTkButton(
            botones_frame,
            text="✏️",
            width=40,
            height=30,
            command=lambda: self._editar_evento(evento['id']),
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        btn_editar.pack(side="top", pady=(0, 5))
        
        # Botón eliminar
        btn_eliminar = ctk.CTkButton(
            botones_frame,
            text="🗑️",
            width=40,
            height=30,
            command=lambda: self._eliminar_evento(evento['id'], evento['titulo']),
            fg_color="#e74c3c",
            hover_color="#c0392b"
        )
        btn_eliminar.pack(side="top")
    
    def _get_tipo_color(self, tipo: str) -> str:
        """Obtiene el color para un tipo de evento"""
        colores = {
            'reunion': '#3498db',
            'tarea': '#9b59b6',
            'recordatorio': '#f39c12',
            'cumpleaños': '#e91e63',
            'festivo': '#27ae60',
            'otro': '#95a5a6'
        }
        return colores.get(tipo, '#95a5a6')
    
    def _get_estado_color(self, estado: str) -> str:
        """Obtiene el color para un estado"""
        colores = {
            'pendiente': '#f39c12',
            'en_progreso': '#3498db',
            'completado': '#27ae60',
            'cancelado': '#e74c3c'
        }
        return colores.get(estado, '#95a5a6')
    
    def _get_prioridad_color(self, prioridad: str) -> str:
        """Obtiene el color para una prioridad"""
        colores = {
            'alta': '#e74c3c',
            'media': '#f39c12',
            'baja': '#27ae60'
        }
        return colores.get(prioridad, '#95a5a6')
