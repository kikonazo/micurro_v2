"""
Formulario de Contacto - Agregar/Editar contactos
==================================================

Ventana modal para crear o editar contactos de la libreta de direcciones.
"""

import customtkinter as ctk
from tkinter import messagebox
from typing import Optional, Dict, Callable


class ContactoForm(ctk.CTkToplevel):
    """Formulario para agregar o editar un contacto."""

    def __init__(self, parent, data_manager, contacto: Optional[Dict] = None,
                 callback: Optional[Callable] = None):
        """
        Inicializa el formulario de contacto.

        Args:
            parent: Ventana padre
            data_manager: Instancia de EmailDataManager
            contacto: Diccionario con datos del contacto (None para nuevo)
            callback: Función a llamar después de guardar
        """
        super().__init__(parent)

        self.data_manager = data_manager
        self.contacto = contacto
        self.callback = callback
        self.es_edicion = contacto is not None

        # Configurar ventana
        titulo = "Editar Contacto" if self.es_edicion else "Nuevo Contacto"
        self.title(titulo)
        self.geometry("550x700")
        self.resizable(False, False)

        # Centrar ventana
        self.transient(parent)
        self.grab_set()

        self._crear_interfaz()

        # Cargar datos si es edición
        if self.es_edicion:
            self._cargar_datos()

        # Atajos de teclado
        self.bind('<Return>', lambda e: self._guardar())
        self.bind('<Escape>', lambda e: self._cancelar())

    def _crear_interfaz(self):
        """Crea la interfaz del formulario."""

        # Frame principal con padding
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Título
        titulo = "✏️ Editar Contacto" if self.es_edicion else "➕ Nuevo Contacto"
        titulo_label = ctk.CTkLabel(
            main_frame,
            text=titulo,
            font=ctk.CTkFont(size=20, weight="bold")
        )
        titulo_label.pack(pady=(0, 15))

        # Frame scrollable para campos (para que siempre quepan los botones)
        campos_scroll = ctk.CTkScrollableFrame(main_frame, height=420)
        campos_scroll.pack(fill="both", expand=False, pady=(0, 10))

        # Frame para campos dentro del scroll
        campos_frame = campos_scroll

        # Campo: Nombre *
        ctk.CTkLabel(
            campos_frame,
            text="Nombre completo: *",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.nombre_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Ej: Juan Pérez García"
        )
        self.nombre_entry.pack(fill="x", pady=(0, 15))

        # Campo: Email *
        ctk.CTkLabel(
            campos_frame,
            text="Email: *",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.email_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Ej: juan.perez@empresa.com"
        )
        self.email_entry.pack(fill="x", pady=(0, 15))

        # Campo: Teléfono
        ctk.CTkLabel(
            campos_frame,
            text="Teléfono:",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.telefono_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Ej: +34 600 123 456"
        )
        self.telefono_entry.pack(fill="x", pady=(0, 15))

        # Campo: Empresa
        ctk.CTkLabel(
            campos_frame,
            text="Empresa:",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.empresa_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Ej: Tecnología S.L."
        )
        self.empresa_entry.pack(fill="x", pady=(0, 15))

        # Campo: Cargo
        ctk.CTkLabel(
            campos_frame,
            text="Cargo:",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.cargo_entry = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Ej: Director de IT"
        )
        self.cargo_entry.pack(fill="x", pady=(0, 15))

        # Campo: Categoría
        ctk.CTkLabel(
            campos_frame,
            text="Categoría:",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        categorias = [
            "Cliente",
            "Proveedor",
            "Empleado",
            "Candidato",
            "Socio",
            "Contacto Personal",
            "Otro"
        ]

        self.categoria_combo = ctk.CTkComboBox(
            campos_frame,
            values=categorias,
            state="readonly"
        )
        self.categoria_combo.set("Cliente")
        self.categoria_combo.pack(fill="x", pady=(0, 15))

        # Campo: Notas
        ctk.CTkLabel(
            campos_frame,
            text="Notas:",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        self.notas_text = ctk.CTkTextbox(
            campos_frame,
            height=80
        )
        self.notas_text.pack(fill="x", pady=(0, 15))

        # Nota de campos requeridos
        ctk.CTkLabel(
            campos_frame,
            text="* Campos requeridos",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack(anchor="w", pady=(5, 0))

        # === SECCIÓN DE BOTONES (FUERA DEL SCROLL) ===
        # Frame fijo para botones (siempre visible)
        botones_container = ctk.CTkFrame(main_frame, fg_color="transparent")
        botones_container.pack(fill="x", pady=(5, 0))

        # Botones
        botones_frame = ctk.CTkFrame(botones_container, fg_color="transparent")
        botones_frame.pack(fill="x", pady=(0, 0))

        # Botón Cancelar
        btn_cancelar = ctk.CTkButton(
            botones_frame,
            text="❌ Cancelar",
            command=self._cancelar,
            fg_color="gray",
            hover_color="#5a5a5a",
            width=150,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        btn_cancelar.pack(side="left", padx=(0, 10))

        # Botón Guardar
        texto_guardar = "💾 Actualizar" if self.es_edicion else "✅ Guardar"
        btn_guardar = ctk.CTkButton(
            botones_frame,
            text=texto_guardar,
            command=self._guardar,
            width=150,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#059669",
            hover_color="#047857"
        )
        btn_guardar.pack(side="right")

        # Instrucción de atajos (dentro del contenedor de botones)
        ctk.CTkLabel(
            botones_container,
            text="💡 Presiona Enter para guardar o Escape para cancelar",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        ).pack(pady=(8, 0))

        # Focus en el primer campo
        self.nombre_entry.focus()

    def _cargar_datos(self):
        """Carga los datos del contacto en el formulario."""
        if not self.contacto:
            return

        self.nombre_entry.insert(0, self.contacto.get('nombre', ''))
        self.email_entry.insert(0, self.contacto.get('email', ''))

        if self.contacto.get('telefono'):
            self.telefono_entry.insert(0, self.contacto['telefono'])

        if self.contacto.get('empresa'):
            self.empresa_entry.insert(0, self.contacto['empresa'])

        if self.contacto.get('cargo'):
            self.cargo_entry.insert(0, self.contacto['cargo'])

        if self.contacto.get('categoria'):
            self.categoria_combo.set(self.contacto['categoria'])

        if self.contacto.get('notas'):
            self.notas_text.insert("1.0", self.contacto['notas'])

    def _validar_campos(self) -> bool:
        """Valida que los campos requeridos estén completos."""
        nombre = self.nombre_entry.get().strip()
        email = self.email_entry.get().strip()

        if not nombre:
            messagebox.showerror(
                "Error de validación",
                "El nombre es requerido",
                parent=self
            )
            self.nombre_entry.focus()
            return False

        if not email:
            messagebox.showerror(
                "Error de validación",
                "El email es requerido",
                parent=self
            )
            self.email_entry.focus()
            return False

        return True

    def _guardar(self):
        """Guarda el contacto en la base de datos."""

        # Validar campos
        if not self._validar_campos():
            return

        # Recopilar datos
        nombre = self.nombre_entry.get().strip()
        email = self.email_entry.get().strip()
        telefono = self.telefono_entry.get().strip() or None
        empresa = self.empresa_entry.get().strip() or None
        cargo = self.cargo_entry.get().strip() or None
        categoria = self.categoria_combo.get()
        notas = self.notas_text.get("1.0", "end-1c").strip() or None

        try:
            if self.es_edicion:
                # Actualizar contacto existente
                exito, mensaje = self.data_manager.actualizar_contacto(
                    self.contacto['id'],
                    nombre=nombre,
                    email=email,
                    telefono=telefono,
                    empresa=empresa,
                    cargo=cargo,
                    categoria=categoria,
                    notas=notas
                )
            else:
                # Agregar nuevo contacto
                exito, mensaje, _ = self.data_manager.agregar_contacto(
                    nombre=nombre,
                    email=email,
                    telefono=telefono,
                    empresa=empresa,
                    cargo=cargo,
                    categoria=categoria,
                    notas=notas
                )

            if exito:
                messagebox.showinfo("Éxito", mensaje, parent=self)

                # Llamar callback si existe
                if self.callback:
                    self.callback()

                self.destroy()
            else:
                messagebox.showerror("Error", mensaje, parent=self)

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Error inesperado al guardar: {str(e)}",
                parent=self
            )

    def _cancelar(self):
        """Cancela y cierra el formulario."""
        self.destroy()

