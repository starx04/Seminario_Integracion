# app/presentation/api/routers/pedidos.py
from datetime import date

from fastapi import APIRouter, Depends, Query, Request, status

from app.application.use_cases.pedidos.add_item import AddItemUseCase
from app.application.use_cases.pedidos.confirm_pedido import ConfirmPedidoUseCase
from app.application.use_cases.pedidos.create_pedido import CreatePedidoUseCase
from app.application.use_cases.pedidos.delete_pedido import DeletePedidoUseCase
from app.application.use_cases.pedidos.get_pedido import GetPedidoUseCase
from app.application.use_cases.pedidos.get_pedido_stats import GetPedidoStatsUseCase
from app.application.use_cases.pedidos.list_pedidos import ListPedidosUseCase
from app.application.use_cases.pedidos.update_pedido_status import UpdatePedidoStatusUseCase
from app.domain.entities.user import User
from app.domain.repositories.pedido_repository import PedidoFilters
from app.domain.value_objects import PedidoStats
from app.presentation.api.dependencies import (
    get_add_item_use_case,
    get_confirm_pedido_use_case,
    get_create_pedido_use_case,
    get_current_user,
    get_delete_pedido_use_case,
    get_get_pedido_use_case,
    get_list_pedidos_use_case,
    get_pedido_stats_use_case,
    get_update_pedido_status_use_case,
    require_staff_user,
)
from app.presentation.api.mappers import pedido_to_out
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.schemas.pedidos import (
    AddItemIn,
    PedidoOut,
    PedidoStatsOut,
    UpdateStatusIn,
)

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


@router.get("/stats/", response_model=PedidoStatsOut, summary="Estadísticas de pedidos")
def pedido_stats(
    _staff: User = Depends(require_staff_user),
    use_case: GetPedidoStatsUseCase = Depends(get_pedido_stats_use_case),
) -> PedidoStats:
    return use_case.execute()


@router.get("/", summary="Listar pedidos")
def list_pedidos(
    request: Request,
    params: PageParams = Depends(),
    status_: str | None = Query(None, alias="status"),
    from_date: date | None = None,
    to_date: date | None = None,
    ordering: str | None = None,
    current_user: User = Depends(get_current_user),
    use_case: ListPedidosUseCase = Depends(get_list_pedidos_use_case),
) -> dict:
    """Staff ve todos los pedidos; un cliente, solo los suyos."""
    filtros = PedidoFilters(
        status=status_, from_date=from_date, to_date=to_date, ordering=ordering
    )
    pagina = use_case.execute(current_user, filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, pedido_to_out)


@router.post(
    "/",
    response_model=PedidoOut,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un pedido vacío",
)
def create_pedido(
    current_user: User = Depends(get_current_user),
    use_case: CreatePedidoUseCase = Depends(get_create_pedido_use_case),
) -> PedidoOut:
    return pedido_to_out(use_case.execute(current_user.id))


@router.get("/{pedido_id}/", response_model=PedidoOut, summary="Ver un pedido")
def get_pedido(
    pedido_id: int,
    current_user: User = Depends(get_current_user),
    use_case: GetPedidoUseCase = Depends(get_get_pedido_use_case),
) -> PedidoOut:
    return pedido_to_out(use_case.execute(pedido_id, current_user))


@router.delete(
    "/{pedido_id}/",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar un pedido",
)
def delete_pedido(
    pedido_id: int,
    current_user: User = Depends(get_current_user),
    use_case: DeletePedidoUseCase = Depends(get_delete_pedido_use_case),
) -> None:
    use_case.execute(pedido_id, current_user)


@router.post(
    "/{pedido_id}/add-item/",
    response_model=PedidoOut,
    summary="Agregar un equipo al pedido",
)
def add_item(
    pedido_id: int,
    data: AddItemIn,
    current_user: User = Depends(get_current_user),
    use_case: AddItemUseCase = Depends(get_add_item_use_case),
) -> PedidoOut:
    return pedido_to_out(use_case.execute(pedido_id, current_user, data.equipo_id, data.quantity))


@router.post("/{pedido_id}/confirm/", response_model=PedidoOut, summary="Confirmar un pedido")
def confirm_pedido(
    pedido_id: int,
    current_user: User = Depends(get_current_user),
    use_case: ConfirmPedidoUseCase = Depends(get_confirm_pedido_use_case),
) -> PedidoOut:
    return pedido_to_out(use_case.execute(pedido_id, current_user))


@router.post(
    "/{pedido_id}/update-status/",
    response_model=PedidoOut,
    summary="Cambiar el estado de un pedido",
)
def update_status(
    pedido_id: int,
    data: UpdateStatusIn,
    _staff: User = Depends(require_staff_user),
    use_case: UpdatePedidoStatusUseCase = Depends(get_update_pedido_status_use_case),
) -> PedidoOut:
    return pedido_to_out(use_case.execute(pedido_id, data.status))
