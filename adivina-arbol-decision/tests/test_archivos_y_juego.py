"""Pruebas de archivos (cargar/guardar/validar) y del controlador Juego."""

import json
import os
import tempfile
import unittest
from pathlib import Path

from adivina.archivos import RepositorioArbol
from adivina.arbol import ArbolDecision
from adivina.errores import ErrorArchivo, ErrorValidacion
from adivina.juego import CARPETA_EJEMPLOS, Juego


def a_lista(arbol):
    """Representación comparable del árbol (solo para las pruebas)."""
    return [(n.texto, rama, prof) for n, _, rama, prof in arbol.recorrer_preorden()]


class PruebasArchivos(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.repo = RepositorioArbol()

    def tearDown(self):
        self._tmp.cleanup()

    def escribir(self, nombre, contenido, modo="w"):
        ruta = self.dir / nombre
        if modo == "wb":
            ruta.write_bytes(contenido)
        else:
            ruta.write_text(contenido, encoding="utf-8")
        return ruta

    def test_guardar_y_cargar_conserva_todo(self):
        j = Juego(ruta_autoguardado=self.dir / "auto.json")
        j.responder(True); j.confirmar_adivinanza(False)
        j.aprender("Gato", "¿Maúlla?", True)
        ruta = self.dir / "mi_arbol.json"
        self.repo.guardar(j.arbol, ruta)
        cargado = self.repo.cargar(ruta)
        self.assertEqual(a_lista(cargado), a_lista(j.arbol))
        self.assertEqual(cargado.tema, j.arbol.tema)

    def test_el_archivo_es_json_legible_con_tildes(self):
        ruta = self.dir / "a.json"
        self.repo.guardar(ArbolDecision.por_defecto(), ruta)
        texto = ruta.read_text(encoding="utf-8")
        self.assertIn("¿Es un animal?", texto)          # sin escapes \u00bf
        self.assertEqual(json.loads(texto)["formato"], "arbol-decision")

    def test_archivo_inexistente(self):
        with self.assertRaisesRegex(ErrorArchivo, "no existe"):
            self.repo.cargar(self.dir / "nada.json")

    def test_ruta_es_carpeta(self):
        with self.assertRaises(ErrorArchivo):
            self.repo.cargar(self.dir)

    def test_archivo_vacio(self):
        with self.assertRaisesRegex(ErrorArchivo, "vacío"):
            self.repo.cargar(self.escribir("v.json", ""))
        with self.assertRaisesRegex(ErrorArchivo, "vacío"):
            self.repo.cargar(self.escribir("v2.json", "  \n\n "))

    def test_json_danado(self):
        with self.assertRaisesRegex(ErrorArchivo, "dañado"):
            self.repo.cargar(self.escribir("d.json", '{"raiz": {"tipo": "pregunta", '))

    def test_binario_no_utf8(self):
        with self.assertRaises(ErrorArchivo):
            self.repo.cargar(self.escribir("b.json", b"\xff\xfe\x00\x81\x82", modo="wb"))

    def test_estructuras_incorrectas(self):
        malos = {
            "lista": "[1, 2, 3]",
            "sin_raiz": '{"tema": "x"}',
            "formato_ajeno": '{"formato": "otra-cosa", "raiz": {"tipo": "respuesta", "texto": "A"}}',
            "tipo_desconocido": '{"raiz": {"tipo": "hoja", "texto": "A"}}',
            "sin_texto": '{"raiz": {"tipo": "respuesta"}}',
            "texto_vacio": '{"raiz": {"tipo": "respuesta", "texto": "  "}}',
            "pregunta_sin_no": '{"raiz": {"tipo": "pregunta", "texto": "¿?", "si": {"tipo": "respuesta", "texto": "A"}}}',
            "respuesta_con_hijos": '{"raiz": {"tipo": "respuesta", "texto": "A", "si": {"tipo": "respuesta", "texto": "B"}}}',
            "hijo_invalido": '{"raiz": {"tipo": "pregunta", "texto": "¿Q?", "si": 5, "no": {"tipo": "respuesta", "texto": "B"}}}',
        }
        for nombre, contenido in malos.items():
            with self.subTest(nombre):
                with self.assertRaises(ErrorArchivo):
                    self.repo.cargar(self.escribir(nombre + ".json", contenido))

    def test_guardar_en_ruta_imposible_no_revienta(self):
        # El padre de la ruta es un archivo, no una carpeta -> OSError -> ErrorArchivo
        archivo = self.escribir("archivo.txt", "hola")
        with self.assertRaises(ErrorArchivo):
            self.repo.guardar(ArbolDecision.por_defecto(), archivo / "hijo.json")

    def test_guardado_crea_copia_bak(self):
        ruta = self.dir / "x.json"
        self.repo.guardar(ArbolDecision.por_defecto(), ruta)
        self.repo.guardar(ArbolDecision.por_defecto(), ruta)
        self.assertTrue((self.dir / "x.json.bak").exists())
        self.assertFalse((self.dir / "x.json.tmp").exists())


class PruebasJuego(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.auto = self.dir / "datos" / "arbol_guardado.json"

    def tearDown(self):
        self._tmp.cleanup()

    def test_autoguardado_y_persistencia_entre_ejecuciones(self):
        j1 = Juego(ruta_autoguardado=self.auto)
        j1.responder(True); j1.confirmar_adivinanza(False)
        r = j1.aprender("Gato", "¿Maúlla?", True)
        self.assertTrue(r.guardado)
        self.assertTrue(self.auto.exists())
        # «Cerrar y abrir la aplicación»: un Juego nuevo carga el archivo guardado
        j2 = Juego(ruta_autoguardado=self.auto)
        self.assertEqual(j2.arbol.contar(), (3, 1, 2))     # arranca con el árbol por defecto
        j2.cargar_archivo(self.auto)
        self.assertEqual(j2.arbol.contar(), (5, 2, 3))
        self.assertIn("Gato", j2.arbol.respuestas())

    def test_aprende_varias_partidas_seguidas_y_guarda_cada_vez(self):
        j = Juego(ruta_autoguardado=self.auto)
        for correcta, pregunta in [("Gato", "¿Maúlla?"), ("Pez", "¿Vive en el agua?")]:
            j.nueva_partida()
            j.responder(True)                       # ¿Es un animal? Sí
            while j.partida.estado.name == "PREGUNTANDO":
                j.responder(False)                  # siempre No hasta llegar a una hoja
            j.confirmar_adivinanza(False)
            self.assertTrue(j.aprender(correcta, pregunta, True).guardado)
        guardado = RepositorioArbol().cargar(self.auto)
        self.assertEqual(guardado.contar()[2], 4)

    def test_error_de_carga_deja_intacto_el_arbol_actual(self):
        j = Juego(ruta_autoguardado=self.auto)
        antes = j.arbol
        with self.assertRaises(ErrorArchivo):
            j.cargar_archivo(self.dir / "no_existe.json")
        self.assertIs(j.arbol, antes)
        j.nueva_partida()
        j.responder(True)   # sigue funcionando con el árbol por defecto

    def test_validacion_en_aprender_no_guarda_nada(self):
        j = Juego(ruta_autoguardado=self.auto)
        j.responder(True); j.confirmar_adivinanza(False)
        with self.assertRaises(ErrorValidacion):
            j.aprender("", "¿Maúlla?", True)
        self.assertFalse(self.auto.exists())

    def test_fallo_al_guardar_no_detiene_el_juego(self):
        bloqueo = self.dir / "es_archivo"
        bloqueo.write_text("x")
        j = Juego(ruta_autoguardado=bloqueo / "sub" / "arbol.json")
        j.responder(True); j.confirmar_adivinanza(False)
        r = j.aprender("Gato", "¿Maúlla?", True)
        self.assertFalse(r.guardado)
        self.assertTrue(r.error)
        self.assertEqual(j.arbol.contar(), (5, 2, 3))   # en memoria sí aprendió

    def test_cargar_archivo_cambia_destino_del_autoguardado(self):
        copia = self.dir / "copia.json"
        j = Juego(ruta_autoguardado=self.auto)
        j.guardar(copia)
        j2 = Juego(ruta_autoguardado=self.auto)
        j2.cargar_archivo(copia)
        j2.responder(True); j2.confirmar_adivinanza(False)
        j2.aprender("Gato", "¿Maúlla?", True)
        self.assertEqual(RepositorioArbol().cargar(copia).contar(), (5, 2, 3))
        self.assertFalse(self.auto.exists())


class PruebasEjemplos(unittest.TestCase):
    def test_los_cinco_ejemplos_son_validos(self):
        archivos = sorted(CARPETA_EJEMPLOS.glob("*.json"))
        self.assertEqual(len(archivos), 5)
        for ruta in archivos:
            with self.subTest(ruta.name):
                arbol = RepositorioArbol().cargar(ruta)
                nodos, preguntas, hojas = arbol.contar()
                self.assertGreaterEqual(hojas, 10)
                self.assertEqual(nodos, 2 * hojas - 1)
                respuestas = [r.casefold() for r in arbol.respuestas()]
                self.assertEqual(len(respuestas), len(set(respuestas)), "respuestas repetidas")

    def test_se_puede_jugar_y_adivinar_cada_respuesta_de_cada_ejemplo(self):
        """Para cada hoja de cada árbol, se recorre el camino que la lleva hasta
        ella y se comprueba que la partida termina proponiendo esa respuesta."""
        from adivina.partida import Estado, Partida
        for ruta in sorted(CARPETA_EJEMPLOS.glob("*.json")):
            arbol = RepositorioArbol().cargar(ruta)
            # camino hasta cada hoja: reconstruido con el recorrido en preorden
            caminos = {}
            for nodo, padre, rama, _ in arbol.recorrer_preorden():
                previo = caminos.get(id(padre), [])
                caminos[id(nodo)] = previo + ([rama] if padre is not None else [])
                if nodo.es_hoja():
                    p = Partida(arbol)
                    for r in caminos[id(nodo)]:
                        p.responder(r)
                    self.assertEqual(p.estado, Estado.ADIVINANDO)
                    self.assertEqual(p.respuesta_propuesta, nodo.texto)


if __name__ == "__main__":
    unittest.main()
