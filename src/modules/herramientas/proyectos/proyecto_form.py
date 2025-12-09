"""
Formulario de Proyecto
======================

Interfaz para crear y editar proyectos.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import datetime
from typing import Optional
from .proyectos_data_manager import ProyectosDataManager


class ProyectoForm(ctk.CTkToplevel):
    """Formulario para crear/editar proyectos."""

    def __init__(self, parent, data_manager: ProyectosDataManager,
                 proyecto_id: Optional[int] = None, callback=None):
        """
        Inicializa el formulario de proyecto.

        Args:
            parent: Ventana padre
            data_manager: Gestor de datos
            proyecto_id: ID del proyecto a editar (None para nuevo)
            callback: Función a llamar después de guardar
        """
        super().__init__(parent)

        self.data_manager = data_manager
        self.proyecto_id = proyecto_id
        self.callback = callback
        self.proyecto_actual = None

        # Configurar ventana
        titulo = "Editar Proyecto" if proyecto_id else "Nuevo Proyecto"
        self.title(titulo)

        # Calcular tamaño (60% de la pantalla para modal)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = int(screen_width * 0.60)
        window_height = int(screen_height * 0.75)

        # Centrar ventana
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.geometry(f'{window_width}x{window_height}+{x}+{y}')

        # Hacer modal y traer al frente
        self.transient(parent)
        self.lift()
        self.focus_force()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))
        self.grab_set()

        self._crear_interfaz()

        # Cargar datos si es edición
        if self.proyecto_id:
            self._cargar_proyecto()

    def _crear_interfaz(self):
        """Crea la interfaz del formulario."""

        # Frame principal con scroll
        main_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # ========== TÍTULO ==========
        ctk.CTkLabel(
            main_frame,
            text="📊 Información del Proyecto",
            font=("Segoe UI", 18, "bold")
        ).pack(pady=(0, 20))

        # ========== INFORMACIÓN BÁSICA ==========
        info_frame = ctk.CTkFrame(main_frame)
        info_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            info_frame,
            text="Información Básica",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        # Nombre
        self._crear_campo(info_frame, "Nombre del Proyecto: *", "entry_nombre",
                         placeholder="Ej: Presentación Anual 2025")

        # Categoría
        cat_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        cat_frame.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            cat_frame,
            text="Categoría: *",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        self.combo_categoria = ctk.CTkComboBox(
            cat_frame,
            values=["Cliente", "Interno", "Marketing", "Ventas", "Capacitación", "Otro"],
            height=35,
            font=("Segoe UI", 12)
        )
        self.combo_categoria.pack(fill="x", pady=(0, 10))
        self.combo_categoria.set("Interno")

        # Cliente
        self._crear_campo(info_frame, "Cliente:", "entry_cliente",
                         placeholder="Nombre del cliente (opcional)")

        # Descripción
        desc_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        desc_frame.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            desc_frame,
            text="Descripción:",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        self.text_descripcion = ctk.CTkTextbox(
            desc_frame,
            height=80,
            font=("Segoe UI", 11)
        )
        self.text_descripcion.pack(fill="x", pady=(0, 15))

        # ========== ESTADO Y FECHAS ==========
        estado_frame = ctk.CTkFrame(main_frame)
        estado_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            estado_frame,
            text="Estado y Fechas",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        # Estado
        est_frame = ctk.CTkFrame(estado_frame, fg_color="transparent")
        est_frame.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            est_frame,
            text="Estado:",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        self.combo_estado = ctk.CTkComboBox(
            est_frame,
            values=["en_progreso", "completado", "archivado", "cancelado"],
            height=35,
            font=("Segoe UI", 12)
        )
        self.combo_estado.pack(fill="x", pady=(0, 10))
        self.combo_estado.set("en_progreso")

        # Fechas en fila
        fechas_frame = ctk.CTkFrame(estado_frame, fg_color="transparent")
        fechas_frame.pack(fill="x", padx=15, pady=5)

        # Fecha de creación
        fecha_creacion_frame = ctk.CTkFrame(fechas_frame, fg_color="transparent")
        fecha_creacion_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkLabel(
            fecha_creacion_frame,
            text="Fecha de Creación:",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        self.entry_fecha_creacion = ctk.CTkEntry(
            fecha_creacion_frame,
            placeholder_text="YYYY-MM-DD",
            height=35,
            font=("Segoe UI", 12)
        )
        self.entry_fecha_creacion.pack(fill="x", pady=(0, 10))
        self.entry_fecha_creacion.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # Fecha de entrega
        fecha_entrega_frame = ctk.CTkFrame(fechas_frame, fg_color="transparent")
        fecha_entrega_frame.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            fecha_entrega_frame,
            text="Fecha de Entrega:",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        self.entry_fecha_entrega = ctk.CTkEntry(
            fecha_entrega_frame,
            placeholder_text="YYYY-MM-DD (opcional)",
            height=35,
            font=("Segoe UI", 12)
        )
        self.entry_fecha_entrega.pack(fill="x", pady=(0, 15))

        # ========== RESPONSABLE ==========
        resp_frame = ctk.CTkFrame(main_frame)
        resp_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            resp_frame,
            text="Responsable",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        # Selector de responsable
        resp_sel_frame = ctk.CTkFrame(resp_frame, fg_color="transparent")
        resp_sel_frame.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            resp_sel_frame,
            text="Asignar Responsable:",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        # Cargar empleados
        empleados = self.data_manager.obtener_empleados_disponibles()
        empleados_nombres = ["Sin asignar"] + [e['nombre_completo'] for e in empleados]
        self.empleados_dict = {e['nombre_completo']: e['id'] for e in empleados}

        self.combo_responsable = ctk.CTkComboBox(
            resp_sel_frame,
            values=empleados_nombres,
            height=35,
            font=("Segoe UI", 12)
        )
        self.combo_responsable.pack(fill="x", pady=(0, 15))
        self.combo_responsable.set("Sin asignar")

        # ========== NOTAS ==========
        notas_frame = ctk.CTkFrame(main_frame)
        notas_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            notas_frame,
            text="Notas Adicionales",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        notas_content = ctk.CTkFrame(notas_frame, fg_color="transparent")
        notas_content.pack(fill="x", padx=15, pady=5)

        self.text_notas = ctk.CTkTextbox(
            notas_content,
            height=100,
            font=("Segoe UI", 11)
        )
        self.text_notas.pack(fill="x", pady=(0, 15))

        # ========== BOTONES ==========
        botones_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        botones_frame.pack(fill="x", pady=(10, 0))

        ctk.CTkLabel(
            botones_frame,
            text="* Campos obligatorios",
            font=("Segoe UI", 10),
            text_color="gray"
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            botones_frame,
            text="❌ Cancelar",
            command=self.destroy,
            width=120,
            height=35,
            font=("Segoe UI", 12),
            fg_color="#666666",
            hover_color="#555555"
        ).pack(side="right", padx=5)

        ctk.CTkButton(
            botones_frame,
            text="💾 Guardar",
            command=self._guardar_proyecto,
            width=120,
            height=35,
            font=("Segoe UI", 12, "bold"),
            fg_color="#2ECC71",
            hover_color="#27AE60"
        ).pack(side="right", padx=5)

    def _crear_campo(self, parent, label: str, attr_name: str, placeholder: str = ""):
        """Crea un campo de entrada con su etiqueta."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            frame,
            text=label,
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        entry = ctk.CTkEntry(
            frame,
            placeholder_text=placeholder,
            height=35,
            font=("Segoe UI", 12)
        )
        entry.pack(fill="x", pady=(0, 10))
        setattr(self, attr_name, entry)

    def _cargar_proyecto(self):
        """Carga los datos de un proyecto existente."""
        proyecto = self.data_manager.obtener_proyecto(self.proyecto_id)

        if not proyecto:
            messagebox.showerror("Error", "No se pudo cargar el proyecto")
            self.destroy()
            return

        self.proyecto_actual = proyecto

        # Llenar campos
        self.entry_nombre.insert(0, proyecto['nombre'])
        self.combo_categoria.set(proyecto.get('categoria', 'Interno'))

        if proyecto.get('cliente'):
            self.entry_cliente.insert(0, proyecto['cliente'])

        if proyecto.get('descripcion'):
            self.text_descripcion.insert("1.0", proyecto['descripcion'])

        self.combo_estado.set(proyecto.get('estado', 'en_progreso'))

        if proyecto.get('fecha_creacion'):
            self.entry_fecha_creacion.delete(0, "end")
            self.entry_fecha_creacion.insert(0, proyecto['fecha_creacion'])

        if proyecto.get('fecha_entrega'):
            self.entry_fecha_entrega.insert(0, proyecto['fecha_entrega'])

        if proyecto.get('notas'):
            self.text_notas.insert("1.0", proyecto['notas'])

        # Responsable
        if proyecto.get('responsable_id'):
            # Buscar el nombre del responsable
            for nombre, emp_id in self.empleados_dict.items():
                if emp_id == proyecto['responsable_id']:
                    self.combo_responsable.set(nombre)
                    break

    def _guardar_proyecto(self):
        """Guarda el proyecto."""
        # Validar campos obligatorios
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            messagebox.showwarning("Campo Requerido", "Debes ingresar un nombre para el proyecto")
            self.entry_nombre.focus()
            return

        # Obtener valores
        categoria = self.combo_categoria.get()
        cliente = self.entry_cliente.get().strip() or None
        descripcion = self.text_descripcion.get("1.0", "end-1c").strip() or None
        estado = self.combo_estado.get()
        fecha_creacion = self.entry_fecha_creacion.get().strip()
        fecha_entrega = self.entry_fecha_entrega.get().strip() or None
        notas = self.text_notas.get("1.0", "end-1c").strip() or None

        # Responsable
        responsable_nombre = self.combo_responsable.get()
        responsable_id = self.empleados_dict.get(responsable_nombre, None)

        try:
            if self.proyecto_id:
                # Actualizar proyecto existente
                exito, mensaje = self.data_manager.actualizar_proyecto(
                    self.proyecto_id,
                    nombre=nombre,
                    descripcion=descripcion,
                    categoria=categoria,
                    estado=estado,
                    cliente=cliente,
                    responsable_id=responsable_id,
                    fecha_creacion=fecha_creacion,
                    fecha_entrega=fecha_entrega,
                    notas=notas
                )
            else:
                # Crear nuevo proyecto
                exito, mensaje, nuevo_id = self.data_manager.agregar_proyecto(
                    nombre=nombre,
                    descripcion=descripcion,
                    categoria=categoria,
                    estado=estado,
                    cliente=cliente,
                    responsable_id=responsable_id,
                    fecha_creacion=fecha_creacion,
                    fecha_entrega=fecha_entrega,
                    notas=notas
                )

            if exito:
                messagebox.showinfo("Éxito", mensaje)

                # Llamar callback si existe
                if self.callback:
                    self.callback()

                self.destroy()
            else:
                messagebox.showerror("Error", mensaje)

        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar proyecto:\n{str(e)}")

