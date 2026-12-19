"""Pruebas unitarias básicas de GestorTareas.

Se usa unittest (librería estándar) para no depender de paquetes de prueba
adicionales. Los tests usan un archivo temporal, así no modifican data/tareas.txt
y se puede verificar también la persistencia entre instancias del gestor.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from domain.tarea import TareaNoEncontradaError, TituloInvalidoError
from repositories.archivo_repo import RepositorioTareasArchivo
from services.gestor_tareas import GestorTareas


class TestGestorTareas(unittest.TestCase):
    """Pruebas de la lógica de negocio central."""

    def setUp(self) -> None:
        """Prepara un repositorio temporal antes de cada prueba."""
        self._directorio = tempfile.TemporaryDirectory()
        self._ruta = Path(self._directorio.name) / "tareas.txt"
        self.gestor = GestorTareas(RepositorioTareasArchivo(self._ruta))

    def tearDown(self) -> None:
        """Limpia el directorio temporal después de cada prueba."""
        self._directorio.cleanup()

    def test_agregar_asigna_id_y_estado_pendiente(self) -> None:
        """Una tarea nueva recibe id autoincremental y queda pendiente."""
        tarea = self.gestor.agregar("Comprar leche")
        self.assertEqual(tarea.id, 1)
        self.assertEqual(tarea.titulo, "Comprar leche")
        self.assertFalse(tarea.completada)

    def test_agregar_titulo_vacio_lanza_error(self) -> None:
        """La validación del dominio rechaza títulos vacíos o con espacios."""
        with self.assertRaises(TituloInvalidoError):
            self.gestor.agregar("   ")

    def test_completar_cambia_estado_y_devuelve_tarea(self) -> None:
        """Completar una tarea existente la marca como completada."""
        tarea = self.gestor.agregar("Estudiar")
        completada = self.gestor.completar(tarea.id)
        self.assertTrue(completada.completada)
        self.assertEqual(completada.id, tarea.id)

    def test_completar_id_inexistente_lanza_error(self) -> None:
        """Completar un id que no existe lanza la excepción de dominio."""
        with self.assertRaises(TareaNoEncontradaError):
            self.gestor.completar(99)

    def test_eliminar_y_devolver_tarea(self) -> None:
        """Eliminar una tarea existente la quita del gestor y la devuelve."""
        tarea = self.gestor.agregar("Lavar platos")
        eliminada = self.gestor.eliminar(tarea.id)
        self.assertEqual(eliminada.id, tarea.id)
        self.assertEqual(self.gestor.listar_pendientes(), [])

    def test_eliminar_id_inexistente_lanza_error(self) -> None:
        """Eliminar un id que no existe lanza la excepción de dominio."""
        with self.assertRaises(TareaNoEncontradaError):
            self.gestor.eliminar(99)

    def test_listar_solo_pendientes(self) -> None:
        """El listado excluye las tareas completadas."""
        pendiente = self.gestor.agregar("A")
        completada = self.gestor.agregar("B")
        self.gestor.completar(completada.id)
        pendientes = self.gestor.listar_pendientes()
        self.assertEqual([t.id for t in pendientes], [pendiente.id])

    def test_obtener_por_id(self) -> None:
        """Obtener una tarea existente devuelve sus datos."""
        tarea = self.gestor.agregar("Leer")
        obtenida = self.gestor.obtener(tarea.id)
        self.assertEqual(obtenida.titulo, "Leer")
        with self.assertRaises(TareaNoEncontradaError):
            self.gestor.obtener(99)

    def test_persistencia_entre_instancias(self) -> None:
        """Los datos sobreviven al crear un nuevo gestor con el mismo archivo."""
        self.gestor.agregar("Persistir")
        otro_gestor = GestorTareas(RepositorioTareasArchivo(self._ruta))
        self.assertEqual([t.titulo for t in otro_gestor.listar_pendientes()], ["Persistir"])

    def test_ids_no_se_reutilizan(self) -> None:
        """Tras eliminar la última tarea, el siguiente id no se repite."""
        tarea = self.gestor.agregar("Temporal")
        self.gestor.eliminar(tarea.id)
        otro_gestor = GestorTareas(RepositorioTareasArchivo(self._ruta))
        nueva = otro_gestor.agregar("Nueva")
        self.assertEqual(nueva.id, 2)

    def test_archivo_corrupto_no_rompe_la_app(self) -> None:
        """Un JSON inválido se trata como estado inicial vacío."""
        self._ruta.write_text("{no es json", encoding="utf-8")
        gestor = GestorTareas(RepositorioTareasArchivo(self._ruta))
        self.assertEqual(gestor.listar_pendientes(), [])


if __name__ == "__main__":
    unittest.main()
