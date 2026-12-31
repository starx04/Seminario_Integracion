# app/presentation/api/routers/equipos.py
from decimal import Decimal

from fastapi import APIRouter, Depends, Request

from app.application.use_cases.equipos.create_equipo import CreateEquipoUseCase
from app.application.use_cases.equipos.delete_equipo import DeleteEquipoUseCase
from app.application.use_cases.equipos.get_equipo import GetEquipoUseCase
from app.application.use_cases.equipos.get_equipo_stats import GetEquipoStatsUseCase
from app.application.use_cases.equipos.list_available_equipos import ListAvailableEquiposUseCase
from app.application.use_cases.equipos.list_equipos import ListEquiposUseCase
from app.application.use_cases.equipos.restock_equipo import RestockEquipoUseCase
from app.application.use_cases.equipos.update_equipo import UpdateEquipoUseCase
from app.domain.entities.equipo import EquipoMovil
from app.domain.entities.user import User
from app.domain.repositories.equipo_repository import EquipoMovilFilters
from app.domain.value_objects import EquipoMovilStats
from app.presentation.api.dependencies import (
    get_create_equipo_use_case,
    get_current_user,
    get_delete_equipo_use_case,
    get_equipo_stats_use_case,
    get_get_equipo_use_case,
    get_list_available_equipos_use_case,
    get_list_equipos_use_case,
    get_restock_equipo_use_case,
    get_update_equipo_use_case,
    require_staff_user,
    staff_write_or_read,
)
from app.presentation.api.mappers import equipo_view_to_out
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.patch_body import documentar_patch, leer_patch
from app.presentation.api.schemas.equipos import (
    EquipoMovilCreate,
    EquipoMovilOut,
    EquipoMovilPut,
    EquipoMovilStatsOut,
    EquipoMovilUpdate,
    RestockIn,
    RestockOut,
)

router = APIRouter(prefix="/equipos", tags=["Equipos"])


@router.get("/available/", summary="Catálogo público de equipos disponibles")
def available_equipos(
    request: Request,
    params: PageParams = Depends(),
    use_case: ListAvailableEquiposUseCase = Depends(get_list_available_equipos_use_case),
) -> dict:
    """Catálogo público: equipos activos y con stock. No requiere autenticación."""
    pagina = use_case.execute(params.page, params.page_size)
    return paginated_response(pagina, params, request, equipo_view_to_out)


@router.get("/stats/", response_model=EquipoMovilStatsOut, summary="Estadísticas de equipos")
def equipo_stats(
    _usuario: User = Depends(get_current_user),
    use_case: GetEquipoStatsUseCase = Depends(get_equipo_stats_use_case),
) -> EquipoMovilStats:
    return use_case.execute()


@router.get("/", summary="Listar y filtrar equipos")
def list_equipos(
    request: Request,
    params: PageParams = Depends(),
    name: str | None = None,
    price_min: Decimal | None = None,
    price_max: Decimal | None = None,
    stock_min: int | None = None,
    stock_max: int | None = None,
    marca: int | None = None,
    marca_name: str | None = None,
    is_active: bool | None = None,
    search: str | None = None,
    ordering: str | None = None,
    _usuario: User = Depends(staff_write_or_read),
    use_case: ListEquiposUseCase = Depends(get_list_equipos_use_case),
) -> dict:
    filtros = EquipoMovilFilters(
        name=name,
        price_min=price_min,
        price_max=price_max,
        stock_min=stock_min,
        stock_max=stock_max,
        marca_id=marca,
        marca_name=marca_name,
        is_active=is_active,
        search=search,
        ordering=ordering,
    )
    pagina = use_case.execute(filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, equipo_view_to_out)


@router.post("/", response_model=EquipoMovilOut, status_code=201, summary="Crear un equipo")
def create_equipo(
    payload: EquipoMovilCreate,
    _usuario: User = Depends(staff_write_or_read),
    use_case: CreateEquipoUseCase = Depends(get_create_equipo_use_case),
) -> EquipoMovilOut:
    return equipo_view_to_out(use_case.execute(EquipoMovil(id=None, **payload.model_dump())))


@router.get("/{equipo_id}/", response_model=EquipoMovilOut, summary="Ver un equipo")
def get_equipo(
    equipo_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: GetEquipoUseCase = Depends(get_get_equipo_use_case),
) -> EquipoMovilOut:
    return equipo_view_to_out(use_case.execute(equipo_id))


@router.patch(
    "/{equipo_id}/",
    response_model=EquipoMovilOut,
    openapi_extra=documentar_patch(EquipoMovilUpdate, "image"),
    summary="Editar un equipo o subir su imagen",
)
async def update_equipo(
    equipo_id: int,
    request: Request,
    _usuario: User = Depends(require_staff_user),
    use_case: UpdateEquipoUseCase = Depends(get_update_equipo_use_case),
) -> EquipoMovilOut:
    """Acepta JSON o `multipart/form-data`; este último permite subir `image`."""
    cambios, imagen = await leer_patch(request, EquipoMovilUpdate, "image")
    return equipo_view_to_out(use_case.execute(equipo_id, cambios, imagen))


@router.put("/{equipo_id}/", response_model=EquipoMovilOut, summary="Reemplazar un equipo")
def replace_equipo(
    equipo_id: int,
    payload: EquipoMovilPut,
    _usuario: User = Depends(staff_write_or_read),
    use_case: UpdateEquipoUseCase = Depends(get_update_equipo_use_case),
) -> EquipoMovilOut:
    return equipo_view_to_out(use_case.execute(equipo_id, payload.model_dump()))


@router.delete("/{equipo_id}/", status_code=204, summary="Eliminar un equipo")
def delete_equipo(
    equipo_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: DeleteEquipoUseCase = Depends(get_delete_equipo_use_case),
) -> None:
    use_case.execute(equipo_id)


@router.post("/{equipo_id}/restock/", response_model=RestockOut, summary="Reabastecer stock")
def restock_equipo(
    equipo_id: int,
    payload: RestockIn,
    _usuario: User = Depends(require_staff_user),
    use_case: RestockEquipoUseCase = Depends(get_restock_equipo_use_case),
) -> RestockOut:
    equipo = use_case.execute(equipo_id, payload.quantity)
    return RestockOut(id=equipo.id, name=equipo.name, new_stock=equipo.stock)
