"""Modelo de dominio de la aplicación.

Este módulo define la entidad Tarea y las excepciones de negocio. Se mantiene
en la capa de dominio para que la lógica central no dependa de la consola, de
FastAPI ni de la forma en que se guardan los datos.
"""

from __future__ import annotations


class ErrorDominio(Exception):
    """Excepción base para errores de negocio.

    Tener una base común permite que la CLI o la API capturen cualquier error
    de dominio con un solo except cuando convenga, y también diferenciar los
    errores esperados del negocio de otros errores inesperados del programa.
    """


class TituloInvalidoError(ErrorDominio):
    """Se lanza cuando el título de una tarea no cumple la regla de negocio.

    La validación vive en el dominio para que no se pueda crear una tarea
    inválida desde ninguna interfaz (CLI o API).
    """

    def __init__(self, mensaje: str = "El título de la tarea no puede estar vacío.") -> None:
        # Guardamos el mensaje en la excepción para que cada interfaz lo muestre
        # o lo transforme (por ejemplo, la API lo devolverá en la respuesta HTTP).
        super().__init__(mensaje)


class TareaNoEncontradaError(ErrorDominio):
    """Se lanza cuando se intenta operar sobre una tarea que no existe.

    Se guarda el id para que la interfaz pueda construir un mensaje claro o un
    detalle HTTP sin tener que adivinar qué dato faltó.
    """

    def __init__(self, tarea_id: int) -> None:
        self.tarea_id = tarea_id
        super().__init__(f"No existe una tarea con id {tarea_id}.")


class Tarea:
    """Representa una tarea del gestor.

    Es una entidad de dominio porque modela un concepto central del negocio.
    Sus atributos son simples y explícitos para que el código sea fácil de
    explicar y de serializar más adelante.
    """

    def __init__(self, id: int, titulo: str, completada: bool = False) -> None:
        # El id lo asigna el gestor (no el usuario). Aquí solo lo almacenamos.
        self.id = id
        # Validamos antes de guardar para que el objeto nunca quede en un estado
        # inválido. strip() elimina espacios al inicio/fin para evitar títulos
        # "vacíos" formados solo por espacios.
        titulo_limpio = titulo.strip()
        if not titulo_limpio:
            raise TituloInvalidoError()
        self.titulo = titulo_limpio
        # Por defecto una tarea nueva queda pendiente (completada=False),
        # tal como lo pide el enunciado.
        self.completada = completada

    def marcar_completada(self) -> None:
        """Marca la tarea como completada.

        El cambio de estado se hace mediante un método para expresar la intención
        del negocio en lugar de modificar el atributo desde cualquier lugar.
        """
        self.completada = True

    def __repr__(self) -> str:
        # Representación útil para depuración y pruebas rápidas en consola.
        estado = "completada" if self.completada else "pendiente"
        return f"Tarea(id={self.id}, titulo={self.titulo!r}, estado={estado})"
