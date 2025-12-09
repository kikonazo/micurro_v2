"""
🔧 Módulo de Herramientas - MiCurro v2.0
======================================

Utilidades administrativas, cambio de idiomas y mantenimiento del sistema.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import sqlite3
from datetime import datetime
import shutil
import os
from pathlib import Path
import json

class HerramientasModule:
    """Módulo de herramientas y utilidades administrativas."""
    
    def __init__(self, parent_frame, db_manager, logger, config):
        """Inicializa el módulo de herramientas."""
        self.parent_frame = parent_frame
        self.db_manager = db_manager
        self.logger = logger
        self.config = config
        
        # Limpiar frame padre
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        self.create_interface()
        
        self.logger.info("🔧 Módulo de Herramientas inicializado")
    
    def create_interface(self):
        """Crea la interfaz del módulo de herramientas."""
        # Header del módulo
        self.create_header()
        
        # Contenido principal con scroll
        main_scroll = ctk.CTkScrollableFrame(self.parent_frame)
        main_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Crear secciones de herramientas
        self.create_email_section(main_scroll)
        self.create_proyectos_section(main_scroll)
        self.create_database_section(main_scroll)
        self.create_system_section(main_scroll)
        self.create_language_section(main_scroll)
        self.create_maintenance_section(main_scroll)
    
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
            text="🔧 Herramientas Administrativas",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(anchor="w")
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Utilidades de sistema, mantenimiento y configuración",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        )
        subtitle_label.pack(anchor="w")
        
        # Información del sistema
        info_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        info_frame.pack(side="right", fill="y", padx=20, pady=15)
        
        version_label = ctk.CTkLabel(
            info_frame,
            text=f"🏢 MiCurro v{self.config.get('version', '2.0.0')}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#4A90E2"
        )
        version_label.pack(anchor="e")
        
        date_label = ctk.CTkLabel(
            info_frame,
            text=f"📅 {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            font=ctk.CTkFont(size=10),
            text_color="gray60"
        )
        date_label.pack(anchor="e")
    
    def create_email_section(self, parent):
        """Crea la sección de Email y Comunicación."""
        # Título de sección
        email_title = ctk.CTkLabel(
            parent,
            text="📧 Email y Comunicación",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#ea580c"
        )
        email_title.pack(anchor="w", pady=(20, 10))

        # Marco para herramientas de email
        email_frame = ctk.CTkFrame(parent, corner_radius=15)
        email_frame.pack(fill="x", pady=(0, 20))

        # Grid para organizar botones
        email_content = ctk.CTkFrame(email_frame, fg_color="transparent")
        email_content.pack(fill="x", padx=20, pady=20)

        # Descripción
        desc_label = ctk.CTkLabel(
            email_content,
            text="Gestiona contactos y envía emails a tu equipo",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        )
        desc_label.pack(anchor="w", pady=(0, 15))

        # Fila 1: Libreta y Configuración SMTP
        row1_frame = ctk.CTkFrame(email_content, fg_color="transparent")
        row1_frame.pack(fill="x", pady=(0, 10))

        libreta_btn = ctk.CTkButton(
            row1_frame,
            text="📇 Libreta de Direcciones",
            command=self.abrir_libreta_direcciones,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#059669",
            hover_color="#047857",
            width=200
        )
        libreta_btn.pack(side="left", padx=(0, 10))

        config_smtp_btn = ctk.CTkButton(
            row1_frame,
            text="⚙️ Config. SMTP",
            command=self.abrir_config_smtp,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#7c3aed",
            hover_color="#6d28d9",
            width=200
        )
        config_smtp_btn.pack(side="left", padx=(0, 10))

        # Fila 2: Enviar Email y Plantillas
        row2_frame = ctk.CTkFrame(email_content, fg_color="transparent")
        row2_frame.pack(fill="x", pady=(0, 10))

        email_btn = ctk.CTkButton(
            row2_frame,
            text="✉️ Enviar Email",
            command=self.abrir_enviar_email,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#0891b2",
            hover_color="#0e7490",
            width=200
        )
        email_btn.pack(side="left", padx=(0, 10))

        plantillas_btn = ctk.CTkButton(
            row2_frame,
            text="📄 Plantillas",
            command=self.abrir_plantillas,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#f59e0b",
            hover_color="#d97706",
            width=200
        )
        plantillas_btn.pack(side="left", padx=(0, 10))

        # Fila 3: Historial
        row3_frame = ctk.CTkFrame(email_content, fg_color="transparent")
        row3_frame.pack(fill="x", pady=(0, 10))

        historial_btn = ctk.CTkButton(
            row3_frame,
            text="📊 Historial de Envíos",
            command=self.abrir_historial_emails,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            width=200
        )
        historial_btn.pack(side="left")

    def create_proyectos_section(self, parent):
        """Crea la sección de gestión de proyectos."""
        # Título de sección
        proyectos_title = ctk.CTkLabel(
            parent,
            text="📊 Gestión de Proyectos",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#9b59b6"
        )
        proyectos_title.pack(anchor="w", pady=(20, 10))

        # Marco para proyectos
        proyectos_frame = ctk.CTkFrame(parent, corner_radius=15)
        proyectos_frame.pack(fill="x", pady=(0, 20))

        # Grid para organizar botones
        proyectos_content = ctk.CTkFrame(proyectos_frame, fg_color="transparent")
        proyectos_content.pack(fill="x", padx=20, pady=20)

        # Descripción
        desc_label = ctk.CTkLabel(
            proyectos_content,
            text="Gestiona proyectos y visualiza presentaciones PowerPoint",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        )
        desc_label.pack(anchor="w", pady=(0, 15))

        # Botón principal
        proyectos_btn = ctk.CTkButton(
            proyectos_content,
            text="📊 Gestor de Proyectos",
            command=self.abrir_proyectos,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#9b59b6",
            hover_color="#8e44ad",
            width=200
        )
        proyectos_btn.pack(side="left", padx=(0, 10))

    def create_database_section(self, parent):
        """Crea la sección de herramientas de base de datos."""
        # Título de sección
        db_title = ctk.CTkLabel(
            parent,
            text="💾 Gestión de Base de Datos",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#2563eb"
        )
        db_title.pack(anchor="w", pady=(20, 10))
        
        # Marco para herramientas de BD
        db_frame = ctk.CTkFrame(parent, corner_radius=15)
        db_frame.pack(fill="x", pady=(0, 20))
        
        # Grid para organizar botones
        db_content = ctk.CTkFrame(db_frame, fg_color="transparent")
        db_content.pack(fill="x", padx=20, pady=20)
        
        # Fila 1: Backup y Restaurar
        row1_frame = ctk.CTkFrame(db_content, fg_color="transparent")
        row1_frame.pack(fill="x", pady=(0, 10))
        
        backup_btn = ctk.CTkButton(
            row1_frame,
            text="📦 Crear Backup",
            command=self.create_backup,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#059669",
            hover_color="#047857",
            width=200
        )
        backup_btn.pack(side="left", padx=(0, 10))
        
        restore_btn = ctk.CTkButton(
            row1_frame,
            text="🔄 Restaurar BD",
            command=self.restore_database,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#7c3aed",
            hover_color="#6d28d9",
            width=200
        )
        restore_btn.pack(side="left", padx=(0, 10))
        
        # Fila 2: Optimizar y Limpiar
        row2_frame = ctk.CTkFrame(db_content, fg_color="transparent")
        row2_frame.pack(fill="x", pady=(0, 10))
        
        optimize_btn = ctk.CTkButton(
            row2_frame,
            text="⚡ Optimizar BD",
            command=self.optimize_database,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#ea580c",
            hover_color="#c2410c",
            width=200
        )
        optimize_btn.pack(side="left", padx=(0, 10))
        
        stats_btn = ctk.CTkButton(
            row2_frame,
            text="📊 Info BD",
            command=self.show_database_info,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#0891b2",
            hover_color="#0e7490",
            width=200
        )
        stats_btn.pack(side="left")
    
    def create_system_section(self, parent):
        """Crea la sección de herramientas del sistema."""
        # Título de sección
        sys_title = ctk.CTkLabel(
            parent,
            text="⚙️ Configuración del Sistema",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#059669"
        )
        sys_title.pack(anchor="w", pady=(20, 10))
        
        # Marco para herramientas del sistema
        sys_frame = ctk.CTkFrame(parent, corner_radius=15)
        sys_frame.pack(fill="x", pady=(0, 20))
        
        sys_content = ctk.CTkFrame(sys_frame, fg_color="transparent")
        sys_content.pack(fill="x", padx=20, pady=20)
        
        # Configuraciones
        config_row = ctk.CTkFrame(sys_content, fg_color="transparent")
        config_row.pack(fill="x", pady=(0, 10))
        
        theme_btn = ctk.CTkButton(
            config_row,
            text="🌙 Cambiar Tema",
            command=self.change_theme,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#6366f1",
            hover_color="#4f46e5",
            width=200
        )
        theme_btn.pack(side="left", padx=(0, 10))
        
        logs_btn = ctk.CTkButton(
            config_row,
            text="📋 Ver Logs",
            command=self.view_logs,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#dc2626",
            hover_color="#b91c1c",
            width=200
        )
        logs_btn.pack(side="left", padx=(0, 10))
        
        config_btn = ctk.CTkButton(
            config_row,
            text="⚙️ Configuración",
            command=self.edit_config,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#6b7280",
            hover_color="#4b5563",
            width=200
        )
        config_btn.pack(side="left")
    
    def create_language_section(self, parent):
        """Crea la sección de idiomas."""
        # Título de sección
        lang_title = ctk.CTkLabel(
            parent,
            text="🌍 Sistema de Idiomas",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#7c3aed"
        )
        lang_title.pack(anchor="w", pady=(20, 10))
        
        # Marco para idiomas
        lang_frame = ctk.CTkFrame(parent, corner_radius=15)
        lang_frame.pack(fill="x", pady=(0, 20))
        
        lang_content = ctk.CTkFrame(lang_frame, fg_color="transparent")
        lang_content.pack(fill="x", padx=20, pady=20)
        
        # Información de estado
        status_label = ctk.CTkLabel(
            lang_content,
            text="🚧 Funcionalidad en desarrollo",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#ea580c"
        )
        status_label.pack(pady=(0, 10))
        
        # Idiomas disponibles (preview)
        lang_row = ctk.CTkFrame(lang_content, fg_color="transparent")
        lang_row.pack(fill="x")
        
        spanish_btn = ctk.CTkButton(
            lang_row,
            text="🇪🇸 Español",
            command=lambda: self.change_language("es"),
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#059669",
            hover_color="#047857",
            width=150,
            state="disabled"
        )
        spanish_btn.pack(side="left", padx=(0, 10))
        
        english_btn = ctk.CTkButton(
            lang_row,
            text="🇬🇧 English",
            command=lambda: self.change_language("en"),
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            width=150,
            state="disabled"
        )
        english_btn.pack(side="left", padx=(0, 10))
        
        french_btn = ctk.CTkButton(
            lang_row,
            text="🇫🇷 Français",
            command=lambda: self.change_language("fr"),
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#7c3aed",
            hover_color="#6d28d9",
            width=150,
            state="disabled"
        )
        french_btn.pack(side="left")
    
    def create_maintenance_section(self, parent):
        """Crea la sección de mantenimiento."""
        # Título de sección
        maint_title = ctk.CTkLabel(
            parent,
            text="🛠️ Mantenimiento del Sistema",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#dc2626"
        )
        maint_title.pack(anchor="w", pady=(20, 10))
        
        # Marco para mantenimiento
        maint_frame = ctk.CTkFrame(parent, corner_radius=15)
        maint_frame.pack(fill="x", pady=(0, 20))
        
        maint_content = ctk.CTkFrame(maint_frame, fg_color="transparent")
        maint_content.pack(fill="x", padx=20, pady=20)
        
        # Herramientas de mantenimiento
        maint_row1 = ctk.CTkFrame(maint_content, fg_color="transparent")
        maint_row1.pack(fill="x", pady=(0, 10))
        
        clean_btn = ctk.CTkButton(
            maint_row1,
            text="🧹 Limpiar Temporales",
            command=self.clean_temp_files,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#059669",
            hover_color="#047857",
            width=200
        )
        clean_btn.pack(side="left", padx=(0, 10))
        
        repair_btn = ctk.CTkButton(
            maint_row1,
            text="🔧 Reparar Sistema",
            command=self.repair_system,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#ea580c",
            hover_color="#c2410c",
            width=200
        )
        repair_btn.pack(side="left", padx=(0, 10))
        
        reset_btn = ctk.CTkButton(
            maint_row1,
            text="⚠️ Reset Configuración",
            command=self.reset_config,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#dc2626",
            hover_color="#b91c1c",
            width=200
        )
        reset_btn.pack(side="left")
        
        # Información del sistema
        info_section = ctk.CTkFrame(maint_content, fg_color="gray20", corner_radius=10)
        info_section.pack(fill="x", pady=(15, 0))
        
        info_title = ctk.CTkLabel(
            info_section,
            text="📋 Información del Sistema",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        info_title.pack(pady=(10, 5))
        
        # Información básica
        try:
            db_size = os.path.getsize("data/db/micurro.db") / 1024  # KB
            info_text = f"💾 Tamaño BD: {db_size:.1f} KB\n"
            info_text += f"📊 Versión BD: {self.config.get('db_version', '1.2')}\n"
            info_text += f"⚙️ Versión App: {self.config.get('version', '2.0.0')}"
        except:
            info_text = "💾 Base de datos: Disponible\n⚙️ Sistema: Funcionando"
        
        info_label = ctk.CTkLabel(
            info_section,
            text=info_text,
            font=ctk.CTkFont(size=11),
            text_color="gray70"
        )
        info_label.pack(pady=(0, 10))
    
    # Métodos de funcionalidad
    def create_backup(self):
        """Crea un backup de la base de datos."""
        try:
            from src.utils.paths import get_user_data_path

            # Crear directorio de backups si no existe
            backup_dir = get_user_data_path("data/backups")
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Nombre del backup con timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"micurro_backup_{timestamp}.db"
            backup_path = backup_dir / backup_name
            
            # Copiar base de datos
            db_path = get_user_data_path("data/db/micurro.db")
            shutil.copy2(db_path, backup_path)

            self.logger.info(f"📦 Backup creado: {backup_name}")
            messagebox.showinfo(
                "Backup Creado",
                f"Backup creado exitosamente:\n\n{backup_name}\n\nUbicación: data/backups/"
            )
            
        except Exception as e:
            self.logger.error(f"❌ Error creando backup: {e}")
            messagebox.showerror("Error", f"Error creando backup:\n{e}")
    
    def restore_database(self):
        """Restaura la base de datos desde un backup."""
        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo de backup",
            initialdir="data/backups",
            filetypes=[("Base de datos", "*.db"), ("Todos los archivos", "*.*")]
        )
        
        if file_path:
            result = messagebox.askyesno(
                "Confirmar Restauración",
                "⚠️ ADVERTENCIA: Esta acción reemplazará la base de datos actual.\n\n"
                "Todos los datos no respaldados se perderán.\n\n"
                "¿Está seguro de continuar?"
            )
            
            if result:
                try:
                    shutil.copy2(file_path, "data/db/micurro.db")
                    self.logger.info(f"🔄 Base de datos restaurada desde: {Path(file_path).name}")
                    messagebox.showinfo(
                        "Restauración Exitosa",
                        "Base de datos restaurada exitosamente.\n\n"
                        "Reinicie la aplicación para aplicar los cambios."
                    )
                except Exception as e:
                    self.logger.error(f"❌ Error restaurando BD: {e}")
                    messagebox.showerror("Error", f"Error restaurando base de datos:\n{e}")
    
    def optimize_database(self):
        """Optimiza la base de datos."""
        try:
            # Ejecutar VACUUM para optimizar
            self.db_manager.execute_query("VACUUM", fetch=False)
            self.db_manager.execute_query("ANALYZE", fetch=False)
            
            self.logger.info("⚡ Base de datos optimizada")
            messagebox.showinfo(
                "Optimización Completa",
                "Base de datos optimizada exitosamente.\n\n"
                "Se ha liberado espacio no utilizado y mejorado el rendimiento."
            )
            
        except Exception as e:
            self.logger.error(f"❌ Error optimizando BD: {e}")
            messagebox.showerror("Error", f"Error optimizando base de datos:\n{e}")
    
    def show_database_info(self):
        """Muestra información detallada de la base de datos."""
        try:
            # Obtener estadísticas de tablas
            tables_info = self.db_manager.execute_query(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
            
            info_text = "📊 INFORMACIÓN DE BASE DE DATOS\n"
            info_text += "=" * 40 + "\n\n"
            
            for table in tables_info:
                table_name = table[0]
                count_result = self.db_manager.execute_query(
                    f"SELECT COUNT(*) FROM {table_name}"
                )
                count = count_result[0][0] if count_result else 0
                info_text += f"📋 {table_name}: {count} registros\n"
            
            # Tamaño del archivo
            try:
                size = os.path.getsize("data/db/micurro.db")
                info_text += f"\n💾 Tamaño: {size:,} bytes ({size/1024:.1f} KB)"
            except:
                info_text += "\n💾 Tamaño: No disponible"
            
            messagebox.showinfo("Información de Base de Datos", info_text)
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo info BD: {e}")
            messagebox.showerror("Error", f"Error obteniendo información:\n{e}")
    
    def change_theme(self):
        """Cambia el tema de la aplicación."""
        current_theme = ctk.get_appearance_mode()
        new_theme = "light" if current_theme == "dark" else "dark"
        
        ctk.set_appearance_mode(new_theme)
        self.config.set('theme', new_theme)
        
        self.logger.info(f"🌙 Tema cambiado a: {new_theme}")
        messagebox.showinfo(
            "Tema Cambiado",
            f"Tema cambiado a: {new_theme.capitalize()}\n\n"
            "El cambio se aplicará completamente al reiniciar la aplicación."
        )
    
    def view_logs(self):
        """Abre el visor de logs."""
        messagebox.showinfo(
            "Ver Logs",
            "📋 Los logs se encuentran en:\n\n"
            "logs/micurro.log\n\n"
            "Puede abrirlos con cualquier editor de texto."
        )
    
    def edit_config(self):
        """Abre editor de configuración."""
        messagebox.showinfo(
            "Configuración",
            "⚙️ Archivo de configuración:\n\n"
            "data/config.json\n\n"
            "⚠️ Edite con cuidado y reinicie la aplicación."
        )
    
    def change_language(self, lang_code):
        """Cambia el idioma de la aplicación."""
        messagebox.showwarning(
            "Función en Desarrollo",
            f"🚧 El cambio de idioma a {lang_code} estará disponible en futuras versiones.\n\n"
            "Por ahora, la aplicación solo está disponible en español."
        )
    
    # === MÉTODOS DEL MÓDULO DE EMAIL ===

    def abrir_libreta_direcciones(self):
        """Abre la ventana de Libreta de Direcciones."""
        try:
            from src.modules.herramientas.email.libreta_direcciones import LibretaDirecciones

            libreta = LibretaDirecciones(self.parent_frame.winfo_toplevel())
            self.logger.info("📇 Libreta de direcciones abierta")

        except Exception as e:
            self.logger.error(f"❌ Error abriendo libreta de direcciones: {e}")
            messagebox.showerror(
                "Error",
                f"Error al abrir la libreta de direcciones:\n\n{e}"
            )

    def abrir_config_smtp(self):
        """Abre el gestor de configuraciones SMTP."""
        try:
            from src.modules.herramientas.email.gestor_config_smtp import GestorConfigSMTP

            gestor = GestorConfigSMTP(self.parent_frame.winfo_toplevel())
            self.logger.info("⚙️ Gestor de configuraciones SMTP abierto")

        except Exception as e:
            self.logger.error(f"❌ Error abriendo gestor de configuraciones SMTP: {e}")
            messagebox.showerror(
                "Error",
                f"Error al abrir el gestor de configuraciones SMTP:\n\n{e}"
            )

    def abrir_enviar_email(self):
        """Abre la ventana para enviar emails."""
        try:
            from src.modules.herramientas.email.email_composer import EmailComposer

            composer = EmailComposer(self.parent_frame.winfo_toplevel())
            self.logger.info("📧 Compositor de emails abierto")

        except Exception as e:
            self.logger.error(f"❌ Error abriendo compositor de emails: {e}")
            messagebox.showerror(
                "Error",
                f"Error al abrir el compositor de emails:\n\n{e}"
            )

    def abrir_plantillas(self):
        """Abre el gestor de plantillas de email."""
        try:
            from src.modules.herramientas.email.plantilla_editor import GestorPlantillas
            from src.modules.herramientas.email.email_data_manager import EmailDataManager

            data_manager = EmailDataManager()
            # Guardar referencia para evitar garbage collection
            self._ventana_plantillas = GestorPlantillas(self.parent_frame.winfo_toplevel(), data_manager)
            self.logger.info("📄 Gestor de plantillas abierto")

        except Exception as e:
            self.logger.error(f"❌ Error abriendo gestor de plantillas: {e}")
            messagebox.showerror(
                "Error",
                f"Error al abrir el gestor de plantillas:\n\n{e}"
            )

    def abrir_historial_emails(self):
        """Abre el historial de emails enviados."""
        try:
            from src.modules.herramientas.email.historial_viewer import HistorialViewer
            from src.modules.herramientas.email.email_data_manager import EmailDataManager

            data_manager = EmailDataManager()
            # Guardar referencia para evitar garbage collection
            self._ventana_historial = HistorialViewer(self.parent_frame.winfo_toplevel(), data_manager)
            self.logger.info("📊 Historial de emails abierto")

        except Exception as e:
            self.logger.error(f"❌ Error abriendo historial de emails: {e}")
            messagebox.showerror(
                "Error",
                f"Error al abrir el historial de emails:\n\n{e}"
            )

    # === FIN MÉTODOS DEL MÓDULO DE EMAIL ===

    # === MÉTODOS DEL MÓDULO DE PROYECTOS ===

    def abrir_proyectos(self):
        """Abre el gestor de proyectos."""
        try:
            from src.modules.herramientas.proyectos.visor_proyectos import VisorProyectos

            # Guardar referencia para evitar garbage collection
            self._ventana_proyectos = VisorProyectos(self.parent_frame.winfo_toplevel())
            self.logger.info("📊 Gestor de proyectos abierto")

        except Exception as e:
            self.logger.error(f"❌ Error abriendo gestor de proyectos: {e}")
            messagebox.showerror(
                "Error",
                f"Error al abrir el gestor de proyectos:\n\n{e}"
            )

    # === FIN MÉTODOS DEL MÓDULO DE PROYECTOS ===

    def clean_temp_files(self):
        """Limpia archivos temporales."""
        try:
            temp_cleaned = 0
            
            # Limpiar logs antiguos (mantener solo los últimos 10)
            log_dir = Path("logs")
            if log_dir.exists():
                log_files = sorted(log_dir.glob("*.log.*"))
                if len(log_files) > 10:
                    for log_file in log_files[:-10]:
                        log_file.unlink()
                        temp_cleaned += 1
            
            self.logger.info(f"🧹 Limpieza completada: {temp_cleaned} archivos")
            messagebox.showinfo(
                "Limpieza Completada",
                f"🧹 Limpieza de archivos temporales completada.\n\n"
                f"Archivos limpiados: {temp_cleaned}"
            )
            
        except Exception as e:
            self.logger.error(f"❌ Error en limpieza: {e}")
            messagebox.showerror("Error", f"Error durante la limpieza:\n{e}")
    
    def repair_system(self):
        """Ejecuta reparaciones básicas del sistema."""
        try:
            repairs = 0
            
            # Verificar y crear directorios necesarios
            required_dirs = ["data/db", "data/exports", "data/backups", "logs"]
            for dir_path in required_dirs:
                Path(dir_path).mkdir(parents=True, exist_ok=True)
                repairs += 1
            
            # Verificar integridad de BD
            integrity_check = self.db_manager.execute_query("PRAGMA integrity_check")
            if integrity_check and integrity_check[0][0] == "ok":
                repairs += 1
            
            self.logger.info(f"🔧 Sistema reparado: {repairs} elementos verificados")
            messagebox.showinfo(
                "Reparación Completada",
                f"🔧 Reparación del sistema completada.\n\n"
                f"Elementos verificados/reparados: {repairs}"
            )
            
        except Exception as e:
            self.logger.error(f"❌ Error en reparación: {e}")
            messagebox.showerror("Error", f"Error durante la reparación:\n{e}")
    
    def reset_config(self):
        """Resetea la configuración a valores por defecto."""
        result = messagebox.askyesno(
            "Confirmar Reset",
            "⚠️ ADVERTENCIA: Esta acción restaurará la configuración a valores por defecto.\n\n"
            "Se perderán todas las personalizaciones.\n\n"
            "¿Está seguro de continuar?"
        )
        
        if result:
            try:
                # Resetear configuración
                default_config = {
                    "app_name": "MiCurro v2.0",
                    "version": "2.0.0",
                    "theme": "dark",
                    "color_theme": "blue",
                    "window_size": "1200x800",
                    "db_version": "1.2"
                }
                
                with open("data/config.json", "w", encoding="utf-8") as f:
                    json.dump(default_config, f, indent=4, ensure_ascii=False)
                
                self.logger.info("⚠️ Configuración reseteada a valores por defecto")
                messagebox.showinfo(
                    "Reset Completado",
                    "⚠️ Configuración reseteada exitosamente.\n\n"
                    "Reinicie la aplicación para aplicar los cambios."
                )
                
            except Exception as e:
                self.logger.error(f"❌ Error reseteando configuración: {e}")
                messagebox.showerror("Error", f"Error reseteando configuración:\n{e}")