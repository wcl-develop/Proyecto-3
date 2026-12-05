"""Pruebas del árbol y de la partida: reproducen la «Prueba guiada» del anexo."""

import unittest

from adivina.arbol import ArbolDecision
from adivina.errores import ErrorEstado, ErrorValidacion
from adivina.nodos import NodoPregunta, NodoRespuesta
from adivina.partida import Estado, Partida


def jugar_y_aprender(arbol, respuestas_sn, correcta, pregunta, si_para_nueva):
    """Juega una partida respondiendo la lista de Sí/No hasta llegar a la hoja,
    dice que NO era esa y enseña la respuesta nueva."""
    p = Partida(arbol)
    for r in respuestas_sn:
        p.responder(r)
    assert p.estado is Estado.ADIVINANDO
    p.confirmar_adivinanza(False)
    p.aprender(correcta, pregunta, si_para_nueva)
    return p


class PruebasArbol(unittest.TestCase):
    def test_arbol_por_defecto(self):
        a = ArbolDecision.por_defecto()
        self.assertEqual(a.contar(), (3, 1, 2))
        self.assertEqual(a.raiz.texto, "¿Es un animal?")
        self.assertEqual(a.raiz.si.texto, "Perro")
        self.assertEqual(a.raiz.no.texto, "Computadora")

    def test_partida1_acierta_y_no_cambia_el_arbol(self):
        a = ArbolDecision.por_defecto()
        p = Partida(a)
        self.assertEqual(p.texto_actual, "¿Es un animal?")
        p.responder(True)
        self.assertEqual(p.estado, Estado.ADIVINANDO)
        self.assertEqual(p.texto_actual, "¿Estabas pensando en Perro?")
        p.confirmar_adivinanza(True)
        self.assertEqual(p.estado, Estado.GANADA)
        self.assertEqual(a.contar(), (3, 1, 2))

    def test_secuencia_completa_del_anexo(self):
        a = ArbolDecision.por_defecto()
        # Partida 2: Gato
        jugar_y_aprender(a, [True], "Gato", "¿Maúlla?", True)
        self.assertEqual(a.contar(), (5, 2, 3))
        self.assertEqual(a.raiz.si.texto, "¿Maúlla?")
        self.assertEqual(a.raiz.si.si.texto, "Gato")
        self.assertEqual(a.raiz.si.no.texto, "Perro")
        # Partida 3: Águila (en la rama No de ¿Maúlla?)
        jugar_y_aprender(a, [True, False], "Águila", "¿Puede volar?", True)
        self.assertEqual(a.contar(), (7, 3, 4))
        # Partida 4: Carro (reemplaza Computadora)
        jugar_y_aprender(a, [False], "Carro", "¿Sirve para transportarse?", True)
        self.assertEqual(a.contar(), (9, 4, 5))
        # Partida 5: Delfín
        jugar_y_aprender(a, [True, False, False], "Delfín", "¿Vive en el agua?", True)
        self.assertEqual(a.contar(), (11, 5, 6))
        # Partida 6: reconoce Gato sin agregar nodos
        p = Partida(a)
        p.responder(True)
        p.responder(True)
        self.assertEqual(p.texto_actual, "¿Estabas pensando en Gato?")
        p.confirmar_adivinanza(True)
        self.assertEqual(p.estado, Estado.GANADA)
        self.assertEqual(a.contar(), (11, 5, 6))
        # N = 2R - 1
        nodos, _, hojas = a.contar()
        self.assertEqual(nodos, 2 * hojas - 1)
        self.assertEqual(sorted(a.respuestas()),
                         sorted(["Gato", "Águila", "Delfín", "Perro", "Carro", "Computadora"]))

    def test_si_la_respuesta_nueva_es_no_va_en_la_rama_no(self):
        a = ArbolDecision.por_defecto()
        jugar_y_aprender(a, [True], "Gato", "¿Ladra?", False)
        self.assertEqual(a.raiz.si.texto, "¿Ladra?")
        self.assertEqual(a.raiz.si.si.texto, "Perro")   # la anterior se conserva en Sí
        self.assertEqual(a.raiz.si.no.texto, "Gato")    # la nueva en No

    def test_hoja_raiz_se_puede_reemplazar(self):
        a = ArbolDecision(NodoRespuesta("Perro"))
        p = Partida(a)
        self.assertEqual(p.estado, Estado.ADIVINANDO)
        p.confirmar_adivinanza(False)
        p.aprender("Gato", "maúlla", True)
        self.assertIsInstance(a.raiz, NodoPregunta)
        self.assertEqual(a.raiz.texto, "¿maúlla?")

    def test_validaciones_no_modifican_el_arbol(self):
        a = ArbolDecision.por_defecto()
        p = Partida(a)
        p.responder(True)
        p.confirmar_adivinanza(False)
        casos = [
            ("", "¿Maúlla?", True),        # respuesta vacía
            ("   ", "¿Maúlla?", True),     # solo espacios
            ("Gato", "", True),            # pregunta vacía
            ("Gato", " ¿? ", True),        # pregunta sin contenido
            ("Gato", "¿Maúlla?", None),    # no indicó Sí/No
            ("perro", "¿Maúlla?", True),   # igual a la respuesta incorrecta
        ]
        for correcta, pregunta, si in casos:
            with self.assertRaises(ErrorValidacion, msg=str((correcta, pregunta, si))):
                p.aprender(correcta, pregunta, si)
            self.assertEqual(a.contar(), (3, 1, 2))
            self.assertEqual(p.estado, Estado.APRENDIENDO)
        # y después de los errores todavía se puede aprender bien
        p.aprender("Gato", "Maúlla", True)
        self.assertEqual(p.estado, Estado.APRENDIDA)
        self.assertEqual(a.raiz.si.texto, "¿Maúlla?")  # se agregan ¿ ?

    def test_acciones_fuera_de_estado(self):
        p = Partida(ArbolDecision.por_defecto())
        with self.assertRaises(ErrorEstado):
            p.confirmar_adivinanza(True)
        with self.assertRaises(ErrorEstado):
            p.aprender("Gato", "¿Maúlla?", True)
        p.responder(True)
        with self.assertRaises(ErrorEstado):
            p.responder(True)

    def test_reiniciar_vuelve_a_la_raiz(self):
        p = Partida(ArbolDecision.por_defecto())
        p.responder(False)
        p.reiniciar()
        self.assertEqual(p.estado, Estado.PREGUNTANDO)
        self.assertEqual(p.texto_actual, "¿Es un animal?")
        self.assertEqual(p.recorrido, [])

    def test_nodo_pregunta_siempre_tiene_dos_hijos(self):
        with self.assertRaises(ErrorValidacion):
            NodoPregunta("¿Algo?", NodoRespuesta("A"), None)
        with self.assertRaises(ErrorValidacion):
            NodoRespuesta("   ")


if __name__ == "__main__":
    unittest.main()
