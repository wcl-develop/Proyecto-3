"""Partida: el recorrido del árbol durante UN juego.

Es una pequeña máquina de estados. La interfaz solo le dice «el usuario
respondió Sí/No» y consulta el estado para saber qué mostrar; todas las
reglas del juego viven aquí, no en los botones.
"""

from enum import Enum, auto

from .arbol import ArbolDecision
from .errores import ErrorEstado


class Estado(Enum):
    PREGUNTANDO = auto()   # se muestra una pregunta (nodo interno)
    ADIVINANDO = auto()    # se llegó a una hoja: «¿Estabas pensando en X?»
    GANADA = auto()        # el sistema acertó
    APRENDIENDO = auto()   # el sistema falló: se espera la información nueva
    APRENDIDA = auto()     # el árbol ya incorporó la respuesta nueva


class Partida:
    """Recorre el árbol según las respuestas Sí/No del usuario."""

    def __init__(self, arbol):
        if not isinstance(arbol, ArbolDecision):
            raise TypeError("Partida necesita un ArbolDecision.")
        self._arbol = arbol
        self.reiniciar()

    def reiniciar(self):
        """Vuelve a la raíz del árbol y borra el recorrido."""
        self._actual = self._arbol.raiz
        self._padre = None
        self._rama = None
        self._recorrido = []          # lista de (texto_mostrado, respuesta_bool)
        self._estado = self._estado_segun_nodo()

    # ---- consultas ----------------------------------------------------
    @property
    def estado(self):
        return self._estado

    @property
    def recorrido(self):
        """Copia de las preguntas/respuestas de esta partida."""
        return list(self._recorrido)

    @property
    def texto_actual(self):
        """Texto que debe mostrar la interfaz en los estados PREGUNTANDO y ADIVINANDO."""
        if self._estado is Estado.PREGUNTANDO:
            return self._actual.texto
        if self._estado is Estado.ADIVINANDO:
            return f"¿Estabas pensando en {self._actual.texto}?"
        return ""

    @property
    def respuesta_propuesta(self):
        """Texto de la hoja a la que se llegó (la respuesta que el sistema propuso)."""
        return self._actual.texto if self._actual.es_hoja() else ""

    # ---- acciones -----------------------------------------------------
    def responder(self, si):
        """Procesa Sí (True) / No (False) a una pregunta y avanza por el árbol."""
        self._exigir(Estado.PREGUNTANDO)
        self._recorrido.append((self._actual.texto, bool(si)))
        self._padre = self._actual
        self._rama = bool(si)
        self._actual = self._actual.hijo(bool(si))
        self._estado = self._estado_segun_nodo()

    def confirmar_adivinanza(self, acerto):
        """El usuario indica si la hoja propuesta era en lo que pensaba."""
        self._exigir(Estado.ADIVINANDO)
        self._recorrido.append((self.texto_actual, bool(acerto)))
        self._estado = Estado.GANADA if acerto else Estado.APRENDIENDO

    def aprender(self, respuesta_correcta, pregunta, respuesta_si):
        """Incorpora al árbol la respuesta nueva. Si los datos no son válidos
        lanza ErrorValidacion y la partida sigue en APRENDIENDO."""
        self._exigir(Estado.APRENDIENDO)
        self._arbol.aprender(
            self._padre, self._rama, self._actual, respuesta_correcta, pregunta, respuesta_si
        )
        self._estado = Estado.APRENDIDA

    # ---- internos -----------------------------------------------------
    def _estado_segun_nodo(self):
        return Estado.ADIVINANDO if self._actual.es_hoja() else Estado.PREGUNTANDO

    def _exigir(self, esperado):
        if self._estado is not esperado:
            raise ErrorEstado(
                f"Acción no permitida ahora (estado: {self._estado.name}, se esperaba {esperado.name})."
            )
