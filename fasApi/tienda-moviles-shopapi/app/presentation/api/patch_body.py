# app/presentation/api/patch_body.py
"""Lectura de los PATCH que aceptan JSON o `multipart/form-data` (para subir
una imagen). Convierte el `UploadFile` de Starlette en el `UploadedFile` del
dominio, así los casos de uso no conocen el framework web."""
from json import JSONDecodeError
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ValidationError
from starlette.datastructures import UploadFile

from app.domain.entities.uploaded_file import UploadedFile


async def leer_patch(
    request: Request, schema: type[BaseModel], campo_archivo: str
) -> tuple[dict[str, Any], UploadedFile | None]:
    """Devuelve los cambios validados y el archivo; si algo es inválido, 422."""
    archivo: UploadedFile | None = None

    if request.headers.get("content-type", "").startswith("multipart/form-data"):
        form = await request.form()
        # Un campo vacío del formulario significa "no cambiar".
        datos: Any = {k: v for k, v in form.items() if isinstance(v, str) and v != ""}
        subido = form.get(campo_archivo)
        if isinstance(subido, UploadFile) and subido.filename:
            archivo = UploadedFile(
                filename=subido.filename,
                content_type=subido.content_type or "",
                content=await subido.read(),
            )
    else:
        try:
            datos = await request.json()
        except (JSONDecodeError, UnicodeDecodeError) as exc:
            raise RequestValidationError(
                [{"type": "json_invalid", "loc": ("body",), "msg": "JSON decode error", "input": {}}]
            ) from exc

    try:
        cambios = schema.model_validate(datos).model_dump(exclude_unset=True)
    except ValidationError as exc:
        errores = exc.errors(include_url=False, include_context=False)
        raise RequestValidationError(
            [{**error, "loc": ("body", *error["loc"])} for error in errores]
        ) from exc
    return cambios, archivo


def documentar_patch(schema: type[BaseModel], campo_archivo: str) -> dict[str, Any]:
    """`openapi_extra` para que Swagger muestre ambos formatos de entrada."""
    json_schema = schema.model_json_schema()
    formulario = {
        "type": "object",
        "properties": {
            **json_schema["properties"],
            campo_archivo: {"type": "string", "format": "binary"},
        },
    }
    return {
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {"schema": json_schema},
                "multipart/form-data": {"schema": formulario},
            },
        }
    }
