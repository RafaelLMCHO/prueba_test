"""Repositorio de tareas basado en archivo de texto.

Se encarga únicamente de leer y escribir tareas en disco. Guarda la información
en formato JSON (dentro de un archivo .txt) para que sea legible y fácil de
inspeccionar durante la prueba.
"""

from __future__ import annotations

import json
from pathlib import Path

from domain.tarea import Tarea


class RepositorioTareasArchivo:
    """Persiste tareas y el contador de IDs en un archivo JSON.

    Esta clase aísla el detalle de almacenamiento para que el gestor no sepa
    cómo ni dónde se guardan los datos (separación de responsabilidades).
    """

    def __init__(self, ruta_archivo: str | Path | None = None) -> None:
        # Ruta por defecto: carpeta data/tareas.txt dentro del proyecto.
        # Se calcula desde este archivo para que funcione sin depender del
        # directorio actual desde donde se ejecute el programa.
        base = Path(__file__).resolve().parent.parent
        self._ruta = Path(ruta_archivo) if ruta_archivo is not None else base / "data" / "tareas.txt"

    @property
    def ruta(self) -> Path:
        """Expone la ruta para poder mostrarla o probarla si hace falta."""
        return self._ruta

    def cargar(self) -> tuple[int, dict[int, Tarea]]:
        """Lee el archivo y devuelve (siguiente_id, tareas).

        Si el archivo no existe, está vacío o está corrupto, devuelve un estado
        inicial válido para que la aplicación siga funcionando.
        """
        self._asegurar_archivo()

        try:
            contenido = self._ruta.read_text(encoding="utf-8").strip()
        except OSError:
            # Si no se puede leer por un problema de E/S, arrancamos en limpio.
            return 1, {}

        if not contenido:
            # Archivo vacío: es un estado posible (por ejemplo recién creado).
            return 1, {}

        try:
            datos = json.loads(contenido)
        except json.JSONDecodeError:
            # JSON corrupto: no rompemos la app; usamos estado inicial.
            return 1, {}

        if not isinstance(datos, dict):
            return 1, {}

        siguiente_id = datos.get("siguiente_id", 1)
        tareas_raw = datos.get("tareas", [])

        # Validamos el contador para evitar IDs inválidos al reanudar.
        if not isinstance(siguiente_id, int) or siguiente_id < 1:
            siguiente_id = 1

        tareas: dict[int, Tarea] = {}
        if not isinstance(tareas_raw, list):
            return siguiente_id, tareas

        for item in tareas_raw:
            # Ignoramos elementos mal formados para no perder toda la carga por
            # un registro dañado.
            if not isinstance(item, dict):
                continue
            try:
                tarea_id = int(item["id"])
                titulo = str(item["titulo"])
                completada = bool(item.get("completada", False))
                tarea = Tarea(id=tarea_id, titulo=titulo, completada=completada)
            except (KeyError, TypeError, ValueError):
                # Si falta un dato o no es válido, saltamos ese registro.
                continue
            except Exception:
                # Cualquier otra excepción de dominio (ej. título vacío) también
                # hace que descartemos solo ese registro.
                continue
            tareas[tarea.id] = tarea

        # Si el contador guardado quedó por detrás de un ID existente, lo
        # ajustamos para mantener la regla de no reutilizar IDs.
        if tareas:
            max_id = max(tareas.keys())
            if siguiente_id <= max_id:
                siguiente_id = max_id + 1

        return siguiente_id, tareas

    def guardar(self, siguiente_id: int, tareas: dict[int, Tarea]) -> None:
        """Guarda el estado completo en el archivo como JSON legible.

        Se persiste también siguiente_id para que los IDs eliminados no se
        reutilicen entre ejecuciones (incluso si se borró la última tarea).
        """
        self._asegurar_archivo()

        datos = {
            "siguiente_id": siguiente_id,
            "tareas": [
                {
                    "id": tarea.id,
                    "titulo": tarea.titulo,
                    "completada": tarea.completada,
                }
                # Ordenamos por id para que el archivo sea estable y fácil de leer.
                for tarea in sorted(tareas.values(), key=lambda t: t.id)
            ],
        }

        # indent=2 y ensure_ascii=False para que el .txt sea legible y conserve
        # acentos/caracteres en español.
        contenido = json.dumps(datos, indent=2, ensure_ascii=False)
        self._ruta.write_text(contenido, encoding="utf-8")

    def _asegurar_archivo(self) -> None:
        """Crea la carpeta y el archivo de persistencia si no existen."""
        # parents=True crea data/ si falta; exist_ok=True evita error si ya existe.
        self._ruta.parent.mkdir(parents=True, exist_ok=True)
        if not self._ruta.exists():
            # Creamos un estado inicial válido para dejar el archivo listo.
            estado_inicial = {"siguiente_id": 1, "tareas": []}
            self._ruta.write_text(
                json.dumps(estado_inicial, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
