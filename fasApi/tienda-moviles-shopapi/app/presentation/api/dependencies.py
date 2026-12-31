# app/presentation/api/dependencies.py
"""Composition root: aquí, y solo aquí, se conectan las implementaciones
concretas (SQLAlchemy, bcrypt, JWT...) con los casos de uso que dependen de
sus interfaces. Los routers no instancian nada directamente."""

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.application.use_cases.auth.login import LoginUseCase
from app.application.use_cases.auth.logout import LogoutUseCase
from app.application.use_cases.auth.refresh_token import RefreshTokenUseCase
from app.application.use_cases.auth.register_user import RegisterUserUseCase
from app.application.use_cases.auth.resolve_current_user import ResolveCurrentUserUseCase
from app.application.use_cases.auth.verify_token import VerifyTokenUseCase
from app.application.use_cases.pedidos.add_item import AddItemUseCase
from app.application.use_cases.pedidos.confirm_pedido import ConfirmPedidoUseCase
from app.application.use_cases.pedidos.create_pedido import CreatePedidoUseCase
from app.application.use_cases.pedidos.delete_pedido import DeletePedidoUseCase
from app.application.use_cases.pedidos.get_pedido import GetPedidoUseCase
from app.application.use_cases.pedidos.get_pedido_stats import GetPedidoStatsUseCase
from app.application.use_cases.pedidos.list_pedidos import ListPedidosUseCase
from app.application.use_cases.pedidos.update_pedido_status import UpdatePedidoStatusUseCase
from app.application.use_cases.users.change_password import ChangePasswordUseCase
from app.application.use_cases.users.get_profile import GetProfileUseCase
from app.application.use_cases.users.update_profile import UpdateProfileUseCase
from app.application.use_cases.users.create_user import CreateUserUseCase
from app.application.use_cases.users.delete_user import DeleteUserUseCase
from app.application.use_cases.users.get_user import GetUserUseCase
from app.application.use_cases.users.get_user_stats import GetUserStatsUseCase
from app.application.use_cases.users.list_users import ListUsersUseCase
from app.application.use_cases.users.toggle_user_active import ToggleUserActiveUseCase
from app.application.use_cases.users.update_user import UpdateUserUseCase
from app.application.use_cases.emails.build_notification_recipients import BuildNotificationRecipientsUseCase
from app.application.use_cases.emails.dispatch_notification_emails import DispatchNotificationEmailsUseCase
from app.domain.entities.user import User
from app.domain.exceptions import PermissionDeniedError
from app.domain.repositories.pedido_repository import PedidoRepository
from app.domain.repositories.token_blacklist_repository import TokenBlacklistRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.image_storage import ImageStorage
from app.domain.services.password_hasher import PasswordHasher
from app.domain.services.token_service import TokenService
from app.infrastructure.db.database import get_db
from app.infrastructure.persistence.pedido_repository_impl import SqlAlchemyPedidoRepository
from app.infrastructure.persistence.token_blacklist_repository_impl import (
    SqlAlchemyTokenBlacklistRepository,
)
from app.infrastructure.persistence.user_repository_impl import SqlAlchemyUserRepository
from app.infrastructure.security.bcrypt_password_hasher import BcryptPasswordHasher
from app.infrastructure.security.jose_token_service import JoseTokenService
from app.application.use_cases.equipos.create_equipo import CreateEquipoUseCase
from app.application.use_cases.equipos.delete_equipo import DeleteEquipoUseCase
from app.application.use_cases.equipos.get_equipo import GetEquipoUseCase
from app.application.use_cases.equipos.get_equipo_stats import GetEquipoStatsUseCase
from app.application.use_cases.equipos.list_available_equipos import ListAvailableEquiposUseCase
from app.application.use_cases.equipos.list_equipos import ListEquiposUseCase
from app.application.use_cases.equipos.restock_equipo import RestockEquipoUseCase
from app.application.use_cases.equipos.update_equipo import UpdateEquipoUseCase
from app.application.use_cases.marcas.create_marca import CreateMarcaUseCase
from app.application.use_cases.marcas.delete_marca import DeleteMarcaUseCase
from app.application.use_cases.marcas.get_marca import GetMarcaUseCase
from app.application.use_cases.marcas.get_marca_stats import GetMarcaStatsUseCase
from app.application.use_cases.marcas.list_marca_equipos import ListMarcaEquiposUseCase
from app.application.use_cases.marcas.list_marcas import ListMarcasUseCase
from app.application.use_cases.marcas.replace_marca import ReplaceMarcaUseCase
from app.application.use_cases.marcas.update_marca import UpdateMarcaUseCase
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.repositories.marca_repository import MarcaRepository
from app.infrastructure.persistence.equipo_repository_impl import SqlAlchemyEquipoMovilRepository
from app.infrastructure.persistence.marca_repository_impl import SqlAlchemyMarcaRepository
from app.application.use_cases.auth.confirm_password_reset import ConfirmPasswordResetUseCase
from app.application.use_cases.auth.request_password_reset import RequestPasswordResetUseCase
from app.domain.repositories.password_reset_repository import PasswordResetRepository
from app.domain.services.email_sender import EmailSender
from app.infrastructure.config import settings
from app.infrastructure.email.console_smtp_email_sender import ConsoleSmtpEmailSender
from app.infrastructure.persistence.password_reset_repository_impl import (
    SqlAlchemyPasswordResetRepository,
)
from app.infrastructure.storage.local_image_storage import LocalImageStorage

