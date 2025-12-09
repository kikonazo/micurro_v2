"""
🏢 Ventana Principal de MiCurro v2.0
===================================

Interfaz principal con menú de navegación moderno y limpio.
"""

import customtkinter as ctk
from tkinter import messagebox
import logging
from pathlib import Path
from ..modules import PersonalModule, VacacionesModule, EnfermedadModule

class MainWindow:
    """Ventana principal de la aplicación."""
    
    def __init__(self, config, logger, db_manager):
        """Inicializa la ventana principal."""
        self.config = config
        self.logger = logger
        self.db_manager = db_manager
        self.root = None
        self.current_module = None
        
        # Configurar tema
        ctk.set_appearance_mode(self.config.get('theme', 'dark'))
        ctk.set_default_color_theme(self.config.get('color_theme', 'blue'))
        
        self.logger.info("🖥️ Inicializando ventana principal")
    
    def create_window(self):
        """Crea la ventana principal."""
        self.root = ctk.CTk()
        self.root.title(f"🏢 {self.config.get('app_name', 'MiCurro v2.0')}")
        
        # Configurar tamaño y posición
        window_size = self.config.get('window_size', '1200x800')
        self.root.geometry(window_size)
        
        # Maximizar ventana (no pantalla completa, para mantener barra de título)
        try:
            self.root.state('zoomed')  # Windows maximizado
        except:
            try:
                self.root.attributes('-zoomed', True)  # Linux maximizado
            except:
                pass  # Fallback al tamaño por defecto
        
        # Permitir alternar pantalla completa con F11
        self.root.bind('<F11>', self.toggle_fullscreen)
        
        # Configurar cierre de ventana
        self.root.protocol("WM_DELETE_WINDOW", self.exit_application)
        
        # Configurar atajos de teclado
        self.root.bind('<Control-q>', lambda e: self.exit_application())
        self.root.bind('<Alt-F4>', lambda e: self.exit_application())
        
        # Crear interfaz
        self.create_header()
        self.create_main_content()
        self.create_footer()
        
        self.logger.info("✅ Ventana principal creada")
    
    def create_header(self):
        """Crea el header con título y logo mejorado."""
        header_frame = ctk.CTkFrame(self.root, height=90, corner_radius=0, fg_color="#1e293b")
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Logo y título
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(expand=True, fill="both", padx=25, pady=12)
        
        # Logo (si existe)
        logo_path = Path("logs/team_l_logo.png")
        if logo_path.exists():
            try:
                from PIL import Image
                logo_image = ctk.CTkImage(
                    light_image=Image.open(logo_path),
                    dark_image=Image.open(logo_path),
                    size=(65, 65)
                )
                logo_label = ctk.CTkLabel(title_frame, image=logo_image, text="")
                logo_label.pack(side="left", padx=(0, 25))
            except Exception as e:
                self.logger.warning(f"No se pudo cargar el logo: {e}")
                # Logo de fallback
                fallback_logo = ctk.CTkLabel(
                    title_frame,
                    text="🏢",
                    font=ctk.CTkFont(size=50),
                )
                fallback_logo.pack(side="left", padx=(0, 25))
        else:
            # Logo de fallback si no existe archivo
            fallback_logo = ctk.CTkLabel(
                title_frame,
                text="🏢",
                font=ctk.CTkFont(size=50),
            )
            fallback_logo.pack(side="left", padx=(0, 25))
        
        # Contenedor de títulos
        titles_frame = ctk.CTkFrame(title_frame, fg_color="transparent")
        titles_frame.pack(side="left", fill="y")
        
        # Título principal
        title_label = ctk.CTkLabel(
            titles_frame,
            text="MiCurro v2.0",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#f1f5f9"
        )
        title_label.pack(anchor="w")
        
        # Subtítulo
        subtitle_label = ctk.CTkLabel(
            titles_frame,
            text="💼 Sistema Integral de Gestión de Personal",
            font=ctk.CTkFont(size=15),
            text_color="#94a3b8"
        )
        subtitle_label.pack(anchor="w", pady=(2, 0))
        
        # Panel derecho con información
        right_panel = ctk.CTkFrame(title_frame, fg_color="transparent")
        right_panel.pack(side="right", fill="y")
        
        # Fecha y hora actual
        from datetime import datetime
        current_time = datetime.now().strftime("%d/%m/%Y • %H:%M")
        time_label = ctk.CTkLabel(
            right_panel,
            text=f"📅 {current_time}",
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8"
        )
        time_label.pack(anchor="e")
        
        # Información de versión
        version_label = ctk.CTkLabel(
            right_panel,
            text=f"🔥 v{self.config.get('version', '2.0.0')} • Arquitectura Moderna",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#60a5fa"
        )
        version_label.pack(anchor="e", pady=(5, 0))
    
    def create_main_content(self):
        """Crea el contenido principal con menú de módulos."""
        main_frame = ctk.CTkFrame(self.root, corner_radius=0)
        main_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Panel lateral de navegación
        self.create_navigation_panel(main_frame)
        
        # Área de contenido principal
        self.create_content_area(main_frame)
    
    def create_navigation_panel(self, parent):
        """Crea el panel de navegación lateral."""
        nav_frame = ctk.CTkFrame(parent, width=250, corner_radius=0)
        nav_frame.pack(side="left", fill="y", padx=0, pady=0)
        nav_frame.pack_propagate(False)
        
        # Título del menú
        nav_title = ctk.CTkLabel(
            nav_frame,
            text="📋 MÓDULOS",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        nav_title.pack(pady=(20, 10))
        
        # Separador
        separator = ctk.CTkFrame(nav_frame, height=2, fg_color="gray30")
        separator.pack(fill="x", padx=20, pady=(0, 20))
        
        # Botones de módulos
        self.create_module_buttons(nav_frame)
        
        # Separador inferior
        separator2 = ctk.CTkFrame(nav_frame, height=2, fg_color="gray30")
        separator2.pack(fill="x", padx=20, pady=(20, 10))
        
        # Botones de configuración
        self.create_config_buttons(nav_frame)
        
        # Botón de salida destacado al final
        self.create_exit_button(nav_frame)
    
    def create_module_buttons(self, parent):
        """Crea los botones de los módulos principales."""
        modules = [
            ("📊", "Dashboard", self.open_dashboard, "#10b981"),  # Dashboard primero
            ("👥", "Personal", self.open_personal, "#2563eb"),
            ("🏖️", "Vacaciones", self.open_vacaciones, "#059669"),
            ("🩺", "Enfermedad", self.open_enfermedad, "#dc2626"),
            ("📅", "Agenda", self.open_agenda, "#7c3aed"),
            ("⭐", "Performance", self.open_performance, "#ea580c"),
            ("📈", "Estadísticas", self.open_estadisticas, "#0891b2"),
            ("🔧", "Herramientas", self.open_herramientas, "#6366f1"),
        ]
        
        self.module_buttons = {}
        
        for icon, name, command, color in modules:
            # Botón principal con color personalizado (sin descripción)
            button = ctk.CTkButton(
                parent,
                text=f"{icon}  {name}",
                command=command,
                height=45,
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w",
                corner_radius=12,
                fg_color=color,
                hover_color=self.darken_color(color),
                text_color="white"
            )
            button.pack(fill="x", padx=12, pady=4)
            
            self.module_buttons[name.lower()] = button
    
    def darken_color(self, hex_color):
        """Oscurece un color hexadecimal para el efecto hover."""
        # Convertir hex a RGB
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        # Oscurecer cada componente
        darkened = tuple(max(0, int(c * 0.8)) for c in rgb)
        
        # Convertir de vuelta a hex
        return f"#{darkened[0]:02x}{darkened[1]:02x}{darkened[2]:02x}"
    
    def toggle_fullscreen(self, event=None):
        """Alterna entre pantalla completa y ventana normal."""
        current_state = self.root.attributes('-fullscreen')
        self.root.attributes('-fullscreen', not current_state)
        
        if not current_state:
            self.logger.info("🖥️ Pantalla completa activada")
        else:
            self.logger.info("🪟 Pantalla completa desactivada")
    
    def create_config_buttons(self, parent):
        """Crea botones de configuración y utilidades."""
        config_buttons = [
            ("💾", "Backup", self.open_backup, "#059669"),
            ("🌙", "Pantalla Completa", self.toggle_fullscreen, "#4f46e5"),
            ("❓", "Ayuda", self.open_help, "#7c3aed"),
        ]
        
        for icon, name, command, color in config_buttons:
            button = ctk.CTkButton(
                parent,
                text=f"{icon}  {name}",
                command=command,
                height=38,
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=color,
                hover_color=self.darken_color(color),
                corner_radius=8
            )
            # Empaquetamos normalmente para que aparezcan en orden
            button.pack(fill="x", padx=12, pady=2)
    
    def create_exit_button(self, parent):
        """Crea el botón de salida destacado."""
        # Marco para el botón de salida
        exit_frame = ctk.CTkFrame(parent, fg_color="transparent")
        exit_frame.pack(fill="x", padx=12, pady=(20, 15), side="bottom")
        
        # Botón de salida destacado
        exit_button = ctk.CTkButton(
            exit_frame,
            text="🚪  SALIR",
            command=self.exit_application,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#dc2626",
            hover_color="#b91c1c",
            corner_radius=10,
            border_width=2,
            border_color="#ef4444"
        )
        exit_button.pack(fill="x")
        
        # Texto informativo
        info_label = ctk.CTkLabel(
            exit_frame,
            text="Ctrl+Q para salir rápido",
            font=ctk.CTkFont(size=9),
            text_color="gray60"
        )
        info_label.pack(pady=(3, 0))
    
    def create_content_area(self, parent):
        """Crea el área de contenido principal."""
        self.content_frame = ctk.CTkFrame(parent, corner_radius=0)
        self.content_frame.pack(side="right", fill="both", expand=True)
        
        # Mostrar pantalla de bienvenida por defecto
        self.show_welcome_screen()
    
    def get_dashboard_stats(self):
        """Obtiene las estadísticas del dashboard desde la base de datos."""
        try:
            # Obtener número total de empleados
            empleados_result = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM personal"
            )
            total_empleados = empleados_result[0][0] if empleados_result else 0
            
            # Obtener empleados activos
            activos_result = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM personal WHERE activo = 1"
            )
            empleados_activos = activos_result[0][0] if activos_result else 0
            
            # Obtener estadísticas de vacaciones por estado
            vacaciones_pendientes_result = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM vacaciones WHERE estado = 'pendiente'"
            )
            vacaciones_pendientes = vacaciones_pendientes_result[0][0] if vacaciones_pendientes_result else 0
            
            vacaciones_aprobadas_result = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM vacaciones WHERE estado = 'aprobada'"
            )
            vacaciones_aprobadas = vacaciones_aprobadas_result[0][0] if vacaciones_aprobadas_result else 0
            
            vacaciones_rechazadas_result = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM vacaciones WHERE estado = 'rechazada'"
            )
            vacaciones_rechazadas = vacaciones_rechazadas_result[0][0] if vacaciones_rechazadas_result else 0
            
            # Obtener bajas médicas activas (ejemplo)  
            bajas_result = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM enfermedades WHERE Estado = 'Activa'"
            )
            bajas_activas = bajas_result[0][0] if bajas_result else 0
            
            # Crear resumen de vacaciones
            vacaciones_total = vacaciones_pendientes + vacaciones_aprobadas + vacaciones_rechazadas
            
            # Crear datos especiales para vacaciones con información detallada
            vacaciones_data = {
                "pendientes": vacaciones_pendientes,
                "aprobadas": vacaciones_aprobadas, 
                "rechazadas": vacaciones_rechazadas,
                "total": vacaciones_total
            }
            
            return [
                ("👥", "Empleados", str(total_empleados), f"{empleados_activos} activos", "#2563eb"),
                ("🏖️", "Vacaciones", str(vacaciones_total), vacaciones_data, "#059669"),
                ("🩺", "Bajas médicas", str(bajas_activas), "Activas", "#dc2626"),
                ("📅", "Eventos", "0", "Este mes", "#7c3aed"),
            ]
            
        except Exception as e:
            self.logger.error(f"Error obteniendo estadísticas: {e}")
            # Fallback con estadísticas por defecto
            vacaciones_fallback = {
                "pendientes": 0,
                "aprobadas": 0,
                "rechazadas": 0,
                "total": 0
            }
            return [
                ("👥", "Empleados", "0", "Registrados", "#2563eb"),
                ("🏖️", "Vacaciones", "0", vacaciones_fallback, "#059669"),
                ("🩺", "Bajas médicas", "0", "Activas", "#dc2626"),
                ("📅", "Eventos", "0", "Este mes", "#7c3aed"),
            ]
    
    def show_welcome_screen(self):
        """Muestra la pantalla de bienvenida."""
        # Limpiar contenido previo
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Crear contenido de bienvenida
        welcome_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        welcome_frame.pack(expand=True, fill="both", padx=40, pady=40)
        
        # Título de bienvenida
        welcome_title = ctk.CTkLabel(
            welcome_frame,
            text="¡Bienvenido a MiCurro v2.0! 🎉",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        welcome_title.pack(pady=(50, 20))
        
        # Descripción
        welcome_desc = ctk.CTkLabel(
            welcome_frame,
            text="Sistema integral de gestión de personal completamente renovado\\n" +
                 "con arquitectura moderna y diseño limpio.",
            font=ctk.CTkFont(size=16),
            text_color="gray70"
        )
        welcome_desc.pack(pady=(0, 40))
        
        # Estadísticas rápidas
        self.create_quick_stats(welcome_frame)
        
        # Accesos rápidos
        self.create_quick_actions(welcome_frame)
    
    def create_quick_stats(self, parent):
        """Crea tarjetas de estadísticas rápidas."""
        stats_frame = ctk.CTkFrame(parent)
        stats_frame.pack(fill="x", pady=(0, 30))
        
        stats_title = ctk.CTkLabel(
            stats_frame,
            text="📊 Resumen Rápido",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        stats_title.pack(pady=15)
        
        # Grid de estadísticas
        stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_grid.pack(fill="x", padx=20, pady=(0, 20))
        
        # Obtener estadísticas reales de la base de datos
        stats = self.get_dashboard_stats()
        
        # Mapeo de acciones para cada tarjeta
        card_actions = {
            "Empleados": self.open_personal,
            "Vacaciones": self.open_vacaciones,
            "Bajas médicas": self.open_enfermedad,
            "Eventos": self.open_agenda
        }
        
        for i, (icon, title, value, subtitle, color) in enumerate(stats):
            row = i // 2
            col = i % 2
            
            # Crear tarjeta interactiva si tiene acción asignada
            action = card_actions.get(title)
            if action:
                stat_card = ctk.CTkButton(
                    stats_grid, 
                    text="", 
                    width=220, 
                    height=110, 
                    corner_radius=15,
                    fg_color="gray20",
                    hover_color="gray15",
                    command=action
                )
            else:
                stat_card = ctk.CTkFrame(stats_grid, width=220, height=110, corner_radius=15)
            
            stat_card.grid(row=row, column=col, padx=12, pady=8, sticky="ew")
            stat_card.grid_propagate(False)
            
            # Crear frame contenedor dentro de la tarjeta (funciona tanto para Frame como Button)
            card_container = ctk.CTkFrame(stat_card, fg_color="transparent")
            if hasattr(stat_card, 'configure') and 'command' in str(stat_card.configure()):
                # Es un botón, usar place para posicionar el contenido
                card_container.place(relx=0, rely=0, relwidth=1, relheight=1)
            else:
                # Es un frame normal, usar pack
                card_container.pack(fill="both", expand=True)
            
            # Header con icono y color
            header_frame = ctk.CTkFrame(card_container, height=35, fg_color=color, corner_radius=10)
            header_frame.pack(fill="x", padx=8, pady=(8, 5))
            header_frame.pack_propagate(False)
            
            icon_label = ctk.CTkLabel(header_frame, text=icon, font=ctk.CTkFont(size=20))
            icon_label.pack(side="left", padx=(10, 5), pady=5)
            
            title_label = ctk.CTkLabel(header_frame, text=title, font=ctk.CTkFont(size=12, weight="bold"), text_color="white")
            title_label.pack(side="left", pady=5)
            
            # Agregar indicador de clic si es interactivo
            if action:
                click_indicator = ctk.CTkLabel(header_frame, text="👆", font=ctk.CTkFont(size=12), text_color="white")
                click_indicator.pack(side="right", padx=(5, 10), pady=5)
            
            # Contenido
            content_frame = ctk.CTkFrame(card_container, fg_color="transparent")
            content_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
            
            value_label = ctk.CTkLabel(content_frame, text=value, font=ctk.CTkFont(size=24, weight="bold"), text_color=color)
            value_label.pack(pady=(5, 2))
            
            # Manejar caso especial de vacaciones con resumen detallado
            if title == "Vacaciones" and isinstance(subtitle, dict):
                self.create_vacaciones_summary(content_frame, subtitle)
            else:
                subtitle_label = ctk.CTkLabel(content_frame, text=subtitle, font=ctk.CTkFont(size=11), text_color="gray60")
                subtitle_label.pack()
        
        # Configurar grid
        stats_grid.grid_columnconfigure(0, weight=1)
        stats_grid.grid_columnconfigure(1, weight=1)
    
    def create_vacaciones_summary(self, parent, vacaciones_data):
        """Crea el resumen visual de vacaciones con colores específicos."""
        # Colores del sistema de vacaciones
        estado_colors = {
            "pendientes": "#ea580c",  # Naranja para pendientes
            "aprobadas": "#059669",   # Verde para aprobadas  
            "rechazadas": "#dc2626"   # Rojo para rechazadas
        }
        
        # Frame contenedor para el resumen
        summary_frame = ctk.CTkFrame(parent, fg_color="transparent")
        summary_frame.pack(fill="x", pady=(0, 2))
        
        # Frame para cada estado con su número
        estados_frame = ctk.CTkFrame(summary_frame, fg_color="transparent")
        estados_frame.pack(fill="x")
        
        # Configurar grid para distribuir equitativamente
        estados_frame.grid_columnconfigure(0, weight=1)
        estados_frame.grid_columnconfigure(1, weight=1)  
        estados_frame.grid_columnconfigure(2, weight=1)
        
        # Datos de estados
        estados_info = [
            ("🔄", "pendientes", vacaciones_data.get("pendientes", 0)),
            ("✅", "aprobadas", vacaciones_data.get("aprobadas", 0)),
            ("❌", "rechazadas", vacaciones_data.get("rechazadas", 0))
        ]
        
        for col, (emoji, estado, cantidad) in enumerate(estados_info):
            # Frame para cada estado
            estado_frame = ctk.CTkFrame(estados_frame, fg_color="transparent")
            estado_frame.grid(row=0, column=col, padx=2, sticky="ew")
            
            # Emoji del estado
            emoji_label = ctk.CTkLabel(
                estado_frame, 
                text=emoji, 
                font=ctk.CTkFont(size=12),
                text_color="gray70"
            )
            emoji_label.pack()
            
            # Número grande con color específico
            numero_label = ctk.CTkLabel(
                estado_frame,
                text=str(cantidad),
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=estado_colors[estado]
            )
            numero_label.pack()
            
            # Etiqueta pequeña del estado
            etiqueta_label = ctk.CTkLabel(
                estado_frame,
                text=estado.capitalize()[:4],  # Primeras 4 letras
                font=ctk.CTkFont(size=8),
                text_color="gray50"
            )
            etiqueta_label.pack()
    
    def create_quick_actions(self, parent):
        """Crea botones de acciones rápidas."""
        actions_frame = ctk.CTkFrame(parent)
        actions_frame.pack(fill="x")
        
        actions_title = ctk.CTkLabel(
            actions_frame,
            text="🚀 Acciones Rápidas",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        actions_title.pack(pady=15)
        
        buttons_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        quick_actions = [
            ("�‍💼 Nuevo Empleado", self.open_personal, "#2563eb"),
            ("🏖️ Solicitar Vacaciones", self.open_vacaciones, "#059669"),
            ("📅 Nueva Cita", self.open_agenda, "#7c3aed"),
            ("📊 Ver Estadísticas", self.open_estadisticas, "#0891b2"),
        ]
        
        for i, (text, command, color) in enumerate(quick_actions):
            row = i // 2
            col = i % 2
            
            button = ctk.CTkButton(
                buttons_frame,
                text=text,
                command=command,
                height=55,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color=color,
                hover_color=self.darken_color(color),
                corner_radius=12
            )
            button.grid(row=row, column=col, padx=10, pady=5, sticky="ew")
        
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)
    
    def create_footer(self):
        """Crea el footer con información de estado."""
        footer = ctk.CTkFrame(self.root, height=30, corner_radius=0)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        
        status_label = ctk.CTkLabel(
            footer,
            text="✅ Sistema listo • Base de datos conectada",
            font=ctk.CTkFont(size=10),
            text_color="gray60"
        )
        status_label.pack(side="left", padx=10, pady=5)
        
        # Información adicional en el footer
        info_label = ctk.CTkLabel(
            footer,
            text="MiCurro v2.0 • Arquitectura moderna • CustomTkinter",
            font=ctk.CTkFont(size=10),
            text_color="gray50"
        )
        info_label.pack(side="right", padx=10, pady=5)
    
    # Métodos de navegación a módulos
    def open_personal(self):
        """Abre el módulo de personal."""
        self.logger.info("📂 Abriendo módulo de Personal")
        try:
            # Cargar el módulo de personal real
            self.current_module = PersonalModule(
                self.content_frame, 
                self.db_manager, 
                self.logger
            )
        except Exception as e:
            self.logger.error(f"❌ Error cargando módulo de Personal: {e}")
            self.show_module_placeholder("👥 Personal", f"Error: {e}")
    
    def open_vacaciones(self):
        """Abre el módulo de vacaciones."""
        self.logger.info("📂 Abriendo módulo de Vacaciones")
        try:
            # Cargar el módulo de vacaciones real
            self.current_module = VacacionesModule(
                self.content_frame, 
                self.db_manager, 
                self.logger
            )
        except Exception as e:
            self.logger.error(f"❌ Error cargando módulo de Vacaciones: {e}")
            self.show_module_placeholder("🏖️ Vacaciones", f"Error: {e}")
    
    def return_to_main(self):
        """Vuelve al contenido principal (dashboard)."""
        self.logger.info("🏠 Volviendo al dashboard principal")
        self.current_module = None
        # Mostrar pantalla de bienvenida
        self.show_welcome_screen()
    
    def open_enfermedad(self):
        """Abre el módulo de enfermedad."""
        self.logger.info("📂 Abriendo módulo de Enfermedad")
        try:
            # Cargar el módulo de enfermedad real
            self.current_module = EnfermedadModule(
                self.content_frame, 
                self.db_manager, 
                self.logger,
                back_callback=self.return_to_main
            )
        except Exception as e:
            self.logger.error(f"❌ Error cargando módulo de Enfermedad: {e}")
            self.show_module_placeholder("🏥 Enfermedad", f"Error: {e}")
    
    def open_agenda(self):
        """Abre el módulo de agenda."""
        self.logger.info("📂 Abriendo módulo de Agenda")
        try:
            # Limpiar contenido previo
            for widget in self.content_frame.winfo_children():
                widget.destroy()
            
            from ..modules.agenda.agenda_module import AgendaModule
            self.current_module = AgendaModule(self.content_frame)
            self.current_module.pack(expand=True, fill="both", padx=10, pady=10)
        except Exception as e:
            self.logger.error(f"❌ Error cargando módulo de Agenda: {e}")
            self.show_module_placeholder("📅 Agenda", f"Error: {e}")
    
    def open_performance(self):
        """Abre el módulo de performance."""
        self.logger.info("📂 Abriendo módulo de Performance")
        try:
            from ..modules.performance.performance_module import PerformanceModule
            self.current_module = PerformanceModule(self.content_frame, self.db_manager, self.logger)
        except Exception as e:
            self.logger.error(f"❌ Error cargando módulo de Performance: {e}")
            self.show_module_placeholder("⭐ Performance", f"Error: {e}")
    
    def open_estadisticas(self):
        """Abre el módulo de estadísticas."""
        self.logger.info("📂 Abriendo módulo de Estadísticas")
        try:
            from ..modules.estadisticas import EstadisticasModule
            
            # Limpiar contenido previo
            for widget in self.content_frame.winfo_children():
                widget.destroy()
            
            # Crear y mostrar módulo de estadísticas
            self.current_module = EstadisticasModule(self.content_frame, self.db_manager)
            self.current_module.pack(expand=True, fill="both", padx=10, pady=10)
            
            self.logger.info("✅ Módulo de Estadísticas cargado correctamente")
        except Exception as e:
            self.logger.error(f"❌ Error cargando módulo de Estadísticas: {e}")
            self.show_module_placeholder("📊 Estadísticas", f"Error: {e}")
    
    def open_herramientas(self):
        """Abre el módulo de herramientas."""
        self.logger.info("📂 Abriendo módulo de Herramientas")
        try:
            # Cargar el módulo de herramientas real
            from ..modules.herramientas_module import HerramientasModule
            self.current_module = HerramientasModule(
                self.content_frame, 
                self.db_manager, 
                self.logger,
                self.config
            )
        except Exception as e:
            self.logger.error(f"❌ Error cargando módulo de Herramientas: {e}")
            self.show_module_placeholder("🔧 Herramientas", f"Error: {e}")
    
    def open_dashboard(self):
        """Abre el dashboard principal."""
        self.logger.info("📊 Abriendo Dashboard Principal")
        try:
            # Limpiar contenido previo
            for widget in self.content_frame.winfo_children():
                widget.destroy()

            from ..modules.dashboard_module import DashboardPrincipal
            self.current_module = DashboardPrincipal(
                self.content_frame,
                self.db_manager,
                self.logger,
                self  # Pasar instancia de la app para navegación
            )

        except Exception as e:
            self.logger.error(f"❌ Error cargando Dashboard: {e}")
            messagebox.showerror("Error", f"Error cargando Dashboard:\n{e}")

    def create_dashboard_stats(self, parent):
        """Crea la sección de estadísticas generales del dashboard."""
        stats_frame = ctk.CTkFrame(parent, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))

        # Título de estadísticas
        stats_title = ctk.CTkLabel(
            stats_frame,
            text="📈 Estadísticas Generales",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        stats_title.pack(pady=10)

        # Grid para estadísticas
        stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_grid.pack(fill="x", padx=20)

        # Obtener estadísticas reales de la base de datos
        stats = self.get_dashboard_stats()

        for i, (icon, title, value, subtitle, color) in enumerate(stats):
            row = i // 2
            col = i % 2

            # Tarjeta de estadística
            stat_card = ctk.CTkFrame(stats_grid, corner_radius=15, fg_color="gray20")
            stat_card.grid(row=row, column=col, padx=10, pady=10, sticky="ew")
            stat_card.grid_propagate(False)

            # Contenido de la tarjeta
            content_frame = ctk.CTkFrame(stat_card, fg_color="transparent")
            content_frame.pack(fill="both", expand=True, padx=10, pady=10)

            # Header con icono y título
            header_frame = ctk.CTkFrame(content_frame, height=40, fg_color=color, corner_radius=10)
            header_frame.pack(fill="x", padx=5, pady=(5, 10))
            header_frame.pack_propagate(False)

            icon_label = ctk.CTkLabel(header_frame, text=icon, font=ctk.CTkFont(size=18))
            icon_label.pack(side="left", padx=(10, 5), pady=5)

            title_label = ctk.CTkLabel(header_frame, text=title, font=ctk.CTkFont(size=12, weight="bold"), text_color="white")
            title_label.pack(side="left", pady=5)

            # Contenido principal
            value_label = ctk.CTkLabel(content_frame, text=value, font=ctk.CTkFont(size=24, weight="bold"), text_color=color)
            value_label.pack(pady=(5, 2))

            subtitle_label = ctk.CTkLabel(content_frame, text=subtitle, font=ctk.CTkFont(size=11), text_color="gray60")
            subtitle_label.pack()

        # Configurar grid
        stats_grid.grid_columnconfigure(0, weight=1)
        stats_grid.grid_columnconfigure(1, weight=1)

    def show_module_placeholder(self, title, description):
        """Muestra placeholder para módulos en desarrollo."""
        # Limpiar contenido
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        placeholder_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        placeholder_frame.pack(expand=True, fill="both", padx=40, pady=40)
        
        # Título del módulo
        module_title = ctk.CTkLabel(
            placeholder_frame,
            text=title,
            font=ctk.CTkFont(size=28, weight="bold")
        )
        module_title.pack(pady=(50, 10))
        
        # Descripción
        module_desc = ctk.CTkLabel(
            placeholder_frame,
            text=description,
            font=ctk.CTkFont(size=16),
            text_color="gray70"
        )
        module_desc.pack(pady=(0, 30))
        
        # Mensaje de desarrollo mejorado
        dev_frame = ctk.CTkFrame(placeholder_frame, corner_radius=15, fg_color="#f59e0b")
        dev_frame.pack(pady=20)
        
        dev_header = ctk.CTkLabel(
            dev_frame,
            text="🚧 MÓDULO EN DESARROLLO 🚧",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white"
        )
        dev_header.pack(padx=40, pady=(20, 10))
        
        dev_content = ctk.CTkLabel(
            dev_frame,
            text="Este módulo será implementado en las siguientes iteraciones.\\n\\n✨ Por ahora puedes explorar la nueva interfaz y estructura\\n🎯 Arquitectura moderna y escalable\\n💡 Diseño intuitivo y funcional",
            font=ctk.CTkFont(size=14),
            text_color="white",
            justify="center"
        )
        dev_content.pack(padx=40, pady=(0, 10))
        
        # Características implementadas
        features_frame = ctk.CTkFrame(dev_frame, fg_color="gray20", corner_radius=10)
        features_frame.pack(padx=20, pady=(0, 20), fill="x")
        
        features_label = ctk.CTkLabel(
            features_frame,
            text="✅ Pantalla completa (ESC/F11)  •  ✅ Navegación moderna  •  ✅ Base de datos inicializada",
            font=ctk.CTkFont(size=12),
            text_color="white"
        )
        features_label.pack(pady=15)
        
        # Botón para volver al inicio
        back_button = ctk.CTkButton(
            placeholder_frame,
            text="🏠 Volver al Inicio",
            command=self.show_welcome_screen,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        back_button.pack(pady=20)
    
    # Métodos de configuración
    def open_backup(self):
        """Abre backup."""
        self.logger.info("💾 Abriendo backup")
        messagebox.showinfo("Backup", "Sistema de backup próximamente disponible")
    
    def open_help(self):
        """Abre ayuda."""
        self.logger.info("❓ Abriendo ayuda")
        messagebox.showinfo("Ayuda", "Sistema de ayuda próximamente disponible")
    
    def exit_application(self):
        """Solicita confirmación y cierra la aplicación."""
        result = messagebox.askyesno(
            "Salir de MiCurro",
            "¿Está seguro de que desea cerrar la aplicación?\n\nTodos los cambios no guardados se perderán.",
            icon="question"
        )
        
        if result:
            self.on_closing()
    
    def on_closing(self):
        """Maneja el cierre de la aplicación."""
        self.logger.info("🔚 Cerrando aplicación")
        try:
            self.root.quit()
            self.root.destroy()
        except:
            pass
    
    def run(self):
        """Ejecuta la aplicación."""
        self.create_window()
        self.logger.info("🚀 Aplicación iniciada")
        self.root.mainloop()

    # Métodos para que el dashboard pueda navegar
    def abrir_personal(self):
        """Wrapper para dashboard."""
        self.open_personal()

    def abrir_agenda(self):
        """Wrapper para dashboard."""
        self.open_agenda()

    def abrir_enfermedad(self):
        """Wrapper para dashboard."""
        self.open_enfermedad()

    def abrir_herramientas(self):
        """Wrapper para dashboard."""
        self.open_herramientas()

