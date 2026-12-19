"""Punto de entrada de la aplicación.

Permite lanzar la interfaz de consola (CLI) o el servidor de la API con un
argumento simple. Mantener un único punto de entrada hace más fácil explicar
cómo se ejecuta el proyecto y deja un lugar claro para la configuración común.
"""

from __future__ import annotations

import argparse


def construir_parser() -> argparse.ArgumentParser:
    """Define los argumentos de línea de comandos.

    Se usa argparse (librería estándar) para no agregar dependencias solo para
    elegir entre "cli" y "api". El valor por defecto es "cli" porque la prueba
    pide primero una aplicación de consola funcional.
    """
    parser = argparse.ArgumentParser(description="Gestor de Tareas (CLI o API)")
    parser.add_argument(
        "modo",
        nargs="?",
        choices=["cli", "api"],
        default="cli",
        help="Modo de ejecución: 'cli' para consola, 'api' para FastAPI (por defecto: cli).",
    )
    return parser


def ejecutar_cli() -> None:
    """Inicia la aplicación de consola.

    La importación se hace dentro de la función para que este archivo se pueda
    ejecutar aunque los módulos de la CLI todavía no estén implementados
    (útil durante la construcción incremental del proyecto).
    """
    from interfaces.cli import ejecutar

    ejecutar()


def ejecutar_api() -> None:
    """Levanta el servidor FastAPI con uvicorn.

    Se importa uvicorn aquí para que la ejecución de la CLI no dependa de que
    las dependencias de la API estén instaladas en pasos tempranos.
    """
    import uvicorn

    # "interfaces.api:app" apunta al objeto FastAPI que se definirá en
    # interfaces/api.py en los pasos de la API.
    uvicorn.run("interfaces.api:app", host="127.0.0.1", port=8000, reload=True)


def main() -> None:
    """Lee el modo solicitado y delega en la función correspondiente."""
    parser = construir_parser()
    args = parser.parse_args()

    if args.modo == "api":
        ejecutar_api()
    else:
        ejecutar_cli()


if __name__ == "__main__":
    main()


# Diseño: se eligió una arquitectura en capas ligera (domain, repositories,
# services e interfaces) para que la CLI y la API compartan el mismo servicio
# GestorTareas y no dupliquen reglas de negocio ni acceso a datos. Dentro del
# gestor las tareas se guardan en un dict por ID para buscar, actualizar y
# eliminar en O(1); los IDs son autoincrementalmente generados por el gestor y
# su contador (siguiente_id) se persiste junto a las tareas en un archivo .txt
# con JSON legible, de modo que no se reutilicen ni aun tras borrar la última
# tarea. El repositorio se inyecta por constructor y es el único que toca el
# archivo (creándolo y tolerando contenidos vacíos o corruptos), mientras que
# la CLI y FastAPI solo delegan en el gestor y traducen sus excepciones a
# mensajes o códigos HTTP; así cualquier cambio en la lógica de negocio afecta
# a las dos interfaces a la vez sin replicar código.
