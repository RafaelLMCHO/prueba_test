"""Servicio de lógica de negocio del gestor de tareas.

Esta clase concentra las operaciones del sistema. La CLI y la API delegan en
ella para no duplicar reglas ni acceso a datos.
"""

from __future__ import annotations

from domain.tarea import Tarea, TareaNoEncontradaError
from repositories.archivo_repo import RepositorioTareasArchivo


class GestorTareas:
    """Coordina operaciones y persistencia de tareas.

    El repositorio se inyecta por constructor (inyección de dependencias simple):
    el gestor es la única clase que habla con él. Así la lógica de negocio queda
    desacoplada del archivo y se puede reutilizar igual desde la CLI y desde la API.
    """

    def __init__(self, repositorio: RepositorioTareasArchivo | None = None) -> None:
        # Si no se pasa repositorio, usamos el de archivo por defecto. Permite
        # crear el gestor sin parámetros en la CLI y facilita las pruebas.
        self._repositorio = repositorio if repositorio is not None else RepositorioTareasArchivo()

        # Cargamos el estado guardado al iniciar. El repositorio ya se encarga
        # de crear el archivo y de tolerar contenidos vacíos o corruptos.
        self._siguiente_id, datos = self._repositorio.cargar()

        # Reconstruimos el dict en memoria a partir de las tareas persistidas.
        # Usamos un dict indexado por ID (dict[int, Tarea]) en lugar de una lista
        # porque buscar, obtener, actualizar y eliminar por id es O(1) en promedio;
        # con una lista sería O(n) al recorrer hasta encontrar el id.
        self._tareas: dict[int, Tarea] = datos

    def _guardar(self) -> None:
        """Guarda el estado actual usando el repositorio inyectado.

        Este método privado centraliza la persistencia para no repetir la
        llamada en cada operación que modifica datos.
        """
        self._repositorio.guardar(self._siguiente_id, self._tareas)

    def agregar(self, titulo: str) -> Tarea:
        """Crea una tarea nueva con estado pendiente y la persiste.

        La validación del título la hace la entidad Tarea; aquí se asigna el ID
        y se registra la tarea en la estructura de datos.
        """
        tarea = Tarea(id=self._siguiente_id, titulo=titulo)
        self._tareas[tarea.id] = tarea
        # Avanzamos el contador después de asignarlo para que el próximo alta
        # reciba un ID distinto. No se decrementa al eliminar (regla de negocio).
        self._siguiente_id += 1
        self._guardar()
        return tarea

    def eliminar(self, tarea_id: int) -> Tarea:
        """Elimina una tarea por su ID y la devuelve.

        Si el ID no existe, lanza TareaNoEncontradaError para que la interfaz
        decida cómo mostrar el error (mensaje en CLI o 404 en API).
        """
        # pop intenta sacar la tarea del diccionario. Si no está, devuelve None
        # (el valor por defecto que pasamos) y así podemos lanzar la excepción
        # de dominio de forma explícita.
        tarea = self._tareas.pop(tarea_id, None)
        if tarea is None:
            raise TareaNoEncontradaError(tarea_id)
        # No tocamos _siguiente_id: los IDs eliminados no se reutilizan.
        self._guardar()
        return tarea

    def completar(self, tarea_id: int) -> Tarea:
        """Marca como completada la tarea indicada por ID.

        Busca la tarea en el diccionario. Si no existe, lanza
        TareaNoEncontradaError. Si existe, delega el cambio de estado al método
        de la entidad para mantener la lógica del dominio encapsulada.
        """
        tarea = self._tareas.get(tarea_id)
        if tarea is None:
            raise TareaNoEncontradaError(tarea_id)
        tarea.marcar_completada()
        self._guardar()
        return tarea

    def listar_pendientes(self) -> list[Tarea]:
        """Devuelve las tareas que aún no están completadas.

        Recorre los valores del diccionario y filtra por estado. Se devuelve una
        lista nueva para que la interfaz pueda recorrerla sin depender de la
        estructura interna del gestor.
        """
        return [tarea for tarea in self._tareas.values() if not tarea.completada]

    def obtener(self, tarea_id: int) -> Tarea:
        """Devuelve una tarea por ID, sin modificarla.

        La API usa este método para el endpoint GET /tareas/{id}. Si el ID no
        existe, lanza TareaNoEncontradaError para traducirlo a 404.
        """
        tarea = self._tareas.get(tarea_id)
        if tarea is None:
            raise TareaNoEncontradaError(tarea_id)
        return tarea
