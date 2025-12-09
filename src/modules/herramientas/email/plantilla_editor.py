"""
Editor de Plantillas de Email
==============================

Interfaz para crear, editar y gestionar plantillas de email.
"""

import customtkinter as ctk
from tkinter import messagebox, scrolledtext
import json
import sqlite3
from typing import Dict, Optional, List
from .email_data_manager import EmailDataManager


class PlantillaEditor(ctk.CTkToplevel):
    """Ventana para editar plantillas de email."""

    def __init__(self, parent, data_manager: EmailDataManager, plantilla_id: Optional[int] = None, callback=None):
        """
        Inicializa el editor de plantillas.

        Args:
            parent: Ventana padre
            data_manager: Gestor de datos
            plantilla_id: ID de plantilla a editar (None para nueva)
            callback: Función a llamar después de guardar
        """
        super().__init__(parent)

        self.data_manager = data_manager
        self.plantilla_id = plantilla_id
        self.callback = callback
        self.plantilla_actual = None

        # Configurar ventana
        titulo = "Editar Plantilla" if plantilla_id else "Nueva Plantilla"
        self.title(titulo)

        # Calcular tamaño adaptativo (70% de la pantalla para modal)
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

        # Categorías predefinidas
        self.categorias = [
            "Comunicado",
            "Felicitación",
            "Recordatorio",
            "Convocatoria",
            "Solicitud",
            "Agradecimiento",
            "Información",
            "Otros"
        ]

        # Variables disponibles para plantillas
        self.variables_info = {
            "{nombre}": "Nombre del contacto",
            "{email}": "Email del contacto",
            "{empresa}": "Empresa del contacto",
            "{cargo}": "Cargo del contacto",
            "{fecha}": "Fecha actual",
            "{hora}": "Hora actual",
            "{dia_semana}": "Día de la semana",
            "{mes}": "Mes actual",
            "{año}": "Año actual"
        }

        self._crear_interfaz()

        # Cargar datos si es edición
        if self.plantilla_id:
            self._cargar_plantilla()

    def _crear_interfaz(self):
        """Crea la interfaz del editor."""

        # Frame principal con scroll
        main_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # ========== INFORMACIÓN BÁSICA ==========
        info_frame = ctk.CTkFrame(main_frame)
        info_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            info_frame,
            text="📝 Información de la Plantilla",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        # Nombre de la plantilla
        nombre_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        nombre_frame.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            nombre_frame,
            text="Nombre de la Plantilla: *",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        self.entry_nombre = ctk.CTkEntry(
            nombre_frame,
            placeholder_text="Ej: Bienvenida a nuevos empleados",
            height=35,
            font=("Segoe UI", 12)
        )
        self.entry_nombre.pack(fill="x", pady=(0, 10))

        # Categoría
        categoria_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        categoria_frame.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            categoria_frame,
            text="Categoría: *",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        self.combo_categoria = ctk.CTkComboBox(
            categoria_frame,
            values=self.categorias,
            height=35,
            font=("Segoe UI", 12),
            dropdown_font=("Segoe UI", 11)
        )
        self.combo_categoria.pack(fill="x", pady=(0, 15))
        self.combo_categoria.set(self.categorias[0])

        # ========== CONTENIDO DEL EMAIL ==========
        contenido_frame = ctk.CTkFrame(main_frame)
        contenido_frame.pack(fill="both", expand=True, pady=(0, 15))

        ctk.CTkLabel(
            contenido_frame,
            text="✉️ Contenido del Email",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        # Asunto
        asunto_frame = ctk.CTkFrame(contenido_frame, fg_color="transparent")
        asunto_frame.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            asunto_frame,
            text="Asunto: *",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        self.entry_asunto = ctk.CTkEntry(
            asunto_frame,
            placeholder_text="Ej: Bienvenido/a {nombre} a la empresa",
            height=35,
            font=("Segoe UI", 12)
        )
        self.entry_asunto.pack(fill="x", pady=(0, 10))

        # Cuerpo del mensaje
        cuerpo_frame = ctk.CTkFrame(contenido_frame, fg_color="transparent")
        cuerpo_frame.pack(fill="both", expand=True, padx=15, pady=5)

        ctk.CTkLabel(
            cuerpo_frame,
            text="Cuerpo del Mensaje: *",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(0, 5))

        # Frame para el text widget con scroll
        text_container = ctk.CTkFrame(cuerpo_frame)
        text_container.pack(fill="both", expand=True, pady=(0, 15))

        self.text_cuerpo = scrolledtext.ScrolledText(
            text_container,
            wrap="word",
            font=("Segoe UI", 11),
            height=15,
            bg="#2b2b2b",
            fg="white",
            insertbackground="white",
            relief="flat",
            padx=10,
            pady=10
        )
        self.text_cuerpo.pack(fill="both", expand=True, padx=2, pady=2)

        # ========== VARIABLES DISPONIBLES ==========
        variables_frame = ctk.CTkFrame(main_frame)
        variables_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            variables_frame,
            text="🔤 Variables Disponibles",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 10), padx=15, anchor="w")

        ctk.CTkLabel(
            variables_frame,
            text="Puedes usar estas variables en el asunto y cuerpo del mensaje:",
            font=("Segoe UI", 10),
            text_color="gray"
        ).pack(padx=15, anchor="w")

        # Grid de variables
        vars_grid = ctk.CTkFrame(variables_frame, fg_color="transparent")
        vars_grid.pack(fill="x", padx=15, pady=(10, 15))

        row = 0
        col = 0
        for variable, descripcion in self.variables_info.items():
            var_btn = ctk.CTkButton(
                vars_grid,
                text=f"{variable}",
                width=120,
                height=28,
                font=("Consolas", 10),
                fg_color="#404040",
                hover_color="#505050",
                command=lambda v=variable: self._insertar_variable(v)
            )
            var_btn.grid(row=row, column=col, padx=5, pady=3, sticky="w")

            ctk.CTkLabel(
                vars_grid,
                text=descripcion,
                font=("Segoe UI", 9),
                text_color="gray"
            ).grid(row=row, column=col+1, padx=5, pady=3, sticky="w")

            row += 1
            if row >= 5:
                row = 0
                col += 2

        # ========== BOTONES DE ACCIÓN ==========
        botones_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        botones_frame.pack(fill="x", pady=(0, 10))

        # Nota obligatoria
        ctk.CTkLabel(
            botones_frame,
            text="* Campos obligatorios",
            font=("Segoe UI", 10),
            text_color="gray"
        ).pack(side="left", padx=5)

        # Botones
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
            text="💾 Guardar Plantilla",
            command=self._guardar_plantilla,
            width=150,
            height=35,
            font=("Segoe UI", 12, "bold"),
            fg_color="#2ECC71",
            hover_color="#27AE60"
        ).pack(side="right", padx=5)

        ctk.CTkButton(
            botones_frame,
            text="👁️ Vista Previa",
            command=self._mostrar_vista_previa,
            width=130,
            height=35,
            font=("Segoe UI", 12),
            fg_color="#3498DB",
            hover_color="#2980B9"
        ).pack(side="right", padx=5)

    def _insertar_variable(self, variable: str):
        """Inserta una variable en la posición del cursor."""
        self.text_cuerpo.insert("insert", variable)
        self.text_cuerpo.focus()

    def _cargar_plantilla(self):
        """Carga los datos de una plantilla existente."""
        plantilla = self.data_manager.obtener_plantilla(self.plantilla_id)

        if not plantilla:
            messagebox.showerror("Error", "No se pudo cargar la plantilla")
            self.destroy()
            return

        self.plantilla_actual = plantilla

        # Llenar campos
        self.entry_nombre.insert(0, plantilla['nombre'])
        self.entry_asunto.insert(0, plantilla['asunto'])
        self.text_cuerpo.insert("1.0", plantilla['cuerpo'])

        # Seleccionar categoría
        if plantilla['categoria'] in self.categorias:
            self.combo_categoria.set(plantilla['categoria'])

    def _validar_campos(self) -> bool:
        """Valida que los campos requeridos estén completos."""
        if not self.entry_nombre.get().strip():
            messagebox.showwarning("Campo Requerido", "Debes ingresar un nombre para la plantilla")
            self.entry_nombre.focus()
            return False

        if not self.entry_asunto.get().strip():
            messagebox.showwarning("Campo Requerido", "Debes ingresar un asunto")
            self.entry_asunto.focus()
            return False

        if not self.text_cuerpo.get("1.0", "end-1c").strip():
            messagebox.showwarning("Campo Requerido", "Debes ingresar el cuerpo del mensaje")
            self.text_cuerpo.focus()
            return False

        return True

    def _guardar_plantilla(self):
        """Guarda la plantilla."""
        if not self._validar_campos():
            return

        nombre = self.entry_nombre.get().strip()
        asunto = self.entry_asunto.get().strip()
        cuerpo = self.text_cuerpo.get("1.0", "end-1c").strip()
        categoria = self.combo_categoria.get()

        # Extraer variables usadas
        import re
        variables_usadas = list(set(re.findall(r'\{[^}]+\}', asunto + cuerpo)))

        try:
            conn = self.data_manager._get_connection()
            cursor = conn.cursor()

            if self.plantilla_id:
                # Actualizar plantilla existente
                cursor.execute("""
                    UPDATE plantillas_email
                    SET nombre = ?, asunto = ?, cuerpo = ?, categoria = ?, 
                        variables = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (nombre, asunto, cuerpo, categoria, json.dumps(variables_usadas), self.plantilla_id))

                mensaje = f"Plantilla '{nombre}' actualizada exitosamente"
            else:
                # Crear nueva plantilla
                cursor.execute("""
                    INSERT INTO plantillas_email (nombre, asunto, cuerpo, categoria, variables)
                    VALUES (?, ?, ?, ?, ?)
                """, (nombre, asunto, cuerpo, categoria, json.dumps(variables_usadas)))

                mensaje = f"Plantilla '{nombre}' creada exitosamente"

            conn.commit()
            conn.close()

            messagebox.showinfo("Éxito", mensaje)

            # Llamar callback si existe
            if self.callback:
                self.callback()

            self.destroy()

        except sqlite3.IntegrityError:
            messagebox.showerror("Error", f"Ya existe una plantilla con el nombre '{nombre}'")
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar plantilla:\n{str(e)}")

    def _mostrar_vista_previa(self):
        """Muestra una vista previa de la plantilla con valores de ejemplo."""
        if not self._validar_campos():
            return

        # Valores de ejemplo
        valores_ejemplo = {
            "{nombre}": "Juan Pérez",
            "{email}": "juan.perez@ejemplo.com",
            "{empresa}": "MiEmpresa S.A.",
            "{cargo}": "Gerente de Ventas",
            "{fecha}": "06/12/2025",
            "{hora}": "14:30",
            "{dia_semana}": "Viernes",
            "{mes}": "Diciembre",
            "{año}": "2025"
        }

        asunto = self.entry_asunto.get().strip()
        cuerpo = self.text_cuerpo.get("1.0", "end-1c").strip()

        # Reemplazar variables
        for variable, valor in valores_ejemplo.items():
            asunto = asunto.replace(variable, valor)
            cuerpo = cuerpo.replace(variable, valor)

        # Ventana de vista previa
        preview = ctk.CTkToplevel(self)
        preview.title("Vista Previa de Plantilla")
        preview.geometry("700x500")
        preview.transient(self)
        preview.grab_set()

        # Centrar
        preview.update_idletasks()
        width = preview.winfo_width()
        height = preview.winfo_height()
        x = (preview.winfo_screenwidth() // 2) - (width // 2)
        y = (preview.winfo_screenheight() // 2) - (height // 2)
        preview.geometry(f'{width}x{height}+{x}+{y}')

        # Contenido
        frame = ctk.CTkFrame(preview)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            frame,
            text="👁️ Vista Previa",
            font=("Segoe UI", 18, "bold")
        ).pack(pady=(10, 20))

        ctk.CTkLabel(
            frame,
            text="Esta es una simulación con valores de ejemplo",
            font=("Segoe UI", 10),
            text_color="gray"
        ).pack(pady=(0, 15))

        # Asunto
        asunto_frame = ctk.CTkFrame(frame)
        asunto_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            asunto_frame,
            text="Asunto:",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))

        ctk.CTkLabel(
            asunto_frame,
            text=asunto,
            font=("Segoe UI", 11),
            wraplength=600,
            justify="left"
        ).pack(anchor="w", padx=15, pady=(0, 10))

        # Cuerpo
        cuerpo_frame = ctk.CTkFrame(frame)
        cuerpo_frame.pack(fill="both", expand=True, pady=(0, 15))

        ctk.CTkLabel(
            cuerpo_frame,
            text="Cuerpo:",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))

        text_preview = scrolledtext.ScrolledText(
            cuerpo_frame,
            wrap="word",
            font=("Segoe UI", 11),
            bg="#2b2b2b",
            fg="white",
            relief="flat",
            padx=15,
            pady=10,
            state="normal"
        )
        text_preview.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        text_preview.insert("1.0", cuerpo)
        text_preview.config(state="disabled")

        # Botón cerrar
        ctk.CTkButton(
            frame,
            text="Cerrar",
            command=preview.destroy,
            width=120,
            height=35,
            font=("Segoe UI", 12)
        ).pack(pady=(0, 10))


class GestorPlantillas(ctk.CTkToplevel):
    """Ventana para gestionar todas las plantillas."""

    def __init__(self, parent, data_manager: EmailDataManager):
        """
        Inicializa el gestor de plantillas.

        Args:
            parent: Ventana padre
            data_manager: Gestor de datos
        """
        super().__init__(parent)

        self.data_manager = data_manager
        self.plantillas_actuales = []

        # Configurar ventana
        self.title("Gestor de Plantillas de Email")

        # Calcular tamaño (80% del ancho y alto de la pantalla)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = int(screen_width * 0.8)
        window_height = int(screen_height * 0.8)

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
        self._cargar_plantillas()

    def _crear_interfaz(self):
        """Crea la interfaz del gestor."""

        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Título
        titulo_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        titulo_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            titulo_frame,
            text="📝 Plantillas de Email",
            font=("Segoe UI", 20, "bold")
        ).pack(side="left")

        ctk.CTkButton(
            titulo_frame,
            text="➕ Nueva Plantilla",
            command=self._nueva_plantilla,
            width=150,
            height=35,
            font=("Segoe UI", 12, "bold"),
            fg_color="#2ECC71",
            hover_color="#27AE60"
        ).pack(side="right", padx=5)

        # Frame de búsqueda y filtros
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
            placeholder_text="Nombre de plantilla...",
            width=250,
            height=32,
            font=("Segoe UI", 11)
        )
        self.entry_buscar.pack(side="left", padx=5, pady=10)
        self.entry_buscar.bind('<KeyRelease>', lambda e: self._filtrar_plantillas())

        # Filtro por categoría
        ctk.CTkLabel(
            filtros_frame,
            text="Categoría:",
            font=("Segoe UI", 12)
        ).pack(side="left", padx=(15, 5), pady=10)

        categorias = ["Todas", "Comunicado", "Felicitación", "Recordatorio",
                     "Convocatoria", "Solicitud", "Agradecimiento", "Información", "Otros"]

        self.combo_filtro_categoria = ctk.CTkComboBox(
            filtros_frame,
            values=categorias,
            width=150,
            height=32,
            font=("Segoe UI", 11),
            command=lambda e: self._filtrar_plantillas()
        )
        self.combo_filtro_categoria.pack(side="left", padx=5, pady=10)
        self.combo_filtro_categoria.set("Todas")

        # Lista de plantillas
        lista_frame = ctk.CTkFrame(main_frame)
        lista_frame.pack(fill="both", expand=True)

        # Headers
        headers_frame = ctk.CTkFrame(lista_frame, height=40)
        headers_frame.pack(fill="x", padx=2, pady=(2, 0))
        headers_frame.pack_propagate(False)

        headers = [
            ("Nombre", 0.35),
            ("Categoría", 0.15),
            ("Asunto", 0.30),
            ("Creada", 0.12),
            ("Acciones", 0.08)
        ]

        for texto, peso in headers:
            ctk.CTkLabel(
                headers_frame,
                text=texto,
                font=("Segoe UI", 11, "bold")
            ).place(relx=sum([h[1] for h in headers[:headers.index((texto, peso))]]),
                   rely=0.5, anchor="w", relwidth=peso)

        # Frame scrollable para plantillas
        self.scroll_frame = ctk.CTkScrollableFrame(lista_frame)
        self.scroll_frame.pack(fill="both", expand=True, padx=2, pady=2)

    def _cargar_plantillas(self):
        """Carga todas las plantillas desde la base de datos."""
        self.plantillas_actuales = self.data_manager.obtener_plantillas()
        self._mostrar_plantillas(self.plantillas_actuales)

    def _mostrar_plantillas(self, plantillas: List[Dict]):
        """Muestra las plantillas en la lista."""
        # Limpiar lista actual
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        if not plantillas:
            ctk.CTkLabel(
                self.scroll_frame,
                text="No hay plantillas disponibles",
                font=("Segoe UI", 12),
                text_color="gray"
            ).pack(pady=50)
            return

        # Mostrar cada plantilla
        for plantilla in plantillas:
            self._crear_fila_plantilla(plantilla)

    def _crear_fila_plantilla(self, plantilla: Dict):
        """Crea una fila para mostrar una plantilla."""
        fila = ctk.CTkFrame(self.scroll_frame, height=50, fg_color="#2b2b2b")
        fila.pack(fill="x", pady=2)
        fila.pack_propagate(False)

        # Nombre
        nombre_label = ctk.CTkLabel(
            fila,
            text=plantilla['nombre'],
            font=("Segoe UI", 11),
            anchor="w"
        )
        nombre_label.place(relx=0, rely=0.5, anchor="w", relwidth=0.35, x=10)

        # Categoría
        cat_label = ctk.CTkLabel(
            fila,
            text=plantilla['categoria'] or "Sin categoría",
            font=("Segoe UI", 10),
            anchor="w"
        )
        cat_label.place(relx=0.35, rely=0.5, anchor="w", relwidth=0.15)

        # Asunto (truncado)
        asunto = plantilla['asunto']
        if len(asunto) > 45:
            asunto = asunto[:42] + "..."

        asunto_label = ctk.CTkLabel(
            fila,
            text=asunto,
            font=("Segoe UI", 10),
            anchor="w",
            text_color="gray"
        )
        asunto_label.place(relx=0.50, rely=0.5, anchor="w", relwidth=0.30)

        # Fecha de creación
        from datetime import datetime
        fecha_str = plantilla['created_at']
        try:
            fecha = datetime.strptime(fecha_str, "%Y-%m-%d %H:%M:%S")
            fecha_texto = fecha.strftime("%d/%m/%Y")
        except:
            fecha_texto = "N/A"

        fecha_label = ctk.CTkLabel(
            fila,
            text=fecha_texto,
            font=("Segoe UI", 10),
            anchor="w"
        )
        fecha_label.place(relx=0.80, rely=0.5, anchor="w", relwidth=0.12)

        # Botones de acción
        acciones_frame = ctk.CTkFrame(fila, fg_color="transparent")
        acciones_frame.place(relx=0.92, rely=0.5, anchor="w", relwidth=0.08)

        # Editar
        btn_editar = ctk.CTkButton(
            acciones_frame,
            text="✏️",
            width=30,
            height=30,
            font=("Segoe UI", 14),
            fg_color="#3498DB",
            hover_color="#2980B9",
            command=lambda p=plantilla: self._editar_plantilla(p['id'])
        )
        btn_editar.pack(side="left", padx=2)

        # Eliminar
        btn_eliminar = ctk.CTkButton(
            acciones_frame,
            text="🗑️",
            width=30,
            height=30,
            font=("Segoe UI", 14),
            fg_color="#E74C3C",
            hover_color="#C0392B",
            command=lambda p=plantilla: self._eliminar_plantilla(p['id'], p['nombre'])
        )
        btn_eliminar.pack(side="left", padx=2)

    def _filtrar_plantillas(self):
        """Filtra las plantillas según los criterios de búsqueda."""
        texto_buscar = self.entry_buscar.get().lower()
        categoria = self.combo_filtro_categoria.get()

        plantillas_filtradas = []

        for plantilla in self.plantillas_actuales:
            # Filtro de texto
            if texto_buscar:
                nombre = plantilla.get('nombre', '').lower()
                asunto = plantilla.get('asunto', '').lower()
                if texto_buscar not in nombre and texto_buscar not in asunto:
                    continue

            # Filtro de categoría
            if categoria != "Todas":
                # Obtener categoría de la plantilla (puede ser None o string vacío)
                plantilla_cat = plantilla.get('categoria') or ''

                # Normalizar ambas categorías para comparación (minúsculas, sin tildes)
                import unicodedata
                def normalizar(texto):
                    """Normaliza texto quitando tildes y convirtiendo a minúsculas."""
                    texto = texto.lower().strip()
                    # Quitar tildes
                    texto = unicodedata.normalize('NFD', texto)
                    texto = ''.join(c for c in texto if unicodedata.category(c) != 'Mn')
                    return texto

                cat_plantilla_norm = normalizar(plantilla_cat)
                cat_filtro_norm = normalizar(categoria)

                if cat_plantilla_norm != cat_filtro_norm:
                    continue

            plantillas_filtradas.append(plantilla)

        self._mostrar_plantillas(plantillas_filtradas)

    def _nueva_plantilla(self):
        """Abre el editor para crear una nueva plantilla."""
        PlantillaEditor(self, self.data_manager, callback=self._cargar_plantillas)

    def _editar_plantilla(self, plantilla_id: int):
        """Abre el editor para editar una plantilla existente."""
        PlantillaEditor(self, self.data_manager, plantilla_id=plantilla_id,
                       callback=self._cargar_plantillas)

    def _eliminar_plantilla(self, plantilla_id: int, nombre: str):
        """Elimina una plantilla."""
        respuesta = messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Estás seguro de que deseas eliminar la plantilla '{nombre}'?\n\n"
            "Esta acción no se puede deshacer."
        )

        if not respuesta:
            return

        try:
            conn = self.data_manager._get_connection()
            cursor = conn.cursor()

            # Marcar como inactiva en lugar de eliminar
            cursor.execute("""
                UPDATE plantillas_email
                SET activo = 0
                WHERE id = ?
            """, (plantilla_id,))

            conn.commit()
            conn.close()

            messagebox.showinfo("Éxito", f"Plantilla '{nombre}' eliminada exitosamente")
            self._cargar_plantillas()

        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar plantilla:\n{str(e)}")