_bearer_scheme = HTTPBearer()

__all__ = ["get_db"]

# ── Servicios (sin estado por-request, se pueden instanciar una sola vez) ──

_password_hasher = BcryptPasswordHasher()
_token_service = JoseTokenService()
_image_storage = LocalImageStorage()


def get_password_hasher() -> PasswordHasher:
    return _password_hasher


def get_token_service() -> TokenService:
    return _token_service


def get_image_storage() -> ImageStorage:
    return _image_storage


# ── Repositorios (dependen de la sesión de BD, una por request) ───────────


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return SqlAlchemyUserRepository(db)


def get_token_blacklist_repository(db: Session = Depends(get_db)) -> TokenBlacklistRepository:
    return SqlAlchemyTokenBlacklistRepository(db)


# ── Casos de uso ────────────────────────────────────────────────────────


def get_register_use_case(
    users: UserRepository = Depends(get_user_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
    tokens: TokenService = Depends(get_token_service),
) -> RegisterUserUseCase:
    return RegisterUserUseCase(users, hasher, tokens)


def get_login_use_case(
    users: UserRepository = Depends(get_user_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
    tokens: TokenService = Depends(get_token_service),
) -> LoginUseCase:
    return LoginUseCase(users, hasher, tokens)


def get_resolve_current_user_use_case(
    users: UserRepository = Depends(get_user_repository),
    tokens: TokenService = Depends(get_token_service),
) -> ResolveCurrentUserUseCase:
    return ResolveCurrentUserUseCase(users, tokens)


def get_refresh_token_use_case(
    users: UserRepository = Depends(get_user_repository),
    blacklist: TokenBlacklistRepository = Depends(get_token_blacklist_repository),
    tokens: TokenService = Depends(get_token_service),
) -> RefreshTokenUseCase:
    return RefreshTokenUseCase(users, blacklist, tokens)


def get_verify_token_use_case(
    blacklist: TokenBlacklistRepository = Depends(get_token_blacklist_repository),
    tokens: TokenService = Depends(get_token_service),
) -> VerifyTokenUseCase:
    return VerifyTokenUseCase(blacklist, tokens)


def get_logout_use_case(
    blacklist: TokenBlacklistRepository = Depends(get_token_blacklist_repository),
    tokens: TokenService = Depends(get_token_service),
) -> LogoutUseCase:
    return LogoutUseCase(blacklist, tokens)


# ── Dependencias de autenticación/autorización HTTP ────────────────────────


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
    use_case: ResolveCurrentUserUseCase = Depends(get_resolve_current_user_use_case),
) -> User:
    return use_case.execute(credentials.credentials)


def require_staff_user(usuario: User = Depends(get_current_user)) -> User:
    if not usuario.is_staff:
        raise PermissionDeniedError()
    return usuario


def staff_write_or_read(request: Request, usuario: User = Depends(get_current_user)) -> User:
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return usuario
    if not usuario.is_staff:
        raise PermissionDeniedError()
    return usuario

_email_sender = ConsoleSmtpEmailSender()


def get_email_sender() -> EmailSender:
    return _email_sender


def get_password_reset_repository(db: Session = Depends(get_db)) -> PasswordResetRepository:
    return SqlAlchemyPasswordResetRepository(db)


def get_request_password_reset_use_case(
    users: UserRepository = Depends(get_user_repository),
    reset_tokens: PasswordResetRepository = Depends(get_password_reset_repository),
) -> RequestPasswordResetUseCase:
    return RequestPasswordResetUseCase(
        users, reset_tokens, frontend_url=settings.FRONTEND_URL, debug=settings.debug
    )


def get_confirm_password_reset_use_case(
    users: UserRepository = Depends(get_user_repository),
    reset_tokens: PasswordResetRepository = Depends(get_password_reset_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
) -> ConfirmPasswordResetUseCase:
    return ConfirmPasswordResetUseCase(users, reset_tokens, hasher)


# ── Marcas y equipos móviles ─────────────────────────────────────────────


def get_marca_repository(db: Session = Depends(get_db)) -> MarcaRepository:
    return SqlAlchemyMarcaRepository(db)


def get_equipo_repository(db: Session = Depends(get_db)) -> EquipoMovilRepository:
    return SqlAlchemyEquipoMovilRepository(db)


def get_list_marcas_use_case(
    marcas: MarcaRepository = Depends(get_marca_repository),
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> ListMarcasUseCase:
    return ListMarcasUseCase(marcas, equipos)


def get_create_marca_use_case(
    marcas: MarcaRepository = Depends(get_marca_repository),
) -> CreateMarcaUseCase:
    return CreateMarcaUseCase(marcas)


def get_get_marca_use_case(
    marcas: MarcaRepository = Depends(get_marca_repository),
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> GetMarcaUseCase:
    return GetMarcaUseCase(marcas, equipos)


def get_update_marca_use_case(
    marcas: MarcaRepository = Depends(get_marca_repository),
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> UpdateMarcaUseCase:
    return UpdateMarcaUseCase(marcas, equipos)


def get_replace_marca_use_case(
    marcas: MarcaRepository = Depends(get_marca_repository),
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> ReplaceMarcaUseCase:
    return ReplaceMarcaUseCase(marcas, equipos)


def get_delete_marca_use_case(
    marcas: MarcaRepository = Depends(get_marca_repository),
) -> DeleteMarcaUseCase:
    return DeleteMarcaUseCase(marcas)


def get_marca_stats_use_case(
    marcas: MarcaRepository = Depends(get_marca_repository),
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> GetMarcaStatsUseCase:
    return GetMarcaStatsUseCase(marcas, equipos)


def get_list_marca_equipos_use_case(
    marcas: MarcaRepository = Depends(get_marca_repository),
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> ListMarcaEquiposUseCase:
    return ListMarcaEquiposUseCase(marcas, equipos)


def get_create_equipo_use_case(
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
    marcas: MarcaRepository = Depends(get_marca_repository),
) -> CreateEquipoUseCase:
    return CreateEquipoUseCase(equipos, marcas)


def get_delete_equipo_use_case(
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> DeleteEquipoUseCase:
    return DeleteEquipoUseCase(equipos)


def get_get_equipo_use_case(
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> GetEquipoUseCase:
    return GetEquipoUseCase(equipos)


def get_equipo_stats_use_case(
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> GetEquipoStatsUseCase:
    return GetEquipoStatsUseCase(equipos)


def get_list_available_equipos_use_case(
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> ListAvailableEquiposUseCase:
    return ListAvailableEquiposUseCase(equipos)


def get_list_equipos_use_case(
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> ListEquiposUseCase:
    return ListEquiposUseCase(equipos)


def get_restock_equipo_use_case(
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> RestockEquipoUseCase:
    return RestockEquipoUseCase(equipos)


def get_update_equipo_use_case(
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
    marcas: MarcaRepository = Depends(get_marca_repository),
    images: ImageStorage = Depends(get_image_storage),
) -> UpdateEquipoUseCase:
    return UpdateEquipoUseCase(equipos, marcas, images)


# ── Pedidos ──────────────────────────────────────────────────────────────


def get_pedido_repository(db: Session = Depends(get_db)) -> PedidoRepository:
    return SqlAlchemyPedidoRepository(db)


def get_add_item_use_case(
    pedidos: PedidoRepository = Depends(get_pedido_repository),
    equipos: EquipoMovilRepository = Depends(get_equipo_repository),
) -> AddItemUseCase:
    return AddItemUseCase(pedidos, equipos)


def get_confirm_pedido_use_case(
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> ConfirmPedidoUseCase:
    return ConfirmPedidoUseCase(pedidos)


def get_create_pedido_use_case(
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> CreatePedidoUseCase:
    return CreatePedidoUseCase(pedidos)


def get_delete_pedido_use_case(
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> DeletePedidoUseCase:
    return DeletePedidoUseCase(pedidos)


def get_get_pedido_use_case(
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> GetPedidoUseCase:
    return GetPedidoUseCase(pedidos)


def get_pedido_stats_use_case(
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> GetPedidoStatsUseCase:
    return GetPedidoStatsUseCase(pedidos)


def get_list_pedidos_use_case(
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> ListPedidosUseCase:
    return ListPedidosUseCase(pedidos)


def get_update_pedido_status_use_case(
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> UpdatePedidoStatusUseCase:
    return UpdatePedidoStatusUseCase(pedidos)


def get_change_password_use_case(
    users: UserRepository = Depends(get_user_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
) -> ChangePasswordUseCase:
    return ChangePasswordUseCase(users, hasher)


def get_profile_use_case(
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> GetProfileUseCase:
    return GetProfileUseCase(pedidos)


def get_update_profile_use_case(
    users: UserRepository = Depends(get_user_repository),
    pedidos: PedidoRepository = Depends(get_pedido_repository),
    images: ImageStorage = Depends(get_image_storage),
) -> UpdateProfileUseCase:
    return UpdateProfileUseCase(users, pedidos, images)


def get_create_user_use_case(
    users: UserRepository = Depends(get_user_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
) -> CreateUserUseCase:
    return CreateUserUseCase(users, hasher)


def get_delete_user_use_case(
    users: UserRepository = Depends(get_user_repository),
) -> DeleteUserUseCase:
    return DeleteUserUseCase(users)


def get_get_user_use_case(
    users: UserRepository = Depends(get_user_repository),
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> GetUserUseCase:
    return GetUserUseCase(users, pedidos)


def get_user_stats_use_case(
    users: UserRepository = Depends(get_user_repository),
) -> GetUserStatsUseCase:
    return GetUserStatsUseCase(users)


def get_list_users_use_case(
    users: UserRepository = Depends(get_user_repository),
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> ListUsersUseCase:
    return ListUsersUseCase(users, pedidos)


def get_toggle_user_active_use_case(
    users: UserRepository = Depends(get_user_repository),
) -> ToggleUserActiveUseCase:
    return ToggleUserActiveUseCase(users)


def get_update_user_use_case(
    users: UserRepository = Depends(get_user_repository),
    pedidos: PedidoRepository = Depends(get_pedido_repository),
) -> UpdateUserUseCase:
    return UpdateUserUseCase(users, pedidos)


def get_build_notification_recipients_use_case(
    users: UserRepository = Depends(get_user_repository),
) -> BuildNotificationRecipientsUseCase:
    return BuildNotificationRecipientsUseCase(users)


def get_dispatch_notification_emails_use_case(
    email_sender: EmailSender = Depends(get_email_sender),
) -> DispatchNotificationEmailsUseCase:
    return DispatchNotificationEmailsUseCase(email_sender)
