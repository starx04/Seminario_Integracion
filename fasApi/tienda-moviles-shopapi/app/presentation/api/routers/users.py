# app/presentation/api/routers/users.py
from fastapi import APIRouter, Depends, Request

from app.application.use_cases.users.change_password import ChangePasswordUseCase
from app.application.use_cases.users.create_user import CreateUserUseCase
from app.application.use_cases.users.delete_user import DeleteUserUseCase
from app.application.use_cases.users.get_profile import GetProfileUseCase
from app.application.use_cases.users.get_user import GetUserUseCase
from app.application.use_cases.users.get_user_stats import GetUserStatsUseCase
from app.application.use_cases.users.list_users import ListUsersUseCase
from app.application.use_cases.users.toggle_user_active import ToggleUserActiveUseCase
from app.application.use_cases.users.update_profile import UpdateProfileUseCase
from app.application.use_cases.users.update_user import UpdateUserUseCase
from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserFilters
from app.domain.value_objects import UserStats
from app.presentation.api.dependencies import (
    get_change_password_use_case,
    get_create_user_use_case,
    get_current_user,
    get_delete_user_use_case,
    get_get_user_use_case,
    get_list_users_use_case,
    get_profile_use_case,
    get_toggle_user_active_use_case,
    get_update_profile_use_case,
    get_update_user_use_case,
    get_user_stats_use_case,
    require_staff_user,
)
from app.presentation.api.mappers import user_view_to_admin_out, user_view_to_profile_out
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.patch_body import documentar_patch, leer_patch
from app.presentation.api.schemas.users import (
    ChangePasswordIn,
    MessageOut,
    ToggleActiveOut,
    UserAdminCreate,
    UserAdminOut,
    UserAdminPut,
    UserAdminUpdate,
    UserProfileOut,
    UserProfileUpdate,
    UserStatsOut,
)

router = APIRouter(prefix="/users", tags=["Usuarios"])


@router.get("/profile/", response_model=UserProfileOut, summary="Ver mi perfil")
def get_profile(
    usuario: User = Depends(get_current_user),
    use_case: GetProfileUseCase = Depends(get_profile_use_case),
) -> UserProfileOut:
    return user_view_to_profile_out(use_case.execute(usuario))


@router.patch(
    "/profile/",
    response_model=UserProfileOut,
    openapi_extra=documentar_patch(UserProfileUpdate, "avatar"),
    summary="Editar mi perfil o subir mi avatar",
)
async def update_profile(
    request: Request,
    usuario: User = Depends(get_current_user),
    use_case: UpdateProfileUseCase = Depends(get_update_profile_use_case),
) -> UserProfileOut:
    """Acepta JSON o `multipart/form-data`; este último permite subir `avatar`."""
    cambios, avatar = await leer_patch(request, UserProfileUpdate, "avatar")
    return user_view_to_profile_out(use_case.execute(usuario, cambios, avatar))


@router.post("/change-password/", response_model=MessageOut, summary="Cambiar mi contraseña")
def change_password(
    payload: ChangePasswordIn,
    usuario: User = Depends(get_current_user),
    use_case: ChangePasswordUseCase = Depends(get_change_password_use_case),
) -> MessageOut:
    mensaje = use_case.execute(
        usuario, payload.current_password, payload.new_password, payload.new_password2
    )
    return MessageOut(message=mensaje)


# ── Administración: exclusivo de staff, también para leer ─────────────────


@router.get("/stats/", response_model=UserStatsOut, summary="Estadísticas de usuarios")
def user_stats(
    _staff: User = Depends(require_staff_user),
    use_case: GetUserStatsUseCase = Depends(get_user_stats_use_case),
) -> UserStats:
    return use_case.execute()


@router.get("/", summary="Listar usuarios")
def list_users(
    request: Request,
    params: PageParams = Depends(),
    is_staff: bool | None = None,
    is_active: bool | None = None,
    search: str | None = None,
    ordering: str | None = None,
    _staff: User = Depends(require_staff_user),
    use_case: ListUsersUseCase = Depends(get_list_users_use_case),
) -> dict:
    filtros = UserFilters(search=search, is_staff=is_staff, is_active=is_active, ordering=ordering)
    pagina = use_case.execute(filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, user_view_to_admin_out)


@router.post("/", response_model=UserAdminOut, status_code=201, summary="Crear un usuario")
def create_user(
    payload: UserAdminCreate,
    _staff: User = Depends(require_staff_user),
    use_case: CreateUserUseCase = Depends(get_create_user_use_case),
) -> UserAdminOut:
    return user_view_to_admin_out(use_case.execute(**payload.model_dump()))


@router.get("/{user_id}/", response_model=UserAdminOut, summary="Ver un usuario")
def get_user(
    user_id: int,
    _staff: User = Depends(require_staff_user),
    use_case: GetUserUseCase = Depends(get_get_user_use_case),
) -> UserAdminOut:
    return user_view_to_admin_out(use_case.execute(user_id))


@router.patch("/{user_id}/", response_model=UserAdminOut, summary="Editar un usuario")
def update_user(
    user_id: int,
    payload: UserAdminUpdate,
    _staff: User = Depends(require_staff_user),
    use_case: UpdateUserUseCase = Depends(get_update_user_use_case),
) -> UserAdminOut:
    cambios = payload.model_dump(exclude_unset=True)
    return user_view_to_admin_out(use_case.execute(user_id, cambios))


@router.put("/{user_id}/", response_model=UserAdminOut, summary="Reemplazar un usuario")
def replace_user(
    user_id: int,
    payload: UserAdminPut,
    _staff: User = Depends(require_staff_user),
    use_case: UpdateUserUseCase = Depends(get_update_user_use_case),
) -> UserAdminOut:
    return user_view_to_admin_out(use_case.execute(user_id, payload.model_dump()))


@router.delete("/{user_id}/", status_code=204, summary="Eliminar un usuario")
def delete_user(
    user_id: int,
    _staff: User = Depends(require_staff_user),
    use_case: DeleteUserUseCase = Depends(get_delete_user_use_case),
) -> None:
    use_case.execute(user_id)


@router.post(
    "/{user_id}/toggle-active/",
    response_model=ToggleActiveOut,
    summary="Activar o desactivar un usuario",
)
def toggle_active(
    user_id: int,
    _staff: User = Depends(require_staff_user),
    use_case: ToggleUserActiveUseCase = Depends(get_toggle_user_active_use_case),
) -> ToggleActiveOut:
    mensaje, is_active = use_case.execute(user_id)
    return ToggleActiveOut(message=mensaje, is_active=is_active)
