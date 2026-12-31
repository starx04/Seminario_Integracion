# app/presentation/api/routers/emails.py
from fastapi import APIRouter, BackgroundTasks, Depends

from app.application.use_cases.emails.build_notification_recipients import (
    BuildNotificationRecipientsUseCase,
)
from app.application.use_cases.emails.dispatch_notification_emails import (
    DispatchNotificationEmailsUseCase,
)
from app.domain.entities.user import User
from app.presentation.api.dependencies import (
    get_build_notification_recipients_use_case,
    get_dispatch_notification_emails_use_case,
    require_staff_user,
)
from app.presentation.api.schemas.emails import SendNotificationRequest, SendNotificationResponse

router = APIRouter(prefix="/emails", tags=["Notificaciones"])


@router.post("/send/", response_model=SendNotificationResponse, summary="Enviar una notificación")
def send_notification(
    body: SendNotificationRequest,
    background_tasks: BackgroundTasks,
    _staff: User = Depends(require_staff_user),
    build_recipients: BuildNotificationRecipientsUseCase = Depends(
        get_build_notification_recipients_use_case
    ),
    dispatch: DispatchNotificationEmailsUseCase = Depends(
        get_dispatch_notification_emails_use_case
    ),
) -> SendNotificationResponse:
    """Envía a un cliente (`user_id`) o a todos los clientes activos. El envío
    corre en segundo plano: `sent` indica destinatarios encolados."""
    recipients = build_recipients.execute(body.user_id)
    background_tasks.add_task(dispatch.execute, recipients, body.subject, body.message)
    return SendNotificationResponse(
        detail=f"Correo enviado a {len(recipients)} usuario(s).", sent=len(recipients), failed=0
    )
