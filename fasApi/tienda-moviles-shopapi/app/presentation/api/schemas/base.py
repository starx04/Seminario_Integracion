# app/presentation/api/schemas/base.py
from typing import Any

from pydantic import BaseModel, field_validator


class PatchModel(BaseModel):
    """Base de los esquemas PATCH: un campo se puede omitir (no cambia), pero
    enviarlo como `null` no es válido y responde 422."""

    @field_validator("*", mode="before")
    @classmethod
    def _rechazar_null(cls, valor: Any) -> Any:
        if valor is None:
            raise ValueError("This field may not be null.")
        return valor
