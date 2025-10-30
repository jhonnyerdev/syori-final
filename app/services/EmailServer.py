import smtplib
import email.utils
from email.mime.text import MIMEText
import os
from typing import List

class EmailServer:
    email_dir = os.getenv("EMAIL_DIR")
    email_password = os.getenv("EMAIL_PASSWORD")
    email_smtp = os.getenv("EMAIL_SMTP")
    email_port = int(os.getenv("EMAIL_PORT", 587))  # Puerto por defecto (587)

    @classmethod
    def enviar_email(cls, destinatarios: List[str], asunto: str, contenido_html:str) -> bool:
        try:
            # Crear el mensaje
            msg = MIMEText(contenido_html, 'html')
            msg['Subject'] = asunto
            msg['From'] = email.utils.formataddr(('SYS_ORI', cls.email_dir))
            msg['To'] = ', '.join(destinatarios)

            # Agregar CC si hay destinatarios en copia

            # Conexión con el servidor SMTP
            with smtplib.SMTP(cls.email_smtp, cls.email_port) as connection:
                connection.starttls()
                connection.login(user=cls.email_dir, password=cls.email_password)
                connection.sendmail(cls.email_dir, destinatarios, msg.as_string())
            return True
        except Exception as e:
            print(f"Error al enviar el correo: {e}")
            return False