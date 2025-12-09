"""
AgendaDataManager - Gestor de datos para eventos y participantes
Proporciona operaciones CRUD completas para el módulo de agenda
"""

from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from src.database.db_manager import DatabaseManager
from src.utils.logger import ModuleLogger

logger = ModuleLogger('agenda_data')


class AgendaDataManager:
    """Gestor de datos para eventos y participantes del calendario"""
    
    def __init__(self):
        self.db = DatabaseManager()
    
    def _fetch_one(self, query, params=None):
        """Helper para obtener un solo resultado"""
        resultados = self.db.execute_query(query, params, fetch=True)
        if resultados:
            row = resultados[0]
            # sqlite3.Row se puede indexar con nombres de columnas
            return {key: row[key] for key in row.keys()}
        return None
    
    def _fetch_all(self, query, params=None):
        """Helper para obtener todos los resultados"""
        resultados = self.db.execute_query(query, params, fetch=True)
        if resultados:
            # Convertir cada Row a dict
            return [{key: row[key] for key in row.keys()} for row in resultados]
        return []
    
    # ========== OPERACIONES CRUD DE EVENTOS ==========
    
    def crear_evento(self, datos_evento: Dict) -> Tuple[bool, str, Optional[int]]:
        """
        Crea un nuevo evento en la agenda
        
        Args:
            datos_evento: Diccionario con los datos del evento
                - titulo: str (requerido)
                - descripcion: str (opcional)
                - tipo: str (reunion, tarea, recordatorio, cumpleaños, festivo, otro)
                - fecha_inicio: str o datetime (requerido)
                - fecha_fin: str o datetime (opcional)
                - ubicacion: str (opcional)
                - estado: str (pendiente, en_progreso, completado, cancelado)
                - prioridad: str (baja, media, alta)
                - color: str (hex color, opcional)
                - recordatorio_minutos: int (opcional)
                - notas: str (opcional)
                - participantes: List[int] (IDs de empleados, opcional)
        
        Returns:
            Tuple[bool, str, Optional[int]]: (éxito, mensaje, id_evento)
        """
        try:
            # Validar datos requeridos
            if not datos_evento.get('titulo'):
                return False, "El título del evento es obligatorio", None
            
            if not datos_evento.get('fecha_inicio'):
                return False, "La fecha de inicio es obligatoria", None
            
            # Validar tipo de evento - debe coincidir con CHECK constraint de la tabla eventos
            tipos_validos = ['Reunión', 'Entrevista', 'Evaluación', 'Formación', 'Personal', 'Otro']
            tipo = datos_evento.get('tipo', 'Otro')
            if tipo not in tipos_validos:
                return False, f"Tipo de evento inválido. Opciones: {', '.join(tipos_validos)}", None
            
            # Validar estado - debe coincidir con CHECK constraint de la tabla eventos
            estados_validos = ['Pendiente', 'Confirmado', 'Cancelado', 'Completado']
            estado = datos_evento.get('estado', 'Pendiente')
            if estado not in estados_validos:
                return False, f"Estado inválido. Opciones: {', '.join(estados_validos)}", None
            
            # Validar prioridad - debe coincidir con CHECK constraint de la tabla eventos
            prioridades_validas = ['Baja', 'Media', 'Alta']
            prioridad = datos_evento.get('prioridad', 'Media')
            if prioridad not in prioridades_validas:
                return False, f"Prioridad inválida. Opciones: {', '.join(prioridades_validas)}", None
            
            # Convertir fechas si son strings
            fecha_inicio = datos_evento['fecha_inicio']
            if isinstance(fecha_inicio, str):
                try:
                    fecha_inicio = datetime.fromisoformat(fecha_inicio)
                except ValueError:
                    return False, "Formato de fecha de inicio inválido. Use ISO format (YYYY-MM-DD HH:MM:SS)", None
            
            fecha_fin = datos_evento.get('fecha_fin')
            if fecha_fin:
                if isinstance(fecha_fin, str):
                    try:
                        fecha_fin = datetime.fromisoformat(fecha_fin)
                    except ValueError:
                        return False, "Formato de fecha fin inválido. Use ISO format (YYYY-MM-DD HH:MM:SS)", None
                
                # Validar que fecha_fin sea posterior a fecha_inicio
                if fecha_fin < fecha_inicio:
                    return False, "La fecha de fin debe ser posterior a la fecha de inicio", None
            
            # Preparar query de inserción
            query = """
                INSERT INTO eventos (
                    titulo, descripcion, tipo, fecha_inicio, fecha_fin,
                    ubicacion, estado, prioridad, color, recordatorio_minutos, notas
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            parametros = (
                datos_evento['titulo'],
                datos_evento.get('descripcion', ''),
                tipo,
                fecha_inicio.strftime('%Y-%m-%d %H:%M:%S'),
                fecha_fin.strftime('%Y-%m-%d %H:%M:%S') if fecha_fin else None,
                datos_evento.get('ubicacion', ''),
                estado,
                prioridad,
                datos_evento.get('color', '#3498db'),
                datos_evento.get('recordatorio_minutos', 15),
                datos_evento.get('notas', '')
            )
            
            # Ejecutar inserción y obtener el ID del evento creado
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, parametros)
                evento_id = cursor.lastrowid
                conn.commit()

            # Agregar participantes si existen
            participantes = datos_evento.get('participantes', [])
            if participantes:
                exito_participantes, msg_participantes = self.agregar_participantes(evento_id, participantes)
                if not exito_participantes:
                    logger.warning(f"Evento creado pero hubo problema con participantes: {msg_participantes}")
            
            logger.info(f"✅ Evento '{datos_evento['titulo']}' creado exitosamente (ID: {evento_id})")
            return True, f"Evento '{datos_evento['titulo']}' creado exitosamente", evento_id
            
        except Exception as e:
            error_msg = f"Error al crear evento: {str(e)}"
            logger.error(error_msg)
            return False, error_msg, None
    
    def actualizar_evento(self, evento_id: int, datos_evento: Dict) -> Tuple[bool, str]:
        """
        Actualiza un evento existente
        
        Args:
            evento_id: ID del evento a actualizar
            datos_evento: Diccionario con los campos a actualizar
        
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            # Verificar que el evento existe
            evento_actual = self.obtener_evento_por_id(evento_id)
            if not evento_actual:
                return False, f"No se encontró el evento con ID {evento_id}"
            
            # Construir lista de campos a actualizar
            campos_actualizar = []
            parametros = []
            
            if 'titulo' in datos_evento:
                campos_actualizar.append("titulo = ?")
                parametros.append(datos_evento['titulo'])
            
            if 'descripcion' in datos_evento:
                campos_actualizar.append("descripcion = ?")
                parametros.append(datos_evento['descripcion'])
            
            if 'tipo' in datos_evento:
                tipos_validos = ['Reunión', 'Entrevista', 'Evaluación', 'Formación', 'Personal', 'Otro']
                if datos_evento['tipo'] not in tipos_validos:
                    return False, f"Tipo de evento inválido. Opciones: {', '.join(tipos_validos)}"
                campos_actualizar.append("tipo = ?")
                parametros.append(datos_evento['tipo'])
            
            if 'fecha_inicio' in datos_evento:
                fecha_inicio = datos_evento['fecha_inicio']
                if isinstance(fecha_inicio, str):
                    fecha_inicio = datetime.fromisoformat(fecha_inicio)
                campos_actualizar.append("fecha_inicio = ?")
                parametros.append(fecha_inicio.strftime('%Y-%m-%d %H:%M:%S'))
            
            if 'fecha_fin' in datos_evento:
                fecha_fin = datos_evento['fecha_fin']
                if fecha_fin:
                    if isinstance(fecha_fin, str):
                        fecha_fin = datetime.fromisoformat(fecha_fin)
                    campos_actualizar.append("fecha_fin = ?")
                    parametros.append(fecha_fin.strftime('%Y-%m-%d %H:%M:%S'))
                else:
                    campos_actualizar.append("fecha_fin = ?")
                    parametros.append(None)
            
            if 'ubicacion' in datos_evento:
                campos_actualizar.append("ubicacion = ?")
                parametros.append(datos_evento['ubicacion'])
            
            if 'estado' in datos_evento:
                estados_validos = ['Pendiente', 'Confirmado', 'Cancelado', 'Completado']
                if datos_evento['estado'] not in estados_validos:
                    return False, f"Estado inválido. Opciones: {', '.join(estados_validos)}"
                campos_actualizar.append("estado = ?")
                parametros.append(datos_evento['estado'])
            
            if 'prioridad' in datos_evento:
                prioridades_validas = ['Baja', 'Media', 'Alta']
                if datos_evento['prioridad'] not in prioridades_validas:
                    return False, f"Prioridad inválida. Opciones: {', '.join(prioridades_validas)}"
                campos_actualizar.append("prioridad = ?")
                parametros.append(datos_evento['prioridad'])
            
            if 'color' in datos_evento:
                campos_actualizar.append("color = ?")
                parametros.append(datos_evento['color'])
            
            if 'recordatorio_minutos' in datos_evento:
                campos_actualizar.append("recordatorio_minutos = ?")
                parametros.append(datos_evento['recordatorio_minutos'])
            
            if 'notas' in datos_evento:
                campos_actualizar.append("notas = ?")
                parametros.append(datos_evento['notas'])
            
            # Agregar campo updated_at
            campos_actualizar.append("updated_at = CURRENT_TIMESTAMP")
            
            if not campos_actualizar:
                return False, "No se especificaron campos para actualizar"
            
            # Construir y ejecutar query
            query = f"UPDATE eventos SET {', '.join(campos_actualizar)} WHERE id = ?"
            parametros.append(evento_id)
            
            self.db.execute_query(query, tuple(parametros))
            
            # Actualizar participantes si se especificaron
            if 'participantes' in datos_evento:
                # Eliminar participantes actuales
                self.db.execute_query("DELETE FROM evento_participantes WHERE evento_id = ?", (evento_id,))
                # Agregar nuevos participantes
                if datos_evento['participantes']:
                    self.agregar_participantes(evento_id, datos_evento['participantes'])
            
            logger.info(f"✅ Evento ID {evento_id} actualizado exitosamente")
            return True, "Evento actualizado exitosamente"
            
        except Exception as e:
            error_msg = f"Error al actualizar evento: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def eliminar_evento(self, evento_id: int) -> Tuple[bool, str]:
        """
        Elimina un evento y sus participantes asociados
        
        Args:
            evento_id: ID del evento a eliminar
        
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            # Verificar que el evento existe
            evento = self.obtener_evento_por_id(evento_id)
            if not evento:
                return False, f"No se encontró el evento con ID {evento_id}"
            
            titulo = evento['titulo']
            
            # Eliminar participantes primero (integridad referencial)
            self.db.execute_query("DELETE FROM evento_participantes WHERE evento_id = ?", (evento_id,))
            
            # Eliminar evento
            self.db.execute_query("DELETE FROM eventos WHERE id = ?", (evento_id,))
            
            logger.info(f"🗑️ Evento '{titulo}' (ID: {evento_id}) eliminado exitosamente")
            return True, f"Evento '{titulo}' eliminado exitosamente"
            
        except Exception as e:
            error_msg = f"Error al eliminar evento: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def obtener_evento_por_id(self, evento_id: int) -> Optional[Dict]:
        """
        Obtiene un evento por su ID con sus participantes
        
        Args:
            evento_id: ID del evento
        
        Returns:
            Dict con datos del evento o None si no existe
        """
        try:
            query = "SELECT * FROM eventos WHERE id = ?"
            resultado = self._fetch_one(query, (evento_id,))
            
            if not resultado:
                return None
            
            # Convertir resultado a diccionario
            evento = dict(resultado)
            
            # Obtener participantes
            evento['participantes'] = self.obtener_participantes(evento_id)
            
            return evento
            
        except Exception as e:
            logger.error(f"Error al obtener evento: {str(e)}")
            return None
    
    # ========== CONSULTAS Y FILTROS ==========
    
    def listar_eventos(self, filtros: Optional[Dict] = None) -> List[Dict]:
        """
        Lista eventos con filtros opcionales
        
        Args:
            filtros: Diccionario con filtros opcionales:
                - fecha_inicio: datetime (eventos desde esta fecha)
                - fecha_fin: datetime (eventos hasta esta fecha)
                - tipo: str (filtrar por tipo)
                - estado: str (filtrar por estado)
                - prioridad: str (filtrar por prioridad)
                - buscar: str (buscar en título y descripción)
                - empleado_id: int (eventos donde participa este empleado)
        
        Returns:
            List[Dict]: Lista de eventos
        """
        try:
            query = "SELECT * FROM eventos WHERE 1=1"
            parametros = []
            
            if filtros:
                if filtros.get('fecha_inicio'):
                    query += " AND fecha_inicio >= ?"
                    fecha = filtros['fecha_inicio']
                    if isinstance(fecha, str):
                        fecha = datetime.fromisoformat(fecha)
                    parametros.append(fecha.strftime('%Y-%m-%d %H:%M:%S'))
                
                if filtros.get('fecha_fin'):
                    query += " AND fecha_inicio <= ?"
                    fecha = filtros['fecha_fin']
                    if isinstance(fecha, str):
                        fecha = datetime.fromisoformat(fecha)
                    parametros.append(fecha.strftime('%Y-%m-%d %H:%M:%S'))
                
                if filtros.get('tipo'):
                    query += " AND tipo = ?"
                    parametros.append(filtros['tipo'])
                
                if filtros.get('estado'):
                    query += " AND estado = ?"
                    parametros.append(filtros['estado'])
                
                if filtros.get('prioridad'):
                    query += " AND prioridad = ?"
                    parametros.append(filtros['prioridad'])
                
                if filtros.get('buscar'):
                    query += " AND (titulo LIKE ? OR descripcion LIKE ?)"
                    buscar = f"%{filtros['buscar']}%"
                    parametros.extend([buscar, buscar])
                
                if filtros.get('empleado_id'):
                    query += """ AND id IN (
                        SELECT evento_id FROM evento_participantes 
                        WHERE empleado_id = ?
                    )"""
                    parametros.append(filtros['empleado_id'])
            
            query += " ORDER BY fecha_inicio ASC"
            
            resultados = self._fetch_all(query, tuple(parametros))
            eventos = [dict(row) for row in resultados]
            
            # Agregar participantes a cada evento
            for evento in eventos:
                evento['participantes'] = self.obtener_participantes(evento['id'])
            
            return eventos
            
        except Exception as e:
            logger.error(f"Error al listar eventos: {str(e)}")
            return []
    
    def obtener_eventos_del_dia(self, fecha: datetime) -> List[Dict]:
        """
        Obtiene eventos de un día específico
        
        Args:
            fecha: Fecha del día
        
        Returns:
            List[Dict]: Lista de eventos del día
        """
        fecha_inicio = fecha.replace(hour=0, minute=0, second=0, microsecond=0)
        fecha_fin = fecha.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        return self.listar_eventos({
            'fecha_inicio': fecha_inicio,
            'fecha_fin': fecha_fin
        })
    
    def obtener_eventos_del_mes(self, año: int, mes: int) -> List[Dict]:
        """
        Obtiene eventos de un mes específico
        
        Args:
            año: Año
            mes: Mes (1-12)
        
        Returns:
            List[Dict]: Lista de eventos del mes
        """
        from calendar import monthrange
        
        fecha_inicio = datetime(año, mes, 1, 0, 0, 0)
        ultimo_dia = monthrange(año, mes)[1]
        fecha_fin = datetime(año, mes, ultimo_dia, 23, 59, 59)
        
        return self.listar_eventos({
            'fecha_inicio': fecha_inicio,
            'fecha_fin': fecha_fin
        })
    
    def obtener_eventos_pendientes(self) -> List[Dict]:
        """
        Obtiene eventos pendientes (no completados ni cancelados)
        
        Returns:
            List[Dict]: Lista de eventos pendientes
        """
        query = """
            SELECT * FROM eventos 
            WHERE estado NOT IN ('completado', 'cancelado')
            AND fecha_inicio >= datetime('now')
            ORDER BY fecha_inicio ASC
        """
        
        resultados = self._fetch_all(query)
        eventos = [dict(row) for row in resultados]
        
        for evento in eventos:
            evento['participantes'] = self.obtener_participantes(evento['id'])
        
        return eventos
    
    def obtener_proximos_eventos(self, dias: int = 7, limite: int = 10) -> List[Dict]:
        """
        Obtiene los próximos eventos en los siguientes N días
        
        Args:
            dias: Número de días hacia adelante
            limite: Máximo de eventos a retornar
        
        Returns:
            List[Dict]: Lista de próximos eventos
        """
        fecha_inicio = datetime.now()
        fecha_fin = fecha_inicio + timedelta(days=dias)
        
        query = """
            SELECT * FROM eventos 
            WHERE fecha_inicio BETWEEN ? AND ?
            AND estado NOT IN ('completado', 'cancelado')
            ORDER BY fecha_inicio ASC
            LIMIT ?
        """
        
        parametros = (
            fecha_inicio.strftime('%Y-%m-%d %H:%M:%S'),
            fecha_fin.strftime('%Y-%m-%d %H:%M:%S'),
            limite
        )
        
        resultados = self._fetch_all(query, parametros)
        eventos = [dict(row) for row in resultados]
        
        for evento in eventos:
            evento['participantes'] = self.obtener_participantes(evento['id'])
        
        return eventos
    
    # ========== GESTIÓN DE PARTICIPANTES ==========
    
    def agregar_participantes(self, evento_id: int, empleados_ids: List[int], confirmado: bool = False) -> Tuple[bool, str]:
        """
        Agrega participantes a un evento
        
        Args:
            evento_id: ID del evento
            empleados_ids: Lista de IDs de empleados
            confirmado: Si los participantes están confirmados
        
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            if not empleados_ids:
                return True, "No hay participantes para agregar"
            
            # Verificar que el evento existe
            if not self.obtener_evento_por_id(evento_id):
                return False, f"No se encontró el evento con ID {evento_id}"
            
            # Verificar que los empleados existen
            placeholders = ','.join(['?'] * len(empleados_ids))
            query_verificacion = f"SELECT id FROM personal WHERE id IN ({placeholders})"
            empleados_existentes = self._fetch_all(query_verificacion, tuple(empleados_ids))
            ids_existentes = [row['id'] for row in empleados_existentes]
            
            ids_invalidos = set(empleados_ids) - set(ids_existentes)
            if ids_invalidos:
                return False, f"Empleados no encontrados: {ids_invalidos}"
            
            # Insertar participantes
            query_insertar = """
                INSERT OR IGNORE INTO evento_participantes (evento_id, empleado_id, confirmado)
                VALUES (?, ?, ?)
            """
            
            for empleado_id in empleados_ids:
                self.db.execute_query(query_insertar, (evento_id, empleado_id, confirmado))
            
            logger.info(f"✅ {len(empleados_ids)} participantes agregados al evento {evento_id}")
            return True, f"{len(empleados_ids)} participantes agregados exitosamente"
            
        except Exception as e:
            error_msg = f"Error al agregar participantes: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def eliminar_participante(self, evento_id: int, empleado_id: int) -> Tuple[bool, str]:
        """
        Elimina un participante de un evento
        
        Args:
            evento_id: ID del evento
            empleado_id: ID del empleado
        
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            query = "DELETE FROM evento_participantes WHERE evento_id = ? AND empleado_id = ?"
            cursor = self.db.execute_query(query, (evento_id, empleado_id))
            
            if cursor.rowcount == 0:
                return False, "Participante no encontrado en este evento"
            
            logger.info(f"🗑️ Participante {empleado_id} eliminado del evento {evento_id}")
            return True, "Participante eliminado exitosamente"
            
        except Exception as e:
            error_msg = f"Error al eliminar participante: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def confirmar_participante(self, evento_id: int, empleado_id: int, confirmado: bool = True) -> Tuple[bool, str]:
        """
        Confirma o rechaza la participación de un empleado
        
        Args:
            evento_id: ID del evento
            empleado_id: ID del empleado
            confirmado: True para confirmar, False para rechazar
        
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            query = """
                UPDATE evento_participantes 
                SET confirmado = ? 
                WHERE evento_id = ? AND empleado_id = ?
            """
            cursor = self.db.execute_query(query, (confirmado, evento_id, empleado_id))
            
            if cursor.rowcount == 0:
                return False, "Participante no encontrado en este evento"
            
            estado = "confirmada" if confirmado else "rechazada"
            logger.info(f"✅ Participación {estado} para empleado {empleado_id} en evento {evento_id}")
            return True, f"Participación {estado} exitosamente"
            
        except Exception as e:
            error_msg = f"Error al confirmar participante: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def obtener_participantes(self, evento_id: int) -> List[Dict]:
        """
        Obtiene lista de participantes de un evento con datos del empleado
        
        Args:
            evento_id: ID del evento
        
        Returns:
            List[Dict]: Lista de participantes con datos completos
        """
        try:
            query = """
                SELECT 
                    ep.id,
                    ep.empleado_id,
                    ep.confirmado,
                    p.nombre,
                    p.apellidos,
                    p.email,
                    p.departamento
                FROM evento_participantes ep
                JOIN personal p ON ep.empleado_id = p.id
                WHERE ep.evento_id = ?
                ORDER BY p.nombre, p.apellidos
            """
            
            resultados = self._fetch_all(query, (evento_id,))
            return [dict(row) for row in resultados]
            
        except Exception as e:
            logger.error(f"Error al obtener participantes: {str(e)}")
            return []
    
    def obtener_eventos_empleado(self, empleado_id: int, fecha_inicio: Optional[datetime] = None) -> List[Dict]:
        """
        Obtiene todos los eventos donde participa un empleado
        
        Args:
            empleado_id: ID del empleado
            fecha_inicio: Fecha desde la cual buscar (opcional)
        
        Returns:
            List[Dict]: Lista de eventos
        """
        filtros = {'empleado_id': empleado_id}
        if fecha_inicio:
            filtros['fecha_inicio'] = fecha_inicio
        
        return self.listar_eventos(filtros)
    
    # ========== ESTADÍSTICAS ==========
    
    def obtener_estadisticas_eventos(self) -> Dict:
        """
        Obtiene estadísticas generales de eventos
        
        Returns:
            Dict con estadísticas
        """
        try:
            stats = {}
            
            # Total de eventos
            total = self._fetch_one("SELECT COUNT(*) as total FROM eventos")
            stats['total_eventos'] = total['total']
            
            # Eventos por estado
            query_estado = """
                SELECT estado, COUNT(*) as total 
                FROM eventos 
                GROUP BY estado
            """
            resultados_estado = self._fetch_all(query_estado)
            stats['por_estado'] = {row['estado']: row['total'] for row in resultados_estado}
            
            # Eventos por tipo
            query_tipo = """
                SELECT tipo, COUNT(*) as total 
                FROM eventos 
                GROUP BY tipo
            """
            resultados_tipo = self._fetch_all(query_tipo)
            stats['por_tipo'] = {row['tipo']: row['total'] for row in resultados_tipo}
            
            # Eventos por prioridad
            query_prioridad = """
                SELECT prioridad, COUNT(*) as total 
                FROM eventos 
                GROUP BY prioridad
            """
            resultados_prioridad = self._fetch_all(query_prioridad)
            stats['por_prioridad'] = {row['prioridad']: row['total'] for row in resultados_prioridad}
            
            # Eventos pendientes
            query_pendientes = """
                SELECT COUNT(*) as total 
                FROM eventos 
                WHERE estado NOT IN ('completado', 'cancelado')
                AND fecha_inicio >= datetime('now')
            """
            pendientes = self._fetch_one(query_pendientes)
            stats['pendientes'] = pendientes['total']
            
            # Eventos próximos (7 días)
            fecha_limite = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
            query_proximos = """
                SELECT COUNT(*) as total 
                FROM eventos 
                WHERE fecha_inicio BETWEEN datetime('now') AND ?
                AND estado NOT IN ('completado', 'cancelado')
            """
            proximos = self._fetch_one(query_proximos, (fecha_limite,))
            stats['proximos_7_dias'] = proximos['total']
            
            return stats
            
        except Exception as e:
            logger.error(f"Error al obtener estadísticas: {str(e)}")
            return {}
