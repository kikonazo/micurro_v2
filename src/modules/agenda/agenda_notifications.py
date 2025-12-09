"""
AgendaNotifications - Sistema de notificaciones y recordatorios de eventos
Proporciona alertas y recordatorios automáticos para eventos próximos
"""

import threading
import time
from datetime import datetime, timedelta
from typing import List, Dict, Callable, Optional
from tkinter import messagebox
from src.modules.agenda.agenda_data_manager import AgendaDataManager
from src.utils.logger import ModuleLogger

logger = ModuleLogger('agenda_notifications')


class AgendaNotifications:
    """Sistema de notificaciones para eventos de agenda"""
    
    def __init__(self, parent_window=None):
        """
        Inicializa el sistema de notificaciones
        
        Args:
            parent_window: Ventana padre para mostrar notificaciones
        """
        self.parent_window = parent_window
        self.data_manager = AgendaDataManager()
        
        # Estado del servicio
        self.activo = False
        self.thread = None
        self.intervalo_verificacion = 60  # Verificar cada 60 segundos
        
        # Callback personalizado para notificaciones
        self.callback_notificacion: Optional[Callable] = None
        
        # IDs de eventos ya notificados (para evitar duplicados)
        self.eventos_notificados = set()
    
    def iniciar(self):
        """Inicia el servicio de notificaciones en segundo plano"""
        if self.activo:
            logger.warning("El servicio de notificaciones ya está activo")
            return
        
        self.activo = True
        self.thread = threading.Thread(target=self._run_service, daemon=True)
        self.thread.start()
        logger.info("✅ Servicio de notificaciones iniciado")
    
    def detener(self):
        """Detiene el servicio de notificaciones"""
        if not self.activo:
            return
        
        self.activo = False
        if self.thread:
            self.thread.join(timeout=2)
        logger.info("🛑 Servicio de notificaciones detenido")
    
    def set_callback(self, callback: Callable):
        """
        Establece un callback personalizado para manejar notificaciones
        
        Args:
            callback: Función que recibe (evento, minutos_restantes)
        """
        self.callback_notificacion = callback
    
    def _run_service(self):
        """Ejecuta el servicio de verificación de notificaciones"""
        logger.info("🔄 Servicio de notificaciones en ejecución...")
        
        while self.activo:
            try:
                self._verificar_eventos_proximos()
                time.sleep(self.intervalo_verificacion)
            except Exception as e:
                logger.error(f"Error en servicio de notificaciones: {str(e)}")
                time.sleep(self.intervalo_verificacion)
    
    def _verificar_eventos_proximos(self):
        """Verifica eventos próximos que requieren notificación"""
        ahora = datetime.now()
        
        # Obtener eventos de las próximas 24 horas
        eventos = self.data_manager.obtener_proximos_eventos(dias=1, limite=50)
        
        for evento in eventos:
            try:
                # Calcular minutos hasta el evento
                fecha_inicio = datetime.fromisoformat(evento['fecha_inicio'])
                minutos_restantes = (fecha_inicio - ahora).total_seconds() / 60
                
                # Verificar si debe notificarse
                recordatorio_minutos = evento.get('recordatorio_minutos', 15)
                
                # Generar clave única para este evento y momento de notificación
                evento_key = f"{evento['id']}_{recordatorio_minutos}"
                
                # Notificar si está dentro del tiempo de recordatorio y no se ha notificado
                if 0 <= minutos_restantes <= recordatorio_minutos and evento_key not in self.eventos_notificados:
                    self._enviar_notificacion(evento, minutos_restantes)
                    self.eventos_notificados.add(evento_key)
                
                # También notificar eventos que comienzan ahora (0-5 minutos)
                evento_key_ahora = f"{evento['id']}_ahora"
                if 0 <= minutos_restantes <= 5 and evento_key_ahora not in self.eventos_notificados:
                    self._enviar_notificacion_inicio(evento, minutos_restantes)
                    self.eventos_notificados.add(evento_key_ahora)
                
                # Limpiar eventos notificados muy antiguos (eventos pasados hace más de 1 hora)
                if minutos_restantes < -60:
                    self.eventos_notificados.discard(evento_key)
                    self.eventos_notificados.discard(evento_key_ahora)
            
            except Exception as e:
                logger.error(f"Error al procesar evento {evento.get('id', 'desconocido')}: {str(e)}")
    
    def _enviar_notificacion(self, evento: Dict, minutos_restantes: float):
        """
        Envía una notificación de recordatorio
        
        Args:
            evento: Datos del evento
            minutos_restantes: Minutos hasta el inicio del evento
        """
        try:
            minutos = int(minutos_restantes)
            titulo = evento['titulo']
            fecha_inicio = datetime.fromisoformat(evento['fecha_inicio'])
            hora_inicio = fecha_inicio.strftime('%H:%M')
            
            # Construir mensaje
            if minutos <= 1:
                tiempo_texto = "ahora mismo"
            elif minutos < 60:
                tiempo_texto = f"en {minutos} minutos"
            else:
                horas = minutos // 60
                tiempo_texto = f"en {horas} hora{'s' if horas > 1 else ''}"
            
            mensaje = f"⏰ Recordatorio de evento\n\n"
            mensaje += f"📋 {titulo}\n"
            mensaje += f"🕐 Inicio: {hora_inicio}\n"
            mensaje += f"⏳ Comienza {tiempo_texto}"
            
            if evento.get('ubicacion'):
                mensaje += f"\n📍 {evento['ubicacion']}"
            
            # Usar callback personalizado si existe
            if self.callback_notificacion:
                self.callback_notificacion(evento, minutos_restantes)
            else:
                # Mostrar messagebox por defecto
                self._mostrar_notificacion_default(titulo, mensaje)
            
            logger.info(f"🔔 Notificación enviada: {titulo} ({minutos} minutos)")
        
        except Exception as e:
            logger.error(f"Error al enviar notificación: {str(e)}")
    
    def _enviar_notificacion_inicio(self, evento: Dict, minutos_restantes: float):
        """
        Envía notificación cuando un evento está comenzando
        
        Args:
            evento: Datos del evento
            minutos_restantes: Minutos hasta el inicio
        """
        try:
            titulo = evento['titulo']
            
            mensaje = f"▶️ Evento comenzando\n\n"
            mensaje += f"📋 {titulo}\n"
            mensaje += f"🕐 ¡El evento está comenzando ahora!"
            
            if evento.get('ubicacion'):
                mensaje += f"\n📍 {evento['ubicacion']}"
            
            if self.callback_notificacion:
                self.callback_notificacion(evento, minutos_restantes)
            else:
                self._mostrar_notificacion_default(f"▶️ {titulo}", mensaje, tipo="info")
            
            logger.info(f"▶️ Notificación de inicio: {titulo}")
        
        except Exception as e:
            logger.error(f"Error al enviar notificación de inicio: {str(e)}")
    
    def _mostrar_notificacion_default(self, titulo: str, mensaje: str, tipo: str = "warning"):
        """
        Muestra una notificación usando messagebox de tkinter
        
        Args:
            titulo: Título de la notificación
            mensaje: Mensaje de la notificación
            tipo: Tipo de notificación (warning, info, error)
        """
        if not self.parent_window:
            logger.warning("No hay ventana padre configurada para mostrar notificaciones")
            return
        
        try:
            # Mostrar notificación en el hilo principal de tkinter
            if tipo == "info":
                self.parent_window.after(0, lambda: messagebox.showinfo(titulo, mensaje))
            elif tipo == "error":
                self.parent_window.after(0, lambda: messagebox.showerror(titulo, mensaje))
            else:
                self.parent_window.after(0, lambda: messagebox.showwarning(titulo, mensaje))
        
        except Exception as e:
            logger.error(f"Error al mostrar notificación default: {str(e)}")
    
    def verificar_ahora(self):
        """Fuerza una verificación inmediata de eventos (útil para testing)"""
        logger.info("🔍 Verificación manual de eventos...")
        self._verificar_eventos_proximos()
    
    def obtener_proximos_recordatorios(self, limite: int = 5) -> List[Dict]:
        """
        Obtiene los próximos recordatorios pendientes
        
        Args:
            limite: Número máximo de recordatorios a retornar
        
        Returns:
            Lista de eventos con recordatorios próximos
        """
        ahora = datetime.now()
        eventos = self.data_manager.obtener_proximos_eventos(dias=7, limite=50)
        
        recordatorios = []
        for evento in eventos:
            try:
                fecha_inicio = datetime.fromisoformat(evento['fecha_inicio'])
                minutos_restantes = (fecha_inicio - ahora).total_seconds() / 60
                recordatorio_minutos = evento.get('recordatorio_minutos', 15)
                
                # Solo incluir si está pendiente de notificación
                if minutos_restantes > 0 and minutos_restantes <= recordatorio_minutos * 2:
                    evento['minutos_restantes'] = int(minutos_restantes)
                    recordatorios.append(evento)
            
            except Exception as e:
                logger.error(f"Error al procesar recordatorio: {str(e)}")
        
        # Ordenar por minutos restantes
        recordatorios.sort(key=lambda e: e['minutos_restantes'])
        
        return recordatorios[:limite]
    
    def limpiar_notificaciones(self):
        """Limpia el registro de eventos notificados"""
        self.eventos_notificados.clear()
        logger.info("🧹 Registro de notificaciones limpiado")
    
    def esta_activo(self) -> bool:
        """
        Verifica si el servicio está activo
        
        Returns:
            bool: True si está activo
        """
        return self.activo
    
    def obtener_resumen_pendientes(self) -> Dict:
        """
        Obtiene un resumen de eventos pendientes con notificación
        
        Returns:
            Dict con estadísticas de eventos pendientes
        """
        ahora = datetime.now()
        eventos = self.data_manager.obtener_proximos_eventos(dias=7, limite=100)
        
        resumen = {
            'total_proximos': len(eventos),
            'hoy': 0,
            'proximas_24h': 0,
            'proxima_semana': 0,
            'con_recordatorio': 0,
            'sin_recordatorio': 0
        }
        
        for evento in eventos:
            try:
                fecha_inicio = datetime.fromisoformat(evento['fecha_inicio'])
                diferencia = fecha_inicio - ahora
                horas_restantes = diferencia.total_seconds() / 3600
                
                # Clasificar por tiempo
                if fecha_inicio.date() == ahora.date():
                    resumen['hoy'] += 1
                
                if horas_restantes <= 24:
                    resumen['proximas_24h'] += 1
                
                if diferencia.days <= 7:
                    resumen['proxima_semana'] += 1
                
                # Clasificar por recordatorio
                if evento.get('recordatorio_minutos', 0) > 0:
                    resumen['con_recordatorio'] += 1
                else:
                    resumen['sin_recordatorio'] += 1
            
            except Exception as e:
                logger.error(f"Error al procesar evento en resumen: {str(e)}")
        
        return resumen


