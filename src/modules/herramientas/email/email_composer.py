"""
Email Composer - Interfaz de composición de emails
===================================================

Ventana para redactar y enviar emails.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from typing import Optional, List, Dict, Tuple
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from src.modules.herramientas.email.email_data_manager import EmailDataManager
from src.modules.herramientas.email.email_sender import EmailSender


class EmailComposer(ctk.CTkToplevel):
    """Ventana de composición de emails."""

    def __init__(self, parent, destinatarios_preseleccionados: List[str] = None,
                 destinatarios_predefinidos: List[str] = None,
                 asunto_predefinido: str = None,
                 cuerpo_predefinido: str = None):
        """
        Inicializa el compositor de emails.

        Args:
            parent: Ventana padre
            destinatarios_preseleccionados: Lista de emails preseleccionados (deprecated)
            destinatarios_predefinidos: Lista de emails predefinidos
            asunto_predefinido: Asunto predefinido del email
            cuerpo_predefinido: Cuerpo predefinido del email
        """
        super().__init__(parent)

        self.data_manager = EmailDataManager()
        self.email_sender = EmailSender()
        self.adjuntos = []

        # Soportar ambos parámetros para compatibilidad
        self.destinatarios_preseleccionados = (destinatarios_predefinidos or
                                               destinatarios_preseleccionados or [])
        self.asunto_predefinido = asunto_predefinido
        self.cuerpo_predefinido = cuerpo_predefinido

        # Configurar ventana
        self.title("✉️ Redactar Email")
        self.geometry("900x750")

        # Centrar ventana
        self.transient(parent)

        self._crear_interfaz()

        # Cargar destinatarios preseleccionados
        if self.destinatarios_preseleccionados:
            self.para_entry.insert(0, ', '.join(self.destinatarios_preseleccionados))

        # Cargar asunto predefinido
        if self.asunto_predefinido:
            self.asunto_entry.insert(0, self.asunto_predefinido)

        # Cargar cuerpo predefinido
        if self.cuerpo_predefinido:
            self.cuerpo_text.insert("1.0", self.cuerpo_predefinido)

    def _crear_interfaz(self):
        """Crea la interfaz del compositor."""

        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # === HEADER ===
        header_frame = ctk.CTkFrame(main_frame)
        header_frame.pack(fill="x", pady=(0, 10))

        # Título
        titulo_label = ctk.CTkLabel(
            header_frame,
            text="✉️ Redactar Email",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo_label.pack(side="left", padx=10, pady=10)

        # Botón Enviar (destacado en el header)
        btn_enviar_header = ctk.CTkButton(
            header_frame,
            text="📤 Enviar Email",
            command=self._enviar_email,
            width=150,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#059669",
            hover_color="#047857"
        )
        btn_enviar_header.pack(side="right", padx=10, pady=10)

        # === CONTENIDO ===
        content_frame = ctk.CTkFrame(main_frame)
        content_frame.pack(fill="both", expand=True)

        # Scrollable frame para campos
        campos_scroll = ctk.CTkScrollableFrame(content_frame, height=580)
        campos_scroll.pack(fill="both", expand=True, padx=10, pady=10)

        # === SECCIÓN: DESTINATARIOS ===
        dest_frame = ctk.CTkFrame(campos_scroll, fg_color="transparent")
        dest_frame.pack(fill="x", pady=(0, 5))

        # Para
        para_label_frame = ctk.CTkFrame(dest_frame, fg_color="transparent")
        para_label_frame.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(
            para_label_frame,
            text="Para: *",
            anchor="w",
            width=80
        ).pack(side="left")

        btn_seleccionar_para = ctk.CTkButton(
            para_label_frame,
            text="📇 Seleccionar",
            command=lambda: self._abrir_selector_contactos('para'),
            width=120,
            height=25,
            font=ctk.CTkFont(size=11)
        )
        btn_seleccionar_para.pack(side="right")

        self.para_entry = ctk.CTkEntry(
            dest_frame,
            placeholder_text="email1@ejemplo.com, email2@ejemplo.com"
        )
        self.para_entry.pack(fill="x", pady=(0, 10))

        # CC
        cc_label_frame = ctk.CTkFrame(dest_frame, fg_color="transparent")
        cc_label_frame.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(
            cc_label_frame,
            text="CC:",
            anchor="w",
            width=80
        ).pack(side="left")

        btn_seleccionar_cc = ctk.CTkButton(
            cc_label_frame,
            text="📇 Seleccionar",
            command=lambda: self._abrir_selector_contactos('cc'),
            width=120,
            height=25,
            font=ctk.CTkFont(size=11)
        )
        btn_seleccionar_cc.pack(side="right")

        self.cc_entry = ctk.CTkEntry(
            dest_frame,
            placeholder_text="Opcional"
        )
        self.cc_entry.pack(fill="x", pady=(0, 10))

        # CCO
        cco_label_frame = ctk.CTkFrame(dest_frame, fg_color="transparent")
        cco_label_frame.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(
            cco_label_frame,
            text="CCO:",
            anchor="w",
            width=80
        ).pack(side="left")

        btn_seleccionar_cco = ctk.CTkButton(
            cco_label_frame,
            text="📇 Seleccionar",
            command=lambda: self._abrir_selector_contactos('cco'),
            width=120,
            height=25,
            font=ctk.CTkFont(size=11)
        )
        btn_seleccionar_cco.pack(side="right")

        self.cco_entry = ctk.CTkEntry(
            dest_frame,
            placeholder_text="Opcional (oculto para otros destinatarios)"
        )
        self.cco_entry.pack(fill="x", pady=(0, 10))

        # Separador
        ctk.CTkFrame(campos_scroll, height=2, fg_color="gray").pack(fill="x", pady=10)

        # === SECCIÓN: ASUNTO Y PLANTILLA ===
        asunto_frame = ctk.CTkFrame(campos_scroll, fg_color="transparent")
        asunto_frame.pack(fill="x", pady=(0, 5))

        # Asunto
        asunto_label_frame = ctk.CTkFrame(asunto_frame, fg_color="transparent")
        asunto_label_frame.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(
            asunto_label_frame,
            text="Asunto: *",
            anchor="w",
            width=80
        ).pack(side="left")

        # Selector de plantillas
        plantillas_label_frame = ctk.CTkFrame(asunto_label_frame, fg_color="transparent")
        plantillas_label_frame.pack(side="right")

        ctk.CTkLabel(
            plantillas_label_frame,
            text="Plantilla:",
            font=ctk.CTkFont(size=11)
        ).pack(side="left", padx=(0, 5))

        self.plantilla_combo = ctk.CTkComboBox(
            plantillas_label_frame,
            values=["Ninguna"],
            command=self._cargar_plantilla,
            width=200
        )
        self.plantilla_combo.pack(side="left")

        self.asunto_entry = ctk.CTkEntry(
            asunto_frame,
            placeholder_text="Ej: Reunión importante / Actualización del proyecto"
        )
        self.asunto_entry.pack(fill="x", pady=(0, 10))

        # === SECCIÓN: CUERPO DEL MENSAJE ===
        ctk.CTkLabel(
            campos_scroll,
            text="Mensaje: *",
            anchor="w"
        ).pack(fill="x", pady=(5, 5))

        # Opciones de formato
        formato_frame = ctk.CTkFrame(campos_scroll, fg_color="transparent")
        formato_frame.pack(fill="x", pady=(0, 5))

        self.html_var = ctk.BooleanVar(value=False)
        self.html_check = ctk.CTkCheckBox(
            formato_frame,
            text="Usar formato HTML",
            variable=self.html_var
        )
        self.html_check.pack(side="left")

        # Editor de texto
        self.cuerpo_text = ctk.CTkTextbox(
            campos_scroll,
            height=250,
            font=ctk.CTkFont(size=12)
        )
        self.cuerpo_text.pack(fill="both", expand=True, pady=(0, 10))

        # === SECCIÓN: ADJUNTOS ===
        adjuntos_label = ctk.CTkLabel(
            campos_scroll,
            text="📎 Archivos Adjuntos:",
            anchor="w",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        adjuntos_label.pack(fill="x", pady=(10, 5))

        adjuntos_control_frame = ctk.CTkFrame(campos_scroll, fg_color="transparent")
        adjuntos_control_frame.pack(fill="x", pady=(0, 5))

        btn_agregar_adjunto = ctk.CTkButton(
            adjuntos_control_frame,
            text="➕ Agregar Archivo",
            command=self._agregar_adjunto,
            width=150,
            height=30,
            fg_color="#0891b2",
            hover_color="#0e7490"
        )
        btn_agregar_adjunto.pack(side="left")

        # Lista de adjuntos
        self.adjuntos_frame = ctk.CTkFrame(campos_scroll)
        self.adjuntos_frame.pack(fill="x", pady=(5, 10))

        # Nota de campos requeridos
        ctk.CTkLabel(
            campos_scroll,
            text="* Campos requeridos",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack(anchor="w", pady=(5, 0))

        # === BARRA DE BOTONES ===
        botones_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        botones_frame.pack(fill="x", pady=(10, 0))

        # Botón Cancelar
        btn_cancelar = ctk.CTkButton(
            botones_frame,
            text="❌ Cancelar",
            command=self.destroy,
            width=120,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="gray",
            hover_color="#5a5a5a"
        )
        btn_cancelar.pack(side="left", padx=5)

        # Botón Enviar
        btn_enviar = ctk.CTkButton(
            botones_frame,
            text="📤 Enviar Email",
            command=self._enviar_email,
            width=150,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#059669",
            hover_color="#047857"
        )
        btn_enviar.pack(side="right", padx=5)

        # Cargar datos
        self._cargar_plantillas()

    def _cargar_plantillas(self):
        """Carga las plantillas disponibles."""
        plantillas = self.data_manager.obtener_plantillas()

        valores = ["Ninguna"] + [p['nombre'] for p in plantillas]
        self.plantilla_combo.configure(values=valores)
        self.plantilla_combo.set("Ninguna")

        # Guardar plantillas para uso posterior
        self.plantillas_dict = {p['nombre']: p for p in plantillas}

    def _cargar_plantilla(self, nombre_plantilla: str):
        """
        Carga una plantilla seleccionada.

        Args:
            nombre_plantilla: Nombre de la plantilla
        """
        if nombre_plantilla == "Ninguna":
            return

        plantilla = self.plantillas_dict.get(nombre_plantilla)
        if not plantilla:
            return

        # Cargar asunto
        self.asunto_entry.delete(0, "end")
        self.asunto_entry.insert(0, plantilla['asunto'])

        # Cargar cuerpo
        self.cuerpo_text.delete("1.0", "end")
        self.cuerpo_text.insert("1.0", plantilla['cuerpo'])

        messagebox.showinfo(
            "Plantilla Cargada",
            f"Plantilla '{nombre_plantilla}' cargada.\n\n"
            f"Recuerda reemplazar las variables si las hay (ej: {{{{nombre}}}}).",
            parent=self
        )

    def _abrir_selector_contactos(self, campo: str):
        """
        Abre un selector de contactos.

        Args:
            campo: 'para', 'cc' o 'cco'
        """
        SelectorContactos(self, self.data_manager, campo, self._agregar_destinatarios)

    def _agregar_destinatarios(self, campo: str, emails: List[str]):
        """
        Agrega destinatarios al campo correspondiente.

        Args:
            campo: 'para', 'cc' o 'cco'
            emails: Lista de emails a agregar
        """
        if campo == 'para':
            entry = self.para_entry
        elif campo == 'cc':
            entry = self.cc_entry
        else:
            entry = self.cco_entry

        # Obtener emails actuales
        actuales = entry.get().strip()

        # Agregar nuevos
        if actuales:
            nuevos = actuales + ', ' + ', '.join(emails)
        else:
            nuevos = ', '.join(emails)

        entry.delete(0, "end")
        entry.insert(0, nuevos)

    def _agregar_adjunto(self):
        """Abre diálogo para seleccionar archivo adjunto."""
        archivos = filedialog.askopenfilenames(
            title="Seleccionar archivos adjuntos",
            parent=self
        )

        for archivo in archivos:
            if archivo:
                self.adjuntos.append({
                    'ruta': archivo,
                    'nombre': Path(archivo).name
                })
                self._actualizar_lista_adjuntos()

    def _actualizar_lista_adjuntos(self):
        """Actualiza la lista visual de adjuntos."""
        # Limpiar lista
        for widget in self.adjuntos_frame.winfo_children():
            widget.destroy()

        if not self.adjuntos:
            ctk.CTkLabel(
                self.adjuntos_frame,
                text="Sin archivos adjuntos",
                text_color="gray"
            ).pack(pady=5)
            return

        # Mostrar adjuntos
        for i, adjunto in enumerate(self.adjuntos):
            adjunto_frame = ctk.CTkFrame(self.adjuntos_frame)
            adjunto_frame.pack(fill="x", pady=2)

            # Icono y nombre
            ctk.CTkLabel(
                adjunto_frame,
                text=f"📎 {adjunto['nombre']}",
                anchor="w"
            ).pack(side="left", padx=5, fill="x", expand=True)

            # Tamaño
            try:
                tamano = Path(adjunto['ruta']).stat().st_size
                tamano_mb = tamano / 1024 / 1024
                if tamano_mb < 1:
                    tamano_texto = f"{tamano / 1024:.1f} KB"
                else:
                    tamano_texto = f"{tamano_mb:.2f} MB"

                ctk.CTkLabel(
                    adjunto_frame,
                    text=tamano_texto,
                    text_color="gray"
                ).pack(side="left", padx=5)
            except:
                pass

            # Botón eliminar
            btn_eliminar = ctk.CTkButton(
                adjunto_frame,
                text="🗑️",
                command=lambda idx=i: self._eliminar_adjunto(idx),
                width=30,
                height=25,
                fg_color="#e74c3c",
                hover_color="#c0392b"
            )
            btn_eliminar.pack(side="right", padx=5)

    def _eliminar_adjunto(self, indice: int):
        """
        Elimina un adjunto de la lista.

        Args:
            indice: Índice del adjunto a eliminar
        """
        if 0 <= indice < len(self.adjuntos):
            del self.adjuntos[indice]
            self._actualizar_lista_adjuntos()

    def _validar_campos(self) -> Tuple[bool, str]:
        """
        Valida que los campos requeridos estén completos.

        Returns:
            Tupla (válido, mensaje_error)
        """
        # Para
        para = self.para_entry.get().strip()
        if not para:
            return False, "Debes especificar al menos un destinatario en 'Para'"

        # Asunto
        asunto = self.asunto_entry.get().strip()
        if not asunto:
            return False, "El asunto es requerido"

        # Cuerpo
        cuerpo = self.cuerpo_text.get("1.0", "end-1c").strip()
        if not cuerpo:
            return False, "El mensaje no puede estar vacío"

        return True, ""

    def _parsear_emails(self, texto: str) -> List[str]:
        """
        Parsea una cadena de emails separados por comas.

        Args:
            texto: String con emails

        Returns:
            Lista de emails
        """
        if not texto:
            return []

        emails = [e.strip() for e in texto.split(',')]
        return [e for e in emails if e]

    def _enviar_email(self):
        """Envía el email."""

        # Validar
        valido, error = self._validar_campos()
        if not valido:
            messagebox.showerror("Error de Validación", error, parent=self)
            return

        # Confirmar envío
        destinatarios = self._parsear_emails(self.para_entry.get())
        cc = self._parsear_emails(self.cc_entry.get())
        cco = self._parsear_emails(self.cco_entry.get())

        total_dest = len(destinatarios) + len(cc) + len(cco)

        respuesta = messagebox.askyesno(
            "Confirmar Envío",
            f"¿Enviar email a {total_dest} destinatario(s)?\n\n"
            f"Para: {len(destinatarios)}\n"
            f"CC: {len(cc)}\n"
            f"CCO: {len(cco)}\n"
            f"Adjuntos: {len(self.adjuntos)}",
            parent=self
        )

        if not respuesta:
            return

        # Recopilar datos
        asunto = self.asunto_entry.get().strip()
        cuerpo = self.cuerpo_text.get("1.0", "end-1c").strip()
        usar_html = self.html_var.get()

        # Crear ventana de progreso
        progress = self._crear_ventana_progreso()

        try:
            # Enviar
            exito, mensaje = self.email_sender.enviar_email(
                destinatarios=destinatarios,
                asunto=asunto,
                cuerpo=cuerpo,
                cc=cc if cc else None,
                cco=cco if cco else None,
                adjuntos=self.adjuntos if self.adjuntos else None,
                usar_html=usar_html
            )

            progress.destroy()

            if exito:
                messagebox.showinfo(
                    "✅ Email Enviado",
                    mensaje,
                    parent=self
                )
                self.destroy()
            else:
                messagebox.showerror(
                    "❌ Error al Enviar",
                    mensaje,
                    parent=self
                )

        except Exception as e:
            progress.destroy()
            messagebox.showerror(
                "❌ Error",
                f"Error inesperado al enviar email:\n\n{str(e)}",
                parent=self
            )

    def _crear_ventana_progreso(self):
        """Crea una ventana de progreso mientras se envía el email."""
        progress = ctk.CTkToplevel(self)
        progress.title("Enviando...")
        progress.geometry("400x150")
        progress.transient(self)
        progress.grab_set()

        progress_frame = ctk.CTkFrame(progress)
        progress_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            progress_frame,
            text="📤 Enviando email...",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=20)

        ctk.CTkLabel(
            progress_frame,
            text="Por favor espera...",
            font=ctk.CTkFont(size=12)
        ).pack(pady=10)

        progress.update()

        return progress


class SelectorContactos(ctk.CTkToplevel):
    """Ventana para seleccionar contactos de la libreta."""

    def __init__(self, parent, data_manager, campo: str, callback):
        """
        Inicializa el selector de contactos.

        Args:
            parent: Ventana padre
            data_manager: Instancia de EmailDataManager
            campo: 'para', 'cc' o 'cco'
            callback: Función a llamar con los emails seleccionados
        """
        super().__init__(parent)

        self.data_manager = data_manager
        self.campo = campo
        self.callback = callback
        self.seleccionados = []

        # Configurar ventana
        titulo_campo = {"para": "Para", "cc": "CC", "cco": "CCO"}[campo]
        self.title(f"Seleccionar Contactos ({titulo_campo})")
        self.geometry("700x500")

        # Centrar ventana
        self.transient(parent)
        self.grab_set()

        self._crear_interfaz()
        self._cargar_contactos()

    def _crear_interfaz(self):
        """Crea la interfaz del selector."""

        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Título
        ctk.CTkLabel(
            main_frame,
            text="📇 Seleccionar Contactos",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(0, 10))

        # Búsqueda
        search_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 10))

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Buscar..."
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self._buscar())

        btn_buscar = ctk.CTkButton(
            search_frame,
            text="Buscar",
            command=self._buscar,
            width=100
        )
        btn_buscar.pack(side="left")

        # Lista de contactos
        self.contactos_scroll = ctk.CTkScrollableFrame(main_frame)
        self.contactos_scroll.pack(fill="both", expand=True, pady=(0, 10))

        # Botones
        botones_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        botones_frame.pack(fill="x")

        btn_cancelar = ctk.CTkButton(
            botones_frame,
            text="Cancelar",
            command=self.destroy,
            width=100,
            fg_color="gray",
            hover_color="#5a5a5a"
        )
        btn_cancelar.pack(side="left", padx=5)

        btn_agregar = ctk.CTkButton(
            botones_frame,
            text="✅ Agregar Seleccionados",
            command=self._agregar_seleccionados,
            width=180,
            fg_color="#059669",
            hover_color="#047857"
        )
        btn_agregar.pack(side="right", padx=5)

    def _cargar_contactos(self, contactos=None):
        """Carga los contactos en la lista."""
        # Limpiar lista
        for widget in self.contactos_scroll.winfo_children():
            widget.destroy()

        # Obtener contactos
        if contactos is None:
            contactos = self.data_manager.obtener_todos_contactos()

        if not contactos:
            ctk.CTkLabel(
                self.contactos_scroll,
                text="No hay contactos disponibles",
                text_color="gray"
            ).pack(pady=20)
            return

        # Mostrar contactos
        for contacto in contactos:
            contacto_frame = ctk.CTkFrame(self.contactos_scroll)
            contacto_frame.pack(fill="x", pady=2)

            # Checkbox
            var = ctk.BooleanVar()
            check = ctk.CTkCheckBox(
                contacto_frame,
                text="",
                variable=var,
                command=lambda c=contacto, v=var: self._toggle_contacto(c, v)
            )
            check.pack(side="left", padx=5)

            # Nombre y email
            info_label = ctk.CTkLabel(
                contacto_frame,
                text=f"{contacto['nombre']} <{contacto['email']}>",
                anchor="w"
            )
            info_label.pack(side="left", fill="x", expand=True, padx=5)

    def _toggle_contacto(self, contacto, var):
        """Agrega o quita un contacto de la selección."""
        if var.get():
            if contacto['email'] not in self.seleccionados:
                self.seleccionados.append(contacto['email'])
        else:
            if contacto['email'] in self.seleccionados:
                self.seleccionados.remove(contacto['email'])

    def _buscar(self):
        """Busca contactos según el término."""
        termino = self.search_entry.get().strip()

        if termino:
            contactos = self.data_manager.buscar_contactos(termino)
        else:
            contactos = self.data_manager.obtener_todos_contactos()

        self._cargar_contactos(contactos)

    def _agregar_seleccionados(self):
        """Agrega los contactos seleccionados."""
        if not self.seleccionados:
            messagebox.showwarning(
                "Sin Selección",
                "No has seleccionado ningún contacto",
                parent=self
            )
            return

        self.callback(self.campo, self.seleccionados)
        self.destroy()

