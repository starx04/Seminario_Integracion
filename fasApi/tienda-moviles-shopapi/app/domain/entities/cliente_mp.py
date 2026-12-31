# app/domain/entities/cliente_mp.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Cliente:
    """Datos de facturación y entrega del comprador de equipos móviles."""

    id: int | None
    user_id: int
    cedula: str
    nombres: str
    apellidos: str
    telefono: str = ""
    direccion_entrega: str = ""
    ciudad: str = "Quito"
    created_at: datetime | None = None

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombres} {self.apellidos}".strip()