# ===== FUNCIONES DE UTILIDAD =====

def crear_servicio_notificaciones(parent_window=None, callback=None) -> AgendaNotifications:
    """
    Función de utilidad para crear e iniciar el servicio de notificaciones
    
    Args:
        parent_window: Ventana padre para notificaciones
        callback: Callback personalizado para notificaciones
    
    Returns:
        AgendaNotifications: Instancia del servicio iniciado
    """
    servicio = AgendaNotifications(parent_window)
    
    if callback:
        servicio.set_callback(callback)
    
    servicio.iniciar()
    return servicio


def mostrar_panel_proximos_eventos(parent, servicio_notificaciones: AgendaNotifications):
    """
    Crea un panel widget para mostrar próximos eventos con notificaciones
    
    Args:
        parent: Widget padre
        servicio_notificaciones: Instancia del servicio de notificaciones
    
    Returns:
        CTkFrame: Frame con el panel de próximos eventos
    """
    import customtkinter as ctk
    
    panel = ctk.CTkFrame(parent, corner_radius=10)
    
    # Header
    header = ctk.CTkLabel(
        panel,
        text="🔔 Próximos Recordatorios",
        font=ctk.CTkFont(size=14, weight="bold"),
        anchor="w"
    )
    header.pack(fill="x", padx=10, pady=(10, 5))
    
    # Lista de eventos
    eventos = servicio_notificaciones.obtener_proximos_recordatorios(limite=5)
    
    if not eventos:
        label_vacio = ctk.CTkLabel(
            panel,
            text="No hay recordatorios próximos",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        label_vacio.pack(pady=20)
    else:
        for evento in eventos:
            # Frame para cada evento
            evento_frame = ctk.CTkFrame(panel, fg_color="transparent")
            evento_frame.pack(fill="x", padx=10, pady=5)
            
            # Título
            titulo_label = ctk.CTkLabel(
                evento_frame,
                text=evento['titulo'],
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w"
            )
            titulo_label.pack(fill="x")
            
            # Tiempo restante
            minutos = evento['minutos_restantes']
            if minutos < 60:
                tiempo_texto = f"En {minutos} minutos"
            else:
                horas = minutos // 60
                tiempo_texto = f"En {horas} hora{'s' if horas > 1 else ''}"
            
            tiempo_label = ctk.CTkLabel(
                evento_frame,
                text=f"⏰ {tiempo_texto}",
                font=ctk.CTkFont(size=11),
                text_color="gray",
                anchor="w"
            )
            tiempo_label.pack(fill="x")
    
    return panel
