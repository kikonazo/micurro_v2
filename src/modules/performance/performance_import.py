"""
📥 Módulo de Performance - Importador CSV
=========================================
Importa registros de producción desde archivos CSV
"""

import csv
from datetime import datetime
from tkinter import messagebox

class PerformanceImporter:
    """Importa datos de producción desde CSV."""
    
    def __init__(self, data_manager, logger):
        """Inicializa el importador."""
        self.data_manager = data_manager
        self.logger = logger
    
    def importar_csv(self, archivo_path, delimiter=';'):
        """
        Importa registros desde un archivo CSV.
        
        Formato esperado:
        ID;Empleado;Fecha;Contenedores;Líneas;Turno;Observaciones;Horas Trabajadas;Fecha Registro;Validado;Departamento
        
        Args:
            archivo_path: Ruta al archivo CSV
            delimiter: Delimitador usado (por defecto ;)
        
        Returns:
            dict: Resumen de la importación
        """
        try:
            resultados = {
                'exitosos': 0,
                'errores': 0,
                'omitidos': 0,
                'detalles_errores': []
            }
            
            with open(archivo_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file, delimiter=delimiter)
                
                linea_num = 1  # Header es línea 0
                for row in reader:
                    linea_num += 1
                    
                    try:
                        # Validar y procesar el registro
                        resultado = self._procesar_fila(row, linea_num)
                        
                        if resultado['estado'] == 'exitoso':
                            resultados['exitosos'] += 1
                        elif resultado['estado'] == 'omitido':
                            resultados['omitidos'] += 1
                            resultados['detalles_errores'].append(resultado['mensaje'])
                        else:
                            resultados['errores'] += 1
                            resultados['detalles_errores'].append(resultado['mensaje'])
                    
                    except Exception as e:
                        resultados['errores'] += 1
                        mensaje = f"Línea {linea_num}: Error inesperado - {str(e)}"
                        resultados['detalles_errores'].append(mensaje)
                        self.logger.error(mensaje)
            
            # Registrar resumen
            self.logger.info(f"📥 Importación completada: {resultados['exitosos']} exitosos, "
                           f"{resultados['errores']} errores, {resultados['omitidos']} omitidos")
            
            return resultados
            
        except FileNotFoundError:
            self.logger.error(f"❌ Archivo no encontrado: {archivo_path}")
            raise
        except Exception as e:
            self.logger.error(f"❌ Error importando CSV: {e}")
            raise
    
    def _procesar_fila(self, row, linea_num):
        """
        Procesa una fila del CSV.
        
        Returns:
            dict: {'estado': 'exitoso'|'error'|'omitido', 'mensaje': str}
        """
        try:
            # Obtener nombre del empleado
            nombre_empleado = row.get('Empleado', '').strip()
            if not nombre_empleado:
                return {
                    'estado': 'omitido',
                    'mensaje': f"Línea {linea_num}: Falta nombre de empleado"
                }
            
            # Buscar empleado por nombre
            empleado_id = self._buscar_empleado_por_nombre(nombre_empleado)
            if not empleado_id:
                return {
                    'estado': 'error',
                    'mensaje': f"Línea {linea_num}: Empleado '{nombre_empleado}' no encontrado"
                }
            
            # Procesar fecha
            fecha_str = row.get('Fecha', '').strip()
            if not fecha_str:
                return {
                    'estado': 'omitido',
                    'mensaje': f"Línea {linea_num}: Falta fecha"
                }
            
            fecha_bd = self._convertir_fecha(fecha_str)
            if not fecha_bd:
                return {
                    'estado': 'error',
                    'mensaje': f"Línea {linea_num}: Formato de fecha inválido '{fecha_str}'"
                }
            
            # Procesar valores numéricos
            try:
                contenedores = int(row.get('Contenedores', 0))
                lineas = int(row.get('Líneas', 0))
                horas_trabajadas = float(row.get('Horas Trabajadas', 8.0))
            except ValueError as e:
                return {
                    'estado': 'error',
                    'mensaje': f"Línea {linea_num}: Valor numérico inválido - {str(e)}"
                }
            
            # Procesar turno
            turno = row.get('Turno', 'Mañana').strip()
            if turno not in ['Mañana', 'Tarde', 'Noche']:
                turno = 'Mañana'
            
            # Procesar departamento
            departamento = row.get('Departamento', '').strip()
            if departamento and departamento not in ['LP', 'MP', 'RV', 'SC', 'SK', 'RT', 'LF', 'WW', 'RCY']:
                departamento = None
            
            # Procesar validado
            validado_str = row.get('Validado', 'No').strip().lower()
            validado = validado_str in ['si', 'sí', 'yes', '1', 'true']
            
            # Observaciones
            observaciones = row.get('Observaciones', '').strip() or None
            
            # Preparar datos para insertar
            datos = {
                'empleado_id': empleado_id,
                'fecha': fecha_bd,
                'contenedores': contenedores,
                'lineas': lineas,
                'turno': turno,
                'horas_trabajadas': horas_trabajadas,
                'observaciones': observaciones,
                'departamento': departamento,
                'validado': validado
            }
            
            # Intentar crear el registro
            try:
                self.data_manager.crear_registro(datos)
                return {
                    'estado': 'exitoso',
                    'mensaje': f"Línea {linea_num}: Importado correctamente"
                }
            except ValueError as e:
                # Registro duplicado u otro error de validación
                if "Ya existe un registro" in str(e):
                    return {
                        'estado': 'omitido',
                        'mensaje': f"Línea {linea_num}: {str(e)}"
                    }
                else:
                    return {
                        'estado': 'error',
                        'mensaje': f"Línea {linea_num}: {str(e)}"
                    }
            
        except Exception as e:
            return {
                'estado': 'error',
                'mensaje': f"Línea {linea_num}: Error procesando - {str(e)}"
            }
    
    def _buscar_empleado_por_nombre(self, nombre_completo):
        """
        Busca un empleado por su nombre completo.
        
        Returns:
            int: ID del empleado o None si no se encuentra
        """
        try:
            # Buscar por nombre y apellidos (separados por espacio)
            partes = nombre_completo.split(maxsplit=1)
            
            if len(partes) == 2:
                nombre, apellidos = partes
                
                # Buscar coincidencia exacta
                resultado = self.data_manager.db.execute_query(
                    "SELECT id FROM personal WHERE nombre = ? AND apellidos = ? AND activo = 1",
                    (nombre, apellidos)
                )
                
                if resultado:
                    return resultado[0][0]
            
            # Si no se encuentra, buscar por nombre completo en cualquier orden
            resultado = self.data_manager.db.execute_query(
                """SELECT id FROM personal 
                   WHERE (nombre || ' ' || apellidos = ? OR apellidos || ' ' || nombre = ?)
                   AND activo = 1""",
                (nombre_completo, nombre_completo)
            )
            
            if resultado:
                return resultado[0][0]
            
            # Buscar por similitud (LIKE)
            resultado = self.data_manager.db.execute_query(
                """SELECT id FROM personal 
                   WHERE (nombre LIKE ? OR apellidos LIKE ?)
                   AND activo = 1
                   LIMIT 1""",
                (f"%{nombre_completo}%", f"%{nombre_completo}%")
            )
            
            if resultado:
                return resultado[0][0]
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Error buscando empleado '{nombre_completo}': {e}")
            return None
    
    def _convertir_fecha(self, fecha_str):
        """
        Convierte diferentes formatos de fecha a formato BD (YYYY-MM-DD).
        
        Formatos soportados:
        - dd/mm/yyyy
        - dd-mm-yyyy
        - yyyy-mm-dd
        
        Returns:
            str: Fecha en formato YYYY-MM-DD o None si es inválida
        """
        formatos = [
            '%d/%m/%Y',
            '%d-%m-%Y',
            '%Y-%m-%d',
            '%d/%m/%y',
            '%d-%m-%y'
        ]
        
        for formato in formatos:
            try:
                fecha_obj = datetime.strptime(fecha_str, formato)
                return fecha_obj.strftime('%Y-%m-%d')
            except ValueError:
                continue
        
        return None
    
    def validar_csv(self, archivo_path, delimiter=';'):
        """
        Valida un archivo CSV sin importarlo.
        
        Returns:
            dict: Resumen de la validación
        """
        try:
            resultados = {
                'valido': True,
                'total_lineas': 0,
                'errores': [],
                'advertencias': []
            }
            
            with open(archivo_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file, delimiter=delimiter)
                
                # Validar headers
                headers_requeridos = ['Empleado', 'Fecha', 'Contenedores', 'Líneas']
                headers_encontrados = reader.fieldnames
                
                for header in headers_requeridos:
                    if header not in headers_encontrados:
                        resultados['valido'] = False
                        resultados['errores'].append(f"Falta columna obligatoria: '{header}'")
                
                # Validar cada línea
                linea_num = 1
                for row in reader:
                    linea_num += 1
                    resultados['total_lineas'] = linea_num - 1
                    
                    # Validar empleado
                    if not row.get('Empleado', '').strip():
                        resultados['advertencias'].append(f"Línea {linea_num}: Falta empleado")
                    
                    # Validar fecha
                    fecha_str = row.get('Fecha', '').strip()
                    if not fecha_str:
                        resultados['advertencias'].append(f"Línea {linea_num}: Falta fecha")
                    elif not self._convertir_fecha(fecha_str):
                        resultados['advertencias'].append(f"Línea {linea_num}: Formato de fecha inválido")
                    
                    # Validar valores numéricos
                    try:
                        int(row.get('Contenedores', 0))
                    except ValueError:
                        resultados['advertencias'].append(f"Línea {linea_num}: Contenedores debe ser numérico")
                    
                    try:
                        int(row.get('Líneas', 0))
                    except ValueError:
                        resultados['advertencias'].append(f"Línea {linea_num}: Líneas debe ser numérico")
            
            if resultados['errores']:
                resultados['valido'] = False
            
            return resultados
            
        except FileNotFoundError:
            return {
                'valido': False,
                'total_lineas': 0,
                'errores': ['Archivo no encontrado'],
                'advertencias': []
            }
        except Exception as e:
            return {
                'valido': False,
                'total_lineas': 0,
                'errores': [f'Error leyendo archivo: {str(e)}'],
                'advertencias': []
            }
    
    def generar_plantilla_csv(self, archivo_path):
        """
        Genera un archivo CSV de plantilla con ejemplos.
        
        Args:
            archivo_path: Ruta donde guardar la plantilla
        """
        try:
            headers = [
                'ID', 'Empleado', 'Fecha', 'Contenedores', 'Líneas', 'Turno',
                'Observaciones', 'Horas Trabajadas', 'Fecha Registro', 'Validado', 'Departamento'
            ]
            
            ejemplos = [
                {
                    'ID': '1',
                    'Empleado': 'Juan Pérez',
                    'Fecha': '01/11/2025',
                    'Contenedores': '120',
                    'Líneas': '450',
                    'Turno': 'Mañana',
                    'Observaciones': 'Buen rendimiento',
                    'Horas Trabajadas': '8',
                    'Fecha Registro': '02/11/2025',
                    'Validado': 'Sí',
                    'Departamento': 'LP'
                },
                {
                    'ID': '2',
                    'Empleado': 'María García',
                    'Fecha': '01/11/2025',
                    'Contenedores': '95',
                    'Líneas': '380',
                    'Turno': 'Tarde',
                    'Observaciones': 'Trabajo normal',
                    'Horas Trabajadas': '8',
                    'Fecha Registro': '02/11/2025',
                    'Validado': 'Sí',
                    'Departamento': 'MP'
                }
            ]
            
            with open(archivo_path, 'w', encoding='utf-8', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=headers, delimiter=';')
                writer.writeheader()
                writer.writerows(ejemplos)
            
            self.logger.info(f"✅ Plantilla CSV generada: {archivo_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error generando plantilla: {e}")
            raise
