# app/presentation/api/routers/pedidos.py
from fastapi import APIRouter, Depends, status

from app.application.use_cases.pedidos.add_item import AddItemUseCase
from app.application.use_cases.pedidos.confirm_pedido import ConfirmPedidoUseCase
from app.application.use_cases.pedidos.create_pedido import CreatePedidoUseCase
from app.application.use_cases.pedidos.delete_pedido import DeletePedidoUseCase
from app.application.use_cases.pedidos.get_pedido import GetPedidoUseCase
from app.domain.entities.user import User
from app.presentation.api.dependencies import (
    get_add_item_use_case,
    get_confirm_pedido_use_case,
    get_create_pedido_use_case,
    get_current_user,
    get_delete_pedido_use_case,
    get_get_pedido_use_case,
)
from app.presentation.api.mappers import pedido_to_out
from app.presentation.api.schemas.pedidos import AddItemIn, PedidoOut

router = APIRouter(prefix="/pedidos", tags=["pedidos"])


@router.post("/", response_model=PedidoOut, status_code=status.HTTP_201_CREATED)
def create_pedido(
    current_user: User = Depends(get_current_user),
    use_case: CreatePedidoUseCase = Depends(get_create_pedido_use_case),
) -> PedidoOut:
    return pedido_to_out(use_case.execute(current_user.id))


@router.get("/{pedido_id}/", response_model=PedidoOut)
def get_pedido(
    pedido_id: int,
    current_user: User = Depends(get_current_user),
    use_case: GetPedidoUseCase = Depends(get_get_pedido_use_case),
) -> PedidoOut:
    return pedido_to_out(use_case.execute(pedido_id, current_user))


@router.delete("/{pedido_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_pedido(
    pedido_id: int,
    current_user: User = Depends(get_current_user),
    use_case: DeletePedidoUseCase = Depends(get_delete_pedido_use_case),
) -> None:
    use_case.execute(pedido_id, current_user)


@router.post("/{pedido_id}/add-item/", response_model=PedidoOut)
def add_item(
    pedido_id: int,
    data: AddItemIn,
    current_user: User = Depends(get_current_user),
    use_case: AddItemUseCase = Depends(get_add_item_use_case),
) -> PedidoOut:
    return pedido_to_out(use_case.execute(pedido_id, current_user, data.equipo_id, data.quantity))


@router.post("/{pedido_id}/confirm/", response_model=PedidoOut)
def confirm_pedido(
    pedido_id: int,
    current_user: User = Depends(get_current_user),
    use_case: ConfirmPedidoUseCase = Depends(get_confirm_pedido_use_case),
) -> PedidoOut:
    return pedido_to_out(use_case.execute(pedido_id, current_user))
