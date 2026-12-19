"""Servicio de lógica de negocio del gestor de tareas.

Esta clase concentra las operaciones del sistema. La CLI y la API delegan en
ella para no duplicar reglas ni acceso a datos.
"""

from __future__ import annotations

from domain.tarea import Tarea, TareaNoEncontradaError


class GestorTareas:
    """Coordina las operaciones sobre las tareas usando memoria en un diccionario.

    Recibe (más adelante) un repositorio por constructor para persistir datos.
    Por ahora trabaja solo en memoria para construir la funcionalidad paso a paso.
    """

    def __init__(self) -> None:
        # Usamos un dict indexado por ID (dict[int, Tarea]) en lugar de una lista.
        # La razón es eficiencia y simplicidad de acceso: buscar, obtener, actualizar
        # o eliminar por id es O(1) en promedio con un diccionario. Con una lista
        # habría que recorrer los elementos hasta encontrar el id (O(n)).
        self._tareas: dict[int, Tarea] = {}

        # Contador autoincremental de IDs. Lo lleva el gestor (nunca el usuario).
        # Solo aumenta y nunca se reutiliza, incluso si se eliminan tareas. Esto
        # evita colisiones y hace que los IDs sean estables en el tiempo.
        self._siguiente_id: int = 1

    def agregar(self, titulo: str) -> Tarea:
        """Crea una tarea nueva con estado pendiente y la guarda en memoria.

        La validación del título la hace la entidad Tarea; aquí se asigna el ID
        y se registra la tarea en la estructura de datos.
        """
        tarea = Tarea(id=self._siguiente_id, titulo=titulo)
        self._tareas[tarea.id] = tarea
        # Avanzamos el contador después de asignarlo para que el próximo alta
        # reciba un ID distinto. No se decrementa al eliminar (regla de negocio).
        self._siguiente_id += 1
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
        return tarea

    def listar_pendientes(self) -> list[Tarea]:
        """Devuelve las tareas que aún no están completadas.

        Recorre los valores del diccionario y filtra por estado. Se devuelve una
        lista nueva para que la interfaz pueda recorrerla sin depender de la
        estructura interna del gestor.
        """
        return [tarea for tarea in self._tareas.values() if not tarea.completada]
