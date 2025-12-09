"""
💾 Sistema de Base de Datos para MiCurro v2.0
============================================

Gestión centralizada de base de datos SQLite con conexiones seguras,
migraciones automáticas y operaciones CRUD optimizadas.
"""

import sqlite3
import logging
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime
import json
import shutil
from src.utils.paths import get_user_data_path

class DatabaseManager:
    """Gestor centralizado de base de datos."""
    
    def __init__(self, config=None, logger=None):
        """Inicializa el gestor de base de datos."""
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        
        # Configuración de base de datos
        if config:
            db_relative_path = config.get('database.path', 'data/db/micurro.db')
            self.db_path = get_user_data_path(db_relative_path)
            self.backup_enabled = config.get('database.backup_enabled', True)
            self.backup_interval = config.get('database.backup_interval', 24)
        else:
            self.db_path = get_user_data_path('data/db/micurro.db')
            self.backup_enabled = True
            self.backup_interval = 24
        
        # Crear directorio si no existe
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Inicializar base de datos
        self.initialize_database()
        
        self.logger.info(f"💾 Base de datos inicializada: {self.db_path}")
    
    @contextmanager
    def get_connection(self):
        """Context manager para conexiones de base de datos."""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Permite acceso por nombre de columna
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            self.logger.error(f"❌ Error en conexión de BD: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def fetch_all(self, query, params=None, as_dict: bool = False):
        """Ejecuta una consulta SELECT y devuelve todas las filas.

        Args:
            query: Sentencia SQL a ejecutar (debe ser un SELECT).
            params: Parámetros opcionales para la consulta.
            as_dict: Si es True, convierte cada fila en un dict {columna: valor}.

        Returns:
            Lista de filas (sqlite3.Row) o lista de dicts si as_dict=True.
        """
        try:
            # Reutilizamos execute_query para mantener un único punto de acceso
            results = self.execute_query(query, params=params, fetch=True)
            if not results:
                return []

            if not as_dict:
                return results

            # Convertir sqlite3.Row a dict
            return [
                {key: row[key] for key in row.keys()}
                for row in results
            ]
        except Exception as e:
            self.logger.error(f"❌ Error en fetch_all: {e}")
            raise

    def initialize_database(self):
        """Inicializa la base de datos con las tablas necesarias."""
        try:
            with self.get_connection() as conn:
                # Verificar si ya existe
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                existing_tables = [row[0] for row in cursor.fetchall()]
                
                if not existing_tables:
                    self.logger.info("🔧 Creando estructura inicial de base de datos")
                    self.create_initial_schema(conn)
                else:
                    self.logger.info(f"✅ Base de datos existente con {len(existing_tables)} tablas")
                    self.verify_and_update_schema(conn)
                
        except Exception as e:
            self.logger.error(f"❌ Error inicializando base de datos: {e}")
            raise
    
    def create_initial_schema(self, conn):
        """Crea el esquema inicial de la base de datos."""
        cursor = conn.cursor()
        
        # Tabla de empleados/personal
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS personal (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellidos TEXT NOT NULL,
                email TEXT UNIQUE,
                telefono TEXT,
                departamento TEXT,
                puesto TEXT,
                empresa TEXT,
                fecha_alta DATE,
                fecha_baja DATE,
                activo BOOLEAN DEFAULT 1,
                notas TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de vacaciones
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vacaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                empleado_id INTEGER NOT NULL,
                fecha_inicio DATE NOT NULL,
                fecha_fin DATE NOT NULL,
                dias_solicitados INTEGER NOT NULL,
                tipo_vacacion TEXT DEFAULT 'annual',
                estado TEXT DEFAULT 'pendiente',
                motivo TEXT,
                aprobado_por INTEGER,
                fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                fecha_aprobacion TIMESTAMP,
                notas TEXT,
                FOREIGN KEY (empleado_id) REFERENCES personal (id),
                FOREIGN KEY (aprobado_por) REFERENCES personal (id)
            )
        ''')
        
        # Tabla de enfermedades/bajas médicas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enfermedades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                empleado_id INTEGER NOT NULL,
                fecha_inicio DATE NOT NULL,
                fecha_fin DATE,
                tipo_baja TEXT,
                diagnostico TEXT,
                medico TEXT,
                centro_medico TEXT,
                contingencia TEXT,
                porcentaje_baja INTEGER DEFAULT 100,
                estado TEXT DEFAULT 'activa',
                documentos TEXT,
                notas TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (empleado_id) REFERENCES personal (id)
            )
        ''')
        
        # Tabla de agenda/eventos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agenda (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descripcion TEXT,
                fecha_inicio DATETIME NOT NULL,
                fecha_fin DATETIME,
                tipo_evento TEXT DEFAULT 'reunion',
                empleado_id INTEGER,
                ubicacion TEXT,
                estado TEXT DEFAULT 'programado',
                recordatorio INTEGER DEFAULT 0,
                prioridad TEXT DEFAULT 'normal',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (empleado_id) REFERENCES personal (id)
            )
        ''')
        
        # Tabla de performance/evaluaciones
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                empleado_id INTEGER NOT NULL,
                periodo_inicio DATE NOT NULL,
                periodo_fin DATE NOT NULL,
                tipo_evaluacion TEXT DEFAULT 'anual',
                puntuacion_general REAL,
                objetivos_cumplidos INTEGER,
                objetivos_totales INTEGER,
                competencias TEXT,
                fortalezas TEXT,
                areas_mejora TEXT,
                plan_desarrollo TEXT,
                evaluador_id INTEGER,
                estado TEXT DEFAULT 'pendiente',
                fecha_evaluacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notas TEXT,
                FOREIGN KEY (empleado_id) REFERENCES personal (id),
                FOREIGN KEY (evaluador_id) REFERENCES personal (id)
            )
        ''')
        
        # Tabla de performance de producción (métricas diarias)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance_produccion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                empleado_id INTEGER NOT NULL,
                fecha DATE NOT NULL,
                contenedores INTEGER DEFAULT 0,
                lineas INTEGER DEFAULT 0,
                turno TEXT DEFAULT 'Mañana',
                horas_trabajadas REAL DEFAULT 8.0,
                observaciones TEXT,
                departamento TEXT,
                validado BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (empleado_id) REFERENCES personal (id),
                UNIQUE(empleado_id, fecha)
            )
        ''')

        # Tabla de configuración del sistema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_config (
                key TEXT PRIMARY KEY,
                value TEXT,
                description TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de logs del sistema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                level TEXT,
                module TEXT,
                message TEXT,
                user_id INTEGER,
                FOREIGN KEY (user_id) REFERENCES personal (id)
            )
        ''')
        
        # Tabla de proyectos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS proyectos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                cliente TEXT,
                estado TEXT DEFAULT 'en_progreso',
                fecha_inicio DATE,
                fecha_fin DATE,
                presupuesto REAL,
                responsable_id INTEGER,
                prioridad TEXT DEFAULT 'media',
                progreso INTEGER DEFAULT 0,
                archivo_presentacion TEXT,
                notas TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (responsable_id) REFERENCES personal (id)
            )
        ''')

        # Tabla de contactos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS contactos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellidos TEXT,
                email TEXT NOT NULL UNIQUE,
                telefono TEXT,
                empresa TEXT,
                puesto TEXT,
                departamento TEXT,
                notas TEXT,
                favorito BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Tabla de configuración SMTP
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS smtp_config (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                servidor TEXT NOT NULL,
                puerto INTEGER NOT NULL,
                email TEXT NOT NULL,
                password TEXT NOT NULL,
                use_tls BOOLEAN DEFAULT 1,
                activo BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Tabla de plantillas de email
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plantillas_email (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                asunto TEXT NOT NULL,
                cuerpo TEXT NOT NULL,
                categoria TEXT DEFAULT 'general',
                variables TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Tabla de historial de emails
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historial_emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                destinatarios TEXT NOT NULL,
                asunto TEXT NOT NULL,
                cuerpo TEXT NOT NULL,
                smtp_config_id INTEGER,
                fecha_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                estado TEXT DEFAULT 'enviado',
                error TEXT,
                adjuntos TEXT,
                FOREIGN KEY (smtp_config_id) REFERENCES smtp_config (id)
            )
        ''')

        # Tabla de grupos de contactos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS grupos_contactos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                descripcion TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Tabla de relación contactos-grupos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS contactos_grupos (
                contacto_id INTEGER NOT NULL,
                grupo_id INTEGER NOT NULL,
                PRIMARY KEY (contacto_id, grupo_id),
                FOREIGN KEY (contacto_id) REFERENCES contactos (id) ON DELETE CASCADE,
                FOREIGN KEY (grupo_id) REFERENCES grupos_contactos (id) ON DELETE CASCADE
            )
        ''')

        # Insertar configuración inicial
        initial_config = [
            ('app_version', '2.0.0', 'Versión de la aplicación'),
            ('db_version', '1.4', 'Versión del esquema de base de datos'),
            ('last_backup', '', 'Última fecha de backup'),
            ('company_name', 'Mi Empresa', 'Nombre de la empresa'),
        ]
        
        for key, value, description in initial_config:
            cursor.execute(
                'INSERT OR IGNORE INTO system_config (key, value, description) VALUES (?, ?, ?)',
                (key, value, description)
            )
        
        conn.commit()
        self.logger.info("✅ Esquema inicial de base de datos creado")
    
    def verify_and_update_schema(self, conn):
        """Verifica y actualiza el esquema de la base de datos."""
        cursor = conn.cursor()
        
        # Obtener versión actual de la BD
        cursor.execute("SELECT value FROM system_config WHERE key = 'db_version'")
        result = cursor.fetchone()
        current_version = result[0] if result else '0.0'
        
        self.logger.info(f"🔍 Versión actual de BD: {current_version}")
        
        # Aplicar migraciones si es necesario
        self.apply_migrations(conn, current_version)
    
    def apply_migrations(self, conn, current_version):
        """Aplica migraciones de base de datos."""
        # Definir migraciones disponibles
        migrations = {
            '1.1': self.migrate_to_1_1,
            '1.2': self.migrate_to_1_2,
            '1.3': self.migrate_to_1_3,
            '1.4': self.migrate_to_1_4,  # Nueva migración con tablas faltantes
        }
        
        # Aplicar migraciones en orden
        for version, migration_func in migrations.items():
            if version > current_version:
                self.logger.info(f"🔄 Aplicando migración a versión {version}")
                try:
                    migration_func(conn)
                    # Actualizar versión en BD
                    cursor = conn.cursor()
                    cursor.execute(
                        "UPDATE system_config SET value = ?, updated_at = CURRENT_TIMESTAMP WHERE key = 'db_version'",
                        (version,)
                    )
                    conn.commit()
                    self.logger.info(f"✅ Migración {version} aplicada exitosamente")
                except Exception as e:
                    self.logger.error(f"❌ Error en migración {version}: {e}")
                    conn.rollback()
                    raise
    
    def migrate_to_1_1(self, conn):
        """Migración a versión 1.1 - Agregar campos adicionales."""
        cursor = conn.cursor()
        
        # Ejemplo: agregar campo salario a personal
        try:
            cursor.execute("ALTER TABLE personal ADD COLUMN salario REAL")
        except sqlite3.OperationalError:
            pass  # El campo ya existe
    
    def migrate_to_1_2(self, conn):
        """Migración a versión 1.2 - Índices para mejor rendimiento."""
        cursor = conn.cursor()
        
        # Crear índices para mejor rendimiento
        indices = [
            "CREATE INDEX IF NOT EXISTS idx_personal_activo ON personal(activo)",
            "CREATE INDEX IF NOT EXISTS idx_vacaciones_empleado ON vacaciones(empleado_id)",
            "CREATE INDEX IF NOT EXISTS idx_vacaciones_fechas ON vacaciones(fecha_inicio, fecha_fin)",
            "CREATE INDEX IF NOT EXISTS idx_enfermedades_empleado ON enfermedades(empleado_id)",
            "CREATE INDEX IF NOT EXISTS idx_agenda_fecha ON agenda(fecha_inicio)",
            "CREATE INDEX IF NOT EXISTS idx_performance_empleado ON performance(empleado_id)",
        ]
        
        for index_sql in indices:
            cursor.execute(index_sql)
    
    def migrate_to_1_3(self, conn):
        """Migración a versión 1.3 - Agregar campo empresa y validaciones."""
        cursor = conn.cursor()
        
        # Agregar campo empresa a la tabla personal
        try:
            cursor.execute("ALTER TABLE personal ADD COLUMN empresa TEXT DEFAULT 'NMPC'")
            self.logger.info("✅ Campo 'empresa' agregado a tabla personal")
        except sqlite3.OperationalError as e:
            if "duplicate column" not in str(e).lower():
                raise
            self.logger.info("ℹ️ Campo 'empresa' ya existe")
        
        # SQLite no soporta CHECK constraints en ALTER TABLE, 
        # así que usaremos triggers para validación
        
        # Trigger para validar departamento en INSERT
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS validate_departamento_insert
            BEFORE INSERT ON personal
            FOR EACH ROW
            WHEN NEW.departamento IS NOT NULL 
                AND NEW.departamento NOT IN ('LP', 'MP', 'RV', 'SC', 'SK', 'RT', 'LF', 'WW', 'RCY')
            BEGIN
                SELECT RAISE(ABORT, 'Departamento inválido. Valores permitidos: LP, MP, RV, SC, SK, RT, LF, WW, RCY');
            END;
        ''')
        
        # Trigger para validar departamento en UPDATE
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS validate_departamento_update
            BEFORE UPDATE ON personal
            FOR EACH ROW
            WHEN NEW.departamento IS NOT NULL 
                AND NEW.departamento NOT IN ('LP', 'MP', 'RV', 'SC', 'SK', 'RT', 'LF', 'WW', 'RCY')
            BEGIN
                SELECT RAISE(ABORT, 'Departamento inválido. Valores permitidos: LP, MP, RV, SC, SK, RT, LF, WW, RCY');
            END;
        ''')
        
        # Trigger para validar empresa en INSERT
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS validate_empresa_insert
            BEFORE INSERT ON personal
            FOR EACH ROW
            WHEN NEW.empresa IS NOT NULL 
                AND NEW.empresa NOT IN ('NMPC', 'STARTPEOPLE')
            BEGIN
                SELECT RAISE(ABORT, 'Empresa inválida. Valores permitidos: NMPC, STARTPEOPLE');
            END;
        ''')
        
        # Trigger para validar empresa en UPDATE
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS validate_empresa_update
            BEFORE UPDATE ON personal
            FOR EACH ROW
            WHEN NEW.empresa IS NOT NULL 
                AND NEW.empresa NOT IN ('NMPC', 'STARTPEOPLE')
            BEGIN
                SELECT RAISE(ABORT, 'Empresa inválida. Valores permitidos: NMPC, STARTPEOPLE');
            END;
        ''')
        
        self.logger.info("✅ Validaciones de departamento y empresa configuradas")
        conn.commit()

    def migrate_to_1_4(self, conn):
        """Migración a versión 1.4 - Agregar tablas de proyectos, email y contactos."""
        cursor = conn.cursor()

        # Tabla de proyectos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS proyectos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                cliente TEXT,
                estado TEXT DEFAULT 'en_progreso',
                fecha_inicio DATE,
                fecha_fin DATE,
                presupuesto REAL,
                responsable_id INTEGER,
                prioridad TEXT DEFAULT 'media',
                progreso INTEGER DEFAULT 0,
                archivo_presentacion TEXT,
                notas TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (responsable_id) REFERENCES personal (id)
            )
        ''')
        self.logger.info("✅ Tabla proyectos creada")

        # Tabla de contactos (libreta de direcciones)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS contactos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellidos TEXT,
                email TEXT NOT NULL UNIQUE,
                telefono TEXT,
                empresa TEXT,
                puesto TEXT,
                departamento TEXT,
                notas TEXT,
                favorito BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.logger.info("✅ Tabla contactos creada")

        # Tabla de configuración SMTP
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS smtp_config (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                servidor TEXT NOT NULL,
                puerto INTEGER NOT NULL,
                email TEXT NOT NULL,
                password TEXT NOT NULL,
                use_tls BOOLEAN DEFAULT 1,
                activo BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.logger.info("✅ Tabla smtp_config creada")

        # Tabla de plantillas de email
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plantillas_email (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                asunto TEXT NOT NULL,
                cuerpo TEXT NOT NULL,
                categoria TEXT DEFAULT 'general',
                variables TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.logger.info("✅ Tabla plantillas_email creada")

        # Tabla de historial de emails enviados
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historial_emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                destinatarios TEXT NOT NULL,
                asunto TEXT NOT NULL,
                cuerpo TEXT NOT NULL,
                smtp_config_id INTEGER,
                fecha_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                estado TEXT DEFAULT 'enviado',
                error TEXT,
                adjuntos TEXT,
                FOREIGN KEY (smtp_config_id) REFERENCES smtp_config (id)
            )
        ''')
        self.logger.info("✅ Tabla historial_emails creada")

        # Tabla de grupos de contactos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS grupos_contactos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                descripcion TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.logger.info("✅ Tabla grupos_contactos creada")

        # Tabla de relación contactos-grupos (muchos a muchos)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS contactos_grupos (
                contacto_id INTEGER NOT NULL,
                grupo_id INTEGER NOT NULL,
                PRIMARY KEY (contacto_id, grupo_id),
                FOREIGN KEY (contacto_id) REFERENCES contactos (id) ON DELETE CASCADE,
                FOREIGN KEY (grupo_id) REFERENCES grupos_contactos (id) ON DELETE CASCADE
            )
        ''')
        self.logger.info("✅ Tabla contactos_grupos creada")

        conn.commit()
        self.logger.info("✅ Migración 1.4 completada - Tablas de email y proyectos agregadas")

    
    def backup_database(self, backup_path=None):
        """Crea un backup de la base de datos."""
        if not self.backup_enabled:
            return False
        
        try:
            if not backup_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_path = self.db_path.parent / f"backup_micurro_{timestamp}.db"
            
            shutil.copy2(self.db_path, backup_path)
            
            # Actualizar última fecha de backup
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE system_config SET value = ?, updated_at = CURRENT_TIMESTAMP WHERE key = 'last_backup'",
                    (datetime.now().isoformat(),)
                )
                conn.commit()
            
            self.logger.info(f"💾 Backup creado: {backup_path}")
            return backup_path
            
        except Exception as e:
            self.logger.error(f"❌ Error creando backup: {e}")
            return False
    
    def get_system_info(self):
        """Obtiene información del sistema y estadísticas."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Información básica
                info = {
                    'db_path': str(self.db_path),
                    'db_size': self.db_path.stat().st_size if self.db_path.exists() else 0,
                    'tables': {},
                    'config': {}
                }
                
                # Contar registros por tabla
                tables = ['personal', 'vacaciones', 'enfermedades', 'agenda', 'performance']
                for table in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    info['tables'][table] = cursor.fetchone()[0]
                
                # Configuración del sistema
                cursor.execute("SELECT key, value FROM system_config")
                for key, value in cursor.fetchall():
                    info['config'][key] = value
                
                return info
                
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo información del sistema: {e}")
            return {}
    
    def execute_query(self, query, params=None, fetch=True):
        """Ejecuta una consulta SQL de forma segura."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                
                if fetch:
                    if query.strip().upper().startswith('SELECT'):
                        return cursor.fetchall()
                    else:
                        conn.commit()
                        return cursor.rowcount
                else:
                    conn.commit()
                    return True
                    
        except Exception as e:
            self.logger.error(f"❌ Error ejecutando consulta: {e}")
            self.logger.error(f"   Query: {query}")
            raise
    
    def close(self):
        """Cierra las conexiones de base de datos."""
        # Con context managers, las conexiones se cierran automáticamente
        self.logger.info("🔒 Gestor de base de datos cerrado")