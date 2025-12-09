"""
👥 Módulo de Personal - MiCurro v2.0
==================================

Gestión completa de empleados con CRUD, búsqueda avanzada y exportación.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import sqlite3
from datetime import datetime, date
import re
from pathlib import Path
from PIL import Image, ImageTk
import shutil
import os
from src.utils.paths import get_user_data_path

class PersonalModule:
    """Módulo de gestión de personal."""
    
    def __init__(self, parent_frame, db_manager, logger):
        """Inicializa el módulo de personal."""
        self.parent_frame = parent_frame
        self.db_manager = db_manager
        self.logger = logger
        self.current_employee = None
        self.current_photo_path = None
        
        # Crear directorio de fotos si no existe
        self.photos_dir = get_user_data_path("imagenes/perfiles")
        self.photos_dir.mkdir(parents=True, exist_ok=True)
        
        # Limpiar frame padre
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        self.create_interface()
        self.load_employees()
        
        self.logger.info("👥 Módulo de Personal inicializado")
    
    def format_date_for_display(self, db_date):
        """Convierte fecha de BD (yyyy-mm-dd) a formato visualización (dd-mm-yyyy)."""
        if not db_date:
            return ""
        try:
            date_obj = datetime.strptime(db_date, '%Y-%m-%d')
            return date_obj.strftime('%d-%m-%Y')
        except ValueError:
            return db_date  # Devolver original si no se puede convertir
    
    def format_date_for_db(self, display_date):
        """Convierte fecha de visualización (dd-mm-yyyy) a formato BD (yyyy-mm-dd)."""
        if not display_date:
            return None
        try:
            date_obj = datetime.strptime(display_date, '%d-%m-%Y')
            return date_obj.strftime('%Y-%m-%d')
        except ValueError:
            return None  # Devolver None si no se puede convertir
    
    def create_interface(self):
        """Crea la interfaz del módulo de personal."""
        # Header del módulo
        self.create_header()
        
        # Contenido principal
        main_content = ctk.CTkFrame(self.parent_frame, fg_color="transparent")
        main_content.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Panel izquierdo - Lista de empleados
        self.create_employee_list_panel(main_content)
        
        # Panel derecho - Formulario de empleado
        self.create_employee_form_panel(main_content)
    
    def create_header(self):
        """Crea el header del módulo."""
        header_frame = ctk.CTkFrame(self.parent_frame, height=80, corner_radius=15)
        header_frame.pack(fill="x", padx=20, pady=20)
        header_frame.pack_propagate(False)
        
        # Título con icono
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left", fill="y", padx=20, pady=15)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="👥 Gestión de Personal",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(anchor="w")
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Administra empleados, departamentos y información laboral",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        )
        subtitle_label.pack(anchor="w")
        
        # Botones de acción
        actions_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        actions_frame.pack(side="right", fill="y", padx=20, pady=15)
        
        # Botón nuevo empleado
        new_btn = ctk.CTkButton(
            actions_frame,
            text="➕ Nuevo Empleado",
            command=self.new_employee,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#2E8B57",
            hover_color="#228B22"
        )
        new_btn.pack(side="right", padx=(10, 0))
        
        # Botón importar
        import_btn = ctk.CTkButton(
            actions_frame,
            text="📥 Importar CSV",
            command=self.import_employees,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#9b59b6",
            hover_color="#8e44ad"
        )
        import_btn.pack(side="right", padx=(10, 0))

        # Botón exportar
        export_btn = ctk.CTkButton(
            actions_frame,
            text="📊 Exportar CSV",
            command=self.export_employees,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#4169E1",
            hover_color="#0000CD"
        )
        export_btn.pack(side="right", padx=(10, 0))
        
        # Botón estadísticas
        stats_btn = ctk.CTkButton(
            actions_frame,
            text="📈 Estadísticas",
            command=self.show_statistics,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#FF6347",
            hover_color="#FF4500"
        )
        stats_btn.pack(side="right")
    
    def create_employee_list_panel(self, parent):
        """Crea el panel de lista de empleados."""
        list_frame = ctk.CTkFrame(parent, width=400)
        list_frame.pack(side="left", fill="y", padx=(0, 10))
        list_frame.pack_propagate(False)
        
        # Header de la lista
        list_header = ctk.CTkFrame(list_frame, height=50, corner_radius=10)
        list_header.pack(fill="x", padx=10, pady=10)
        list_header.pack_propagate(False)
        
        # Título de la lista
        list_title = ctk.CTkLabel(
            list_header,
            text="📋 Lista de Empleados",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        list_title.pack(side="left", padx=15, pady=15)
        
        # Contador de empleados
        self.employee_count_label = ctk.CTkLabel(
            list_header,
            text="(0)",
            font=ctk.CTkFont(size=14),
            text_color="gray60"
        )
        self.employee_count_label.pack(side="right", padx=15, pady=15)
        
        # Barra de búsqueda
        search_frame = ctk.CTkFrame(list_frame, fg_color="transparent")
        search_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Buscar empleado...",
            height=35,
            font=ctk.CTkFont(size=12)
        )
        self.search_entry.pack(fill="x", padx=(0, 5), side="left", expand=True)
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
        # Botón limpiar búsqueda
        clear_btn = ctk.CTkButton(
            search_frame,
            text="❌",
            width=35,
            height=35,
            command=self.clear_search,
            fg_color="gray30",
            hover_color="gray40"
        )
        clear_btn.pack(side="right")
        
        # Lista scrollable de empleados
        self.employee_list = ctk.CTkScrollableFrame(list_frame)
        self.employee_list.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    
    def create_employee_form_panel(self, parent):
        """Crea el panel del formulario de empleado."""
        form_frame = ctk.CTkFrame(parent)
        form_frame.pack(side="right", fill="both", expand=True)
        
        # Header del formulario
        form_header = ctk.CTkFrame(form_frame, height=50, corner_radius=10)
        form_header.pack(fill="x", padx=15, pady=15)
        form_header.pack_propagate(False)
        
        self.form_title_label = ctk.CTkLabel(
            form_header,
            text="📝 Información del Empleado",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.form_title_label.pack(side="left", padx=15, pady=15)
        
        # Botones del formulario
        form_buttons_frame = ctk.CTkFrame(form_header, fg_color="transparent")
        form_buttons_frame.pack(side="right", padx=15, pady=10)
        
        self.save_btn = ctk.CTkButton(
            form_buttons_frame,
            text="💾 Guardar",
            command=self.save_employee,
            height=30,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#2E8B57",
            hover_color="#228B22"
        )
        self.save_btn.pack(side="right", padx=(5, 0))
        
        self.cancel_btn = ctk.CTkButton(
            form_buttons_frame,
            text="❌ Cancelar",
            command=self.cancel_edit,
            height=30,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="gray40",
            hover_color="gray50"
        )
        self.cancel_btn.pack(side="right")
        
        # Formulario scrollable
        self.form_scroll = ctk.CTkScrollableFrame(form_frame)
        self.form_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        self.create_form_fields()
    
    def create_form_fields(self):
        """Crea los campos del formulario."""
        # Frame para foto de perfil (arriba centrado)
        photo_frame = ctk.CTkFrame(self.form_scroll, fg_color="transparent")
        photo_frame.pack(fill="x", pady=(10, 20))
        
        # Contenedor centrado para la foto
        photo_container = ctk.CTkFrame(photo_frame, fg_color="transparent")
        photo_container.pack()
        
        # Frame para la imagen
        self.photo_display_frame = ctk.CTkFrame(
            photo_container, 
            width=150, 
            height=150, 
            corner_radius=75,
            fg_color="gray30"
        )
        self.photo_display_frame.pack()
        self.photo_display_frame.pack_propagate(False)
        
        # Label para mostrar la foto
        self.photo_label = ctk.CTkLabel(
            self.photo_display_frame,
            text="👤",
            font=ctk.CTkFont(size=60),
            text_color="gray50"
        )
        self.photo_label.pack(expand=True)
        
        # Botones de foto
        photo_buttons = ctk.CTkFrame(photo_container, fg_color="transparent")
        photo_buttons.pack(pady=(10, 0))
        
        self.upload_photo_btn = ctk.CTkButton(
            photo_buttons,
            text="📷 Subir Foto",
            command=self.upload_photo,
            width=120,
            height=30,
            font=ctk.CTkFont(size=10),
            fg_color="#3b82f6",
            hover_color="#2563eb"
        )
        self.upload_photo_btn.pack(side="left", padx=2)
        
        self.remove_photo_btn = ctk.CTkButton(
            photo_buttons,
            text="🗑️ Quitar",
            command=self.remove_photo,
            width=100,
            height=30,
            font=ctk.CTkFont(size=10),
            fg_color="gray40",
            hover_color="gray50"
        )
        self.remove_photo_btn.pack(side="left", padx=2)
        
        # Frame para organizar campos en columnas
        fields_frame = ctk.CTkFrame(self.form_scroll, fg_color="transparent")
        fields_frame.pack(fill="x", pady=10)
        
        # Columna izquierda
        left_column = ctk.CTkFrame(fields_frame, fg_color="transparent")
        left_column.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Columna derecha
        right_column = ctk.CTkFrame(fields_frame, fg_color="transparent")
        right_column.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # Campos de la columna izquierda
        self.create_field_group(left_column, "👤 Información Personal")
        
        self.nombre_entry = self.create_field(left_column, "Nombre:", "Nombre del empleado")
        self.apellidos_entry = self.create_field(left_column, "Apellidos:", "Apellidos del empleado")
        self.email_entry = self.create_field(left_column, "Email:", "correo@empresa.com")
        self.telefono_entry = self.create_field(left_column, "Teléfono:", "+34 123 456 789")
        
        # Campos de la columna derecha
        self.create_field_group(right_column, "🏢 Información Laboral")
        
        # Empresa (ComboBox)
        empresa_label = ctk.CTkLabel(right_column, text="Empresa:", font=ctk.CTkFont(size=12))
        empresa_label.pack(anchor="w", pady=(10, 2))
        self.empresa_combobox = ctk.CTkComboBox(
            right_column,
            values=["NMPC", "STARTPEOPLE"],
            font=ctk.CTkFont(size=12),
            state="readonly"
        )
        self.empresa_combobox.set("NMPC")
        self.empresa_combobox.pack(fill="x", pady=(0, 10))
        
        # Departamento (ComboBox)
        departamento_label = ctk.CTkLabel(right_column, text="Departamento:", font=ctk.CTkFont(size=12))
        departamento_label.pack(anchor="w", pady=(0, 2))
        self.departamento_combobox = ctk.CTkComboBox(
            right_column,
            values=["LP", "MP", "RV", "SC", "SK", "RT", "LF", "WW", "RCY"],
            font=ctk.CTkFont(size=12),
            state="readonly"
        )
        self.departamento_combobox.set("")
        self.departamento_combobox.pack(fill="x", pady=(0, 10))
        
        self.puesto_entry = self.create_field(right_column, "Puesto:", "Puesto de trabajo")
        
        # Fechas
        self.fecha_alta_entry = self.create_field(right_column, "Fecha Alta:", "dd-mm-yyyy")
        self.fecha_baja_entry = self.create_field(right_column, "Fecha Baja:", "dd-mm-yyyy (opcional)")
        
        # Estado activo
        self.activo_var = ctk.BooleanVar(value=True)
        self.activo_checkbox = ctk.CTkCheckBox(
            right_column,
            text="✅ Empleado Activo",
            variable=self.activo_var,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.activo_checkbox.pack(anchor="w", pady=(10, 5))
        
        # Notas (campo completo)
        self.create_field_group(fields_frame, "📝 Notas Adicionales", full_width=True)
        
        self.notas_textbox = ctk.CTkTextbox(
            fields_frame,
            height=100,
            font=ctk.CTkFont(size=11)
        )
        self.notas_textbox.pack(fill="x", pady=(5, 10))
        
        # Inicialmente deshabilitar campos
        self.toggle_form_fields(False)
    
    def create_field_group(self, parent, title, full_width=False):
        """Crea un grupo de campos con título."""
        if full_width:
            group_frame = ctk.CTkFrame(parent, fg_color="transparent")
            group_frame.pack(fill="x", pady=(20, 5))
        else:
            group_frame = parent
        
        title_label = ctk.CTkLabel(
            group_frame,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#4A90E2"
        )
        title_label.pack(anchor="w", pady=(10, 5))
        
        # Línea separadora
        separator = ctk.CTkFrame(group_frame, height=2, fg_color="gray30")
        separator.pack(fill="x", pady=(0, 10))
    
    def create_field(self, parent, label, placeholder):
        """Crea un campo de entrada con etiqueta."""
        field_frame = ctk.CTkFrame(parent, fg_color="transparent")
        field_frame.pack(fill="x", pady=2)
        
        label_widget = ctk.CTkLabel(
            field_frame,
            text=label,
            font=ctk.CTkFont(size=11, weight="bold"),
            width=100,
            anchor="w"
        )
        label_widget.pack(anchor="w", pady=(5, 2))
        
        entry = ctk.CTkEntry(
            field_frame,
            placeholder_text=placeholder,
            height=30,
            font=ctk.CTkFont(size=11)
        )
        entry.pack(fill="x", pady=(0, 8))
        
        return entry
    
    def load_employees(self):
        """Carga la lista de empleados desde la base de datos."""
        try:
            # Intentar cargar con columna empresa, si falla usar sin ella
            try:
                employees = self.db_manager.execute_query(
                    """SELECT id, nombre, apellidos, departamento, puesto, activo, empresa 
                       FROM personal 
                       ORDER BY apellidos, nombre"""
                )
            except Exception as e:
                if "no such column: empresa" in str(e):
                    # Cargar sin columna empresa (para BD antiguas)
                    employees = self.db_manager.execute_query(
                        """SELECT id, nombre, apellidos, departamento, puesto, activo, '' as empresa 
                           FROM personal 
                           ORDER BY apellidos, nombre"""
                    )
                else:
                    raise

            # Limpiar lista actual
            for widget in self.employee_list.winfo_children():
                widget.destroy()
            
            # Agregar empleados a la lista
            for employee in employees:
                self.create_employee_card(employee)
            
            # Actualizar contador
            self.employee_count_label.configure(text=f"({len(employees)})")
            
            self.logger.info(f"📋 {len(employees)} empleados cargados")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando empleados: {e}")
            messagebox.showerror("Error", f"Error cargando empleados: {e}")
    
    def create_employee_card(self, employee):
        """Crea una tarjeta para un empleado en la lista."""
        card = ctk.CTkFrame(self.employee_list, height=70, corner_radius=8)
        card.pack(fill="x", pady=2)
        card.pack_propagate(False)
        
        # Indicador de estado (índice 5 es activo)
        status_color = "#2ECC71" if employee[5] else "#E74C3C"
        status_indicator = ctk.CTkFrame(card, width=4, fg_color=status_color)
        status_indicator.pack(side="left", fill="y", padx=(5, 10))
        
        # Información del empleado
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, pady=10)
        
        # Nombre completo
        name_label = ctk.CTkLabel(
            info_frame,
            text=f"{employee[1]} {employee[2]}",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        name_label.pack(anchor="w")
        
        # Empresa (índice 6), Departamento (índice 3) y puesto (índice 4)
        empresa = employee[6] if len(employee) > 6 and employee[6] else 'NMPC'
        departamento = employee[3] if employee[3] else 'Sin departamento'
        puesto = employee[4] if employee[4] else 'Sin puesto'
        details_text = f"{empresa} • {departamento} • {puesto}"
        details_label = ctk.CTkLabel(
            info_frame,
            text=details_text,
            font=ctk.CTkFont(size=10),
            text_color="gray60",
            anchor="w"
        )
        details_label.pack(anchor="w")
        
        # Estado (índice 5)
        status_text = "🟢 Activo" if employee[5] else "🔴 Inactivo"
        status_label = ctk.CTkLabel(
            info_frame,
            text=status_text,
            font=ctk.CTkFont(size=9),
            text_color=status_color,
            anchor="w"
        )
        status_label.pack(anchor="w")
        
        # Botones de acción
        actions_frame = ctk.CTkFrame(card, fg_color="transparent", width=90)
        actions_frame.pack(side="right", fill="y", padx=5)
        actions_frame.pack_propagate(False)
        
        # Botón enviar email
        email_btn = ctk.CTkButton(
            actions_frame,
            text="📧",
            width=25,
            height=25,
            command=lambda: self.send_email_to_employee(employee[0]),
            fg_color="#0891b2",
            hover_color="#0e7490"
        )
        email_btn.pack(pady=(5, 2))

        # Botón editar
        edit_btn = ctk.CTkButton(
            actions_frame,
            text="✏️",
            width=25,
            height=25,
            command=lambda: self.edit_employee(employee[0]),
            fg_color="#3498DB",
            hover_color="#2980B9"
        )
        edit_btn.pack(pady=2)

        # Botón eliminar
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            width=25,
            height=25,
            command=lambda: self.delete_employee(employee[0], f"{employee[1]} {employee[2]}"),
            fg_color="#E74C3C",
            hover_color="#C0392B"
        )
        delete_btn.pack(pady=2)
    
    def on_search(self, event=None):
        """Maneja la búsqueda de empleados."""
        search_term = self.search_entry.get().lower()
        
        if not search_term:
            self.load_employees()
            return
        
        try:
            # Buscar empleados que coincidan (con manejo de columna empresa)
            try:
                employees = self.db_manager.execute_query(
                    """SELECT id, nombre, apellidos, departamento, puesto, activo, empresa 
                       FROM personal 
                       WHERE LOWER(nombre) LIKE ?
                          OR LOWER(apellidos) LIKE ?
                          OR LOWER(departamento) LIKE ?
                          OR LOWER(puesto) LIKE ?
                          OR LOWER(empresa) LIKE ?
                       ORDER BY apellidos, nombre""",
                    (search_term, search_term, search_term, search_term, search_term)
                )
            except Exception as e:
                if "no such column: empresa" in str(e):
                    employees = self.db_manager.execute_query(
                        """SELECT id, nombre, apellidos, departamento, puesto, activo, '' as empresa 
                           FROM personal 
                           WHERE LOWER(nombre) LIKE ?
                              OR LOWER(apellidos) LIKE ?
                              OR LOWER(departamento) LIKE ?
                              OR LOWER(puesto) LIKE ?
                           ORDER BY apellidos, nombre""",
                        (search_term, search_term, search_term, search_term)
                    )
                else:
                    raise

            # Limpiar y mostrar resultados
            for widget in self.employee_list.winfo_children():
                widget.destroy()
            
            for employee in employees:
                self.create_employee_card(employee)
            
            self.employee_count_label.configure(text=f"({len(employees)})")
            
        except Exception as e:
            self.logger.error(f"❌ Error en búsqueda: {e}")
    
    def clear_search(self):
        """Limpia la búsqueda."""
        self.search_entry.delete(0, 'end')
        self.load_employees()
    
    def new_employee(self):
        """Prepara el formulario para un nuevo empleado."""
        self.current_employee = None
        self.clear_form()
        self.toggle_form_fields(True)
        self.form_title_label.configure(text="➕ Nuevo Empleado")
        self.logger.info("📝 Preparando formulario para nuevo empleado")
    
    def edit_employee(self, employee_id):
        """Carga un empleado para edición."""
        try:
            employee = self.db_manager.execute_query(
                "SELECT * FROM personal WHERE id = ?",
                (employee_id,)
            )
            
            if employee:
                self.current_employee = employee[0]
                self.load_employee_to_form(employee[0])
                self.toggle_form_fields(True)
                self.form_title_label.configure(text=f"✏️ Editando: {employee[0][1]} {employee[0][2]}")
                self.logger.info(f"📝 Editando empleado ID: {employee_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando empleado: {e}")
            messagebox.showerror("Error", f"Error cargando empleado: {e}")
    
    def load_employee_to_form(self, employee):
        """Carga los datos de un empleado en el formulario."""
        self.nombre_entry.delete(0, 'end')
        self.nombre_entry.insert(0, employee[1] or "")
        
        self.apellidos_entry.delete(0, 'end')
        self.apellidos_entry.insert(0, employee[2] or "")
        
        self.email_entry.delete(0, 'end')
        self.email_entry.insert(0, employee[3] or "")
        
        self.telefono_entry.delete(0, 'end')
        self.telefono_entry.insert(0, employee[4] or "")
        
        # Departamento (índice 5)
        if employee[5]:
            self.departamento_combobox.set(employee[5])
        else:
            self.departamento_combobox.set("")
        
        self.puesto_entry.delete(0, 'end')
        self.puesto_entry.insert(0, employee[6] or "")
        
        self.fecha_alta_entry.delete(0, 'end')
        self.fecha_alta_entry.insert(0, employee[7] or "")
        
        self.fecha_baja_entry.delete(0, 'end')
        self.fecha_baja_entry.insert(0, employee[8] or "")
        
        self.activo_var.set(bool(employee[9]))
        
        self.notas_textbox.delete("1.0", 'end')
        self.notas_textbox.insert("1.0", employee[10] or "")
        
        # Empresa (índice 14)
        if len(employee) > 14 and employee[14]:
            self.empresa_combobox.set(employee[14])
        else:
            self.empresa_combobox.set("NMPC")
        
        # Foto de perfil (índice 15)
        if len(employee) > 15:
            self.load_employee_photo(employee[15])
        else:
            self.load_employee_photo(None)
    
    def clear_form(self):
        """Limpia todos los campos del formulario."""
        self.nombre_entry.delete(0, 'end')
        self.apellidos_entry.delete(0, 'end')
        self.email_entry.delete(0, 'end')
        self.telefono_entry.delete(0, 'end')
        self.empresa_combobox.set("NMPC")
        self.departamento_combobox.set("")
        self.puesto_entry.delete(0, 'end')
        self.fecha_alta_entry.delete(0, 'end')
        self.fecha_baja_entry.delete(0, 'end')
        self.activo_var.set(True)
        self.notas_textbox.delete("1.0", 'end')
        self.remove_photo()
    
    def toggle_form_fields(self, enabled):
        """Habilita o deshabilita los campos del formulario."""
        state = "normal" if enabled else "disabled"
        
        self.nombre_entry.configure(state=state)
        self.apellidos_entry.configure(state=state)
        self.email_entry.configure(state=state)
        self.telefono_entry.configure(state=state)
        combo_state = "readonly" if enabled else "disabled"
        self.empresa_combobox.configure(state=combo_state)
        self.departamento_combobox.configure(state=combo_state)
        self.puesto_entry.configure(state=state)
        self.fecha_alta_entry.configure(state=state)
        self.fecha_baja_entry.configure(state=state)
        self.activo_checkbox.configure(state=state)
        self.notas_textbox.configure(state=state)
        
        # Botones
        button_state = "normal" if enabled else "disabled"
        self.save_btn.configure(state=button_state)
        self.cancel_btn.configure(state=button_state)
        self.upload_photo_btn.configure(state=button_state)
        self.remove_photo_btn.configure(state=button_state)
    
    def validate_form(self):
        """Valida los datos del formulario."""
        errors = []
        
        # Campos obligatorios
        if not self.nombre_entry.get().strip():
            errors.append("• El nombre es obligatorio")
        
        if not self.apellidos_entry.get().strip():
            errors.append("• Los apellidos son obligatorios")
        
        # Validar email
        email = self.email_entry.get().strip()
        if email:
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                errors.append("• El formato del email no es válido")
        
        # Validar fechas
        fecha_alta = self.fecha_alta_entry.get().strip()
        if fecha_alta:
            try:
                datetime.strptime(fecha_alta, '%d-%m-%Y')
            except ValueError:
                errors.append("• La fecha de alta debe tener formato dd-mm-yyyy")
        
        fecha_baja = self.fecha_baja_entry.get().strip()
        if fecha_baja:
            try:
                datetime.strptime(fecha_baja, '%d-%m-%Y')
            except ValueError:
                errors.append("• La fecha de baja debe tener formato dd-mm-yyyy")
        
        return errors
    
    def save_employee(self):
        """Guarda o actualiza un empleado."""
        # Validar formulario
        errors = self.validate_form()
        if errors:
            messagebox.showerror("Errores de validación", "\n".join(errors))
            return
        
        try:
            # Preparar datos
            data = {
                'nombre': self.nombre_entry.get().strip(),
                'apellidos': self.apellidos_entry.get().strip(),
                'email': self.email_entry.get().strip() or None,
                'telefono': self.telefono_entry.get().strip() or None,
                'empresa': self.empresa_combobox.get() or 'NMPC',
                'departamento': self.departamento_combobox.get() or None,
                'puesto': self.puesto_entry.get().strip() or None,
                'fecha_alta': self.fecha_alta_entry.get().strip() or None,
                'fecha_baja': self.fecha_baja_entry.get().strip() or None,
                'activo': self.activo_var.get(),
                'notas': self.notas_textbox.get("1.0", 'end').strip() or None
            }
            
            if self.current_employee:
                # Actualizar empleado existente
                employee_id = self.current_employee[0]
                
                # Guardar foto si hay una nueva
                foto_path = self.save_employee_photo(employee_id)
                if foto_path:
                    data['foto_perfil'] = foto_path
                elif self.current_photo_path:
                    data['foto_perfil'] = self.current_photo_path
                else:
                    data['foto_perfil'] = None
                
                # Intentar con empresa, si falla actualizar sin ella
                try:
                    self.db_manager.execute_query(
                        """UPDATE personal SET 
                           nombre=?, apellidos=?, email=?, telefono=?, empresa=?, departamento=?, 
                           puesto=?, fecha_alta=?, fecha_baja=?, activo=?, notas=?, foto_perfil=?,
                           updated_at=CURRENT_TIMESTAMP
                           WHERE id=?""",
                        (data['nombre'], data['apellidos'], data['email'], data['telefono'],
                         data['empresa'], data['departamento'], data['puesto'], data['fecha_alta'],
                         data['fecha_baja'], data['activo'], data['notas'], data['foto_perfil'], employee_id),
                        fetch=False
                    )
                except Exception as e:
                    if "no such column: empresa" in str(e):
                        # Actualizar sin empresa
                        self.db_manager.execute_query(
                            """UPDATE personal SET 
                               nombre=?, apellidos=?, email=?, telefono=?, departamento=?, 
                               puesto=?, fecha_alta=?, fecha_baja=?, activo=?, notas=?, foto_perfil=?,
                               updated_at=CURRENT_TIMESTAMP
                               WHERE id=?""",
                            (data['nombre'], data['apellidos'], data['email'], data['telefono'],
                             data['departamento'], data['puesto'], data['fecha_alta'],
                             data['fecha_baja'], data['activo'], data['notas'], data['foto_perfil'], employee_id),
                            fetch=False
                        )
                    else:
                        raise

                self.logger.info(f"✅ Empleado actualizado: {data['nombre']} {data['apellidos']}")
                messagebox.showinfo("Éxito", "Empleado actualizado correctamente")
                
            else:
                # Insertar nuevo empleado
                try:
                    result = self.db_manager.execute_query(
                        """INSERT INTO personal 
                           (nombre, apellidos, email, telefono, empresa, departamento, puesto, 
                            fecha_alta, fecha_baja, activo, notas)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (data['nombre'], data['apellidos'], data['email'], data['telefono'],
                         data['empresa'], data['departamento'], data['puesto'], data['fecha_alta'],
                         data['fecha_baja'], data['activo'], data['notas']),
                        fetch=False
                    )
                except Exception as e:
                    if "no such column: empresa" in str(e):
                        # Insertar sin empresa
                        result = self.db_manager.execute_query(
                            """INSERT INTO personal 
                               (nombre, apellidos, email, telefono, departamento, puesto, 
                                fecha_alta, fecha_baja, activo, notas)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                            (data['nombre'], data['apellidos'], data['email'], data['telefono'],
                             data['departamento'], data['puesto'], data['fecha_alta'],
                             data['fecha_baja'], data['activo'], data['notas']),
                            fetch=False
                        )
                    else:
                        raise

                # Obtener ID del nuevo empleado
                employee_id = self.db_manager.execute_query("SELECT last_insert_rowid()")[0][0]
                
                # Guardar foto si la hay
                foto_path = self.save_employee_photo(employee_id)
                if foto_path:
                    self.db_manager.execute_query(
                        "UPDATE personal SET foto_perfil=? WHERE id=?",
                        (foto_path, employee_id),
                        fetch=False
                    )
                
                self.logger.info(f"✅ Nuevo empleado creado: {data['nombre']} {data['apellidos']}")
                messagebox.showinfo("Éxito", "Empleado creado correctamente")
            
            # Recargar lista y limpiar formulario
            self.load_employees()
            self.cancel_edit()
            
        except Exception as e:
            self.logger.error(f"❌ Error guardando empleado: {e}")
            messagebox.showerror("Error", f"Error guardando empleado: {e}")
    
    def cancel_edit(self):
        """Cancela la edición actual."""
        self.current_employee = None
        self.current_photo_path = None
        self.clear_form()
        self.toggle_form_fields(False)
        self.form_title_label.configure(text="📝 Información del Empleado")
        self.logger.info("❌ Edición cancelada")
    
    def upload_photo(self):
        """Permite subir una foto de perfil."""
        file_path = filedialog.askopenfilename(
            title="Seleccionar foto de perfil",
            filetypes=[
                ("Imágenes", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if file_path:
            try:
                # Cargar y redimensionar imagen
                img = Image.open(file_path)
                img = img.resize((150, 150), Image.Resampling.LANCZOS)
                
                # Guardar referencia temporal
                self.current_photo_path = file_path
                
                # Mostrar en el formulario
                photo = ctk.CTkImage(light_image=img, dark_image=img, size=(150, 150))
                self.photo_label.configure(image=photo, text="")
                self.photo_label.image = photo
                
                self.logger.info(f"📷 Foto cargada: {Path(file_path).name}")
                
            except Exception as e:
                self.logger.error(f"❌ Error cargando foto: {e}")
                messagebox.showerror("Error", f"Error cargando la foto:\n{e}")
    
    def remove_photo(self):
        """Elimina la foto de perfil actual."""
        self.current_photo_path = None
        self.photo_label.configure(image="", text="👤")
        self.photo_label.image = None
        self.logger.info("🗑️ Foto eliminada")
    
    def load_employee_photo(self, foto_perfil):
        """Carga la foto de perfil de un empleado."""
        if foto_perfil and os.path.exists(foto_perfil):
            try:
                img = Image.open(foto_perfil)
                img = img.resize((150, 150), Image.Resampling.LANCZOS)
                photo = ctk.CTkImage(light_image=img, dark_image=img, size=(150, 150))
                self.photo_label.configure(image=photo, text="")
                self.photo_label.image = photo
                self.current_photo_path = foto_perfil
            except Exception as e:
                self.logger.error(f"❌ Error cargando foto: {e}")
                self.photo_label.configure(image="", text="👤")
                self.photo_label.image = None
        else:
            self.photo_label.configure(image="", text="👤")
            self.photo_label.image = None
            self.current_photo_path = None
    
    def save_employee_photo(self, employee_id):
        """Guarda la foto de perfil del empleado."""
        if not self.current_photo_path:
            return None
        
        try:
            # Nombre del archivo con ID del empleado
            file_ext = Path(self.current_photo_path).suffix
            new_filename = f"empleado_{employee_id}{file_ext}"
            dest_path = self.photos_dir / new_filename
            
            # Copiar foto al directorio de perfiles
            shutil.copy2(self.current_photo_path, dest_path)
            
            return str(dest_path)
            
        except Exception as e:
            self.logger.error(f"❌ Error guardando foto: {e}")
            return None
    
    def delete_employee(self, employee_id, employee_name):
        """Elimina un empleado."""
        result = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de que desea eliminar a {employee_name}?\n\nEsta acción no se puede deshacer."
        )
        
        if result:
            try:
                self.db_manager.execute_query(
                    "DELETE FROM personal WHERE id = ?",
                    (employee_id,),
                    fetch=False
                )
                
                self.logger.info(f"🗑️ Empleado eliminado: {employee_name}")
                messagebox.showinfo("Éxito", f"Empleado {employee_name} eliminado correctamente")
                
                # Recargar lista
                self.load_employees()
                
                # Si estaba editando este empleado, cancelar edición
                if self.current_employee and self.current_employee[0] == employee_id:
                    self.cancel_edit()
                
            except Exception as e:
                self.logger.error(f"❌ Error eliminando empleado: {e}")
                messagebox.showerror("Error", f"Error eliminando empleado: {e}")
    
    def send_email_to_employee(self, employee_id):
        """
        Abre el compositor de email con datos del empleado pre-llenados.

        Args:
            employee_id: ID del empleado
        """
        try:
            from src.modules.herramientas.email.email_composer import EmailComposer

            # Obtener datos completos del empleado
            try:
                employee_data = self.db_manager.execute_query(
                    """SELECT id, nombre, apellidos, email, departamento, puesto, empresa
                       FROM personal WHERE id = ?""",
                    (employee_id,)
                )
            except Exception as e:
                if "no such column: empresa" in str(e):
                    employee_data = self.db_manager.execute_query(
                        """SELECT id, nombre, apellidos, email, departamento, puesto, '' as empresa
                           FROM personal WHERE id = ?""",
                        (employee_id,)
                    )
                else:
                    raise

            if not employee_data or len(employee_data) == 0:
                messagebox.showerror("Error", "No se encontró el empleado")
                return

            employee = employee_data[0]
            nombre_completo = f"{employee[1]} {employee[2]}"
            email = employee[3]
            departamento = employee[4] if employee[4] else "Sin departamento"
            puesto = employee[5] if employee[5] else "Sin puesto"
            empresa = employee[6] if len(employee) > 6 and employee[6] else "NMPC"

            # Verificar que el empleado tenga email
            if not email:
                respuesta = messagebox.askyesno(
                    "Email No Disponible",
                    f"El empleado {nombre_completo} no tiene email registrado.\n\n"
                    "¿Desea abrir el compositor de email de todas formas?"
                )
                if not respuesta:
                    return
                destinatarios = []
            else:
                destinatarios = [email]

            # Preparar asunto predefinido
            asunto = f"Comunicación para {nombre_completo}"

            # Preparar cuerpo predefinido
            cuerpo = f"Estimado/a {nombre_completo},\n\n"
            cuerpo += f"Departamento: {departamento}\n"
            cuerpo += f"Puesto: {puesto}\n"
            cuerpo += f"Empresa: {empresa}\n\n"
            cuerpo += f"[Escriba su mensaje aquí]\n\n"
            cuerpo += f"Saludos cordiales"

            # Abrir compositor con datos pre-llenados
            composer = EmailComposer(
                self.parent_frame.winfo_toplevel(),
                destinatarios_predefinidos=destinatarios,
                asunto_predefinido=asunto,
                cuerpo_predefinido=cuerpo
            )

            self.logger.info(f"📧 Compositor abierto para empleado: {nombre_completo}")

        except Exception as e:
            self.logger.error(f"❌ Error abriendo compositor desde personal: {e}")
            messagebox.showerror(
                "Error",
                f"Error al abrir el compositor de email:\n\n{e}"
            )

    def search_employees(self, *args):
        """Maneja la búsqueda de empleados."""
        search_term = self.search_entry.get().lower()

        if not search_term:
            self.load_employees()
            return

        try:
            # Buscar empleados que coincidan
            employees = self.db_manager.execute_query(
                """SELECT id, nombre, apellidos, departamento, puesto, activo, empresa 
                   FROM personal 
                   WHERE LOWER(nombre) LIKE ?
                      OR LOWER(apellidos) LIKE ?
                      OR LOWER(departamento) LIKE ?
                      OR LOWER(puesto) LIKE ?
                      OR LOWER(empresa) LIKE ?
                   ORDER BY apellidos, nombre""",
                (search_term, search_term, search_term, search_term, search_term)
            )
            
            # Limpiar y mostrar resultados
            for widget in self.employee_list.winfo_children():
                widget.destroy()

            for employee in employees:
                self.create_employee_card(employee)

            self.employee_count_label.configure(text=f"({len(employees)})")

        except Exception as e:
            self.logger.error(f"❌ Error en búsqueda: {e}")

    def export_employees(self):
        """Exporta la lista de empleados a un archivo CSV o Excel."""
        try:
            import csv
            from datetime import datetime

            # Preguntar dónde guardar el archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_filename = f"empleados_{timestamp}.csv"

            file_path = filedialog.asksaveasfilename(
                title="Guardar exportación de empleados",
                defaultextension=".csv",
                initialfile=default_filename,
                filetypes=[
                    ("CSV (separado por comas)", "*.csv"),
                    ("Todos los archivos", "*.*")
                ]
            )

            if not file_path:
                return  # Usuario canceló

            # Obtener todos los empleados
            employees = self.db_manager.execute_query(
                """SELECT id, nombre, apellidos, email, telefono, departamento, puesto, 
                          fecha_alta, fecha_baja, activo, empresa, notas
                   FROM personal 
                   ORDER BY apellidos, nombre"""
            )

            # Escribir archivo CSV
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.writer(csvfile, delimiter=';')

                # Escribir encabezados
                writer.writerow([
                    'ID', 'Nombre', 'Apellidos', 'Email', 'Teléfono',
                    'Departamento', 'Puesto', 'Fecha Alta', 'Fecha Baja',
                    'Activo', 'Empresa', 'Notas'
                ])

                # Escribir datos
                for emp in employees:
                    # Convertir activo a texto
                    activo_texto = 'Sí' if emp[9] else 'No'

                    writer.writerow([
                        emp[0],  # ID
                        emp[1],  # Nombre
                        emp[2],  # Apellidos
                        emp[3] or '',  # Email
                        emp[4] or '',  # Teléfono
                        emp[5] or '',  # Departamento
                        emp[6] or '',  # Puesto
                        emp[7] or '',  # Fecha Alta
                        emp[8] or '',  # Fecha Baja
                        activo_texto,  # Activo
                        emp[10] or '',  # Empresa
                        emp[11] or ''  # Notas
                    ])

            self.logger.info(f"📊 {len(employees)} empleados exportados a {Path(file_path).name}")
            messagebox.showinfo(
                "Exportación Exitosa",
                f"Se han exportado {len(employees)} empleados correctamente.\n\n"
                f"Archivo: {Path(file_path).name}"
            )

        except Exception as e:
            self.logger.error(f"❌ Error exportando empleados: {e}")
            messagebox.showerror("Error", f"Error exportando empleados:\n{e}")

    def import_employees(self):
        """Importa empleados desde un archivo CSV."""
        try:
            import csv

            # Seleccionar archivo CSV
            file_path = filedialog.askopenfilename(
                title="Seleccionar archivo CSV",
                filetypes=[
                    ("CSV (separado por comas)", "*.csv"),
                    ("Todos los archivos", "*.*")
                ]
            )

            if not file_path:
                return  # Usuario canceló

            # Leer y procesar CSV
            empleados_importados = 0
            empleados_actualizados = 0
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
                        nombre = row.get('Nombre', '').strip()
                        apellidos = row.get('Apellidos', '').strip()

                        if not nombre or not apellidos:
                            errores.append(f"Fila {i}: Nombre y apellidos son obligatorios")
                            continue

                        # Preparar datos
                        email = row.get('Email', '').strip() or None
                        telefono = row.get('Teléfono', '').strip() or None
                        departamento = row.get('Departamento', '').strip() or None
                        puesto = row.get('Puesto', '').strip() or None
                        fecha_alta = row.get('Fecha Alta', '').strip() or None
                        fecha_baja = row.get('Fecha Baja', '').strip() or None
                        empresa = row.get('Empresa', '').strip() or 'NMPC'
                        notas = row.get('Notas', '').strip() or None

                        # Convertir activo
                        activo_texto = row.get('Activo', 'Sí').strip().lower()
                        activo = activo_texto in ['sí', 'si', 'yes', '1', 'true', 'activo']

                        # Verificar si el empleado ya existe (por email o nombre completo)
                        empleado_existente = None
                        if email:
                            empleado_existente = self.db_manager.execute_query(
                                "SELECT id FROM personal WHERE email = ?",
                                (email,)
                            )

                        if not empleado_existente:
                            empleado_existente = self.db_manager.execute_query(
                                "SELECT id FROM personal WHERE nombre = ? AND apellidos = ?",
                                (nombre, apellidos)
                            )

                        if empleado_existente:
                            # Actualizar empleado existente
                            empleado_id = empleado_existente[0][0]
                            self.db_manager.execute_query(
                                """UPDATE personal SET 
                                   nombre=?, apellidos=?, email=?, telefono=?, empresa=?, 
                                   departamento=?, puesto=?, fecha_alta=?, fecha_baja=?, 
                                   activo=?, notas=?, updated_at=CURRENT_TIMESTAMP
                                   WHERE id=?""",
                                (nombre, apellidos, email, telefono, empresa, departamento,
                                 puesto, fecha_alta, fecha_baja, activo, notas, empleado_id),
                                fetch=False
                            )
                            empleados_actualizados += 1
                        else:
                            # Insertar nuevo empleado
                            self.db_manager.execute_query(
                                """INSERT INTO personal 
                                   (nombre, apellidos, email, telefono, empresa, departamento, 
                                    puesto, fecha_alta, fecha_baja, activo, notas)
                                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                                (nombre, apellidos, email, telefono, empresa, departamento,
                                 puesto, fecha_alta, fecha_baja, activo, notas),
                                fetch=False
                            )
                            empleados_importados += 1

                    except Exception as e:
                        errores.append(f"Fila {i}: {str(e)}")

            # Recargar lista
            self.load_employees()

            # Mostrar resultado
            mensaje = f"✅ Importación completada\n\n"
            mensaje += f"Nuevos empleados: {empleados_importados}\n"
            mensaje += f"Empleados actualizados: {empleados_actualizados}\n"

            if errores:
                mensaje += f"\n⚠️ Errores encontrados: {len(errores)}\n\n"
                # Mostrar solo los primeros 5 errores
                for error in errores[:5]:
                    mensaje += f"• {error}\n"
                if len(errores) > 5:
                    mensaje += f"... y {len(errores) - 5} errores más"

            self.logger.info(f"📥 Importados: {empleados_importados}, Actualizados: {empleados_actualizados}")

            if errores:
                messagebox.showwarning("Importación Completada con Advertencias", mensaje)
            else:
                messagebox.showinfo("Importación Exitosa", mensaje)

        except Exception as e:
            self.logger.error(f"❌ Error importando empleados: {e}")
            messagebox.showerror("Error", f"Error importando empleados:\n{e}")

    def show_statistics(self):
        """Muestra estadísticas del personal."""
        try:
            # Obtener estadísticas
            total = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM personal WHERE activo = 1"
            )[0][0]

            por_departamento = self.db_manager.execute_query(
                """SELECT departamento, COUNT(*) 
                   FROM personal 
                   WHERE activo = 1 
                   GROUP BY departamento 
                   ORDER BY COUNT(*) DESC"""
            )

            por_empresa = self.db_manager.execute_query(
                """SELECT empresa, COUNT(*) 
                   FROM personal 
                   WHERE activo = 1 
                   GROUP BY empresa 
                   ORDER BY COUNT(*) DESC"""
            )

            # Construir mensaje
            mensaje = f"📊 ESTADÍSTICAS DE PERSONAL\n"
            mensaje += "=" * 40 + "\n\n"
            mensaje += f"👥 Total empleados activos: {total}\n\n"

            mensaje += "🏢 Por Empresa:\n"
            for empresa, count in por_empresa:
                empresa_name = empresa if empresa else "Sin empresa"
                mensaje += f"   • {empresa_name}: {count}\n"

            mensaje += "\n📁 Por Departamento:\n"
            for dept, count in por_departamento:
                dept_name = dept if dept else "Sin departamento"
                mensaje += f"   • {dept_name}: {count}\n"

            messagebox.showinfo("Estadísticas", mensaje)
            self.logger.info("📈 Estadísticas mostradas")

        except Exception as e:
            self.logger.error(f"❌ Error mostrando estadísticas: {e}")
            messagebox.showerror("Error", f"Error obteniendo estadísticas:\n{e}")
