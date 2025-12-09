"""
Libreta de Direcciones - Gestión de contactos
==============================================

Interfaz principal para gestionar la libreta de contactos.
"""

import customtkinter as ctk
from tkinter import messagebox
import sys
from pathlib import Path

# Asegurar que el path de src está disponible
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from src.modules.herramientas.email.email_data_manager import EmailDataManager
from src.modules.herramientas.email.contacto_form import ContactoForm


class LibretaDirecciones(ctk.CTkToplevel):
    """Ventana de gestión de libreta de direcciones."""

    def __init__(self, parent):
        """
        Inicializa la libreta de direcciones.

        Args:
            parent: Ventana padre
        """
        super().__init__(parent)

        self.data_manager = EmailDataManager()
        self.contactos_actuales = []
        self.grupos = []
        self.grupo_seleccionado = None

        # Configurar ventana
        self.title("📇 Libreta de Direcciones")
        self.geometry("1000x700")

        # Centrar ventana
        self.transient(parent)

        self._crear_interfaz()
        self._cargar_datos()

    def _crear_interfaz(self):
        """Crea la interfaz de la libreta."""

        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # === BARRA SUPERIOR ===
        top_frame = ctk.CTkFrame(main_frame)
        top_frame.pack(fill="x", pady=(0, 10))

        # Título
        titulo_label = ctk.CTkLabel(
            top_frame,
            text="📇 Libreta de Direcciones",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo_label.pack(side="left", padx=10, pady=10)

        # Botón Importar CSV
        btn_importar = ctk.CTkButton(
            top_frame,
            text="📥 Importar CSV",
            command=self._importar_contactos,
            width=140,
            fg_color="#9b59b6",
            hover_color="#8e44ad"
        )
        btn_importar.pack(side="right", padx=5, pady=10)

        # Botón Exportar CSV
        btn_exportar = ctk.CTkButton(
            top_frame,
            text="📊 Exportar CSV",
            command=self._exportar_contactos,
            width=140,
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        btn_exportar.pack(side="right", padx=5, pady=10)

        # Botón Sincronizar Empleados
        btn_sincronizar = ctk.CTkButton(
            top_frame,
            text="🔄 Sincronizar Empleados",
            command=self._sincronizar_empleados,
            width=180
        )
        btn_sincronizar.pack(side="right", padx=10, pady=10)

        # Botón Nuevo Contacto
        btn_nuevo = ctk.CTkButton(
            top_frame,
            text="➕ Nuevo Contacto",
            command=self._abrir_formulario_nuevo,
            width=150
        )
        btn_nuevo.pack(side="right", padx=5, pady=10)

        # === CONTENIDO PRINCIPAL ===
        content_frame = ctk.CTkFrame(main_frame)
        content_frame.pack(fill="both", expand=True)

        # --- Panel Izquierdo: Búsqueda y Filtros ---
        left_panel = ctk.CTkFrame(content_frame, width=250)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)

        # Búsqueda
        search_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        search_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            search_frame,
            text="🔍 Buscar",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", pady=(0, 5))

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Nombre, email o empresa..."
        )
        self.search_entry.pack(fill="x", pady=(0, 5))
        self.search_entry.bind("<KeyRelease>", lambda e: self._buscar_contactos())

        btn_limpiar_busqueda = ctk.CTkButton(
            search_frame,
            text="Limpiar",
            command=self._limpiar_busqueda,
            width=80,
            height=25,
            fg_color="gray",
            hover_color="#5a5a5a"
        )
        btn_limpiar_busqueda.pack(anchor="e")

        # Separador
        ctk.CTkFrame(left_panel, height=2, fg_color="gray").pack(fill="x", padx=10, pady=10)

        # Grupos
        grupos_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        grupos_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Título de grupos
        grupos_header = ctk.CTkFrame(grupos_frame, fg_color="transparent")
        grupos_header.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(
            grupos_header,
            text="👥 Grupos",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left")

        btn_gestionar_grupos = ctk.CTkButton(
            grupos_header,
            text="⚙️",
            command=self._gestionar_grupos,
            width=30,
            height=25
        )
        btn_gestionar_grupos.pack(side="right")

        # Lista de grupos (scrollable)
        self.grupos_scroll = ctk.CTkScrollableFrame(grupos_frame, height=200)
        self.grupos_scroll.pack(fill="both", expand=True, pady=(5, 0))

        # Botón "Todos los contactos"
        btn_todos = ctk.CTkButton(
            self.grupos_scroll,
            text="📋 Todos los contactos",
            command=lambda: self._filtrar_por_grupo(None),
            fg_color="transparent",
            hover_color=("#D3D3D3", "#2b2b2b"),
            anchor="w",
            height=35
        )
        btn_todos.pack(fill="x", pady=2)

        # --- Panel Derecho: Lista de Contactos ---
        right_panel = ctk.CTkFrame(content_frame)
        right_panel.pack(side="left", fill="both", expand=True)

        # Barra de información
        info_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        info_frame.pack(fill="x", padx=10, pady=10)

        self.info_label = ctk.CTkLabel(
            info_frame,
            text="Total de contactos: 0",
            font=ctk.CTkFont(size=12)
        )
        self.info_label.pack(side="left")

        # Tabla de contactos
        self.contactos_scroll = ctk.CTkScrollableFrame(right_panel)
        self.contactos_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Headers de la tabla
        self._crear_headers_tabla()

        # === BARRA INFERIOR ===
        bottom_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        bottom_frame.pack(fill="x", pady=(10, 0))

        # Botón Cerrar
        btn_cerrar = ctk.CTkButton(
            bottom_frame,
            text="Cerrar",
            command=self.destroy,
            width=100,
            fg_color="gray",
            hover_color="#5a5a5a"
        )
        btn_cerrar.pack(side="right", padx=5)

    def _crear_headers_tabla(self):
        """Crea los encabezados de la tabla de contactos."""
        headers_frame = ctk.CTkFrame(self.contactos_scroll, fg_color="#2b2b2b")
        headers_frame.pack(fill="x", pady=(0, 5))

        # Configurar grid
        headers_frame.grid_columnconfigure(0, weight=3)  # Nombre
        headers_frame.grid_columnconfigure(1, weight=3)  # Email
        headers_frame.grid_columnconfigure(2, weight=2)  # Empresa
        headers_frame.grid_columnconfigure(3, weight=1)  # Categoría
        headers_frame.grid_columnconfigure(4, weight=1)  # Acciones

        headers = ["Nombre", "Email", "Empresa", "Categoría", "Acciones"]

        for i, header in enumerate(headers):
            label = ctk.CTkLabel(
                headers_frame,
                text=header,
                font=ctk.CTkFont(weight="bold"),
                anchor="w" if i < 4 else "center"
            )
            label.grid(row=0, column=i, padx=5, pady=5, sticky="ew")

    def _cargar_datos(self):
        """Carga todos los datos iniciales."""
        self._cargar_grupos()
        self._cargar_contactos()

    def _cargar_grupos(self):
        """Carga los grupos de contactos."""
        self.grupos = self.data_manager.obtener_grupos()

        # Limpiar lista actual (excepto el botón "Todos")
        for widget in self.grupos_scroll.winfo_children()[1:]:
            widget.destroy()

        # Agregar grupos
        for grupo in self.grupos:
            color = grupo.get('color', '#3498db')
            total = grupo.get('total_contactos', 0)

            btn_grupo = ctk.CTkButton(
                self.grupos_scroll,
                text=f"⚫ {grupo['nombre']} ({total})",
                command=lambda g=grupo: self._filtrar_por_grupo(g),
                fg_color="transparent",
                hover_color=("#D3D3D3", "#2b2b2b"),
                anchor="w",
                height=35,
                text_color=color
            )
            btn_grupo.pack(fill="x", pady=2)

    def _cargar_contactos(self, contactos=None):
        """
        Carga los contactos en la tabla.

        Args:
            contactos: Lista de contactos a mostrar (None = todos)
        """
        # Limpiar tabla (excepto headers)
        for widget in self.contactos_scroll.winfo_children()[1:]:
            widget.destroy()

        # Obtener contactos si no se proporcionaron
        if contactos is None:
            contactos = self.data_manager.obtener_todos_contactos()

        self.contactos_actuales = contactos

        # Actualizar contador
        self.info_label.configure(text=f"Total de contactos: {len(contactos)}")

        # Mostrar mensaje si no hay contactos
        if not contactos:
            mensaje_frame = ctk.CTkFrame(self.contactos_scroll, fg_color="transparent")
            mensaje_frame.pack(fill="both", expand=True, pady=50)

            ctk.CTkLabel(
                mensaje_frame,
                text="📭 No hay contactos para mostrar",
                font=ctk.CTkFont(size=16),
                text_color="gray"
            ).pack()

            return

        # Mostrar contactos
        for i, contacto in enumerate(contactos):
            bg_color = "#1f1f1f" if i % 2 == 0 else "#2b2b2b"

            contacto_frame = ctk.CTkFrame(self.contactos_scroll, fg_color=bg_color)
            contacto_frame.pack(fill="x", pady=1)

            # Configurar grid
            contacto_frame.grid_columnconfigure(0, weight=3)
            contacto_frame.grid_columnconfigure(1, weight=3)
            contacto_frame.grid_columnconfigure(2, weight=2)
            contacto_frame.grid_columnconfigure(3, weight=1)
            contacto_frame.grid_columnconfigure(4, weight=1)

            # Nombre
            nombre_label = ctk.CTkLabel(
                contacto_frame,
                text=contacto['nombre'],
                anchor="w"
            )
            nombre_label.grid(row=0, column=0, padx=5, pady=8, sticky="w")

            # Email
            email_label = ctk.CTkLabel(
                contacto_frame,
                text=contacto['email'],
                anchor="w",
                text_color="gray"
            )
            email_label.grid(row=0, column=1, padx=5, pady=8, sticky="w")

            # Empresa
            empresa = contacto.get('empresa', '-')
            empresa_label = ctk.CTkLabel(
                contacto_frame,
                text=empresa if empresa else '-',
                anchor="w"
            )
            empresa_label.grid(row=0, column=2, padx=5, pady=8, sticky="w")

            # Categoría
            categoria = contacto.get('categoria', '-')
            categoria_label = ctk.CTkLabel(
                contacto_frame,
                text=categoria if categoria else '-',
                anchor="w"
            )
            categoria_label.grid(row=0, column=3, padx=5, pady=8, sticky="w")

            # Botones de acción
            acciones_frame = ctk.CTkFrame(contacto_frame, fg_color="transparent")
            acciones_frame.grid(row=0, column=4, padx=5, pady=5)

            # Botón Editar
            btn_editar = ctk.CTkButton(
                acciones_frame,
                text="✏️",
                command=lambda c=contacto: self._editar_contacto(c),
                width=35,
                height=28,
                fg_color="#3498db",
                hover_color="#2980b9"
            )
            btn_editar.pack(side="left", padx=2)

            # Botón Eliminar
            btn_eliminar = ctk.CTkButton(
                acciones_frame,
                text="🗑️",
                command=lambda c=contacto: self._eliminar_contacto(c),
                width=35,
                height=28,
                fg_color="#e74c3c",
                hover_color="#c0392b"
            )
            btn_eliminar.pack(side="left", padx=2)

    def _abrir_formulario_nuevo(self):
        """Abre el formulario para crear un nuevo contacto."""
        ContactoForm(self, self.data_manager, callback=self._cargar_datos)

    def _editar_contacto(self, contacto):
        """
        Abre el formulario para editar un contacto.

        Args:
            contacto: Diccionario con los datos del contacto
        """
        ContactoForm(self, self.data_manager, contacto=contacto, callback=self._cargar_datos)

    def _eliminar_contacto(self, contacto):
        """
        Elimina un contacto de la libreta.

        Args:
            contacto: Diccionario con los datos del contacto
        """
        respuesta = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Estás seguro de que deseas eliminar el contacto '{contacto['nombre']}'?\n\n"
            f"Esta acción se puede deshacer desde la base de datos.",
            parent=self
        )

        if respuesta:
            exito, mensaje = self.data_manager.eliminar_contacto(contacto['id'], soft_delete=True)

            if exito:
                messagebox.showinfo("Éxito", mensaje, parent=self)
                self._cargar_datos()
            else:
                messagebox.showerror("Error", mensaje, parent=self)

    def _filtrar_por_grupo(self, grupo):
        """
        Filtra contactos por grupo.

        Args:
            grupo: Diccionario del grupo (None para todos)
        """
        self.grupo_seleccionado = grupo

        if grupo is None:
            # Mostrar todos los contactos
            self._cargar_contactos()
        else:
            # Mostrar contactos del grupo
            contactos = self.data_manager.obtener_contactos_de_grupo(grupo['id'])
            self._cargar_contactos(contactos)

    def _buscar_contactos(self):
        """Busca contactos según el término ingresado."""
        termino = self.search_entry.get().strip()

        if not termino:
            # Si está vacío, mostrar todos
            if self.grupo_seleccionado:
                self._filtrar_por_grupo(self.grupo_seleccionado)
            else:
                self._cargar_contactos()
            return

        # Buscar
        contactos = self.data_manager.buscar_contactos(termino)
        self._cargar_contactos(contactos)

    def _limpiar_busqueda(self):
        """Limpia el campo de búsqueda y muestra todos los contactos."""
        self.search_entry.delete(0, "end")
        self._buscar_contactos()

    def _sincronizar_empleados(self):
        """Sincroniza empleados de la tabla personal como contactos."""
        respuesta = messagebox.askyesno(
            "Sincronizar empleados",
            "¿Deseas sincronizar los empleados de la tabla Personal como contactos?\n\n"
            "Solo se agregarán empleados que aún no estén en la libreta.",
            parent=self
        )

        if respuesta:
            exito, mensaje, cantidad = self.data_manager.sincronizar_empleados_como_contactos()

            if exito:
                messagebox.showinfo("Sincronización completada", mensaje, parent=self)
                self._cargar_datos()
            else:
                messagebox.showerror("Error", mensaje, parent=self)

    def _exportar_contactos(self):
        """Exporta los contactos a un archivo CSV."""
        try:
            import csv
            from datetime import datetime
            from tkinter import filedialog

            # Preguntar dónde guardar el archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_filename = f"contactos_{timestamp}.csv"

            file_path = filedialog.asksaveasfilename(
                title="Guardar exportación de contactos",
                defaultextension=".csv",
                initialfile=default_filename,
                filetypes=[
                    ("CSV (separado por comas)", "*.csv"),
                    ("Todos los archivos", "*.*")
                ],
                parent=self
            )

            if not file_path:
                return  # Usuario canceló

            # Obtener todos los contactos
            contactos = self.data_manager.obtener_todos_contactos(activos_solo=False)

            # Escribir archivo CSV
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.writer(csvfile, delimiter=';')

                # Escribir encabezados
                writer.writerow([
                    'ID', 'Nombre', 'Apellidos', 'Email', 'Teléfono',
                    'Empresa', 'Departamento', 'Cargo', 'Notas'
                ])

                # Escribir datos
                for contacto in contactos:
                    writer.writerow([
                        contacto['id'],
                        contacto.get('nombre', ''),
                        contacto.get('apellidos', ''),
                        contacto.get('email', ''),
                        contacto.get('telefono', ''),
                        contacto.get('empresa', ''),
                        contacto.get('departamento', ''),
                        contacto.get('cargo', ''),
                        contacto.get('notas', '')
                    ])

            messagebox.showinfo(
                "Exportación Exitosa",
                f"Se han exportado {len(contactos)} contactos correctamente.\n\n"
                f"Archivo: {Path(file_path).name}",
                parent=self
            )

        except Exception as e:
            messagebox.showerror("Error", f"Error exportando contactos:\n{e}", parent=self)

    def _importar_contactos(self):
        """Importa contactos desde un archivo CSV."""
        try:
            import csv
            from tkinter import filedialog

            # Seleccionar archivo CSV
            file_path = filedialog.askopenfilename(
                title="Seleccionar archivo CSV",
                filetypes=[
                    ("CSV (separado por comas)", "*.csv"),
                    ("Todos los archivos", "*.*")
                ],
                parent=self
            )

            if not file_path:
                return  # Usuario canceló

            # Leer y procesar CSV
            contactos_importados = 0
            contactos_actualizados = 0
            errores = []

            with open(file_path, 'r', encoding='utf-8-sig') as csvfile:
                # Detectar delimitador
                sample = csvfile.read(1024)
                csvfile.seek(0)
                sniffer = csv.Sniffer()
                try:
                    dialect = sniffer.sniff(sample)
                    delimiter = dialect.delimiter
                except:
                    # Si falla, usar punto y coma por defecto
                    delimiter = ';'

                reader = csv.DictReader(csvfile, delimiter=delimiter)

                for i, row in enumerate(reader, start=2):  # Start at 2 (header is row 1)
                    try:
                        # Validar campos obligatorios
                        email = row.get('Email', '').strip()

                        if not email:
                            errores.append(f"Fila {i}: Email es obligatorio")
                            continue

                        # Preparar datos
                        nombre = row.get('Nombre', '').strip() or None
                        apellidos = row.get('Apellidos', '').strip() or None
                        telefono = row.get('Teléfono', '').strip() or None
                        empresa = row.get('Empresa', '').strip() or None
                        departamento = row.get('Departamento', '').strip() or None
                        cargo = row.get('Cargo', '').strip() or None
                        notas = row.get('Notas', '').strip() or None

                        # Verificar si el contacto ya existe (por email)
                        contactos_existentes = self.data_manager.buscar_contactos(email)
                        contacto_existente = None

                        for contacto in contactos_existentes:
                            if contacto['email'].lower() == email.lower():
                                contacto_existente = contacto
                                break

                        if contacto_existente:
                            # Actualizar contacto existente
                            exito, mensaje = self.data_manager.actualizar_contacto(
                                contacto_existente['id'],
                                nombre=nombre,
                                apellidos=apellidos,
                                email=email,
                                telefono=telefono,
                                empresa=empresa,
                                departamento=departamento,
                                cargo=cargo,
                                notas=notas
                            )
                            if exito:
                                contactos_actualizados += 1
                            else:
                                errores.append(f"Fila {i}: {mensaje}")
                        else:
                            # Insertar nuevo contacto
                            exito, mensaje, _ = self.data_manager.agregar_contacto(
                                nombre=nombre,
                                apellidos=apellidos,
                                email=email,
                                telefono=telefono,
                                empresa=empresa,
                                departamento=departamento,
                                cargo=cargo,
                                notas=notas
                            )
                            if exito:
                                contactos_importados += 1
                            else:
                                errores.append(f"Fila {i}: {mensaje}")

                    except Exception as e:
                        errores.append(f"Fila {i}: {str(e)}")

            # Recargar contactos
            self._cargar_datos()

            # Mostrar resultado
            mensaje = f"✅ Importación completada\n\n"
            mensaje += f"Nuevos contactos: {contactos_importados}\n"
            mensaje += f"Contactos actualizados: {contactos_actualizados}\n"

            if errores:
                mensaje += f"\n⚠️ Errores encontrados: {len(errores)}\n\n"
                # Mostrar solo los primeros 5 errores
                for error in errores[:5]:
                    mensaje += f"• {error}\n"
                if len(errores) > 5:
                    mensaje += f"... y {len(errores) - 5} errores más"

            if errores:
                messagebox.showwarning("Importación Completada con Advertencias", mensaje, parent=self)
            else:
                messagebox.showinfo("Importación Exitosa", mensaje, parent=self)

        except Exception as e:
            messagebox.showerror("Error", f"Error importando contactos:\n{e}", parent=self)

    def _gestionar_grupos(self):
        """Abre el gestor de grupos (TODO: implementar en siguiente fase)."""
        messagebox.showinfo(
            "Próximamente",
            "El gestor de grupos estará disponible en la siguiente actualización.",
            parent=self
        )
