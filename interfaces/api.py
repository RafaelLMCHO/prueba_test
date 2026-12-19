"""API REST con FastAPI.

Expone las operaciones del gestor de tareas como endpoints HTTP. Esta capa es
solo una interfaz: no contiene reglas de negocio ni acceso directo a archivos,
todo se delega en GestorTareas.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from domain.tarea import Tarea, TareaNoEncontradaError, TituloInvalidoError
from services.gestor_tareas import GestorTareas

app = FastAPI(
    title="Gestor de Tareas API",
    description="API REST para gestionar tareas, compartiendo lógica con la CLI.",
    version="0.1.0",
)


# Reutilizamos una sola instancia del gestor para toda la aplicación, igual que
# en la CLI. Así la API y la consola leen y escriben el mismo archivo de datos.
gestor = GestorTareas()


class TareaCreate(BaseModel):
    """Esquema de entrada para crear una tarea.

    Pydantic valida el cuerpo JSON antes de que llegue al gestor. El título
    obligatorio y sin espacios en blanco se controla aquí (422) y también en la
    entidad de dominio (defensa en profundidad).
    """

    titulo: str = Field(min_length=1, description="Título de la tarea (no vacío).")


class TareaResponse(BaseModel):
    """Esquema de salida con la representación JSON de una tarea."""

    id: int
    titulo: str
    completada: bool


def tarea_a_respuesta(tarea: Tarea) -> TareaResponse:
    """Convierte una entidad Tarea al esquema de respuesta.

    Se usa una función pequeña para no repetir la conversión en cada endpoint.
    """
    return TareaResponse(id=tarea.id, titulo=tarea.titulo, completada=tarea.completada)


@app.post("/tareas", response_model=TareaResponse, status_code=status.HTTP_201_CREATED)
def crear_tarea(datos: TareaCreate) -> TareaResponse:
    """POST /tareas: añade una nueva tarea y devuelve 201 Created."""
    try:
        tarea = gestor.agregar(datos.titulo)
        return tarea_a_respuesta(tarea)
    except TituloInvalidoError as error:
        # Aunque Pydantic ya valida min_length, el dominio también puede
        # rechazar un título (por ejemplo, solo espacios). Lo traducimos a 400.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@app.delete("/tareas/{tarea_id}", response_model=TareaResponse, status_code=status.HTTP_200_OK)
def eliminar_tarea(tarea_id: int) -> TareaResponse:
    """DELETE /tareas/{id}: elimina una tarea y devuelve 200 OK.

    FastAPI convierte el parámetro de ruta a int. Si no se puede, responde 422.
    Si el ID no existe, el error de dominio se traduce a 404.
    """
    try:
        tarea = gestor.eliminar(tarea_id)
        return tarea_a_respuesta(tarea)
    except TareaNoEncontradaError as error:
        # Convertimos la excepción de dominio en un código HTTP claro: 404.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@app.put("/tareas/{tarea_id}", response_model=TareaResponse, status_code=status.HTTP_200_OK)
def completar_tarea(tarea_id: int) -> TareaResponse:
    """PUT /tareas/{id}: marca una tarea como completada (200 OK / 404).

    Usamos PUT porque la operación reemplaza el estado de la tarea (pasa a
    completada). La lógica del cambio sigue en el dominio; aquí solo traducimos
    el error de dominio a HTTP.
    """
    try:
        tarea = gestor.completar(tarea_id)
        return tarea_a_respuesta(tarea)
    except TareaNoEncontradaError as error:
        # Mismo criterio que en DELETE: ID inexistente se traduce a 404.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@app.get("/tareas", response_model=list[TareaResponse], status_code=status.HTTP_200_OK)
def listar_tareas_pendientes() -> list[TareaResponse]:
    """GET /tareas: devuelve solo las tareas pendientes (200 OK).

    El filtro por estado no se hace aquí: la API pide al gestor la lista ya
    filtrada, de modo que la regla de negocio sigue en un único lugar.
    """
    return [tarea_a_respuesta(tarea) for tarea in gestor.listar_pendientes()]


@app.get("/tareas/{tarea_id}", response_model=TareaResponse, status_code=status.HTTP_200_OK)
def obtener_tarea(tarea_id: int) -> TareaResponse:
    """GET /tareas/{id}: devuelve los detalles de una tarea (200 OK / 404)."""
    try:
        tarea = gestor.obtener(tarea_id)
        return tarea_a_respuesta(tarea)
    except TareaNoEncontradaError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
