"""
📅 Submódulo de Calendario - MiCurro v2.0
==========================================

Gestión centralizada de fechas, días laborables, festivos y validaciones.
Proporciona funcionalidades robustas de calendario para el sistema.
"""

import calendar
from datetime import datetime, date, timedelta
from typing import List, Tuple, Optional, Dict, Any
import json
from pathlib import Path
from src.utils.paths import get_user_data_path

class CalendarioError(Exception):
    """Excepción personalizada para errores del calendario."""
    pass

class CalendarioManager:
    """Gestor centralizado de funcionalidades de calendario."""
    
    def __init__(self, logger=None):
        """Inicializa el gestor de calendario."""
        self.logger = logger
        self.festivos = {}  # {año: [fechas]}
        self.config_path = get_user_data_path("data/config/festivos.json")
        self.load_festivos()
        
        if self.logger:
            self.logger.info("📅 CalendarioManager inicializado")
    
    # =====================================
    # VALIDACIÓN DE FECHAS
    # =====================================
    
    def validate_date_format(self, date_str: str, formato: str = '%d-%m-%Y') -> Tuple[bool, str, Optional[date]]:
        """
        Valida el formato de una fecha.
        
        Args:
            date_str: Cadena de fecha a validar
            formato: Formato esperado (por defecto dd-mm-yyyy)
            
        Returns:
            Tupla (es_válida, mensaje, fecha_objeto)
        """
        if not date_str or not date_str.strip():
            return False, "La fecha no puede estar vacía", None
            
        try:
            fecha_obj = datetime.strptime(date_str.strip(), formato).date()
            return True, "Fecha válida", fecha_obj
            
        except ValueError:
            return False, f"Formato de fecha inválido. Use: {formato.replace('%d', 'DD').replace('%m', 'MM').replace('%Y', 'YYYY')}", None
    
    def validate_date_range(self, fecha_inicio: str, fecha_fin: str, formato: str = '%d-%m-%Y') -> Tuple[bool, str, Optional[Tuple[date, date]]]:
        """
        Valida un rango de fechas.
        
        Args:
            fecha_inicio: Fecha de inicio
            fecha_fin: Fecha de fin
            formato: Formato de fechas
            
        Returns:
            Tupla (es_válido, mensaje, (fecha_inicio_obj, fecha_fin_obj))
        """
        # Validar fecha inicio
        valid_inicio, msg_inicio, inicio_obj = self.validate_date_format(fecha_inicio, formato)
        if not valid_inicio:
            return False, f"Fecha inicio: {msg_inicio}", None
            
        # Validar fecha fin
        valid_fin, msg_fin, fin_obj = self.validate_date_format(fecha_fin, formato)
        if not valid_fin:
            return False, f"Fecha fin: {msg_fin}", None
            
        # Validar que la fecha fin sea posterior o igual a la fecha inicio
        if fin_obj < inicio_obj:
            return False, "La fecha fin debe ser posterior o igual a la fecha inicio", None
            
        # Validar que las fechas no sean demasiado en el pasado o futuro
        hoy = date.today()
        max_pasado = hoy - timedelta(days=365 * 5)  # 5 años atrás
        max_futuro = hoy + timedelta(days=365 * 2)   # 2 años adelante
        
        if inicio_obj < max_pasado:
            return False, "La fecha inicio es demasiado antigua (máximo 5 años atrás)", None
            
        if fin_obj > max_futuro:
            return False, "La fecha fin es demasiado lejana (máximo 2 años adelante)", None
            
        return True, "Rango de fechas válido", (inicio_obj, fin_obj)
    
    def validate_vacation_period(self, fecha_inicio: str, fecha_fin: str, empleado_id: int = None, 
                                db_manager=None) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Valida un período de vacaciones completo.
        
        Args:
            fecha_inicio: Fecha de inicio
            fecha_fin: Fecha de fin
            empleado_id: ID del empleado (opcional, para validar solapamientos)
            db_manager: Gestor de base de datos
            
        Returns:
            Tupla (es_válido, mensaje, info_adicional)
        """
        # Validar rango básico
        valid_range, msg_range, fechas_obj = self.validate_date_range(fecha_inicio, fecha_fin)
        if not valid_range:
            return False, msg_range, {}
            
        inicio_obj, fin_obj = fechas_obj
        
        # Calcular información del período
        info = self.get_period_info(inicio_obj, fin_obj)
        
        # Validaciones adicionales
        warnings = []
        
        # Verificar si incluye muchos días no laborables
        porcentaje_no_laborables = (info['dias_totales'] - info['dias_laborables']) / info['dias_totales'] * 100
        if porcentaje_no_laborables > 70:
            warnings.append(f"El período incluye {porcentaje_no_laborables:.0f}% de días no laborables")
            
        # Verificar período muy largo
        if info['dias_laborables'] > 20:
            warnings.append(f"Período muy extenso: {info['dias_laborables']} días laborables")
            
        # Verificar solapamientos si se proporciona empleado y DB
        if empleado_id and db_manager:
            solapamientos = self.check_overlapping_vacations(inicio_obj, fin_obj, empleado_id, db_manager)
            if solapamientos:
                return False, f"Conflicto: Ya existe una solicitud en este período", {'solapamientos': solapamientos}
        
        # Preparar mensaje
        mensaje = "Período válido"
        if warnings:
            mensaje += f" (Advertencias: {'; '.join(warnings)})"
            
        info['warnings'] = warnings
        return True, mensaje, info
    
    # =====================================
    # CÁLCULO DE DÍAS
    # =====================================
    
    def calculate_working_days(self, fecha_inicio: date, fecha_fin: date, 
                              incluir_festivos: bool = True) -> Dict[str, int]:
        """
        Calcula días laborables entre dos fechas.
        
        Args:
            fecha_inicio: Fecha de inicio
            fecha_fin: Fecha de fin
            incluir_festivos: Si incluir festivos en el cálculo
            
        Returns:
            Diccionario con información detallada de días
        """
        if fecha_fin < fecha_inicio:
            raise CalendarioError("La fecha fin debe ser posterior a la fecha inicio")
            
        dias_totales = (fecha_fin - fecha_inicio).days + 1
        dias_laborables = 0
        dias_weekend = 0
        dias_festivos = 0
        
        fechas_festivos = []
        fechas_weekend = []
        
        current_date = fecha_inicio
        while current_date <= fecha_fin:
            # Verificar si es fin de semana
            if current_date.weekday() >= 5:  # 5=Sábado, 6=Domingo
                dias_weekend += 1
                fechas_weekend.append(current_date)
            # Verificar si es festivo
            elif incluir_festivos and self.is_festivo(current_date):
                dias_festivos += 1
                fechas_festivos.append(current_date)
            else:
                dias_laborables += 1
                
            current_date += timedelta(days=1)
        
        return {
            'dias_totales': dias_totales,
            'dias_laborables': dias_laborables,
            'dias_weekend': dias_weekend,
            'dias_festivos': dias_festivos,
            'fechas_festivos': fechas_festivos,
            'fechas_weekend': fechas_weekend,
            'porcentaje_laborables': round((dias_laborables / dias_totales * 100), 1) if dias_totales > 0 else 0
        }
    
    def get_period_info(self, fecha_inicio: date, fecha_fin: date) -> Dict[str, Any]:
        """
        Obtiene información completa de un período.
        
        Args:
            fecha_inicio: Fecha de inicio
            fecha_fin: Fecha de fin
            
        Returns:
            Diccionario con información detallada
        """
        dias_info = self.calculate_working_days(fecha_inicio, fecha_fin)
        
        # Información adicional
        info = {
            **dias_info,
            'fecha_inicio': fecha_inicio,
            'fecha_fin': fecha_fin,
            'duracion_semanas': round((fecha_fin - fecha_inicio).days / 7, 1),
            'meses_involucrados': self.get_months_in_period(fecha_inicio, fecha_fin),
            'años_involucrados': list(range(fecha_inicio.year, fecha_fin.year + 1))
        }
        
        return info
    
    def get_months_in_period(self, fecha_inicio: date, fecha_fin: date) -> List[Tuple[int, int]]:
        """
        Obtiene los meses involucrados en un período.
        
        Returns:
            Lista de tuplas (año, mes)
        """
        meses = []
        current = fecha_inicio.replace(day=1)
        fin_month = fecha_fin.replace(day=1)
        
        while current <= fin_month:
            meses.append((current.year, current.month))
            # Siguiente mes
            if current.month == 12:
                current = current.replace(year=current.year + 1, month=1)
            else:
                current = current.replace(month=current.month + 1)
                
        return meses
    
    # =====================================
    # GESTIÓN DE FESTIVOS
    # =====================================
    
    def load_festivos(self):
        """Carga los festivos desde archivo de configuración."""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Convertir strings a objetos date
                    for año, fechas in data.items():
                        self.festivos[int(año)] = [
                            datetime.strptime(fecha, '%Y-%m-%d').date() 
                            for fecha in fechas
                        ]
            else:
                # Crear configuración por defecto
                self.create_default_festivos()
                
        except Exception as e:
            if self.logger:
                self.logger.warning(f"⚠️ Error cargando festivos: {e}")
            self.create_default_festivos()
        
        # Asegurar que siempre tengamos festivos para años actuales
        if not self.festivos:
            self.create_default_festivos()
    
    def create_default_festivos(self):
        """Crea configuración por defecto de festivos (España + Holanda)."""
        año_actual = date.today().year
        
        # Festivos fijos España
        festivos_españa = [
            (1, 1),   # Año Nuevo
            (1, 6),   # Reyes Magos
            (5, 1),   # Día del Trabajo
            (8, 15),  # Asunción de la Virgen
            (10, 12), # Día de la Hispanidad
            (11, 1),  # Todos los Santos
            (12, 6),  # Día de la Constitución
            (12, 8),  # Inmaculada Concepción
            (12, 25), # Navidad
        ]
        
        # Festivos fijos Holanda (Países Bajos)
        festivos_holanda = [
            (1, 1),   # Nieuwjaar (Año Nuevo)
            (5, 4),   # Dodenherdenking (Día del Recuerdo) - conmemoración
            (5, 5),   # Bevrijdingsdag (Día de la Liberación)
            (12, 25), # Eerste Kerstdag (Primer día de Navidad)
            (12, 26), # Tweede Kerstdag (Segundo día de Navidad)
        ]
        
        # Festivos solo España
        festivos_solo_españa = [
            (1, 6),   # Reyes Magos (solo España)
            (8, 15),  # Asunción de la Virgen (solo España)
            (10, 12), # Día de la Hispanidad (solo España)
            (11, 1),  # Todos los Santos (solo España)
            (12, 6),  # Día de la Constitución (solo España)
            (12, 8),  # Inmaculada Concepción (solo España)
        ]
        
        # Combinar todos los festivos
        festivos_comunes = [(1, 1), (5, 1), (12, 25)]  # Comunes a ambos países
        todos_los_festivos = set(festivos_comunes + festivos_holanda + festivos_solo_españa)
        
        # Crear festivos para rango amplio de años (incluye años de prueba)
        for año in range(año_actual - 1, año_actual + 3):
            if año not in self.festivos:
                self.festivos[año] = []
            
            # Agregar festivos fijos
            for mes, dia in todos_los_festivos:
                fecha_festivo = date(año, mes, dia)
                if fecha_festivo not in self.festivos[año]:
                    self.festivos[año].append(fecha_festivo)
            
            # Agregar festivos variables para Holanda
            self._add_dutch_variable_holidays(año)
            
            # Ordenar fechas
            self.festivos[año].sort()
            
        self.save_festivos()
    
    def _add_dutch_variable_holidays(self, año):
        """Agrega festivos variables holandeses para un año específico."""
        try:
            # Calcular Pascua (Easter) usando algoritmo
            easter = self._calculate_easter(año)
            
            # Festivos basados en Pascua
            easter_holidays = [
                (easter - timedelta(days=2), "Goede Vrijdag (Viernes Santo)"),      # Viernes Santo
                (easter + timedelta(days=1), "Tweede Paasdag (Lunes de Pascua)"),   # Lunes de Pascua
                (easter + timedelta(days=39), "Hemelvaart (Ascensión)"),            # Ascensión (39 días después)
                (easter + timedelta(days=50), "Tweede Pinksterdag (Lunes de Pentecostés)"), # Lunes de Pentecostés
            ]
            
            # Agregar festivos de Pascua
            for fecha_festivo, nombre in easter_holidays:
                if fecha_festivo not in self.festivos[año]:
                    self.festivos[año].append(fecha_festivo)
            
            # Koningsdag especial: si cae en domingo, se celebra el sábado
            koningsdag = date(año, 4, 27)
            if koningsdag.weekday() == 6:  # Si es domingo
                koningsdag = date(año, 4, 26)  # Se celebra el sábado
            
            if koningsdag not in self.festivos[año]:
                self.festivos[año].append(koningsdag)
                
        except Exception as e:
            if self.logger:
                self.logger.warning(f"⚠️ Error calculando festivos holandeses para {año}: {e}")
    
    def _calculate_easter(self, año):
        """Calcula la fecha de Pascua para un año dado usando el algoritmo de Gregorian."""
        # Algoritmo para calcular Pascua en el calendario Gregoriano
        a = año % 19
        b = año // 100
        c = año % 100
        d = b // 4
        e = b % 4
        f = (b + 8) // 25
        g = (b - f + 1) // 3
        h = (19 * a + b - d - g + 15) % 30
        i = c // 4
        k = c % 4
        l = (32 + 2 * e + 2 * i - h - k) % 7
        m = (a + 11 * h + 22 * l) // 451
        n = (h + l - 7 * m + 114) // 31
        p = (h + l - 7 * m + 114) % 31
        
        return date(año, n, p + 1)
    
    def save_festivos(self):
        """Guarda los festivos en archivo."""
        try:
            # Crear directorio si no existe
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Convertir dates a strings para JSON
            data = {}
            for año, fechas in self.festivos.items():
                data[str(año)] = [fecha.strftime('%Y-%m-%d') for fecha in fechas]
                
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            if self.logger:
                self.logger.error(f"❌ Error guardando festivos: {e}")
            # No fallar silenciosamente en pruebas
            pass
    
    def is_festivo(self, fecha: date) -> bool:
        """Verifica si una fecha es festivo."""
        año = fecha.year
        return año in self.festivos and fecha in self.festivos[año]
    
    def is_festivo_holandes(self, fecha: date) -> bool:
        """Verifica si una fecha es un festivo específicamente holandés."""
        # Festivos específicamente holandeses
        festivos_holandeses_fijos = [
            (4, 27),  # Koningsdag (puede ser 26 si 27 es domingo)
            (4, 26),  # Koningsdag alternativo
            (5, 4),   # Dodenherdenking
            (5, 5),   # Bevrijdingsdag
            (12, 26), # Tweede Kerstdag
        ]
        
        mes_dia = (fecha.month, fecha.day)
        
        # Verificar festivos fijos holandeses
        if mes_dia in festivos_holandeses_fijos:
            return True
        
        # Verificar festivos variables holandeses (basados en Pascua)
        if self.is_festivo(fecha):
            try:
                año = fecha.year
                easter = self._calculate_easter(año)
                
                # Fechas de Pascua holandesas
                fechas_pascua_holandesas = [
                    easter - timedelta(days=2),  # Goede Vrijdag
                    easter + timedelta(days=1),  # Tweede Paasdag
                    easter + timedelta(days=39), # Hemelvaart
                    easter + timedelta(days=50), # Tweede Pinksterdag
                ]
                
                return fecha in fechas_pascua_holandesas
            except:
                pass
        
        return False
    
    def add_festivo(self, fecha: date, nombre: str = ""):
        """Agrega un festivo."""
        año = fecha.year
        if año not in self.festivos:
            self.festivos[año] = []
            
        if fecha not in self.festivos[año]:
            self.festivos[año].append(fecha)
            self.festivos[año].sort()
            self.save_festivos()
            
            if self.logger:
                self.logger.info(f"📅 Festivo agregado: {fecha} - {nombre}")
    
    def remove_festivo(self, fecha: date):
        """Elimina un festivo."""
        año = fecha.year
        if año in self.festivos and fecha in self.festivos[año]:
            self.festivos[año].remove(fecha)
            self.save_festivos()
            
            if self.logger:
                self.logger.info(f"📅 Festivo eliminado: {fecha}")
    
    def get_festivos_año(self, año: int) -> List[date]:
        """Obtiene todos los festivos de un año."""
        return self.festivos.get(año, []).copy()
    
    # =====================================
    # UTILIDADES DE CALENDARIO
    # =====================================
    
    def get_calendar_month(self, año: int, mes: int) -> Dict[str, Any]:
        """
        Obtiene información completa de un mes calendario.
        
        Returns:
            Diccionario con información del mes
        """
        cal = calendar.monthcalendar(año, mes)
        
        # Información básica
        info = {
            'año': año,
            'mes': mes,
            'nombre_mes': calendar.month_name[mes],
            'dias_mes': calendar.monthrange(año, mes)[1],
            'primer_dia_semana': calendar.monthrange(año, mes)[0],  # 0=Lunes
            'semanas': cal,
            'festivos': [],
            'dias_laborables': 0
        }
        
        # Analizar festivos y días laborables
        for dia in range(1, info['dias_mes'] + 1):
            fecha = date(año, mes, dia)
            
            if self.is_festivo(fecha):
                info['festivos'].append(dia)
            elif fecha.weekday() < 5:  # Lunes a Viernes
                info['dias_laborables'] += 1
        
        return info
    
    def check_overlapping_vacations(self, fecha_inicio: date, fecha_fin: date, 
                                  empleado_id: int, db_manager) -> List[Dict]:
        """
        Verifica solapamientos con vacaciones existentes.
        
        Args:
            fecha_inicio: Fecha inicio nueva solicitud
            fecha_fin: Fecha fin nueva solicitud
            empleado_id: ID del empleado
            db_manager: Gestor de base de datos
            
        Returns:
            Lista de solicitudes que se solapan
        """
        try:
            # Buscar vacaciones aprobadas que se solapen
            query = """
                SELECT id, fecha_inicio, fecha_fin, dias_solicitados, tipo_vacacion, estado
                FROM vacaciones 
                WHERE empleado_id = ? 
                AND estado IN ('aprobada', 'pendiente')
                AND (
                    (fecha_inicio <= ? AND fecha_fin >= ?) OR
                    (fecha_inicio <= ? AND fecha_fin >= ?) OR
                    (fecha_inicio >= ? AND fecha_fin <= ?)
                )
            """
            
            inicio_str = fecha_inicio.strftime('%d-%m-%Y')
            fin_str = fecha_fin.strftime('%d-%m-%Y')
            
            resultados = db_manager.execute_query(
                query, 
                (empleado_id, inicio_str, inicio_str, fin_str, fin_str, inicio_str, fin_str)
            )
            
            solapamientos = []
            for row in resultados:
                solapamientos.append({
                    'id': row[0],
                    'fecha_inicio': row[1],
                    'fecha_fin': row[2],
                    'dias_solicitados': row[3],
                    'tipo_vacacion': row[4],
                    'estado': row[5]
                })
                
            return solapamientos
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"❌ Error verificando solapamientos: {e}")
            return []
    
    def format_date(self, fecha: date, formato: str = '%d-%m-%Y') -> str:
        """Formatea una fecha."""
        return fecha.strftime(formato)
    
    def parse_date(self, fecha_str: str, formato: str = '%d-%m-%Y') -> date:
        """Parsea una fecha desde string."""
        return datetime.strptime(fecha_str, formato).date()
    
    def get_date_info(self, fecha: date) -> Dict[str, Any]:
        """Obtiene información completa de una fecha."""
        return {
            'fecha': fecha,
            'fecha_str': self.format_date(fecha),
            'año': fecha.year,
            'mes': fecha.month,
            'dia': fecha.day,
            'nombre_mes': calendar.month_name[fecha.month],
            'dia_semana': fecha.weekday(),
            'nombre_dia': calendar.day_name[fecha.weekday()],
            'es_weekend': fecha.weekday() >= 5,
            'es_festivo': self.is_festivo(fecha),
            'es_laborable': fecha.weekday() < 5 and not self.is_festivo(fecha)
        }
    
    # =====================================
    # MÉTODOS DE CONVENIENCIA
    # =====================================
    
    def get_next_working_day(self, fecha: date) -> date:
        """Obtiene el siguiente día laborable."""
        siguiente = fecha + timedelta(days=1)
        while siguiente.weekday() >= 5 or self.is_festivo(siguiente):
            siguiente += timedelta(days=1)
        return siguiente
    
    def get_previous_working_day(self, fecha: date) -> date:
        """Obtiene el día laborable anterior."""
        anterior = fecha - timedelta(days=1)
        while anterior.weekday() >= 5 or self.is_festivo(anterior):
            anterior -= timedelta(days=1)
        return anterior
    
    def is_working_day(self, fecha: date) -> bool:
        """Verifica si una fecha es día laborable."""
        return fecha.weekday() < 5 and not self.is_festivo(fecha)
    
    def get_working_days_in_month(self, año: int, mes: int) -> int:
        """Obtiene el número de días laborables en un mes."""
        primer_dia = date(año, mes, 1)
        ultimo_dia = date(año, mes, calendar.monthrange(año, mes)[1])
        
        info = self.calculate_working_days(primer_dia, ultimo_dia)
        return info['dias_laborables']