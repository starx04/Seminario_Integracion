# app/application/use_cases/equipos/get_equipo_stats.py
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.value_objects import EquipoMovilStats


class GetEquipoStatsUseCase:
    def __init__(self, equipos: EquipoMovilRepository) -> None:
        self.equipos = equipos

    def execute(self) -> EquipoMovilStats:
        activos = self.equipos.list_active()
        precios = [e.price for e in activos]
        return EquipoMovilStats(
            total_active=len(activos),
            total_inactive=self.equipos.count_inactive(),
            out_of_stock=sum(1 for e in activos if not e.in_stock),
            avg_price=round(float(sum(precios) / len(precios)), 2) if precios else None,
            max_price=max(precios, default=None),
            min_price=min(precios, default=None),
            total_stock=sum(e.stock for e in activos),
        )
