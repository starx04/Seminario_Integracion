# app/presentation/api/schemas/info.py
from pydantic import BaseModel


class InfoOut(BaseModel):
    estudiante: str
    proyecto: str
    version: str
    documentacion: str
