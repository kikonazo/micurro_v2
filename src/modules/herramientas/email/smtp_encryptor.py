"""
SMTP Password Encryptor - Encriptación segura de contraseñas
=============================================================

Módulo para encriptar y desencriptar contraseñas de servidores SMTP
usando la librería cryptography con Fernet (cifrado simétrico).
"""

from cryptography.fernet import Fernet
from pathlib import Path
import base64
import os
from src.utils.paths import get_user_data_path


class SMTPPasswordEncryptor:
    """Gestor de encriptación de contraseñas SMTP."""

    def __init__(self):
        """Inicializa el encriptador."""
        self.KEY_FILE = get_user_data_path("data/config/.smtp_key")
        self.key = self._load_or_create_key()
        self.cipher = Fernet(self.key)

    def _load_or_create_key(self) -> bytes:
        """
        Carga la clave de encriptación o crea una nueva si no existe.

        Returns:
            Clave de encriptación en bytes
        """
        # Crear directorio si no existe
        self.KEY_FILE.parent.mkdir(parents=True, exist_ok=True)

        if self.KEY_FILE.exists():
            # Cargar clave existente
            with open(self.KEY_FILE, 'rb') as f:
                return f.read()
        else:
            # Generar nueva clave
            key = Fernet.generate_key()
            with open(self.KEY_FILE, 'wb') as f:
                f.write(key)

            # Establecer permisos restrictivos (solo en Unix)
            if os.name != 'nt':  # No es Windows
                os.chmod(self.KEY_FILE, 0o600)

            return key

    def encrypt_password(self, password: str) -> bytes:
        """
        Encripta una contraseña.

        Args:
            password: Contraseña en texto plano

        Returns:
            Contraseña encriptada en bytes
        """
        if not password:
            return b''

        password_bytes = password.encode('utf-8')
        encrypted = self.cipher.encrypt(password_bytes)
        return encrypted

    def decrypt_password(self, encrypted_password: bytes) -> str:
        """
        Desencripta una contraseña.

        Args:
            encrypted_password: Contraseña encriptada en bytes

        Returns:
            Contraseña en texto plano
        """
        if not encrypted_password:
            return ''

        try:
            decrypted = self.cipher.decrypt(encrypted_password)
            return decrypted.decode('utf-8')
        except Exception as e:
            raise ValueError(f"Error al desencriptar contraseña: {str(e)}")

    def encrypt_password_to_string(self, password: str) -> str:
        """
        Encripta una contraseña y la retorna como string base64.

        Args:
            password: Contraseña en texto plano

        Returns:
            Contraseña encriptada como string base64
        """
        encrypted_bytes = self.encrypt_password(password)
        return base64.b64encode(encrypted_bytes).decode('utf-8')

    def decrypt_password_from_string(self, encrypted_string: str) -> str:
        """
        Desencripta una contraseña desde string base64.

        Args:
            encrypted_string: Contraseña encriptada como string base64

        Returns:
            Contraseña en texto plano
        """
        if not encrypted_string:
            return ''

        try:
            encrypted_bytes = base64.b64decode(encrypted_string.encode('utf-8'))
            return self.decrypt_password(encrypted_bytes)
        except Exception as e:
            raise ValueError(f"Error al desencriptar contraseña: {str(e)}")

    @staticmethod
    def generate_new_key() -> bytes:
        """
        Genera una nueva clave de encriptación.

        Returns:
            Nueva clave en bytes
        """
        return Fernet.generate_key()

