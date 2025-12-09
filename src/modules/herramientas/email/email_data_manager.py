"""
Email Data Manager - Gestión de datos del módulo de email
==========================================================

Maneja todas las operaciones de base de datos para:
- Contactos
- Grupos de contactos
- Historial de emails
- Plantillas de email
- Configuración SMTP
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from email_validator import validate_email, EmailNotValidError


class EmailDataManager:
    """Gestor de datos para el módulo de email."""

    def __init__(self, db_path: str = "data/db/micurro.db"):
        """
        Inicializa el gestor de datos.

        Args:
            db_path: Ruta a la base de datos SQLite
        """
        self.db_path = Path(db_path)

        if not self.db_path.exists():
            raise FileNotFoundError(f"Base de datos no encontrada: {db_path}")

    def _get_connection(self) -> sqlite3.Connection:
        """Crea y retorna una conexión a la base de datos."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Permite acceder a columnas por nombre
        return conn

    # ==================== CONTACTOS ====================

    def agregar_contacto(self, nombre: str, email: str, telefono: str = None,
                        empresa: str = None, cargo: str = None, categoria: str = None,
                        empleado_id: int = None, notas: str = None) -> Tuple[bool, str, Optional[int]]:
        """
        Agrega un nuevo contacto a la libreta.

        Args:
            nombre: Nombre del contacto
            email: Dirección de email (será validada)
            telefono: Teléfono opcional
            empresa: Empresa del contacto
            cargo: Cargo en la empresa
            categoria: Categoría del contacto
            empleado_id: ID del empleado si está vinculado a tabla personal
            notas: Notas adicionales

        Returns:
            Tupla (éxito, mensaje, id_contacto)
        """
        # Validar email
        try:
            valid = validate_email(email)
            email = valid.email  # Normalizado
        except EmailNotValidError as e:
            return False, f"Email inválido: {str(e)}", None

        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Verificar si el email ya existe
            cursor.execute("SELECT id FROM contactos WHERE email = ?", (email,))
            if cursor.fetchone():
                conn.close()
                return False, f"El email '{email}' ya existe en la libreta", None

            # Insertar contacto
            cursor.execute("""
                INSERT INTO contactos 
                (nombre, email, telefono, empresa, cargo, categoria, empleado_id, notas)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (nombre, email, telefono, empresa, cargo, categoria, empleado_id, notas))

            contacto_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return True, f"Contacto '{nombre}' agregado exitosamente", contacto_id

        except Exception as e:
            return False, f"Error al agregar contacto: {str(e)}", None

    def obtener_contacto(self, contacto_id: int) -> Optional[Dict]:
        """
        Obtiene un contacto por su ID.

        Args:
            contacto_id: ID del contacto

        Returns:
            Diccionario con los datos del contacto o None si no existe
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM contactos WHERE id = ?", (contacto_id,))
            row = cursor.fetchone()
            conn.close()

            if row:
                return dict(row)
            return None

        except Exception as e:
            print(f"Error al obtener contacto: {e}")
            return None

    def obtener_todos_contactos(self, activos_solo: bool = True) -> List[Dict]:
        """
        Obtiene todos los contactos de la libreta.

        Args:
            activos_solo: Si True, solo retorna contactos activos

        Returns:
            Lista de diccionarios con los datos de los contactos
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if activos_solo:
                cursor.execute("""
                    SELECT * FROM contactos 
                    WHERE activo = 1 
                    ORDER BY nombre
                """)
            else:
                cursor.execute("SELECT * FROM contactos ORDER BY nombre")

            contactos = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return contactos

        except Exception as e:
            print(f"Error al obtener contactos: {e}")
            return []

    def buscar_contactos(self, termino: str) -> List[Dict]:
        """
        Busca contactos por nombre, email o empresa.

        Args:
            termino: Término de búsqueda

        Returns:
            Lista de contactos que coinciden con el término
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            termino_like = f"%{termino}%"
            cursor.execute("""
                SELECT * FROM contactos 
                WHERE activo = 1 
                AND (nombre LIKE ? OR email LIKE ? OR empresa LIKE ?)
                ORDER BY nombre
            """, (termino_like, termino_like, termino_like))

            contactos = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return contactos

        except Exception as e:
            print(f"Error al buscar contactos: {e}")
            return []

    def actualizar_contacto(self, contacto_id: int, **kwargs) -> Tuple[bool, str]:
        """
        Actualiza los datos de un contacto.

        Args:
            contacto_id: ID del contacto a actualizar
            **kwargs: Campos a actualizar (nombre, email, telefono, etc.)

        Returns:
            Tupla (éxito, mensaje)
        """
        # Validar email si se está actualizando
        if 'email' in kwargs:
            try:
                valid = validate_email(kwargs['email'])
                kwargs['email'] = valid.email
            except EmailNotValidError as e:
                return False, f"Email inválido: {str(e)}"

        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Verificar que el contacto existe
            cursor.execute("SELECT id FROM contactos WHERE id = ?", (contacto_id,))
            if not cursor.fetchone():
                conn.close()
                return False, f"Contacto con ID {contacto_id} no encontrado"

            # Construir query dinámicamente
            campos_validos = ['nombre', 'email', 'telefono', 'empresa', 'cargo',
                            'categoria', 'empleado_id', 'notas', 'activo']

            updates = []
            valores = []

            for campo, valor in kwargs.items():
                if campo in campos_validos:
                    updates.append(f"{campo} = ?")
                    valores.append(valor)

            if not updates:
                conn.close()
                return False, "No se proporcionaron campos válidos para actualizar"

            # Agregar updated_at
            updates.append("updated_at = CURRENT_TIMESTAMP")
            valores.append(contacto_id)

            query = f"UPDATE contactos SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, valores)

            conn.commit()
            conn.close()

            return True, "Contacto actualizado exitosamente"

        except Exception as e:
            return False, f"Error al actualizar contacto: {str(e)}"

    def eliminar_contacto(self, contacto_id: int, soft_delete: bool = True) -> Tuple[bool, str]:
        """
        Elimina un contacto de la libreta.

        Args:
            contacto_id: ID del contacto a eliminar
            soft_delete: Si True, marca como inactivo. Si False, elimina de BD

        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if soft_delete:
                cursor.execute("UPDATE contactos SET activo = 0 WHERE id = ?", (contacto_id,))
                mensaje = "Contacto desactivado exitosamente"
            else:
                cursor.execute("DELETE FROM contactos WHERE id = ?", (contacto_id,))
                mensaje = "Contacto eliminado permanentemente"

            if cursor.rowcount == 0:
                conn.close()
                return False, f"Contacto con ID {contacto_id} no encontrado"

            conn.commit()
            conn.close()

            return True, mensaje

        except Exception as e:
            return False, f"Error al eliminar contacto: {str(e)}"

    # ==================== GRUPOS DE CONTACTOS ====================

    def agregar_grupo(self, nombre: str, descripcion: str = None,
                     color: str = "#3498db") -> Tuple[bool, str, Optional[int]]:
        """
        Crea un nuevo grupo de contactos.

        Args:
            nombre: Nombre del grupo
            descripcion: Descripción opcional
            color: Color en formato hex

        Returns:
            Tupla (éxito, mensaje, id_grupo)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO grupos_contactos (nombre, descripcion, color)
                VALUES (?, ?, ?)
            """, (nombre, descripcion, color))

            grupo_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return True, f"Grupo '{nombre}' creado exitosamente", grupo_id

        except sqlite3.IntegrityError:
            return False, f"El grupo '{nombre}' ya existe", None
        except Exception as e:
            return False, f"Error al crear grupo: {str(e)}", None

    def obtener_grupos(self) -> List[Dict]:
        """
        Obtiene todos los grupos de contactos.

        Returns:
            Lista de grupos con conteo de contactos
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT 
                    g.id,
                    g.nombre,
                    g.descripcion,
                    g.color,
                    g.created_at,
                    COUNT(cg.contacto_id) as total_contactos
                FROM grupos_contactos g
                LEFT JOIN contactos_grupos cg ON g.id = cg.grupo_id
                GROUP BY g.id
                ORDER BY g.nombre
            """)

            grupos = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return grupos

        except Exception as e:
            print(f"Error al obtener grupos: {e}")
            return []

    def agregar_contacto_a_grupo(self, contacto_id: int, grupo_id: int) -> Tuple[bool, str]:
        """
        Agrega un contacto a un grupo.

        Args:
            contacto_id: ID del contacto
            grupo_id: ID del grupo

        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO contactos_grupos (contacto_id, grupo_id)
                VALUES (?, ?)
            """, (contacto_id, grupo_id))

            conn.commit()
            conn.close()

            return True, "Contacto agregado al grupo"

        except sqlite3.IntegrityError:
            return False, "El contacto ya está en este grupo"
        except Exception as e:
            return False, f"Error: {str(e)}"

    def quitar_contacto_de_grupo(self, contacto_id: int, grupo_id: int) -> Tuple[bool, str]:
        """
        Quita un contacto de un grupo.

        Args:
            contacto_id: ID del contacto
            grupo_id: ID del grupo

        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM contactos_grupos 
                WHERE contacto_id = ? AND grupo_id = ?
            """, (contacto_id, grupo_id))

            if cursor.rowcount == 0:
                conn.close()
                return False, "El contacto no estaba en este grupo"

            conn.commit()
            conn.close()

            return True, "Contacto quitado del grupo"

        except Exception as e:
            return False, f"Error: {str(e)}"

    def obtener_contactos_de_grupo(self, grupo_id: int) -> List[Dict]:
        """
        Obtiene todos los contactos de un grupo específico.

        Args:
            grupo_id: ID del grupo

        Returns:
            Lista de contactos del grupo
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT c.* 
                FROM contactos c
                INNER JOIN contactos_grupos cg ON c.id = cg.contacto_id
                WHERE cg.grupo_id = ? AND c.activo = 1
                ORDER BY c.nombre
            """, (grupo_id,))

            contactos = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return contactos

        except Exception as e:
            print(f"Error al obtener contactos del grupo: {e}")
            return []

    def obtener_grupos_de_contacto(self, contacto_id: int) -> List[Dict]:
        """
        Obtiene todos los grupos a los que pertenece un contacto.

        Args:
            contacto_id: ID del contacto

        Returns:
            Lista de grupos del contacto
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT g.* 
                FROM grupos_contactos g
                INNER JOIN contactos_grupos cg ON g.id = cg.grupo_id
                WHERE cg.contacto_id = ?
                ORDER BY g.nombre
            """, (contacto_id,))

            grupos = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return grupos

        except Exception as e:
            print(f"Error al obtener grupos del contacto: {e}")
            return []

    # ==================== PLANTILLAS ====================

    def obtener_plantillas(self, categoria: str = None) -> List[Dict]:
        """
        Obtiene plantillas de email.

        Args:
            categoria: Filtrar por categoría (opcional)

        Returns:
            Lista de plantillas
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if categoria:
                cursor.execute("""
                    SELECT * FROM plantillas_email 
                    WHERE activo = 1 AND categoria = ?
                    ORDER BY nombre
                """, (categoria,))
            else:
                cursor.execute("""
                    SELECT * FROM plantillas_email 
                    WHERE activo = 1 
                    ORDER BY nombre
                """)

            plantillas = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return plantillas

        except Exception as e:
            print(f"Error al obtener plantillas: {e}")
            return []

    def obtener_plantilla(self, plantilla_id: int) -> Optional[Dict]:
        """
        Obtiene una plantilla específica.

        Args:
            plantilla_id: ID de la plantilla

        Returns:
            Diccionario con los datos de la plantilla
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM plantillas_email WHERE id = ?", (plantilla_id,))
            row = cursor.fetchone()
            conn.close()

            if row:
                return dict(row)
            return None

        except Exception as e:
            print(f"Error al obtener plantilla: {e}")
            return None

    # ==================== HISTORIAL ====================

    def registrar_email_enviado(self, asunto: str, cuerpo: str, destinatarios: List[str],
                               cc: List[str] = None, cco: List[str] = None,
                               adjuntos: List[Dict] = None, estado: str = "enviado",
                               error: str = None, cuenta_smtp: str = None) -> Tuple[bool, str, Optional[int]]:
        """
        Registra un email enviado en el historial.

        Args:
            asunto: Asunto del email
            cuerpo: Cuerpo del email
            destinatarios: Lista de emails destinatarios
            cc: Lista de emails en copia
            cco: Lista de emails en copia oculta
            adjuntos: Lista de archivos adjuntos
            estado: Estado del envío ('enviado', 'fallido', 'pendiente')
            error: Mensaje de error si falló
            cuenta_smtp: Email desde el que se envió

        Returns:
            Tupla (éxito, mensaje, id_historial)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Convertir listas a JSON
            destinatarios_json = json.dumps(destinatarios)
            cc_json = json.dumps(cc) if cc else None
            cco_json = json.dumps(cco) if cco else None
            adjuntos_json = json.dumps(adjuntos) if adjuntos else None

            cursor.execute("""
                INSERT INTO historial_emails 
                (asunto, cuerpo, destinatarios, cc, cco, adjuntos, estado, error, cuenta_smtp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (asunto, cuerpo, destinatarios_json, cc_json, cco_json,
                  adjuntos_json, estado, error, cuenta_smtp))

            historial_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return True, "Email registrado en historial", historial_id

        except Exception as e:
            return False, f"Error al registrar email: {str(e)}", None

    def obtener_historial_emails(self, limite: int = 50) -> List[Dict]:
        """
        Obtiene el historial de emails enviados.

        Args:
            limite: Número máximo de registros a retornar

        Returns:
            Lista de emails del historial
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM historial_emails 
                ORDER BY fecha_envio DESC 
                LIMIT ?
            """, (limite,))

            historial = []
            for row in cursor.fetchall():
                item = dict(row)
                # Parsear JSON
                item['destinatarios'] = json.loads(item['destinatarios'])
                if item['cc']:
                    item['cc'] = json.loads(item['cc'])
                if item['cco']:
                    item['cco'] = json.loads(item['cco'])
                if item['adjuntos']:
                    item['adjuntos'] = json.loads(item['adjuntos'])
                historial.append(item)

            conn.close()
            return historial

        except Exception as e:
            print(f"Error al obtener historial: {e}")
            return []

    # ==================== SINCRONIZACIÓN CON PERSONAL ====================

    def sincronizar_empleados_como_contactos(self) -> Tuple[bool, str, int]:
        """
        Sincroniza la tabla personal con contactos.
        Agrega empleados que no estén ya en contactos.

        Returns:
            Tupla (éxito, mensaje, cantidad_sincronizada)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Obtener empleados que no están en contactos
            # Verifica tanto por empleado_id como por email para evitar duplicados
            cursor.execute("""
                SELECT p.id, p.nombre, p.apellidos, p.email, p.telefono, p.departamento
                FROM personal p
                WHERE p.activo = 1 
                AND p.email IS NOT NULL 
                AND p.email != ''
                AND NOT EXISTS (
                    SELECT 1 FROM contactos c 
                    WHERE c.empleado_id = p.id OR c.email = p.email
                )
            """)

            empleados = cursor.fetchall()
            cantidad = 0
            errores = []

            for emp in empleados:
                nombre_completo = f"{emp['nombre']} {emp['apellidos']}".strip()

                # Validar email antes de insertar
                try:
                    valid = validate_email(emp['email'])
                    email = valid.email

                    cursor.execute("""
                        INSERT INTO contactos 
                        (nombre, email, telefono, categoria, empleado_id, notas)
                        VALUES (?, ?, ?, 'Empleado', ?, 'Sincronizado desde Personal')
                    """, (nombre_completo, email, emp['telefono'], emp['id']))

                    cantidad += 1

                except EmailNotValidError as e:
                    # Saltar emails inválidos
                    errores.append(f"{nombre_completo}: email inválido")
                    continue
                except Exception as e:
                    # Capturar otros errores
                    errores.append(f"{nombre_completo}: {str(e)}")
                    continue

            conn.commit()
            conn.close()

            # Construir mensaje
            if cantidad > 0:
                mensaje = f"Se sincronizaron {cantidad} empleados como contactos"
                if errores:
                    mensaje += f" ({len(errores)} omitidos)"
                return True, mensaje, cantidad
            else:
                if errores:
                    return True, f"No se sincronizó ningún empleado. {len(errores)} omitidos por errores (emails inválidos o duplicados)", 0
                else:
                    return True, "No hay nuevos empleados para sincronizar. Todos los empleados activos ya están en contactos", 0

        except Exception as e:
            return False, f"Error al sincronizar: {str(e)}", 0

    # ==================== CONFIGURACIÓN SMTP ====================

    def agregar_config_smtp(self, nombre_config: str, servidor: str, puerto: int,
                           usuario: str, password_encrypted: bytes, usar_tls: bool = True,
                           usar_ssl: bool = False, email_remitente: str = None,
                           nombre_remitente: str = None, firma: str = None,
                           predeterminado: bool = False) -> Tuple[bool, str, Optional[int]]:
        """
        Agrega una nueva configuración SMTP.

        Args:
            nombre_config: Nombre descriptivo de la configuración
            servidor: Servidor SMTP (ej: smtp.gmail.com)
            puerto: Puerto SMTP (ej: 587 para TLS, 465 para SSL)
            usuario: Usuario/email para autenticación
            password_encrypted: Contraseña encriptada
            usar_tls: Usar STARTTLS
            usar_ssl: Usar SSL/TLS directo
            email_remitente: Email del remitente
            nombre_remitente: Nombre del remitente
            firma: Firma de email
            predeterminado: Marcar como configuración predeterminada

        Returns:
            Tupla (éxito, mensaje, id_config)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Si es predeterminado, desmarcar otros
            if predeterminado:
                cursor.execute("UPDATE config_smtp SET predeterminado = 0")

            # Insertar configuración
            cursor.execute("""
                INSERT INTO config_smtp 
                (nombre_config, servidor, puerto, usuario, password_encrypted,
                 usar_tls, usar_ssl, email_remitente, nombre_remitente, firma, predeterminado)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (nombre_config, servidor, puerto, usuario, password_encrypted,
                  1 if usar_tls else 0, 1 if usar_ssl else 0, email_remitente or usuario,
                  nombre_remitente, firma, 1 if predeterminado else 0))

            config_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return True, f"Configuración '{nombre_config}' agregada exitosamente", config_id

        except sqlite3.IntegrityError:
            return False, f"Ya existe una configuración con el nombre '{nombre_config}'", None
        except Exception as e:
            return False, f"Error al agregar configuración: {str(e)}", None

    def obtener_config_smtp(self, config_id: int) -> Optional[Dict]:
        """
        Obtiene una configuración SMTP por su ID.

        Args:
            config_id: ID de la configuración

        Returns:
            Diccionario con los datos de la configuración
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM config_smtp WHERE id = ?", (config_id,))
            row = cursor.fetchone()
            conn.close()

            if row:
                return dict(row)
            return None

        except Exception as e:
            print(f"Error al obtener configuración SMTP: {e}")
            return None

    def obtener_todas_config_smtp(self, activas_solo: bool = True) -> List[Dict]:
        """
        Obtiene todas las configuraciones SMTP.

        Args:
            activas_solo: Si True, solo retorna configuraciones activas

        Returns:
            Lista de configuraciones
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if activas_solo:
                cursor.execute("""
                    SELECT * FROM config_smtp 
                    WHERE activo = 1 
                    ORDER BY predeterminado DESC, nombre_config
                """)
            else:
                cursor.execute("SELECT * FROM config_smtp ORDER BY predeterminado DESC, nombre_config")

            configs = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return configs

        except Exception as e:
            print(f"Error al obtener configuraciones SMTP: {e}")
            return []

    def obtener_config_smtp_predeterminada(self) -> Optional[Dict]:
        """
        Obtiene la configuración SMTP predeterminada.

        Returns:
            Diccionario con la configuración predeterminada o None
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM config_smtp 
                WHERE activo = 1 AND predeterminado = 1 
                LIMIT 1
            """)
            row = cursor.fetchone()
            conn.close()

            if row:
                return dict(row)
            return None

        except Exception as e:
            print(f"Error al obtener configuración predeterminada: {e}")
            return None

    def actualizar_config_smtp(self, config_id: int, **kwargs) -> Tuple[bool, str]:
        """
        Actualiza una configuración SMTP.

        Args:
            config_id: ID de la configuración
            **kwargs: Campos a actualizar

        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Verificar que existe
            cursor.execute("SELECT id FROM config_smtp WHERE id = ?", (config_id,))
            if not cursor.fetchone():
                conn.close()
                return False, f"Configuración con ID {config_id} no encontrada"

            # Si se marca como predeterminado, desmarcar otros
            if kwargs.get('predeterminado'):
                cursor.execute("UPDATE config_smtp SET predeterminado = 0")

            # Construir query
            campos_validos = ['nombre_config', 'servidor', 'puerto', 'usuario',
                            'password_encrypted', 'usar_tls', 'usar_ssl',
                            'email_remitente', 'nombre_remitente', 'firma',
                            'activo', 'predeterminado']

            updates = []
            valores = []

            for campo, valor in kwargs.items():
                if campo in campos_validos:
                    updates.append(f"{campo} = ?")
                    valores.append(valor)

            if not updates:
                conn.close()
                return False, "No se proporcionaron campos válidos para actualizar"

            # Agregar updated_at
            updates.append("updated_at = CURRENT_TIMESTAMP")
            valores.append(config_id)

            query = f"UPDATE config_smtp SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, valores)

            conn.commit()
            conn.close()

            return True, "Configuración SMTP actualizada exitosamente"

        except Exception as e:
            return False, f"Error al actualizar configuración: {str(e)}"

    def eliminar_config_smtp(self, config_id: int, soft_delete: bool = True) -> Tuple[bool, str]:
        """
        Elimina una configuración SMTP.

        Args:
            config_id: ID de la configuración
            soft_delete: Si True, marca como inactiva. Si False, elimina de BD

        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if soft_delete:
                cursor.execute("UPDATE config_smtp SET activo = 0 WHERE id = ?", (config_id,))
                mensaje = "Configuración SMTP desactivada exitosamente"
            else:
                cursor.execute("DELETE FROM config_smtp WHERE id = ?", (config_id,))
                mensaje = "Configuración SMTP eliminada permanentemente"

            if cursor.rowcount == 0:
                conn.close()
                return False, f"Configuración con ID {config_id} no encontrada"

            conn.commit()
            conn.close()

            return True, mensaje

        except Exception as e:
            return False, f"Error al eliminar configuración: {str(e)}"

    def marcar_config_smtp_predeterminada(self, config_id: int) -> Tuple[bool, str]:
        """
        Marca una configuración SMTP como predeterminada.

        Args:
            config_id: ID de la configuración

        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Verificar que existe
            cursor.execute("SELECT id, nombre_config FROM config_smtp WHERE id = ?", (config_id,))
            row = cursor.fetchone()
            if not row:
                conn.close()
                return False, f"Configuración con ID {config_id} no encontrada"

            # Desmarcar todas
            cursor.execute("UPDATE config_smtp SET predeterminado = 0")

            # Marcar la seleccionada
            cursor.execute("UPDATE config_smtp SET predeterminado = 1 WHERE id = ?", (config_id,))

            conn.commit()
            conn.close()

            return True, f"'{row['nombre_config']}' marcada como predeterminada"

        except Exception as e:
            return False, f"Error al marcar como predeterminada: {str(e)}"

        except Exception as e:
            return False, f"Error al sincronizar: {str(e)}", 0

