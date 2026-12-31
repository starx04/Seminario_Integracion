# app/domain/entities/imei_bloqueado_mp.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ImeiBloqueado:
    """IMEI reportado como robado o perdido: no se acepta en ventas ni canjes."""

    id: int | None
    imei: str
    motivo: str = "robo"
    reportado_at: datetime | None = None

    @property
    def es_imei_valido(self) -> bool:
        """Valida el formato del IMEI (15 dígitos) con el algoritmo de Luhn."""
        if len(self.imei) != 15 or not self.imei.isdigit():
            return False
        total = 0
        for i, char in enumerate(reversed(self.imei)):
            digito = int(char)
            if i % 2 == 1:
                digito *= 2
                if digito > 9:
                    digito -= 9
            total += digito
        return total % 10 == 0
