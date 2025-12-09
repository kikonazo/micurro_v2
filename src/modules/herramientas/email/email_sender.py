"""
Email Sender - Lógica de envío de emails
=========================================

Módulo para enviar emails usando configuraciones SMTP.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime

from src.modules.herramientas.email.email_data_manager import EmailDataManager
from src.modules.herramientas.email.smtp_encryptor import SMTPPasswordEncryptor


class EmailSender:
    """Gestor de envío de emails."""

    def __init__(self):
        """Inicializa el sender de emails."""
        self.data_manager = EmailDataManager()
        self.encryptor = SMTPPasswordEncryptor()

    def enviar_email(self,
                    destinatarios: List[str],
                    asunto: str,
                    cuerpo: str,
                    cc: List[str] = None,
                    cco: List[str] = None,
                    adjuntos: List[Dict] = None,
                    config_smtp_id: int = None,
                    usar_html: bool = False) -> Tuple[bool, str]:
        """
        Envía un email usando una configuración SMTP.

        Args:
            destinatarios: Lista de emails destinatarios
            asunto: Asunto del email
            cuerpo: Cuerpo del email
            cc: Lista de emails en copia (opcional)
            cco: Lista de emails en copia oculta (opcional)
            adjuntos: Lista de archivos adjuntos (opcional)
            config_smtp_id: ID de configuración SMTP (None = usar predeterminada)
            usar_html: Si True, el cuerpo se interpreta como HTML

        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            # Obtener configuración SMTP
            if config_smtp_id:
                config = self.data_manager.obtener_config_smtp(config_smtp_id)
            else:
                config = self.data_manager.obtener_config_smtp_predeterminada()

            if not config:
                return False, "No hay configuración SMTP disponible. Configura una primero."

            # Validar destinatarios
            if not destinatarios or len(destinatarios) == 0:
                return False, "Debes especificar al menos un destinatario"

            # Crear mensaje
            mensaje = self._crear_mensaje(
                destinatarios=destinatarios,
                asunto=asunto,
                cuerpo=cuerpo,
                cc=cc,
                cco=cco,
                adjuntos=adjuntos,
                config=config,
                usar_html=usar_html
            )

            # Enviar mensaje
            exito, error = self._enviar_mensaje(mensaje, config, destinatarios, cc, cco)

            # Registrar en historial
            estado = "enviado" if exito else "fallido"
            self.data_manager.registrar_email_enviado(
                asunto=asunto,
                cuerpo=cuerpo,
                destinatarios=destinatarios,
                cc=cc,
                cco=cco,
                adjuntos=adjuntos,
                estado=estado,
                error=error if not exito else None,
                cuenta_smtp=config.get('email_remitente')
            )

            if exito:
                total_dest = len(destinatarios) + len(cc or []) + len(cco or [])
                return True, f"Email enviado exitosamente a {total_dest} destinatario(s)"
            else:
                return False, f"Error al enviar email: {error}"

        except Exception as e:
            return False, f"Error inesperado: {str(e)}"

    def _crear_mensaje(self, destinatarios: List[str], asunto: str, cuerpo: str,
                      cc: List[str], cco: List[str], adjuntos: List[Dict],
                      config: Dict, usar_html: bool) -> MIMEMultipart:
        """
        Crea el mensaje MIME con todos los componentes.

        Args:
            destinatarios: Lista de emails destinatarios
            asunto: Asunto del email
            cuerpo: Cuerpo del email
            cc: Lista de CC
            cco: Lista de CCO
            adjuntos: Lista de adjuntos
            config: Configuración SMTP
            usar_html: Si True, usar HTML

        Returns:
            Mensaje MIME completo
        """
        # Crear mensaje multipart
        mensaje = MIMEMultipart()

        # Headers
        mensaje['Subject'] = asunto
        mensaje['From'] = self._formatear_remitente(config)
        mensaje['To'] = ', '.join(destinatarios)

        if cc:
            mensaje['Cc'] = ', '.join(cc)

        # Nota: BCC no se incluye en los headers para mantenerlo oculto

        # Cuerpo del mensaje
        if usar_html:
            parte_cuerpo = MIMEText(cuerpo, 'html', 'utf-8')
        else:
            parte_cuerpo = MIMEText(cuerpo, 'plain', 'utf-8')

        mensaje.attach(parte_cuerpo)

        # Agregar firma si existe
        if config.get('firma'):
            firma_texto = f"\n\n{config['firma']}"
            if usar_html:
                firma_texto = f"<br><br>{config['firma'].replace(chr(10), '<br>')}"

            parte_firma = MIMEText(firma_texto, 'html' if usar_html else 'plain', 'utf-8')
            mensaje.attach(parte_firma)

        # Adjuntar archivos
        if adjuntos:
            for adjunto in adjuntos:
                self._agregar_adjunto(mensaje, adjunto)

        return mensaje

    def _formatear_remitente(self, config: Dict) -> str:
        """
        Formatea el remitente con nombre si está disponible.

        Args:
            config: Configuración SMTP

        Returns:
            String formateado del remitente
        """
        email = config.get('email_remitente') or config.get('usuario')
        nombre = config.get('nombre_remitente')

        if nombre:
            return f"{nombre} <{email}>"
        else:
            return email

    def _agregar_adjunto(self, mensaje: MIMEMultipart, adjunto: Dict):
        """
        Agrega un archivo adjunto al mensaje.

        Args:
            mensaje: Mensaje MIME
            adjunto: Dict con 'ruta' y opcionalmente 'nombre'
        """
        try:
            ruta = Path(adjunto['ruta'])
            nombre = adjunto.get('nombre', ruta.name)

            if not ruta.exists():
                print(f"Advertencia: Archivo no encontrado: {ruta}")
                return

            # Leer archivo
            with open(ruta, 'rb') as f:
                parte = MIMEBase('application', 'octet-stream')
                parte.set_payload(f.read())

            # Encodear en base64
            encoders.encode_base64(parte)

            # Agregar header
            parte.add_header(
                'Content-Disposition',
                f'attachment; filename= {nombre}'
            )

            mensaje.attach(parte)

        except Exception as e:
            print(f"Error al agregar adjunto {adjunto.get('ruta')}: {e}")

    def _enviar_mensaje(self, mensaje: MIMEMultipart, config: Dict,
                       destinatarios: List[str], cc: List[str],
                       cco: List[str]) -> Tuple[bool, Optional[str]]:
        """
        Envía el mensaje usando SMTP.

        Args:
            mensaje: Mensaje MIME completo
            config: Configuración SMTP
            destinatarios: Lista de destinatarios
            cc: Lista de CC
            cco: Lista de CCO

        Returns:
            Tupla (éxito, mensaje_error)
        """
        smtp = None
        try:
            # Desencriptar contraseña
            password = self.encryptor.decrypt_password(config['password_encrypted'])

            # Crear lista completa de destinatarios (incluyendo CC y CCO)
            todos_destinatarios = destinatarios.copy()
            if cc:
                todos_destinatarios.extend(cc)
            if cco:
                todos_destinatarios.extend(cco)

            # Conectar al servidor SMTP
            servidor = config['servidor']
            puerto = config['puerto']
            usar_ssl = bool(config.get('usar_ssl', 0))
            usar_tls = bool(config.get('usar_tls', 1))
            usuario = config['usuario']

            if usar_ssl:
                # Conexión SSL directa
                smtp = smtplib.SMTP_SSL(servidor, puerto, timeout=30)
            else:
                # Conexión normal
                smtp = smtplib.SMTP(servidor, puerto, timeout=30)
                smtp.ehlo()

                if usar_tls:
                    # Iniciar TLS
                    smtp.starttls()
                    smtp.ehlo()

            # Autenticar
            smtp.login(usuario, password)

            # Enviar mensaje
            smtp.send_message(mensaje, to_addrs=todos_destinatarios)

            # Cerrar conexión
            smtp.quit()

            return True, None

        except smtplib.SMTPAuthenticationError as e:
            return False, f"Error de autenticación: {str(e)}"

        except smtplib.SMTPRecipientsRefused as e:
            return False, f"Destinatarios rechazados: {str(e)}"

        except smtplib.SMTPException as e:
            return False, f"Error SMTP: {str(e)}"

        except Exception as e:
            return False, f"Error: {str(e)}"

        finally:
            if smtp:
                try:
                    smtp.quit()
                except:
                    pass

    def enviar_email_masivo(self,
                           destinatarios: List[str],
                           asunto: str,
                           cuerpo: str,
                           adjuntos: List[Dict] = None,
                           config_smtp_id: int = None,
                           usar_html: bool = False) -> Tuple[bool, str, Dict]:
        """
        Envía un email a múltiples destinatarios individualmente.

        Args:
            destinatarios: Lista de emails destinatarios
            asunto: Asunto del email
            cuerpo: Cuerpo del email
            adjuntos: Lista de archivos adjuntos (opcional)
            config_smtp_id: ID de configuración SMTP
            usar_html: Si True, usar HTML

        Returns:
            Tupla (éxito_general, mensaje, estadísticas)
        """
        exitosos = []
        fallidos = []

        for destinatario in destinatarios:
            exito, mensaje = self.enviar_email(
                destinatarios=[destinatario],
                asunto=asunto,
                cuerpo=cuerpo,
                adjuntos=adjuntos,
                config_smtp_id=config_smtp_id,
                usar_html=usar_html
            )

            if exito:
                exitosos.append(destinatario)
            else:
                fallidos.append({'email': destinatario, 'error': mensaje})

        # Estadísticas
        stats = {
            'total': len(destinatarios),
            'exitosos': len(exitosos),
            'fallidos': len(fallidos),
            'lista_exitosos': exitosos,
            'lista_fallidos': fallidos
        }

        if len(fallidos) == 0:
            return True, f"Todos los emails enviados exitosamente ({len(exitosos)}/{len(destinatarios)})", stats
        elif len(exitosos) == 0:
            return False, f"Todos los envíos fallaron ({len(fallidos)}/{len(destinatarios)})", stats
        else:
            return True, f"Envío parcial: {len(exitosos)} exitosos, {len(fallidos)} fallidos", stats

    def probar_plantilla(self, plantilla_id: int, variables: Dict) -> str:
        """
        Procesa una plantilla con variables.

        Args:
            plantilla_id: ID de la plantilla
            variables: Diccionario con variables a reemplazar

        Returns:
            Cuerpo procesado
        """
        plantilla = self.data_manager.obtener_plantilla(plantilla_id)

        if not plantilla:
            return ""

        cuerpo = plantilla['cuerpo']

        # Reemplazar variables
        for nombre, valor in variables.items():
            cuerpo = cuerpo.replace(f"{{{{{nombre}}}}}", str(valor))

        return cuerpo

