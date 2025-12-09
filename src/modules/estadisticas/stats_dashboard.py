"""
StatsDashboard - Dashboard principal de estadísticas
Proporciona una vista consolidada de KPIs de todos los módulos
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from typing import Dict, List
from src.database.db_manager import DatabaseManager
from src.utils.logger import ModuleLogger

logger = ModuleLogger('stats_dashboard')


class StatsDashboard(ctk.CTkFrame):
    """Dashboard principal con KPIs globales"""
    
    def __init__(self, parent, db_manager: DatabaseManager):
        super().__init__(parent, fg_color="transparent")
        
        self.db = db_manager
        
        # Configurar grid
        self.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Crear interfaz
        self._crear_interfaz()
        
        # Cargar datos
        self.refrescar_datos()
    
    def _crear_interfaz(self):
        """Crea la interfaz del dashboard"""
        
        # ===== HEADER =====
        header_frame = ctk.CTkFrame(self, fg_color="#1e293b", corner_radius=15, height=80)
        header_frame.grid(row=0, column=0, columnspan=4, sticky="ew", padx=10, pady=(10, 5))
        header_frame.grid_propagate(False)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="📊 Dashboard General",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=20)
        
        # Fecha actual
        fecha_label = ctk.CTkLabel(
            header_frame,
            text=datetime.now().strftime("%d/%m/%Y"),
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        fecha_label.pack(side="right", padx=20)
        
        # Botón refrescar
        self.btn_refresh = ctk.CTkButton(
            header_frame,
            text="🔄 Actualizar",
            command=self.refrescar_datos,
            width=120,
            height=35
        )
        self.btn_refresh.pack(side="right", padx=10)
        
        # ===== KPI CARDS =====
        # Fila 1: KPIs principales
        self.kpi_frames = {}
        kpis = [
            ("personal", "👥", "Personal", "#3498db"),
            ("vacaciones", "🏖️", "Vacaciones", "#2ecc71"),
            ("enfermedades", "🏥", "Bajas Médicas", "#e74c3c"),
            ("performance", "⭐", "Performance", "#f39c12")
        ]
        
        for i, (key, icon, titulo, color) in enumerate(kpis):
            frame = self._crear_kpi_card(icon, titulo, color)
            frame.grid(row=1, column=i, sticky="nsew", padx=5, pady=5)
            self.kpi_frames[key] = {
                'frame': frame,
                'widgets': {}
            }
        
        # ===== GRÁFICOS RESUMEN =====
        # Fila 2: Gráficos
        self.graficos_frame = ctk.CTkFrame(self, corner_radius=15)
        self.graficos_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=5)
        self.graficos_frame.grid_columnconfigure(0, weight=1)
        self.graficos_frame.grid_rowconfigure(0, weight=1)
        
        # Placeholder para gráfico
        placeholder_label = ctk.CTkLabel(
            self.graficos_frame,
            text="📈 Gráfico de tendencias",
            font=ctk.CTkFont(size=14)
        )
        placeholder_label.grid(row=0, column=0, pady=20)
        
        # Resumen por departamento
        self.departamentos_frame = ctk.CTkFrame(self, corner_radius=15)
        self.departamentos_frame.grid(row=2, column=2, columnspan=2, sticky="nsew", padx=10, pady=5)
        self.departamentos_frame.grid_columnconfigure(0, weight=1)
        self.departamentos_frame.grid_rowconfigure(0, weight=1)
        
        placeholder_dept = ctk.CTkLabel(
            self.departamentos_frame,
            text="🏢 Resumen por departamento",
            font=ctk.CTkFont(size=14)
        )
        placeholder_dept.grid(row=0, column=0, pady=20)
        
        # ===== ALERTAS Y NOTIFICACIONES =====
        self.alertas_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#2c3e50")
        self.alertas_frame.grid(row=3, column=0, columnspan=4, sticky="ew", padx=10, pady=5)
        
        alertas_title = ctk.CTkLabel(
            self.alertas_frame,
            text="🔔 Alertas y Notificaciones",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        alertas_title.pack(anchor="w", padx=15, pady=(10, 5))
        
        self.alertas_container = ctk.CTkFrame(self.alertas_frame, fg_color="transparent")
        self.alertas_container.pack(fill="x", padx=15, pady=(0, 10))
    
    def _crear_kpi_card(self, icon: str, titulo: str, color: str) -> ctk.CTkFrame:
        """
        Crea una card de KPI
        
        Args:
            icon: Emoji del KPI
            titulo: Título del KPI
            color: Color de la card
        """
        card = ctk.CTkFrame(self, corner_radius=15, fg_color=color)
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure((0, 1, 2, 3), weight=1)
        
        # Icon y título
        header = ctk.CTkLabel(
            card,
            text=f"{icon} {titulo}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="white"
        )
        header.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
        
        # Valor principal
        valor_label = ctk.CTkLabel(
            card,
            text="---",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="white"
        )
        valor_label.grid(row=1, column=0, sticky="ew", padx=15, pady=5)
        
        # Descripción
        desc_label = ctk.CTkLabel(
            card,
            text="Cargando...",
            font=ctk.CTkFont(size=12),
            text_color="white"
        )
        desc_label.grid(row=2, column=0, sticky="ew", padx=15, pady=5)
        
        # Indicador de cambio
        cambio_label = ctk.CTkLabel(
            card,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="white"
        )
        cambio_label.grid(row=3, column=0, sticky="ew", padx=15, pady=(5, 15))
        
        # Guardar referencias
        card.valor_label = valor_label
        card.desc_label = desc_label
        card.cambio_label = cambio_label
        
        return card
    
    def refrescar_datos(self):
        """Refresca todos los datos del dashboard"""
        try:
            logger.info("🔄 Refrescando dashboard...")
            
            # Actualizar KPIs
            self._actualizar_kpi_personal()
            self._actualizar_kpi_vacaciones()
            self._actualizar_kpi_enfermedades()
            self._actualizar_kpi_performance()
            
            # Actualizar alertas
            self._actualizar_alertas()
            
            logger.info("✅ Dashboard actualizado")
        
        except Exception as e:
            logger.error(f"Error al refrescar dashboard: {str(e)}")
    
    def _actualizar_kpi_personal(self):
        """Actualiza KPI de personal"""
        try:
            # Total empleados
            total = self.db.execute_query("SELECT COUNT(*) FROM personal")
            total_empleados = total[0][0] if total else 0
            
            # Activos
            activos = self.db.execute_query("SELECT COUNT(*) FROM personal WHERE activo = 1")
            empleados_activos = activos[0][0] if activos else 0
            
            # Actualizar card
            card = self.kpi_frames['personal']['frame']
            card.valor_label.configure(text=str(total_empleados))
            card.desc_label.configure(text=f"{empleados_activos} activos")
            
            # Calcular porcentaje de activos
            porcentaje_activos = (empleados_activos / total_empleados * 100) if total_empleados > 0 else 0
            card.cambio_label.configure(text=f"{porcentaje_activos:.1f}% activos")
        
        except Exception as e:
            logger.error(f"Error en KPI personal: {str(e)}")
    
    def _actualizar_kpi_vacaciones(self):
        """Actualiza KPI de vacaciones"""
        try:
            # Total solicitudes
            total = self.db.execute_query("SELECT COUNT(*) FROM vacaciones")
            total_vacaciones = total[0][0] if total else 0
            
            # Pendientes
            pendientes = self.db.execute_query(
                "SELECT COUNT(*) FROM vacaciones WHERE estado = 'pendiente'"
            )
            vacaciones_pendientes = pendientes[0][0] if pendientes else 0
            
            # Actualizar card
            card = self.kpi_frames['vacaciones']['frame']
            card.valor_label.configure(text=str(total_vacaciones))
            card.desc_label.configure(text=f"{vacaciones_pendientes} pendientes")
            
            # Indicador
            if vacaciones_pendientes > 0:
                card.cambio_label.configure(text=f"⚠️ Requieren revisión")
            else:
                card.cambio_label.configure(text="✅ Al día")
        
        except Exception as e:
            logger.error(f"Error en KPI vacaciones: {str(e)}")
    
    def _actualizar_kpi_enfermedades(self):
        """Actualiza KPI de enfermedades"""
        try:
            # Total bajas
            total = self.db.execute_query("SELECT COUNT(*) FROM enfermedades")
            total_bajas = total[0][0] if total else 0
            
            # Activas (Estado = 'Activa')
            activas = self.db.execute_query(
                "SELECT COUNT(*) FROM enfermedades WHERE Estado = 'Activa'"
            )
            bajas_activas = activas[0][0] if activas else 0
            
            # Actualizar card
            card = self.kpi_frames['enfermedades']['frame']
            card.valor_label.configure(text=str(total_bajas))
            card.desc_label.configure(text=f"{bajas_activas} activas")
            
            # Indicador
            if bajas_activas > 0:
                card.cambio_label.configure(text=f"🔴 {bajas_activas} en curso")
            else:
                card.cambio_label.configure(text="🟢 Sin bajas activas")
        
        except Exception as e:
            logger.error(f"Error en KPI enfermedades: {str(e)}")
    
    def _actualizar_kpi_performance(self):
        """Actualiza KPI de performance"""
        try:
            # Total registros
            total = self.db.execute_query("SELECT COUNT(*) FROM performance_produccion")
            total_registros = total[0][0] if total else 0
            
            # Promedio contenedores
            promedio = self.db.execute_query(
                "SELECT AVG(contenedores) FROM performance_produccion"
            )
            prom_contenedores = promedio[0][0] if promedio and promedio[0][0] else 0
            
            # Actualizar card
            card = self.kpi_frames['performance']['frame']
            card.valor_label.configure(text=str(total_registros))
            card.desc_label.configure(text=f"{prom_contenedores:.1f} cont/día prom")
            
            # Indicador
            if prom_contenedores > 0:
                card.cambio_label.configure(text=f"📊 Producción activa")
            else:
                card.cambio_label.configure(text="Sin datos")
        
        except Exception as e:
            logger.error(f"Error en KPI performance: {str(e)}")
    
    def _actualizar_alertas(self):
        """Actualiza panel de alertas"""
        try:
            # Limpiar alertas anteriores
            for widget in self.alertas_container.winfo_children():
                widget.destroy()
            
            alertas = []
            
            # Verificar vacaciones pendientes
            pendientes = self.db.execute_query(
                "SELECT COUNT(*) FROM vacaciones WHERE estado = 'pendiente'"
            )
            if pendientes and pendientes[0][0] > 0:
                alertas.append(("⚠️", f"{pendientes[0][0]} solicitudes de vacaciones pendientes de revisión", "#f39c12"))
            
            # Verificar bajas activas
            activas = self.db.execute_query(
                "SELECT COUNT(*) FROM enfermedades WHERE Estado = 'Activa'"
            )
            if activas and activas[0][0] > 0:
                alertas.append(("🏥", f"{activas[0][0]} bajas médicas activas actualmente", "#e74c3c"))
            
            # Verificar eventos próximos (de hoy)
            hoy = datetime.now().strftime('%Y-%m-%d')
            eventos = self.db.execute_query(
                f"SELECT COUNT(*) FROM eventos WHERE DATE(fecha_inicio) = '{hoy}'"
            )
            if eventos and eventos[0][0] > 0:
                alertas.append(("📅", f"{eventos[0][0]} eventos programados para hoy", "#3498db"))
            
            # Mostrar alertas
            if alertas:
                for icon, texto, color in alertas:
                    alerta_frame = ctk.CTkFrame(
                        self.alertas_container,
                        fg_color=color,
                        corner_radius=8,
                        height=40
                    )
                    alerta_frame.pack(fill="x", pady=3)
                    alerta_frame.pack_propagate(False)
                    
                    alerta_label = ctk.CTkLabel(
                        alerta_frame,
                        text=f"{icon}  {texto}",
                        font=ctk.CTkFont(size=12, weight="bold"),
                        text_color="white"
                    )
                    alerta_label.pack(side="left", padx=15, pady=10)
            else:
                # Sin alertas
                sin_alertas = ctk.CTkLabel(
                    self.alertas_container,
                    text="✅ No hay alertas pendientes",
                    font=ctk.CTkFont(size=12),
                    text_color="gray"
                )
                sin_alertas.pack(pady=10)
        
        except Exception as e:
            logger.error(f"Error al actualizar alertas: {str(e)}")
