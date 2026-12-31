# app/presentation/api/schemas/emails.py
from pydantic import BaseModel, ConfigDict, Field


class SendNotificationRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"subject": "Oferta de la semana", "message": "20 % en equipos Samsung", "user_id": 2}
            ]
        }
    )

    subject: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1)
    user_id: int | None = None


class SendNotificationResponse(BaseModel):
    detail: str
    sent: int
    failed: int
