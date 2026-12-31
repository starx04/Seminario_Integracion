# app/domain/entities/garantia_mp.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Garantia:
    """Garantía de fábrica asociada al IMEI de un equipo vendido en un pedido."""

    id: int | None
    pedido_id: int
    equipo_id: int
    imei: str
    vence_at: datetime
    created_at: datetime | None = None
    reclamada_at: datetime | None = None

    def is_valid(self, now: datetime) -> bool:
        return self.reclamada_at is None and self.vence_at > now
