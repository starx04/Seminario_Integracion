# app/application/use_cases/emails/dispatch_notification_emails.py
import logging

from app.domain.entities.user import User
from app.domain.services.email_sender import EmailSender

logger = logging.getLogger(__name__)


class DispatchNotificationEmailsUseCase:
    """Corre en segundo plano, cuando la respuesta HTTP ya salió: por eso el
    resultado real del envío solo queda en el log del servidor."""

    def __init__(self, email_sender: EmailSender) -> None:
        self.email_sender = email_sender

    def execute(self, recipients: list[User], subject: str, message: str) -> None:
        sent, failed = 0, 0
        for usuario in recipients:
            body = f"Hola {usuario.username},\n\n{message}"
            try:
                self.email_sender.send(to=usuario.email, subject=subject, body=body)
                sent += 1
            except Exception:  # un correo fallido no debe frenar a los demás
                failed += 1
                logger.exception("Error enviando la notificación al usuario %s", usuario.id)
        logger.info("Notificación terminada: sent=%d failed=%d", sent, failed)
