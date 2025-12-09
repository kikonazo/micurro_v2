"""
📊 Módulo de Performance - Gestión de Datos
===========================================
Gestión de CRUD para registros de producción
"""

from datetime import datetime, date

class PerformanceDataManager:
    """Gestiona las operaciones de datos de performance."""
    
    def __init__(self, db_manager, logger):
        """Inicializa el gestor de datos."""
        self.db = db_manager
        self.logger = logger
    
    def crear_registro(self, datos):
        """
        Crea un nuevo registro de producción.
        
        Args:
            datos: dict con {empleado_id, fecha, contenedores, lineas, turno, 
                   horas_trabajadas, observaciones, departamento, validado}
        
        Returns:
            int: ID del registro creado o None si hay error
        """
        try:
            # Validar datos obligatorios
            if not datos.get('empleado_id'):
                raise ValueError("empleado_id es obligatorio")
            if not datos.get('fecha'):
                raise ValueError("fecha es obligatoria")
            
            # Verificar si ya existe un registro para este empleado en esta fecha
            existente = self.db.execute_query(
                "SELECT id FROM performance_produccion WHERE empleado_id = ? AND fecha = ?",
                (datos['empleado_id'], datos['fecha'])
            )
            
            if existente:
                raise ValueError(f"Ya existe un registro para este empleado en la fecha {datos['fecha']}")
            
            # Insertar registro
            resultado = self.db.execute_query(
                """INSERT INTO performance_produccion 
                   (empleado_id, fecha, contenedores, lineas, turno, horas_trabajadas, 
                    observaciones, departamento, validado)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    datos['empleado_id'],
                    datos['fecha'],
                    datos.get('contenedores', 0),
                    datos.get('lineas', 0),
                    datos.get('turno', 'Mañana'),
                    datos.get('horas_trabajadas', 8.0),
                    datos.get('observaciones'),
                    datos.get('departamento'),
                    datos.get('validado', 0)
                ),
                fetch=False
            )
            
            # Obtener el ID insertado
            ultimo_id = self.db.execute_query("SELECT last_insert_rowid()")[0][0]
            
            self.logger.info(f"✅ Registro de producción creado: ID {ultimo_id}")
            return ultimo_id
            
        except ValueError as e:
            self.logger.error(f"❌ Error de validación: {e}")
            raise
        except Exception as e:
            self.logger.error(f"❌ Error creando registro: {e}")
            raise
    
    def actualizar_registro(self, registro_id, datos):
        """
        Actualiza un registro existente.
        
        Args:
            registro_id: ID del registro a actualizar
            datos: dict con los campos a actualizar
        
        Returns:
            bool: True si se actualizó correctamente
        """
        try:
            campos = []
            valores = []
            
            # Construir query dinámicamente según los campos proporcionados
            campos_permitidos = ['empleado_id', 'contenedores', 'lineas', 'turno', 'horas_trabajadas', 
                                'observaciones', 'departamento', 'validado', 'fecha']
            
            for campo in campos_permitidos:
                if campo in datos:
                    campos.append(f"{campo} = ?")
                    valores.append(datos[campo])
            
            if not campos:
                raise ValueError("No hay campos para actualizar")
            
            # Agregar updated_at
            campos.append("updated_at = CURRENT_TIMESTAMP")
            
            # Agregar el ID al final
            valores.append(registro_id)
            
            query = f"UPDATE performance_produccion SET {', '.join(campos)} WHERE id = ?"
            
            self.db.execute_query(query, tuple(valores), fetch=False)
            
            self.logger.info(f"✅ Registro {registro_id} actualizado")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error actualizando registro: {e}")
            raise
    
    def eliminar_registro(self, registro_id):
        """
        Elimina un registro de producción.
        
        Args:
            registro_id: ID del registro a eliminar
        
        Returns:
            bool: True si se eliminó correctamente
        """
        try:
            self.db.execute_query(
                "DELETE FROM performance_produccion WHERE id = ?",
                (registro_id,),
                fetch=False
            )
            
            self.logger.info(f"🗑️ Registro {registro_id} eliminado")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error eliminando registro: {e}")
            raise
    
    def obtener_registro(self, registro_id):
        """
        Obtiene un registro por su ID.
        
        Returns:
            tuple: Datos del registro o None si no existe
        """
        try:
            resultado = self.db.execute_query(
                """SELECT pp.*, p.nombre, p.apellidos 
                   FROM performance_produccion pp
                   JOIN personal p ON pp.empleado_id = p.id
                   WHERE pp.id = ?""",
                (registro_id,)
            )
            
            return resultado[0] if resultado else None
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo registro: {e}")
            raise
    
    def listar_registros(self, filtros=None, orden='fecha DESC', limite=None):
        """
        Lista registros con filtros opcionales.
        
        Args:
            filtros: dict con {empleado_id, fecha_desde, fecha_hasta, departamento, 
                     turno, validado}
            orden: str con el campo y dirección de ordenamiento
            limite: int con el número máximo de registros
        
        Returns:
            list: Lista de registros
        """
        try:
            query = """
                SELECT pp.*, p.nombre, p.apellidos
                FROM performance_produccion pp
                JOIN personal p ON pp.empleado_id = p.id
                WHERE 1=1
            """
            
            params = []
            
            if filtros:
                if filtros.get('empleado_id'):
                    query += " AND pp.empleado_id = ?"
                    params.append(filtros['empleado_id'])
                
                if filtros.get('fecha_desde'):
                    query += " AND pp.fecha >= ?"
                    params.append(filtros['fecha_desde'])
                
                if filtros.get('fecha_hasta'):
                    query += " AND pp.fecha <= ?"
                    params.append(filtros['fecha_hasta'])
                
                if filtros.get('departamento'):
                    query += " AND pp.departamento = ?"
                    params.append(filtros['departamento'])
                
                if filtros.get('turno'):
                    query += " AND pp.turno = ?"
                    params.append(filtros['turno'])
                
                if filtros.get('validado') is not None:
                    query += " AND pp.validado = ?"
                    params.append(filtros['validado'])
            
            query += f" ORDER BY pp.{orden}"
            
            if limite:
                query += f" LIMIT {limite}"
            
            resultados = self.db.execute_query(query, tuple(params) if params else None)
            
            return resultados if resultados else []
            
        except Exception as e:
            self.logger.error(f"❌ Error listando registros: {e}")
            raise
    
    def buscar_registros(self, termino_busqueda):
        """
        Busca registros por nombre de empleado u observaciones.
        
        Args:
            termino_busqueda: str con el término a buscar
        
        Returns:
            list: Lista de registros que coinciden
        """
        try:
            termino = f"%{termino_busqueda}%"
            
            resultados = self.db.execute_query(
                """SELECT pp.*, p.nombre, p.apellidos
                   FROM performance_produccion pp
                   JOIN personal p ON pp.empleado_id = p.id
                   WHERE p.nombre LIKE ? 
                      OR p.apellidos LIKE ?
                      OR pp.observaciones LIKE ?
                   ORDER BY pp.fecha DESC""",
                (termino, termino, termino)
            )
            
            return resultados if resultados else []
            
        except Exception as e:
            self.logger.error(f"❌ Error buscando registros: {e}")
            raise
    
    def validar_registro(self, registro_id, validado=True):
        """
        Marca un registro como validado/no validado.
        
        Args:
            registro_id: ID del registro
            validado: bool indicando si está validado
        
        Returns:
            bool: True si se actualizó correctamente
        """
        try:
            self.db.execute_query(
                "UPDATE performance_produccion SET validado = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (1 if validado else 0, registro_id),
                fetch=False
            )
            
            estado = "validado" if validado else "no validado"
            self.logger.info(f"✅ Registro {registro_id} marcado como {estado}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error validando registro: {e}")
            raise
    
    def obtener_resumen_empleado(self, empleado_id, fecha_desde=None, fecha_hasta=None):
        """
        Obtiene un resumen de producción de un empleado.
        
        Returns:
            dict: Resumen con totales y promedios
        """
        try:
            query = """
                SELECT 
                    COUNT(*) as total_registros,
                    SUM(contenedores) as total_contenedores,
                    SUM(lineas) as total_lineas,
                    SUM(horas_trabajadas) as total_horas,
                    AVG(contenedores) as prom_contenedores,
                    AVG(lineas) as prom_lineas,
                    AVG(horas_trabajadas) as prom_horas,
                    SUM(CASE WHEN validado = 1 THEN 1 ELSE 0 END) as registros_validados
                FROM performance_produccion
                WHERE empleado_id = ?
            """
            
            params = [empleado_id]
            
            if fecha_desde:
                query += " AND fecha >= ?"
                params.append(fecha_desde)
            
            if fecha_hasta:
                query += " AND fecha <= ?"
                params.append(fecha_hasta)
            
            resultado = self.db.execute_query(query, tuple(params))
            
            if resultado and resultado[0]:
                row = resultado[0]
                return {
                    'total_registros': row[0] or 0,
                    'total_contenedores': row[1] or 0,
                    'total_lineas': row[2] or 0,
                    'total_horas': row[3] or 0,
                    'prom_contenedores': round(row[4], 2) if row[4] else 0,
                    'prom_lineas': round(row[5], 2) if row[5] else 0,
                    'prom_horas': round(row[6], 2) if row[6] else 0,
                    'registros_validados': row[7] or 0
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo resumen: {e}")
            raise
