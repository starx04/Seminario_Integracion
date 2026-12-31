# tests/test_repositories.py
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.domain.entities.marca import Marca
from app.domain.entities.pedido import Pedido, PedidoItem
from app.domain.entities.password_reset_token import PasswordResetToken
from app.domain.entities.equipo import EquipoMovil
from app.domain.entities.user import User
from app.domain.repositories.marca_repository import MarcaFilters
from app.domain.repositories.equipo_repository import EquipoMovilFilters
from app.infrastructure.persistence.marca_repository_impl import SqlAlchemyMarcaRepository
from app.infrastructure.persistence.pedido_repository_impl import SqlAlchemyPedidoRepository
from app.infrastructure.persistence.password_reset_repository_impl import (
    SqlAlchemyPasswordResetRepository,
)
from app.infrastructure.persistence.equipo_repository_impl import SqlAlchemyEquipoMovilRepository
from app.infrastructure.persistence.token_blacklist_repository_impl import (
    SqlAlchemyTokenBlacklistRepository,
)
from app.infrastructure.persistence.user_repository_impl import SqlAlchemyUserRepository


def test_marca_repository_crud_y_unicidad(db_session):
    repo = SqlAlchemyMarcaRepository(db_session)
    creada = repo.add(Marca(id=None, name="Apple", slug="apple"))
    assert creada.id is not None
    assert repo.exists_by_name("Apple") is True
    assert repo.exists_by_name("Apple", exclude_id=creada.id) is False
    page = repo.list(MarcaFilters(), page=1, page_size=10)
    assert page.total == 1


def test_equipo_repository_list_available(db_session):
    marca_repo = SqlAlchemyMarcaRepository(db_session)
    marca = marca_repo.add(Marca(id=None, name="Xiaomi", slug="xiaomi"))

    equipo_repo = SqlAlchemyEquipoMovilRepository(db_session)
    disponible = equipo_repo.add(
        EquipoMovil(id=None, name="Redmi Note 13", price=Decimal("199.99"), marca_id=marca.id, stock=5)
    )
    equipo_repo.add(
        EquipoMovil(id=None, name="Redmi 13C", price=Decimal("129.00"), marca_id=marca.id, stock=0)
    )

    pagina = equipo_repo.list_available(page=1, page_size=10)
    assert pagina.total == 1
    assert pagina.items[0].id == disponible.id

    todos = equipo_repo.list(EquipoMovilFilters(), page=1, page_size=10)
    assert todos.total == 2
    assert equipo_repo.count_active_by_marca(marca.id) == 2


def test_user_repository_stats(db_session):
    repo = SqlAlchemyUserRepository(db_session)
    repo.add(
        User(
            id=None,
            username="ana",
            email="ana@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    repo.add(
        User(
            id=None,
            username="root",
            email="root@test.com",
            hashed_password="x",
            is_staff=True,
            date_joined=datetime.now(timezone.utc),
        )
    )
    stats = repo.get_stats()
    assert stats.total == 2
    assert stats.staff == 1
    assert repo.get_by_username("ana") is not None


def test_pedido_repository_add_item_y_recalcular_total(db_session):
    user_repo = SqlAlchemyUserRepository(db_session)
    user = user_repo.add(
        User(
            id=None,
            username="cliente",
            email="cliente@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    marca_repo = SqlAlchemyMarcaRepository(db_session)
    marca = marca_repo.add(Marca(id=None, name="Motorola", slug="motorola"))
    equipo_repo = SqlAlchemyEquipoMovilRepository(db_session)
    equipo = equipo_repo.add(
        EquipoMovil(id=None, name="Moto G84", price=Decimal("249.99"), marca_id=marca.id, stock=10)
    )

    pedido_repo = SqlAlchemyPedidoRepository(db_session)
    pedido = pedido_repo.add(Pedido(id=None, user_id=user.id))
    pedido.items.append(
        PedidoItem(id=None, pedido_id=pedido.id, equipo_id=equipo.id, quantity=2, unit_price=equipo.price)
    )
    pedido.recalculate_total()
    actualizada = pedido_repo.update(pedido)

    assert actualizada.total == Decimal("499.98")
    assert actualizada.num_items == 1
    assert pedido_repo.count_by_user(user.id) == 1


def test_password_reset_repository_valido_y_usado(db_session):
    user_repo = SqlAlchemyUserRepository(db_session)
    user = user_repo.add(
        User(
            id=None,
            username="reset",
            email="reset@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    repo = SqlAlchemyPasswordResetRepository(db_session)
    ahora = datetime.now(timezone.utc)
    creado = repo.add(
        PasswordResetToken(
            id=None, user_id=user.id, token_hash="hash123", expires_at=ahora + timedelta(hours=1)
        )
    )
    assert repo.get_valid(user.id, "hash123", ahora) is not None
    creado.used_at = ahora
    repo.mark_used(creado)
    assert repo.get_valid(user.id, "hash123", ahora) is None


def test_token_blacklist_repository(db_session):
    repo = SqlAlchemyTokenBlacklistRepository(db_session)
    assert repo.exists("abc") is False
    repo.add("abc")
    assert repo.exists("abc") is True