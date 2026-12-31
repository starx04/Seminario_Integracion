# app/presentation/api/routers/marcas.py
from fastapi import APIRouter, Depends, Request

from app.application.use_cases.marcas.create_marca import CreateMarcaUseCase
from app.application.use_cases.marcas.delete_marca import DeleteMarcaUseCase
from app.application.use_cases.marcas.get_marca import GetMarcaUseCase
from app.application.use_cases.marcas.get_marca_stats import GetMarcaStatsUseCase
from app.application.use_cases.marcas.list_marcas import ListMarcasUseCase
from app.application.use_cases.marcas.list_marca_equipos import (
    ListMarcaEquiposUseCase,
)
from app.application.use_cases.marcas.replace_marca import ReplaceMarcaUseCase
from app.application.use_cases.marcas.update_marca import UpdateMarcaUseCase
from app.domain.entities.user import User
from app.domain.repositories.marca_repository import MarcaFilters
from app.presentation.api.dependencies import (
    get_marca_stats_use_case,
    get_create_marca_use_case,
    get_delete_marca_use_case,
    get_get_marca_use_case,
    get_list_marcas_use_case,
    get_list_marca_equipos_use_case,
    get_replace_marca_use_case,
    get_update_marca_use_case,
    staff_write_or_read,
)
from app.presentation.api.mappers import marca_view_to_out, equipo_to_summary_out
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.schemas.marcas import (
    MarcaCreate,
    MarcaOut,
    MarcaPut,
    MarcaStatsOut,
    MarcaUpdate,
)

router = APIRouter(prefix="/marcas", tags=["Marcas"])


@router.get("/", summary="Listar marcas")
def list_marcas(
    request: Request,
    params: PageParams = Depends(),
    name: str | None = None,
    is_active: bool | None = None,
    search: str | None = None,
    ordering: str | None = None,
    _usuario: User = Depends(staff_write_or_read),
    use_case: ListMarcasUseCase = Depends(get_list_marcas_use_case),
) -> dict:
    filtros = MarcaFilters(name=name, is_active=is_active, search=search, ordering=ordering)
    pagina = use_case.execute(filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, marca_view_to_out)


@router.post("/", response_model=MarcaOut, status_code=201, summary="Crear una marca")
def create_marca(
    payload: MarcaCreate,
    _usuario: User = Depends(staff_write_or_read),
    use_case: CreateMarcaUseCase = Depends(get_create_marca_use_case),
) -> MarcaOut:
    vista = use_case.execute(payload.name, payload.slug, payload.description, payload.is_active)
    return marca_view_to_out(vista)


@router.get("/stats/", response_model=MarcaStatsOut, summary="Estadísticas de marcas")
def marca_stats(
    _usuario: User = Depends(staff_write_or_read),
    use_case: GetMarcaStatsUseCase = Depends(get_marca_stats_use_case),
) -> MarcaStatsOut:
    stats = use_case.execute()
    return MarcaStatsOut(
        total=stats.total,
        active=stats.active,
        inactive=stats.inactive,
        detail=[
            {"id": d.id, "name": d.name, "num_equipos": d.num_equipos, "is_active": d.is_active}
            for d in stats.detail
        ],
    )


@router.get("/{marca_id}/", response_model=MarcaOut, summary="Ver una marca")
def get_marca(
    marca_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: GetMarcaUseCase = Depends(get_get_marca_use_case),
) -> MarcaOut:
    return marca_view_to_out(use_case.execute(marca_id))


@router.patch("/{marca_id}/", response_model=MarcaOut, summary="Editar una marca")
def update_marca(
    marca_id: int,
    payload: MarcaUpdate,
    _usuario: User = Depends(staff_write_or_read),
    use_case: UpdateMarcaUseCase = Depends(get_update_marca_use_case),
) -> MarcaOut:
    cambios = payload.model_dump(exclude_unset=True)
    return marca_view_to_out(use_case.execute(marca_id, cambios))


@router.put("/{marca_id}/", response_model=MarcaOut, summary="Reemplazar una marca")
def replace_marca(
    marca_id: int,
    payload: MarcaPut,
    _usuario: User = Depends(staff_write_or_read),
    use_case: ReplaceMarcaUseCase = Depends(get_replace_marca_use_case),
) -> MarcaOut:
    vista = use_case.execute(
        marca_id, payload.name, payload.slug, payload.description, payload.is_active
    )
    return marca_view_to_out(vista)


@router.delete("/{marca_id}/", status_code=204, summary="Eliminar una marca")
def delete_marca(
    marca_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: DeleteMarcaUseCase = Depends(get_delete_marca_use_case),
) -> None:
    use_case.execute(marca_id)


@router.get("/{marca_id}/equipos/", summary="Listar los equipos de una marca")
def marca_equipos(
    marca_id: int,
    request: Request,
    params: PageParams = Depends(),
    _usuario: User = Depends(staff_write_or_read),
    use_case: ListMarcaEquiposUseCase = Depends(get_list_marca_equipos_use_case),
) -> dict:
    pagina = use_case.execute(marca_id, params.page, params.page_size)
    return paginated_response(pagina, params, request, equipo_to_summary_out)