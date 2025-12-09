"""
Detalle de Proyecto
===================

Ventana para ver detalles y abrir archivos asociados a un proyecto.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import subprocess
import platform
from typing import Dict
from .proyectos_data_manager import ProyectosDataManager


class ProyectoDetalle(ctk.CTkToplevel):
    """Ventana de detalles de un proyecto."""

    def __init__(self, parent, data_manager: ProyectosDataManager, proyecto: Dict):
        """
        Inicializa la ventana de detalles.

        Args:
            parent: Ventana padre
            data_manager: Gestor de datos
            proyecto: Diccionario con los datos del proyecto
        """
        super().__init__(parent)

        self.data_manager = data_manager
        self.proyecto = proyecto
        self.archivos = []

        # Configurar ventana
        self.title(f"Proyecto: {proyecto['nombre']}")

        # Calcular tamaño (70% de la pantalla)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = int(screen_width * 0.70)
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
        self._cargar_archivos()

    def _crear_interfaz(self):
        """Crea la interfaz de detalles."""

        # Frame principal con scroll
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # ========== HEADER ==========
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))

        # Icono de estado
        estado = self.proyecto.get('estado', '')
        emoji_estado = {
            'en_progreso': '⏳',
            'completado': '✅',
            'archivado': '📦',
            'cancelado': '❌'
        }.get(estado, '❓')

        ctk.CTkLabel(
            header_frame,
            text=f"{emoji_estado} {self.proyecto['nombre']}",
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w")

        # ========== INFORMACIÓN DEL PROYECTO ==========
        info_frame = ctk.CTkFrame(main_frame)
        info_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            info_frame,
            text="📋 Información del Proyecto",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        # Grid de información
        info_content = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_content.pack(fill="x", padx=15, pady=(0, 15))

        # Categoría
        self._agregar_campo_info(info_content, "Categoría",
                                self.proyecto.get('categoria', 'N/A'))

        # Cliente
        if self.proyecto.get('cliente'):
            self._agregar_campo_info(info_content, "Cliente",
                                    self.proyecto['cliente'])

        # Estado
        self._agregar_campo_info(info_content, "Estado",
                                estado.replace('_', ' ').title())

        # Fechas
        if self.proyecto.get('fecha_creacion'):
            self._agregar_campo_info(info_content, "Fecha de Creación",
                                    self.proyecto['fecha_creacion'])

        if self.proyecto.get('fecha_entrega'):
            self._agregar_campo_info(info_content, "Fecha de Entrega",
                                    self.proyecto['fecha_entrega'])

        # Descripción
        if self.proyecto.get('descripcion'):
            desc_frame = ctk.CTkFrame(info_content, fg_color="#2b2b2b")
            desc_frame.pack(fill="x", pady=5)

            ctk.CTkLabel(
                desc_frame,
                text="Descripción:",
                font=("Segoe UI", 11, "bold")
            ).pack(anchor="w", padx=10, pady=(10, 5))

            ctk.CTkLabel(
                desc_frame,
                text=self.proyecto['descripcion'],
                font=("Segoe UI", 10),
                wraplength=800,
                justify="left"
            ).pack(anchor="w", padx=10, pady=(0, 10))

        # Notas
        if self.proyecto.get('notas'):
            notas_frame = ctk.CTkFrame(info_content, fg_color="#2b2b2b")
            notas_frame.pack(fill="x", pady=5)

            ctk.CTkLabel(
                notas_frame,
                text="Notas:",
                font=("Segoe UI", 11, "bold")
            ).pack(anchor="w", padx=10, pady=(10, 5))

            ctk.CTkLabel(
                notas_frame,
                text=self.proyecto['notas'],
                font=("Segoe UI", 10),
                wraplength=800,
                justify="left",
                text_color="lightgray"
            ).pack(anchor="w", padx=10, pady=(0, 10))

        # ========== ARCHIVOS ASOCIADOS ==========
        archivos_frame = ctk.CTkFrame(main_frame)
        archivos_frame.pack(fill="both", expand=True, pady=(0, 15))

        # Header de archivos
        archivos_header = ctk.CTkFrame(archivos_frame, fg_color="transparent")
        archivos_header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            archivos_header,
            text="📁 Archivos Asociados",
            font=("Segoe UI", 16, "bold")
        ).pack(side="left")

        ctk.CTkButton(
            archivos_header,
            text="➕ Agregar Archivo",
            command=self._agregar_archivo,
            width=130,
            height=30,
            font=("Segoe UI", 11),
            fg_color="#2ECC71",
            hover_color="#27AE60"
        ).pack(side="right")

        # Lista de archivos
        self.archivos_container = ctk.CTkFrame(archivos_frame, fg_color="transparent")
        self.archivos_container.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        # ========== BOTÓN CERRAR ==========
        ctk.CTkButton(
            main_frame,
            text="Cerrar",
            command=self.destroy,
            width=120,
            height=35,
            font=("Segoe UI", 12)
        ).pack(pady=(10, 0))

    def _agregar_campo_info(self, parent, label: str, valor: str):
        """Agrega un campo de información."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=3)

        ctk.CTkLabel(
            frame,
            text=f"{label}:",
            font=("Segoe UI", 11, "bold"),
            width=150
        ).pack(side="left", anchor="w")

        ctk.CTkLabel(
            frame,
            text=valor,
            font=("Segoe UI", 11)
        ).pack(side="left", anchor="w")

    def _cargar_archivos(self):
        """Carga los archivos asociados al proyecto."""
        self.archivos = self.data_manager.obtener_archivos_proyecto(self.proyecto['id'])
        self._mostrar_archivos()

    def _mostrar_archivos(self):
        """Muestra la lista de archivos."""
        # Limpiar contenedor
        for widget in self.archivos_container.winfo_children():
            widget.destroy()

        if not self.archivos:
            ctk.CTkLabel(
                self.archivos_container,
                text="No hay archivos asociados a este proyecto",
                font=("Segoe UI", 11),
                text_color="gray"
            ).pack(pady=20)
            return

        # Mostrar cada archivo
        for archivo in self.archivos:
            self._crear_fila_archivo(archivo)

    def _crear_fila_archivo(self, archivo: Dict):
        """Crea una fila para mostrar un archivo."""
        fila = ctk.CTkFrame(self.archivos_container, fg_color="#2b2b2b")
        fila.pack(fill="x", pady=5)

        content = ctk.CTkFrame(fila, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=10)

        # Icono según tipo
        tipo = archivo.get('tipo_archivo', '').lower()
        if tipo in ['pptx', 'ppt']:
            icono = "📊"
        elif tipo in ['pdf']:
            icono = "📄"
        elif tipo in ['docx', 'doc']:
            icono = "📝"
        elif tipo in ['xlsx', 'xls']:
            icono = "📈"
        elif tipo in ['png', 'jpg', 'jpeg', 'gif']:
            icono = "🖼️"
        else:
            icono = "📎"

        # Nombre del archivo
        ctk.CTkLabel(
            content,
            text=f"{icono} {archivo['nombre_archivo']}",
            font=("Segoe UI", 12, "bold")
        ).pack(side="left", anchor="w")

        # Tamaño
        if archivo.get('tamano_kb'):
            tamano = archivo['tamano_kb']
            if tamano > 1024:
                tamano_str = f"{tamano/1024:.1f} MB"
            else:
                tamano_str = f"{tamano} KB"

            ctk.CTkLabel(
                content,
                text=tamano_str,
                font=("Segoe UI", 9),
                text_color="gray"
            ).pack(side="left", padx=(10, 0))

        # Botones
        botones_frame = ctk.CTkFrame(content, fg_color="transparent")
        botones_frame.pack(side="right")

        # Botón vista previa (solo para PowerPoint)
        if archivo['nombre_archivo'].lower().endswith(('.ppt', '.pptx')):
            ctk.CTkButton(
                botones_frame,
                text="👁️",
                width=35,
                height=28,
                font=("Segoe UI", 12),
                fg_color="#9b59b6",
                hover_color="#8e44ad",
                command=lambda a=archivo: self._vista_previa_powerpoint(a)
            ).pack(side="left", padx=2)

        # Botón abrir
        ctk.CTkButton(
            botones_frame,
            text="📂 Abrir",
            width=80,
            height=28,
            font=("Segoe UI", 10),
            fg_color="#3498DB",
            hover_color="#2980B9",
            command=lambda a=archivo: self._abrir_archivo(a)
        ).pack(side="left", padx=2)

        # Botón eliminar
        ctk.CTkButton(
            botones_frame,
            text="🗑️",
            width=35,
            height=28,
            font=("Segoe UI", 12),
            fg_color="#E74C3C",
            hover_color="#C0392B",
            command=lambda a=archivo: self._eliminar_archivo(a)
        ).pack(side="left", padx=2)

    def _agregar_archivo(self):
        """Permite agregar un nuevo archivo al proyecto."""
        # Abrir diálogo de selección de archivo
        ruta_archivo = filedialog.askopenfilename(
            title="Seleccionar archivo",
            filetypes=[
                ("Presentaciones PowerPoint", "*.pptx *.ppt"),
                ("Documentos PDF", "*.pdf"),
                ("Todos los archivos", "*.*")
            ]
        )

        if not ruta_archivo:
            return

        # Obtener nombre del archivo
        nombre_archivo = os.path.basename(ruta_archivo)

        # Agregar a la base de datos
        exito, mensaje, archivo_id = self.data_manager.agregar_archivo(
            self.proyecto['id'],
            nombre_archivo,
            ruta_archivo
        )

        if exito:
            messagebox.showinfo("Éxito", "Archivo agregado exitosamente")
            self._cargar_archivos()
        else:
            messagebox.showerror("Error", mensaje)

    def _abrir_archivo(self, archivo: Dict):
        """Abre un archivo con la aplicación predeterminada del sistema."""
        ruta = archivo['ruta_archivo']

        if not os.path.exists(ruta):
            messagebox.showerror(
                "Archivo No Encontrado",
                f"El archivo no se encuentra en la ruta:\n{ruta}\n\n"
                "Puede que haya sido movido o eliminado."
            )
            return

        try:
            # Abrir con la aplicación predeterminada según el sistema operativo
            if platform.system() == 'Windows':
                os.startfile(ruta)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.run(['open', ruta])
            else:  # Linux
                subprocess.run(['xdg-open', ruta])

        except Exception as e:
            messagebox.showerror(
                "Error al Abrir Archivo",
                f"No se pudo abrir el archivo:\n{str(e)}"
            )

    def _vista_previa_powerpoint(self, archivo: Dict):
        """Abre la vista previa del PowerPoint."""
        ruta = archivo['ruta_archivo']

        if not os.path.exists(ruta):
            messagebox.showerror(
                "Archivo No Encontrado",
                f"El archivo no se encuentra en la ruta:\n{ruta}\n\n"
                "Puede que haya sido movido o eliminado."
            )
            return

        try:
            from src.modules.herramientas.proyectos.visor_powerpoint import VisorPowerPoint

            # Abrir visor de PowerPoint
            VisorPowerPoint(self, ruta, self.proyecto['nombre'])

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"No se pudo abrir la vista previa:\n{str(e)}\n\n"
                "Se abrirá con PowerPoint."
            )
            # Si falla, abrir con PowerPoint
            self._abrir_archivo(archivo)

    def _eliminar_archivo(self, archivo: Dict):
        """Elimina un archivo del proyecto."""
        respuesta = messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Estás seguro de que deseas eliminar '{archivo['nombre_archivo']}' del proyecto?\n\n"
            "Nota: Esto solo elimina la asociación, el archivo físico no se eliminará."
        )

        if not respuesta:
            return

        exito, mensaje = self.data_manager.eliminar_archivo(archivo['id'])

        if exito:
            messagebox.showinfo("Éxito", mensaje)
            self._cargar_archivos()
        else:
            messagebox.showerror("Error", mensaje)
