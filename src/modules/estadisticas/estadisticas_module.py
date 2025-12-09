"""
EstadisticasModule - Módulo principal de estadísticas
Sistema integral de análisis y visualización de datos
"""

import customtkinter as ctk
from src.database.db_manager import DatabaseManager
from src.modules.estadisticas.stats_dashboard import StatsDashboard
from src.modules.estadisticas.stats_personal import StatsPersonal
from src.modules.estadisticas.stats_vacaciones import StatsVacaciones
from src.modules.estadisticas.stats_performance import StatsPerformance
from src.modules.estadisticas.stats_enfermedad import StatsEnfermedad
from src.utils.logger import ModuleLogger

logger = ModuleLogger('estadisticas')


class EstadisticasModule(ctk.CTkFrame):
    """Módulo principal de estadísticas con navegación por pestañas"""
    
    def __init__(self, parent, db_manager: DatabaseManager):
        super().__init__(parent, fg_color="transparent")
        
        self.db = db_manager
        
        # Configurar grid principal: fila 0 para navegación, fila 1 para contenido
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)  # Solo el contenido se expande
        
        # Crear interfaz
        self._crear_navegacion()
        self._crear_contenido()
        
        # Mostrar dashboard por defecto
        self.mostrar_vista("dashboard")
        
        logger.info("✅ Módulo de Estadísticas iniciado correctamente")
    
    def _crear_navegacion(self):
        """Crea el sistema de pestañas"""
        nav_frame = ctk.CTkFrame(self, fg_color="#1e293b", corner_radius=10, height=45)
        nav_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        nav_frame.grid_propagate(False)
        nav_frame.grid_columnconfigure(0, weight=1)
        
        # Contenedor de botones
        botones_frame = ctk.CTkFrame(nav_frame, fg_color="transparent")
        botones_frame.grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        # Botón de actualizar a la derecha
        self.btn_actualizar = ctk.CTkButton(
            nav_frame,
            text="🔄",
            command=self._actualizar_todo,
            width=35,
            height=35,
            fg_color="#059669",
            hover_color="#047857",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_actualizar.grid(row=0, column=1, sticky="e", padx=10)
        
        # Definir pestañas
        self.pestanas = {
            "dashboard": {"icono": "🏠", "texto": "Dashboard", "color": "#3498db"},
            "personal": {"icono": "👥", "texto": "Personal", "color": "#9b59b6"},
            "vacaciones": {"icono": "🏖️", "texto": "Vacaciones", "color": "#059669"},
            "performance": {"icono": "📈", "texto": "Performance", "color": "#f39c12"},
            "enfermedad": {"icono": "🏥", "texto": "Enfermedad", "color": "#e74c3c"},
        }
        
        # Crear botones de navegación
        self.botones_nav = {}
        for i, (vista, config) in enumerate(self.pestanas.items()):
            btn = ctk.CTkButton(
                botones_frame,
                text=f"{config['icono']} {config['texto']}",
                command=lambda v=vista: self.mostrar_vista(v),
                width=135,
                height=32,
                fg_color="#334155",
                hover_color=config['color'],
                font=ctk.CTkFont(size=12, weight="bold"),
                corner_radius=8
            )
            btn.pack(side="left", padx=3)
            self.botones_nav[vista] = btn
    
    def _crear_contenido(self):
        """Crea el frame de contenido"""
        self.contenido_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.contenido_frame.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        self.contenido_frame.grid_columnconfigure(0, weight=1)
        self.contenido_frame.grid_rowconfigure(0, weight=1)
        
        # Inicializar vistas (lazy loading)
        self.vistas = {}
        self.vista_actual = None
    
    def mostrar_vista(self, nombre_vista: str):
        """Muestra una vista específica"""
        try:
            # Actualizar estilos de botones
            for vista, btn in self.botones_nav.items():
                if vista == nombre_vista:
                    btn.configure(fg_color=self.pestanas[vista]['color'])
                else:
                    btn.configure(fg_color="#334155")
            
            # Ocultar vista actual
            if self.vista_actual:
                self.vista_actual.grid_forget()
            
            # Crear vista si no existe (lazy loading)
            if nombre_vista not in self.vistas:
                logger.info(f"📊 Creando vista: {nombre_vista}")
                self.vistas[nombre_vista] = self._crear_vista(nombre_vista)
            
            # Mostrar nueva vista
            self.vista_actual = self.vistas[nombre_vista]
            if self.vista_actual:
                self.vista_actual.grid(row=0, column=0, sticky="nsew")
                
                # Actualizar datos de la vista
                if hasattr(self.vista_actual, 'refrescar_datos'):
                    self.vista_actual.refrescar_datos()
            
            logger.info(f"✅ Vista mostrada: {nombre_vista}")
        
        except Exception as e:
            logger.error(f"Error al mostrar vista {nombre_vista}: {str(e)}")
    
    def _crear_vista(self, nombre_vista: str):
        """Crea una vista específica"""
        try:
            if nombre_vista == "dashboard":
                return StatsDashboard(self.contenido_frame, self.db)
            
            elif nombre_vista == "personal":
                return StatsPersonal(self.contenido_frame, self.db)
            
            elif nombre_vista == "vacaciones":
                return StatsVacaciones(self.contenido_frame, self.db)
            
            elif nombre_vista == "performance":
                return StatsPerformance(self.contenido_frame, self.db)
            
            elif nombre_vista == "enfermedad":
                return StatsEnfermedad(self.contenido_frame, self.db)
            
            else:
                logger.warning(f"Vista desconocida: {nombre_vista}")
                return None
        
        except Exception as e:
            logger.error(f"Error al crear vista {nombre_vista}: {str(e)}")
            return None
    
    def _actualizar_todo(self):
        """Actualiza todas las vistas creadas"""
        try:
            logger.info("🔄 Actualizando todas las vistas...")
            
            for nombre, vista in self.vistas.items():
                if hasattr(vista, 'refrescar_datos'):
                    vista.refrescar_datos()
                    logger.info(f"✅ Vista actualizada: {nombre}")
            
            logger.info("✅ Todas las vistas actualizadas correctamente")
        
        except Exception as e:
            logger.error(f"Error al actualizar vistas: {str(e)}")
