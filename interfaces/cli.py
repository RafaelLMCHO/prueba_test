"""Interfaz de consola (CLI).

Este módulo muestra el menú interactivo y delega todas las operaciones en
GestorTareas. La CLI no contiene lógica de negocio ni accede a archivos; solo
lee entradas del usuario, llama al gestor y muestra resultados.
"""

from __future__ import annotations

from domain.tarea import TituloInvalidoError
from services.gestor_tareas import GestorTareas


def mostrar_menu() -> None:
    """Imprime las opciones disponibles en consola."""
    print("\n=== Gestor de Tareas ===")
    print("1. Añadir tarea")
    print("0. Salir")


def pedir_opcion() -> str:
    """Lee la opción elegida por el usuario como texto.

    Se devuelve como string para validar manualmente y evitar errores si el
    usuario escribe algo que no es un número.
    """
    return input("Selecciona una opción: ").strip()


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
        elif opcion == "0":
            print("Hasta luego.")
            break
        else:
            print("Opción no válida. Intenta de nuevo.")
