# app/application/use_cases/marcas/get_marca_stats.py
from app.domain.repositories.marca_repository import MarcaRepository
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.value_objects import MarcaStats, MarcaStatsDetail


class GetMarcaStatsUseCase:
    def __init__(self, marcas: MarcaRepository, equipos: EquipoMovilRepository) -> None:
        self.marcas = marcas
        self.equipos = equipos

    def execute(self) -> MarcaStats:
        marcas = sorted(self.marcas.list_all(), key=lambda c: c.name)
        detalle = [
            MarcaStatsDetail(
                id=c.id,
                name=c.name,
                num_equipos=self.equipos.count_active_by_marca(c.id),
                is_active=c.is_active,
            )
            for c in marcas
        ]
        return MarcaStats(
            total=len(marcas),
            active=sum(1 for c in marcas if c.is_active),
            inactive=sum(1 for c in marcas if not c.is_active),
            detail=detalle,
        )