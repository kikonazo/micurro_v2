"""
Gestor de Datos del Módulo de Proyectos
========================================

Maneja todas las operaciones de base de datos para proyectos y archivos asociados.
"""

import sqlite3
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple


class ProyectosDataManager:
    """Gestor de datos para el módulo de proyectos."""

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
        conn.row_factory = sqlite3.Row
        return conn

    # ==================== PROYECTOS ====================

    def agregar_proyecto(self, nombre: str, descripcion: str = None,
                        categoria: str = None, estado: str = "en_progreso",
                        cliente: str = None, responsable_id: int = None,
                        fecha_creacion: str = None, fecha_entrega: str = None,
                        notas: str = None) -> Tuple[bool, str, Optional[int]]:
        """
        Agrega un nuevo proyecto.

        Returns:
            Tupla (éxito, mensaje, id_proyecto)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if not fecha_creacion:
                fecha_creacion = datetime.now().strftime("%Y-%m-%d")

            cursor.execute("""
                INSERT INTO proyectos 
                (nombre, descripcion, categoria, estado, cliente, responsable_id,
                 fecha_creacion, fecha_entrega, notas)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (nombre, descripcion, categoria, estado, cliente, responsable_id,
                  fecha_creacion, fecha_entrega, notas))

            proyecto_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return True, f"Proyecto '{nombre}' creado exitosamente", proyecto_id

        except Exception as e:
            return False, f"Error al crear proyecto: {str(e)}", None

    def obtener_proyecto(self, proyecto_id: int) -> Optional[Dict]:
        """Obtiene un proyecto por su ID."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM proyectos WHERE id = ?", (proyecto_id,))
            row = cursor.fetchone()
            conn.close()

            if row:
                return dict(row)
            return None

        except Exception as e:
            print(f"Error al obtener proyecto: {e}")
            return None

    def obtener_proyectos(self, solo_activos: bool = True,
                         categoria: str = None,
                         estado: str = None) -> List[Dict]:
        """
        Obtiene lista de proyectos con filtros opcionales.

        Args:
            solo_activos: Si True, solo proyectos activos
            categoria: Filtrar por categoría
            estado: Filtrar por estado

        Returns:
            Lista de proyectos
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            query = "SELECT * FROM proyectos WHERE 1=1"
            params = []

            if solo_activos:
                query += " AND activo = 1"

            if categoria:
                query += " AND categoria = ?"
                params.append(categoria)

            if estado:
                query += " AND estado = ?"
                params.append(estado)

            query += " ORDER BY fecha_creacion DESC"

            cursor.execute(query, params)
            proyectos = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return proyectos

        except Exception as e:
            print(f"Error al obtener proyectos: {e}")
            return []

    def actualizar_proyecto(self, proyecto_id: int, **campos) -> Tuple[bool, str]:
        """
        Actualiza los campos de un proyecto.

        Args:
            proyecto_id: ID del proyecto
            **campos: Campos a actualizar (nombre, descripcion, etc.)

        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Construir query dinámicamente
            campos_validos = ['nombre', 'descripcion', 'categoria', 'estado',
                            'cliente', 'responsable_id', 'fecha_creacion',
                            'fecha_entrega', 'notas']

            campos_update = []
            valores = []

            for campo, valor in campos.items():
                if campo in campos_validos:
                    campos_update.append(f"{campo} = ?")
                    valores.append(valor)

            if not campos_update:
                return False, "No hay campos válidos para actualizar"

            # Agregar updated_at
            campos_update.append("updated_at = CURRENT_TIMESTAMP")
            valores.append(proyecto_id)

            query = f"UPDATE proyectos SET {', '.join(campos_update)} WHERE id = ?"

            cursor.execute(query, valores)
            conn.commit()
            conn.close()

            return True, "Proyecto actualizado exitosamente"

        except Exception as e:
            return False, f"Error al actualizar proyecto: {str(e)}"

    def eliminar_proyecto(self, proyecto_id: int, soft_delete: bool = True) -> Tuple[bool, str]:
        """
        Elimina un proyecto (soft delete por defecto).

        Args:
            proyecto_id: ID del proyecto
            soft_delete: Si True, marca como inactivo; si False, elimina físicamente

        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if soft_delete:
                cursor.execute("""
                    UPDATE proyectos 
                    SET activo = 0, updated_at = CURRENT_TIMESTAMP 
                    WHERE id = ?
                """, (proyecto_id,))
            else:
                cursor.execute("DELETE FROM proyectos WHERE id = ?", (proyecto_id,))

            conn.commit()
            conn.close()

            return True, "Proyecto eliminado exitosamente"

        except Exception as e:
            return False, f"Error al eliminar proyecto: {str(e)}"

    def buscar_proyectos(self, texto: str) -> List[Dict]:
        """
        Busca proyectos por nombre, descripción o cliente.

        Args:
            texto: Texto a buscar

        Returns:
            Lista de proyectos que coinciden
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            texto_busqueda = f"%{texto}%"

            cursor.execute("""
                SELECT * FROM proyectos 
                WHERE activo = 1 AND (
                    nombre LIKE ? OR 
                    descripcion LIKE ? OR 
                    cliente LIKE ? OR
                    notas LIKE ?
                )
                ORDER BY fecha_creacion DESC
            """, (texto_busqueda, texto_busqueda, texto_busqueda, texto_busqueda))

            proyectos = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return proyectos

        except Exception as e:
            print(f"Error en búsqueda: {e}")
            return []

    # ==================== ARCHIVOS DEL PROYECTO ====================

    def agregar_archivo(self, proyecto_id: int, nombre_archivo: str,
                       ruta_archivo: str, tipo_archivo: str = None,
                       descripcion: str = None) -> Tuple[bool, str, Optional[int]]:
        """
        Agrega un archivo asociado a un proyecto.

        Returns:
            Tupla (éxito, mensaje, id_archivo)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Calcular tamaño del archivo si existe
            tamano_kb = None
            if os.path.exists(ruta_archivo):
                tamano_kb = os.path.getsize(ruta_archivo) // 1024

            # Detectar tipo si no se proporciona
            if not tipo_archivo:
                ext = Path(ruta_archivo).suffix.lower()
                tipo_archivo = ext[1:] if ext else 'unknown'

            cursor.execute("""
                INSERT INTO archivos_proyecto 
                (proyecto_id, nombre_archivo, ruta_archivo, tipo_archivo, 
                 tamano_kb, descripcion)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (proyecto_id, nombre_archivo, ruta_archivo, tipo_archivo,
                  tamano_kb, descripcion))

            archivo_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return True, "Archivo agregado exitosamente", archivo_id

        except Exception as e:
            return False, f"Error al agregar archivo: {str(e)}", None

    def obtener_archivos_proyecto(self, proyecto_id: int) -> List[Dict]:
        """Obtiene todos los archivos de un proyecto."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM archivos_proyecto 
                WHERE proyecto_id = ? 
                ORDER BY created_at DESC
            """, (proyecto_id,))

            archivos = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return archivos

        except Exception as e:
            print(f"Error al obtener archivos: {e}")
            return []

    def eliminar_archivo(self, archivo_id: int) -> Tuple[bool, str]:
        """Elimina un archivo del proyecto."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM archivos_proyecto WHERE id = ?", (archivo_id,))
            conn.commit()
            conn.close()

            return True, "Archivo eliminado exitosamente"

        except Exception as e:
            return False, f"Error al eliminar archivo: {str(e)}"

    # ==================== ESTADÍSTICAS ====================

    def obtener_estadisticas(self) -> Dict:
        """Obtiene estadísticas generales de proyectos."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            stats = {}

            # Total de proyectos activos
            cursor.execute("SELECT COUNT(*) FROM proyectos WHERE activo = 1")
            stats['total'] = cursor.fetchone()[0]

            # Por estado
            cursor.execute("""
                SELECT estado, COUNT(*) 
                FROM proyectos 
                WHERE activo = 1 
                GROUP BY estado
            """)
            stats['por_estado'] = {estado: count for estado, count in cursor.fetchall()}

            # Por categoría
            cursor.execute("""
                SELECT categoria, COUNT(*) 
                FROM proyectos 
                WHERE activo = 1 
                GROUP BY categoria
            """)
            stats['por_categoria'] = {cat: count for cat, count in cursor.fetchall()}

            conn.close()
            return stats

        except Exception as e:
            print(f"Error al obtener estadísticas: {e}")
            return {}

    # ==================== RESPONSABLES ====================

    def obtener_empleados_disponibles(self) -> List[Dict]:
        """Obtiene lista de empleados para asignar como responsables."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, nombre, apellidos, departamento 
                FROM personal 
                WHERE activo = 1 
                ORDER BY nombre, apellidos
            """)

            empleados = []
            for row in cursor.fetchall():
                empleados.append({
                    'id': row[0],
                    'nombre_completo': f"{row[1]} {row[2]}",
                    'departamento': row[3]
                })

            conn.close()
            return empleados

        except Exception as e:
            print(f"Error al obtener empleados: {e}")
            return []

