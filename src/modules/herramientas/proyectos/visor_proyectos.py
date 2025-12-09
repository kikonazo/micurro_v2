"""
Visor de Proyectos
==================

Interfaz principal para gestionar y visualizar proyectos.
"""

import customtkinter as ctk
from tkinter import messagebox
import os
import subprocess
import platform
from datetime import datetime
from typing import Dict, List
from .proyectos_data_manager import ProyectosDataManager


class VisorProyectos(ctk.CTkToplevel):
    """Ventana principal del visor de proyectos."""

    def __init__(self, parent):
        """
        Inicializa el visor de proyectos.

        Args:
            parent: Ventana padre
        """
        super().__init__(parent)

        self.data_manager = ProyectosDataManager()
        self.proyectos_actuales = []

        # Configurar ventana
        self.title("Gestor de Proyectos")

        # Calcular tamaño (85% de la pantalla)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = int(screen_width * 0.85)
        window_height = int(screen_height * 0.85)

        # Centrar ventana
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.geometry(f'{window_width}x{window_height}+{x}+{y}')

        # Traer al frente
        self.lift()
        self.focus_force()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))

        self._crear_interfaz()
        self._cargar_proyectos()

    def _crear_interfaz(self):
        """Crea la interfaz del visor."""

        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # ========== HEADER Y ESTADÍSTICAS ==========
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))

        # Título
        ctk.CTkLabel(
            header_frame,
            text="📊 Gestor de Proyectos",
            font=("Segoe UI", 24, "bold")
        ).pack(side="left")

        # Botón nuevo proyecto
        ctk.CTkButton(
            header_frame,
            text="➕ Nuevo Proyecto",
            command=self._nuevo_proyecto,
            width=150,
            height=40,
            font=("Segoe UI", 12, "bold"),
            fg_color="#2ECC71",
            hover_color="#27AE60"
        ).pack(side="right", padx=5)

        # Estadísticas
        self.stats_frame = ctk.CTkFrame(header_frame, fg_color="#2b2b2b")
        self.stats_frame.pack(side="right", padx=10)

        self.label_stats = ctk.CTkLabel(
            self.stats_frame,
            text="Cargando...",
            font=("Segoe UI", 11),
            padx=15,
            pady=8
        )
        self.label_stats.pack()

        # ========== FILTROS ==========
        filtros_frame = ctk.CTkFrame(main_frame)
        filtros_frame.pack(fill="x", pady=(0, 15))

        # Búsqueda
        ctk.CTkLabel(
            filtros_frame,
            text="Buscar:",
            font=("Segoe UI", 12)
        ).pack(side="left", padx=(15, 5), pady=10)

        self.entry_buscar = ctk.CTkEntry(
            filtros_frame,
            placeholder_text="Nombre, cliente o descripción...",
            width=300,
            height=32,
            font=("Segoe UI", 11)
        )
        self.entry_buscar.pack(side="left", padx=5, pady=10)
        self.entry_buscar.bind('<KeyRelease>', lambda e: self._filtrar_proyectos())

        # Filtro por categoría
        ctk.CTkLabel(
            filtros_frame,
            text="Categoría:",
            font=("Segoe UI", 12)
        ).pack(side="left", padx=(15, 5), pady=10)

        self.combo_categoria = ctk.CTkComboBox(
            filtros_frame,
            values=["Todas", "Cliente", "Interno", "Marketing", "Ventas", "Capacitación"],
            width=150,
            height=32,
            font=("Segoe UI", 11),
            command=lambda e: self._filtrar_proyectos()
        )
        self.combo_categoria.pack(side="left", padx=5, pady=10)
        self.combo_categoria.set("Todas")

        # Filtro por estado
        ctk.CTkLabel(
            filtros_frame,
            text="Estado:",
            font=("Segoe UI", 12)
        ).pack(side="left", padx=(15, 5), pady=10)

        self.combo_estado = ctk.CTkComboBox(
            filtros_frame,
            values=["Todos", "En progreso", "Completado", "Archivado", "Cancelado"],
            width=150,
            height=32,
            font=("Segoe UI", 11),
            command=lambda e: self._filtrar_proyectos()
        )
        self.combo_estado.pack(side="left", padx=5, pady=10)
        self.combo_estado.set("Todos")

        # Botón actualizar
        ctk.CTkButton(
            filtros_frame,
            text="🔄",
            width=40,
            height=32,
            font=("Segoe UI", 16),
            command=self._cargar_proyectos
        ).pack(side="left", padx=(15, 5), pady=10)

        # ========== VISTA DE PROYECTOS ==========
        # Frame scrollable para tarjetas de proyectos
        self.scroll_frame = ctk.CTkScrollableFrame(main_frame)
        self.scroll_frame.pack(fill="both", expand=True)

    def _cargar_proyectos(self):
        """Carga todos los proyectos desde la base de datos."""
        self.proyectos_actuales = self.data_manager.obtener_proyectos()
        self._actualizar_estadisticas()
        self._mostrar_proyectos(self.proyectos_actuales)

    def _actualizar_estadisticas(self):
        """Actualiza las estadísticas mostradas."""
        stats = self.data_manager.obtener_estadisticas()

        total = stats.get('total', 0)
        en_progreso = stats.get('por_estado', {}).get('en_progreso', 0)
        completados = stats.get('por_estado', {}).get('completado', 0)

        texto_stats = f"📊 Total: {total} | ⏳ En progreso: {en_progreso} | ✅ Completados: {completados}"
        self.label_stats.configure(text=texto_stats)

    def _mostrar_proyectos(self, proyectos: List[Dict]):
        """Muestra los proyectos como tarjetas."""
        # Limpiar vista actual
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        if not proyectos:
            ctk.CTkLabel(
                self.scroll_frame,
                text="No hay proyectos para mostrar",
                font=("Segoe UI", 14),
                text_color="gray"
            ).pack(pady=50)
            return

        # Crear grid de tarjetas (3 columnas)
        for i, proyecto in enumerate(proyectos):
            fila = i // 3
            columna = i % 3
            self._crear_tarjeta_proyecto(proyecto, fila, columna)

    def _crear_tarjeta_proyecto(self, proyecto: Dict, fila: int, columna: int):
        """Crea una tarjeta para mostrar un proyecto."""

        # Color según estado
        estado = proyecto.get('estado', 'en_progreso')
        if estado == 'completado':
            color_borde = "#2ECC71"
        elif estado == 'en_progreso':
            color_borde = "#3498DB"
        elif estado == 'archivado':
            color_borde = "#95A5A6"
        else:
            color_borde = "#E74C3C"

        # Frame de la tarjeta
        tarjeta = ctk.CTkFrame(
            self.scroll_frame,
            fg_color="#2b2b2b",
            border_width=2,
            border_color=color_borde
        )
        tarjeta.grid(row=fila, column=columna, padx=10, pady=10, sticky="nsew")

        # Configurar peso de las columnas
        self.scroll_frame.grid_columnconfigure(columna, weight=1)

        # Contenido de la tarjeta
        content_frame = ctk.CTkFrame(tarjeta, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=15, pady=15)

        # Nombre del proyecto
        nombre_label = ctk.CTkLabel(
            content_frame,
            text=proyecto['nombre'],
            font=("Segoe UI", 14, "bold"),
            wraplength=280,
            justify="left"
        )
        nombre_label.pack(anchor="w", pady=(0, 5))

        # Categoría
        categoria = proyecto.get('categoria', 'Sin categoría')
        ctk.CTkLabel(
            content_frame,
            text=f"📁 {categoria}",
            font=("Segoe UI", 10),
            text_color="#3498DB"
        ).pack(anchor="w", pady=(0, 5))

        # Cliente (si existe)
        if proyecto.get('cliente'):
            ctk.CTkLabel(
                content_frame,
                text=f"👤 {proyecto['cliente']}",
                font=("Segoe UI", 10),
                text_color="lightgray"
            ).pack(anchor="w", pady=(0, 5))

        # Descripción (truncada)
        descripcion = proyecto.get('descripcion', '')
        if descripcion:
            desc_corta = descripcion[:80] + "..." if len(descripcion) > 80 else descripcion
            ctk.CTkLabel(
                content_frame,
                text=desc_corta,
                font=("Segoe UI", 9),
                text_color="gray",
                wraplength=280,
                justify="left"
            ).pack(anchor="w", pady=(5, 10))

        # Fecha de entrega
        if proyecto.get('fecha_entrega'):
            fecha = proyecto['fecha_entrega']
            ctk.CTkLabel(
                content_frame,
                text=f"📅 Entrega: {fecha}",
                font=("Segoe UI", 9),
                text_color="orange"
            ).pack(anchor="w", pady=(0, 10))

        # Estado
        emoji_estado = {
            'en_progreso': '⏳',
            'completado': '✅',
            'archivado': '📦',
            'cancelado': '❌'
        }.get(estado, '❓')

        ctk.CTkLabel(
            content_frame,
            text=f"{emoji_estado} {estado.replace('_', ' ').title()}",
            font=("Segoe UI", 10, "bold"),
            text_color="white"
        ).pack(anchor="w", pady=(0, 10))

        # Botones de acción
        botones_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        botones_frame.pack(fill="x", pady=(5, 0))

        # Botón abrir archivos
        ctk.CTkButton(
            botones_frame,
            text="📂 Abrir",
            width=80,
            height=28,
            font=("Segoe UI", 10),
            fg_color="#3498DB",
            hover_color="#2980B9",
            command=lambda p=proyecto: self._abrir_proyecto(p)
        ).pack(side="left", padx=(0, 5))

        # Botón editar
        ctk.CTkButton(
            botones_frame,
            text="✏️",
            width=35,
            height=28,
            font=("Segoe UI", 12),
            fg_color="#F39C12",
            hover_color="#E67E22",
            command=lambda p=proyecto: self._editar_proyecto(p['id'])
        ).pack(side="left", padx=(0, 5))

        # Botón eliminar
        ctk.CTkButton(
            botones_frame,
            text="🗑️",
            width=35,
            height=28,
            font=("Segoe UI", 12),
            fg_color="#E74C3C",
            hover_color="#C0392B",
            command=lambda p=proyecto: self._eliminar_proyecto(p['id'], p['nombre'])
        ).pack(side="left")

    def _filtrar_proyectos(self):
        """Filtra los proyectos según los criterios."""
        texto_buscar = self.entry_buscar.get().lower()
        categoria = self.combo_categoria.get()
        estado = self.combo_estado.get()

        proyectos_filtrados = []

        for proyecto in self.proyectos_actuales:
            # Filtro de texto
            if texto_buscar:
                nombre = proyecto.get('nombre', '').lower()
                descripcion = proyecto.get('descripcion', '').lower()
                cliente = proyecto.get('cliente', '').lower()

                if (texto_buscar not in nombre and
                    texto_buscar not in descripcion and
                    texto_buscar not in cliente):
                    continue

            # Filtro de categoría
            if categoria != "Todas":
                if proyecto.get('categoria') != categoria:
                    continue

            # Filtro de estado
            if estado != "Todos":
                estado_proyecto = proyecto.get('estado', '').replace('_', ' ').title()
                if estado_proyecto != estado:
                    continue

            proyectos_filtrados.append(proyecto)

        self._mostrar_proyectos(proyectos_filtrados)

    def _nuevo_proyecto(self):
        """Abre el formulario para crear un nuevo proyecto."""
        from .proyecto_form import ProyectoForm
        ProyectoForm(self, self.data_manager, callback=self._cargar_proyectos)

    def _editar_proyecto(self, proyecto_id: int):
        """Abre el formulario para editar un proyecto."""
        from .proyecto_form import ProyectoForm
        ProyectoForm(self, self.data_manager, proyecto_id=proyecto_id,
                    callback=self._cargar_proyectos)

    def _eliminar_proyecto(self, proyecto_id: int, nombre: str):
        """Elimina un proyecto."""
        respuesta = messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Estás seguro de que deseas eliminar el proyecto '{nombre}'?\n\n"
            "Esta acción marcará el proyecto como inactivo."
        )

        if not respuesta:
            return

        exito, mensaje = self.data_manager.eliminar_proyecto(proyecto_id)

        if exito:
            messagebox.showinfo("Éxito", mensaje)
            self._cargar_proyectos()
        else:
            messagebox.showerror("Error", mensaje)

    def _abrir_proyecto(self, proyecto: Dict):
        """Muestra detalles y archivos del proyecto."""
        from .proyecto_detalle import ProyectoDetalle
        ProyectoDetalle(self, self.data_manager, proyecto)

