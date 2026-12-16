# tests/test_ports.py
from app.domain.entities.marca import Marca
from app.domain.repositories.marca_repository import MarcaFilters, MarcaRepository
from app.domain.services.password_reset_tokens import (
    decode_uid,
    encode_uid,
    generate_reset_token,
    hash_token,
)
from app.domain.services.slugifier import slugify
from app.domain.value_objects import Page


def test_slugify_normaliza_acentos_y_espacios():
    assert slugify("Samsung Electronics") == "samsung-electronics"


def test_encode_decode_uid_roundtrip():
    uid = encode_uid(42)
    assert decode_uid(uid) == 42


def test_decode_uid_invalido_devuelve_none():
    assert decode_uid("!!!no-es-base64!!!") is None


def test_generate_reset_token_hash_es_determinista():
    token_plano, token_hash = generate_reset_token()
    assert hash_token(token_plano) == token_hash


class _InMemoryMarcaRepository(MarcaRepository):
    """Implementación falsa — demuestra que cualquier adaptador que cumpla
    el puerto es intercambiable (DIP/LSP), sin tocar SQLAlchemy ni casos de uso."""

    def __init__(self) -> None:
        self._items: dict[int, Marca] = {}
        self._next_id = 1

    def get_by_id(self, marca_id):
        return self._items.get(marca_id)

    def exists_by_name(self, name, exclude_id=None):
        return any(c.name == name and c.id != exclude_id for c in self._items.values())

    def exists_by_slug(self, slug, exclude_id=None):
        return any(c.slug == slug and c.id != exclude_id for c in self._items.values())

    def add(self, marca):
        marca.id = self._next_id
        self._items[marca.id] = marca
        self._next_id += 1
        return marca

    def update(self, marca):
        self._items[marca.id] = marca
        return marca

    def delete(self, marca):
        del self._items[marca.id]

    def list(self, filters: MarcaFilters, page, page_size):
        items = list(self._items.values())
        return Page(items=items, total=len(items), page=page, page_size=page_size)

    def list_all(self):
        return list(self._items.values())


def test_fake_repository_satisface_el_puerto():
    repo: MarcaRepository = _InMemoryMarcaRepository()
    creada = repo.add(Marca(id=None, name="Apple", slug="apple"))
    assert creada.id == 1
    assert repo.exists_by_name("Apple") is True
    assert repo.get_by_id(1) is creada