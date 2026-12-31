# app/presentation/api/routers/users.py
from fastapi import APIRouter, Depends, Request

from app.application.use_cases.users.change_password import ChangePasswordUseCase
from app.application.use_cases.users.get_profile import GetProfileUseCase
from app.application.use_cases.users.update_profile import UpdateProfileUseCase
from app.domain.entities.user import User
from app.presentation.api.dependencies import (
    get_change_password_use_case,
    get_current_user,
    get_profile_use_case,
    get_update_profile_use_case,
)
from app.presentation.api.mappers import user_view_to_profile_out
from app.presentation.api.patch_body import documentar_patch, leer_patch
from app.presentation.api.schemas.users import (
    ChangePasswordIn,
    MessageOut,
    UserProfileOut,
    UserProfileUpdate,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/profile/", response_model=UserProfileOut)
def get_profile(
    usuario: User = Depends(get_current_user),
    use_case: GetProfileUseCase = Depends(get_profile_use_case),
) -> UserProfileOut:
    return user_view_to_profile_out(use_case.execute(usuario))


@router.patch(
    "/profile/",
    response_model=UserProfileOut,
    openapi_extra=documentar_patch(UserProfileUpdate, "avatar"),
)
async def update_profile(
    request: Request,
    usuario: User = Depends(get_current_user),
    use_case: UpdateProfileUseCase = Depends(get_update_profile_use_case),
) -> UserProfileOut:
    """Acepta JSON o `multipart/form-data`; este último permite subir `avatar`."""
    cambios, avatar = await leer_patch(request, UserProfileUpdate, "avatar")
    return user_view_to_profile_out(use_case.execute(usuario, cambios, avatar))


@router.post("/change-password/", response_model=MessageOut)
def change_password(
    payload: ChangePasswordIn,
    usuario: User = Depends(get_current_user),
    use_case: ChangePasswordUseCase = Depends(get_change_password_use_case),
) -> MessageOut:
    mensaje = use_case.execute(
        usuario, payload.current_password, payload.new_password, payload.new_password2
    )
    return MessageOut(message=mensaje)
