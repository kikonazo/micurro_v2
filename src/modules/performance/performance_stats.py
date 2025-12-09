"""
📊 Módulo de Performance - Estadísticas y KPIs
==============================================
Cálculo de indicadores de rendimiento
"""

from datetime import datetime, timedelta

class PerformanceStats:
    """Calcula estadísticas y KPIs de producción."""
    
    def __init__(self, db_manager, logger):
        """Inicializa el calculador de estadísticas."""
        self.db = db_manager
        self.logger = logger
    
    def calcular_kpis_registro(self, registro):
        """
        Calcula KPIs para un registro específico.
        
        Args:
            registro: dict o tuple con datos del registro
        
        Returns:
            dict: KPIs calculados
        """
        try:
            # Si es tuple, convertir a dict (asumiendo orden de columnas)
            if isinstance(registro, tuple):
                contenedores = registro[3]  # índice según CREATE TABLE
                lineas = registro[4]
                horas = registro[6]
            else:
                contenedores = registro.get('contenedores', 0)
                lineas = registro.get('lineas', 0)
                horas = registro.get('horas_trabajadas', 8.0)
            
            cont_por_hora = round(contenedores / horas, 2) if horas > 0 else 0
            lin_por_hora = round(lineas / horas, 2) if horas > 0 else 0
            lin_por_cont = round(lineas / contenedores, 2) if contenedores > 0 else 0
            
            return {
                'cont_por_hora': cont_por_hora,
                'lin_por_hora': lin_por_hora,
                'lin_por_contenedor': lin_por_cont
            }
            
        except Exception as e:
            self.logger.error(f"❌ Error calculando KPIs: {e}")
            return {'cont_por_hora': 0, 'lin_por_hora': 0, 'lin_por_contenedor': 0}
    
    def obtener_estadisticas_generales(self, filtros=None):
        """
        Obtiene estadísticas generales de producción.
        
        Args:
            filtros: dict opcional con fecha_desde, fecha_hasta, departamento
        
        Returns:
            dict: Estadísticas generales
        """
        try:
            query = """
                SELECT 
                    COUNT(*) as total_registros,
                    COUNT(DISTINCT empleado_id) as total_empleados,
                    SUM(contenedores) as total_contenedores,
                    SUM(lineas) as total_lineas,
                    SUM(horas_trabajadas) as total_horas,
                    AVG(contenedores) as prom_contenedores,
                    AVG(lineas) as prom_lineas,
                    MAX(contenedores) as max_contenedores,
                    MAX(lineas) as max_lineas,
                    SUM(CASE WHEN validado = 1 THEN 1 ELSE 0 END) as validados
                FROM performance_produccion
                WHERE 1=1
            """
            
            params = []
            
            if filtros:
                if filtros.get('fecha_desde'):
                    query += " AND fecha >= ?"
                    params.append(filtros['fecha_desde'])
                
                if filtros.get('fecha_hasta'):
                    query += " AND fecha <= ?"
                    params.append(filtros['fecha_hasta'])
                
                if filtros.get('departamento'):
                    query += " AND departamento = ?"
                    params.append(filtros['departamento'])
            
            resultado = self.db.execute_query(query, tuple(params) if params else None)
            
            if resultado and resultado[0]:
                row = resultado[0]
                total_horas = row[4] or 1
                
                return {
                    'total_registros': row[0] or 0,
                    'total_empleados': row[1] or 0,
                    'total_contenedores': row[2] or 0,
                    'total_lineas': row[3] or 0,
                    'total_horas': round(row[4], 2) if row[4] else 0,
                    'prom_contenedores': round(row[5], 2) if row[5] else 0,
                    'prom_lineas': round(row[6], 2) if row[6] else 0,
                    'max_contenedores': row[7] or 0,
                    'max_lineas': row[8] or 0,
                    'registros_validados': row[9] or 0,
                    'cont_por_hora_global': round((row[2] or 0) / total_horas, 2),
                    'lin_por_hora_global': round((row[3] or 0) / total_horas, 2)
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo estadísticas: {e}")
            raise
    
    def obtener_ranking_empleados(self, criterio='contenedores', limite=10, fecha_desde=None, fecha_hasta=None):
        """
        Obtiene ranking de empleados según un criterio.
        
        Args:
            criterio: 'contenedores', 'lineas', 'cont_por_hora', 'lin_por_hora'
            limite: número de empleados en el ranking
            fecha_desde, fecha_hasta: rango de fechas opcional
        
        Returns:
            list: Ranking de empleados
        """
        try:
            # Mapeo de criterios a campos SQL
            criterios_sql = {
                'contenedores': 'SUM(pp.contenedores)',
                'lineas': 'SUM(pp.lineas)',
                'cont_por_hora': 'SUM(pp.contenedores) / SUM(pp.horas_trabajadas)',
                'lin_por_hora': 'SUM(pp.lineas) / SUM(pp.horas_trabajadas)'
            }
            
            if criterio not in criterios_sql:
                raise ValueError(f"Criterio '{criterio}' no válido")
            
            campo_orden = criterios_sql[criterio]
            
            query = f"""
                SELECT 
                    p.id,
                    p.nombre,
                    p.apellidos,
                    p.departamento,
                    COUNT(pp.id) as num_registros,
                    SUM(pp.contenedores) as total_contenedores,
                    SUM(pp.lineas) as total_lineas,
                    SUM(pp.horas_trabajadas) as total_horas,
                    ROUND(SUM(pp.contenedores) / SUM(pp.horas_trabajadas), 2) as cont_por_hora,
                    ROUND(SUM(pp.lineas) / SUM(pp.horas_trabajadas), 2) as lin_por_hora,
                    {campo_orden} as valor_ranking
                FROM personal p
                JOIN performance_produccion pp ON p.id = pp.empleado_id
                WHERE 1=1
            """
            
            params = []
            
            if fecha_desde:
                query += " AND pp.fecha >= ?"
                params.append(fecha_desde)
            
            if fecha_hasta:
                query += " AND pp.fecha <= ?"
                params.append(fecha_hasta)
            
            query += f"""
                GROUP BY p.id, p.nombre, p.apellidos, p.departamento
                ORDER BY valor_ranking DESC
                LIMIT {limite}
            """
            
            resultados = self.db.execute_query(query, tuple(params) if params else None)
            
            return resultados if resultados else []
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo ranking: {e}")
            raise
    
    def obtener_estadisticas_por_turno(self, fecha_desde=None, fecha_hasta=None):
        """
        Obtiene estadísticas agrupadas por turno.
        
        Returns:
            list: Estadísticas por turno
        """
        try:
            query = """
                SELECT 
                    turno,
                    COUNT(*) as num_registros,
                    COUNT(DISTINCT empleado_id) as num_empleados,
                    SUM(contenedores) as total_contenedores,
                    SUM(lineas) as total_lineas,
                    AVG(contenedores) as prom_contenedores,
                    AVG(lineas) as prom_lineas,
                    SUM(horas_trabajadas) as total_horas
                FROM performance_produccion
                WHERE 1=1
            """
            
            params = []
            
            if fecha_desde:
                query += " AND fecha >= ?"
                params.append(fecha_desde)
            
            if fecha_hasta:
                query += " AND fecha <= ?"
                params.append(fecha_hasta)
            
            query += " GROUP BY turno ORDER BY turno"
            
            resultados = self.db.execute_query(query, tuple(params) if params else None)
            
            # Calcular KPIs adicionales
            stats_por_turno = []
            for row in resultados:
                total_horas = row[7] or 1
                stats_por_turno.append({
                    'turno': row[0],
                    'num_registros': row[1],
                    'num_empleados': row[2],
                    'total_contenedores': row[3],
                    'total_lineas': row[4],
                    'prom_contenedores': round(row[5], 2) if row[5] else 0,
                    'prom_lineas': round(row[6], 2) if row[6] else 0,
                    'total_horas': round(row[7], 2) if row[7] else 0,
                    'cont_por_hora': round(row[3] / total_horas, 2),
                    'lin_por_hora': round(row[4] / total_horas, 2)
                })
            
            return stats_por_turno
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo estadísticas por turno: {e}")
            raise
    
    def obtener_estadisticas_por_departamento(self, fecha_desde=None, fecha_hasta=None):
        """
        Obtiene estadísticas agrupadas por departamento.
        
        Returns:
            list: Estadísticas por departamento
        """
        try:
            query = """
                SELECT 
                    departamento,
                    COUNT(*) as num_registros,
                    COUNT(DISTINCT empleado_id) as num_empleados,
                    SUM(contenedores) as total_contenedores,
                    SUM(lineas) as total_lineas,
                    AVG(contenedores) as prom_contenedores,
                    AVG(lineas) as prom_lineas,
                    SUM(horas_trabajadas) as total_horas
                FROM performance_produccion
                WHERE departamento IS NOT NULL
            """
            
            params = []
            
            if fecha_desde:
                query += " AND fecha >= ?"
                params.append(fecha_desde)
            
            if fecha_hasta:
                query += " AND fecha <= ?"
                params.append(fecha_hasta)
            
            query += " GROUP BY departamento ORDER BY total_lineas DESC"
            
            resultados = self.db.execute_query(query, tuple(params) if params else None)
            
            # Calcular KPIs adicionales
            stats_por_dept = []
            for row in resultados:
                total_horas = row[7] or 1
                stats_por_dept.append({
                    'departamento': row[0],
                    'num_registros': row[1],
                    'num_empleados': row[2],
                    'total_contenedores': row[3],
                    'total_lineas': row[4],
                    'prom_contenedores': round(row[5], 2) if row[5] else 0,
                    'prom_lineas': round(row[6], 2) if row[6] else 0,
                    'total_horas': round(row[7], 2) if row[7] else 0,
                    'cont_por_hora': round(row[3] / total_horas, 2),
                    'lin_por_hora': round(row[4] / total_horas, 2)
                })
            
            return stats_por_dept
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo estadísticas por departamento: {e}")
            raise
    
    def obtener_tendencia_empleado(self, empleado_id, dias=30):
        """
        Obtiene la tendencia de producción de un empleado en los últimos N días.
        
        Returns:
            list: Datos para gráfica de tendencia
        """
        try:
            fecha_desde = (datetime.now() - timedelta(days=dias)).strftime('%Y-%m-%d')
            
            resultados = self.db.execute_query(
                """SELECT 
                    fecha,
                    contenedores,
                    lineas,
                    horas_trabajadas,
                    ROUND(CAST(contenedores AS REAL) / horas_trabajadas, 2) as cont_por_hora,
                    ROUND(CAST(lineas AS REAL) / horas_trabajadas, 2) as lin_por_hora
                FROM performance_produccion
                WHERE empleado_id = ? AND fecha >= ?
                ORDER BY fecha ASC""",
                (empleado_id, fecha_desde)
            )
            
            return resultados if resultados else []
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo tendencia: {e}")
            raise
    
    def comparar_empleados(self, empleado_ids, fecha_desde=None, fecha_hasta=None):
        """
        Compara el rendimiento de varios empleados.
        
        Args:
            empleado_ids: list de IDs de empleados a comparar
        
        Returns:
            dict: Comparativa de empleados
        """
        try:
            if not empleado_ids:
                return {}
            
            placeholders = ','.join('?' * len(empleado_ids))
            query = f"""
                SELECT 
                    p.id,
                    p.nombre,
                    p.apellidos,
                    COUNT(pp.id) as num_registros,
                    AVG(pp.contenedores) as prom_contenedores,
                    AVG(pp.lineas) as prom_lineas,
                    SUM(pp.contenedores) as total_contenedores,
                    SUM(pp.lineas) as total_lineas,
                    SUM(pp.horas_trabajadas) as total_horas
                FROM personal p
                LEFT JOIN performance_produccion pp ON p.id = pp.empleado_id
                WHERE p.id IN ({placeholders})
            """
            
            params = list(empleado_ids)
            
            if fecha_desde:
                query += " AND pp.fecha >= ?"
                params.append(fecha_desde)
            
            if fecha_hasta:
                query += " AND pp.fecha <= ?"
                params.append(fecha_hasta)
            
            query += " GROUP BY p.id, p.nombre, p.apellidos"
            
            resultados = self.db.execute_query(query, tuple(params))
            
            comparativa = {}
            for row in resultados:
                total_horas = row[8] or 1
                comparativa[row[0]] = {
                    'nombre': f"{row[1]} {row[2]}",
                    'num_registros': row[3] or 0,
                    'prom_contenedores': round(row[4], 2) if row[4] else 0,
                    'prom_lineas': round(row[5], 2) if row[5] else 0,
                    'total_contenedores': row[6] or 0,
                    'total_lineas': row[7] or 0,
                    'total_horas': round(row[8], 2) if row[8] else 0,
                    'cont_por_hora': round((row[6] or 0) / total_horas, 2),
                    'lin_por_hora': round((row[7] or 0) / total_horas, 2)
                }
            
            return comparativa
            
        except Exception as e:
            self.logger.error(f"❌ Error comparando empleados: {e}")
            raise
