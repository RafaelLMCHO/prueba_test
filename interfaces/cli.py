"""Interfaz de consola (CLI).

Este módulo muestra el menú interactivo y delega todas las operaciones en
GestorTareas. La CLI no contiene lógica de negocio ni accede a archivos; solo
lee entradas del usuario, llama al gestor y muestra resultados.
"""

from __future__ import annotations

from domain.tarea import TareaNoEncontradaError, TituloInvalidoError
from services.gestor_tareas import GestorTareas


def mostrar_menu() -> None:
    """Imprime las opciones disponibles en consola."""
    print("\n=== Gestor de Tareas ===")
    print("1. Añadir tarea")
    print("2. Eliminar tarea")
    print("3. Marcar tarea como completada")
    print("4. Listar tareas pendientes")
    print("0. Salir")


def pedir_opcion() -> str:
    """Lee la opción elegida por el usuario como texto.

    Se devuelve como string para validar manualmente y evitar errores si el
    usuario escribe algo que no es un número.
    """
    return input("Selecciona una opción: ").strip()


def pedir_id() -> int:
    """Pide un ID numérico al usuario.

    La conversión a entero se hace aquí (capa de interfaz) porque es un asunto
    de formato de entrada, no una regla de negocio del dominio.
    """
    valor = input("ID de la tarea: ").strip()
    return int(valor)


def opcion_agregar(gestor: GestorTareas) -> None:
    """Pide el título y delega la creación de la tarea al gestor."""
    titulo = input("Título de la tarea: ")
    try:
        tarea = gestor.agregar(titulo)
        print(f"Tarea creada: [id={tarea.id}] {tarea.titulo} (pendiente)")
    except TituloInvalidoError as error:
        # Mostramos un mensaje amigable; la excepción viene del dominio porque
        # la regla "título no vacío" es una regla de negocio.
        print(f"Error: {error}")


def opcion_eliminar(gestor: GestorTareas) -> None:
    """Pide un ID y delega la eliminación al gestor."""
    try:
        tarea_id = pedir_id()
        tarea = gestor.eliminar(tarea_id)
        print(f"Tarea eliminada: [id={tarea.id}] {tarea.titulo}")
    except ValueError:
        # Ocurre cuando el usuario escribe algo que no se puede convertir a int.
        print("Error: el ID debe ser un número entero.")
    except TareaNoEncontradaError as error:
        # El gestor lanza esta excepción cuando el ID no existe.
        print(f"Error: {error}")


def opcion_completar(gestor: GestorTareas) -> None:
    """Pide un ID y delega al gestor el cambio de estado a completada."""
    try:
        tarea_id = pedir_id()
        tarea = gestor.completar(tarea_id)
        print(f"Tarea completada: [id={tarea.id}] {tarea.titulo}")
    except ValueError:
        print("Error: el ID debe ser un número entero.")
    except TareaNoEncontradaError as error:
        # Si el ID no existe, mostramos el mensaje de la excepción de dominio.
        print(f"Error: {error}")


def opcion_listar_pendientes(gestor: GestorTareas) -> None:
    """Muestra por pantalla solo las tareas pendientes.

    La CLI no filtra por su cuenta: pide la lista ya filtrada al gestor, que es
    quien conoce la regla de negocio ("pendiente" = no completada).
    """
    pendientes = gestor.listar_pendientes()
    if not pendientes:
        print("No hay tareas pendientes.")
        return

    print("Tareas pendientes:")
    for tarea in pendientes:
        print(f"- [id={tarea.id}] {tarea.titulo}")


def ejecutar() -> None:
    """Inicia el bucle principal del menú de consola."""
    # Se crea una sola instancia del gestor para que las tareas vivan en memoria
    # mientras la aplicación está en ejecución.
    gestor = GestorTareas()

    while True:
        mostrar_menu()
        opcion = pedir_opcion()

        if opcion == "1":
            opcion_agregar(gestor)
        elif opcion == "2":
            opcion_eliminar(gestor)
        elif opcion == "3":
            opcion_completar(gestor)
        elif opcion == "4":
            opcion_listar_pendientes(gestor)
        elif opcion == "0":
            print("Hasta luego.")
            break
        else:
            print("Opción no válida. Intenta de nuevo.")
