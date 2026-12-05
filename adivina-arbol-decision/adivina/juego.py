"""Juego: coordina árbol, partida y archivos (capa de «controlador»).

La interfaz gráfica habla únicamente con esta clase. Así los botones no
contienen lógica: solo llaman a un método de Juego y muestran el resultado.
"""

from dataclasses import dataclass
from pathlib import Path

from .archivos import RepositorioArbol
from .arbol import ArbolDecision
from .errores import ErrorArchivo, ErrorEstado
from .nodos import limpiar_texto, normalizar_pregunta
from .partida import Estado, Partida

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
RUTA_AUTOGUARDADO = RAIZ_PROYECTO / "datos" / "arbol_guardado.json"
CARPETA_EJEMPLOS = RAIZ_PROYECTO / "ejemplos"


@dataclass
class ResultadoAprendizaje:
    """Resultado de aprender: el árbol SIEMPRE se actualiza en memoria; el
    guardado en disco puede fallar sin que eso detenga el juego."""
    guardado: bool
    ruta: Path = None
    error: str = None
    respuesta_nueva: str = ""       # lo que el usuario enseñó (ya limpio)
    respuesta_anterior: str = ""    # la hoja que se había propuesto y falló
    pregunta: str = ""              # la pregunta nueva (ya normalizada con ¿?)


class Juego:
    def __init__(self, repositorio=None, ruta_autoguardado=RUTA_AUTOGUARDADO):
        self._repositorio = repositorio or RepositorioArbol()
        self._ruta_autoguardado = Path(ruta_autoguardado)
        self._arbol = ArbolDecision.por_defecto()
        self._ruta_actual = None        # archivo donde se guarda este árbol
        self._partida = Partida(self._arbol)

    # ---- consultas ----------------------------------------------------
    @property
    def arbol(self):
        return self._arbol

    @property
    def partida(self):
        return self._partida

    @property
    def ruta_actual(self):
        return self._ruta_actual

    @property
    def origen(self):
        """Descripción corta de dónde viene el árbol en uso."""
        if self._ruta_actual is None:
            return "árbol por defecto (aún sin guardar)"
        return f"archivo «{self._ruta_actual.name}»"

    # ---- manejo del árbol ---------------------------------------------
    def cargar_archivo(self, ruta):
        """Carga un árbol desde archivo. Si falla lanza ErrorArchivo y el árbol
        que ya estaba en uso queda intacto."""
        arbol = self._repositorio.cargar(ruta)
        self._arbol = arbol
        self._ruta_actual = Path(ruta)
        self._partida = Partida(arbol)

    def usar_arbol_por_defecto(self):
        self._arbol = ArbolDecision.por_defecto()
        self._ruta_actual = None
        self._partida = Partida(self._arbol)

    def guardar(self, ruta=None):
        """Guarda el árbol (en `ruta`, o en su archivo actual, o en el de
        autoguardado). Devuelve la ruta usada; lanza ErrorArchivo si falla."""
        destino = Path(ruta) if ruta else (self._ruta_actual or self._ruta_autoguardado)
        self._repositorio.guardar(self._arbol, destino)
        self._ruta_actual = destino
        return destino

    # ---- partida -------------------------------------------------------
    def nueva_partida(self):
        self._partida = Partida(self._arbol)

    def responder(self, si):
        self._partida.responder(si)

    def contestar(self, si):
        """Atajo para la interfaz: el botón Sí/No sirve tanto para contestar una
        pregunta como para confirmar la adivinanza final; aquí se decide cuál."""
        estado = self._partida.estado
        if estado is Estado.PREGUNTANDO:
            self._partida.responder(si)
        elif estado is Estado.ADIVINANDO:
            self._partida.confirmar_adivinanza(si)
        else:
            raise ErrorEstado("Ahora no se esperaba una respuesta Sí/No.")

    def confirmar_adivinanza(self, acerto):
        self._partida.confirmar_adivinanza(acerto)

    def aprender(self, respuesta_correcta, pregunta, respuesta_si):
        """Aprende y guarda automáticamente. Los datos inválidos lanzan
        ErrorValidacion (el árbol no cambia); un fallo al guardar NO lanza
        excepción: se informa en el ResultadoAprendizaje."""
        anterior = self._partida.respuesta_propuesta
        self._partida.aprender(respuesta_correcta, pregunta, respuesta_si)
        datos = dict(
            respuesta_nueva=limpiar_texto(respuesta_correcta),
            respuesta_anterior=anterior,
            pregunta=normalizar_pregunta(pregunta),
        )
        try:
            ruta = self.guardar()
            return ResultadoAprendizaje(guardado=True, ruta=ruta, **datos)
        except ErrorArchivo as e:
            return ResultadoAprendizaje(guardado=False, error=str(e), **datos)
