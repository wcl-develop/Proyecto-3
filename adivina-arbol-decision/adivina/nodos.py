"""Nodos del árbol binario de decisión.

Jerarquía:

    Nodo (abstracta)
     ├── NodoPregunta   -> nodo interno: tiene exactamente dos hijos (Sí y No)
     └── NodoRespuesta  -> hoja: una posible respuesta final del sistema

Un NodoPregunta siempre tiene sus dos ramas ocupadas, por eso el árbol cumple
la propiedad N = 2R - 1 (R = número de hojas) que se muestra en el anexo.
"""

from abc import ABC, abstractmethod

from .errores import ErrorValidacion


def limpiar_texto(texto):
    """Quita espacios sobrantes (inicio, fin y repetidos) de un texto."""
    if not isinstance(texto, str):
        raise ErrorValidacion("El texto debe ser una cadena de caracteres.")
    return " ".join(texto.split())


def normalizar_pregunta(texto):
    """Limpia una pregunta y le agrega ¿ y ? si el usuario los omitió.

    Devuelve cadena vacía si el texto no tiene contenido, para que quien la
    llame pueda validar el campo vacío.
    """
    limpio = limpiar_texto(texto).strip("¿?").strip()
    if not limpio:
        return ""
    return f"¿{limpio}?"


class Nodo(ABC):
    """Nodo genérico del árbol: guarda un texto no vacío."""

    def __init__(self, texto):
        limpio = limpiar_texto(texto)
        if not limpio:
            raise ErrorValidacion("El texto de un nodo no puede estar vacío.")
        self._texto = limpio

    @property
    def texto(self):
        return self._texto

    @abstractmethod
    def es_hoja(self):
        """True si el nodo es una respuesta final (no tiene hijos)."""

    def __repr__(self):
        return f"{type(self).__name__}({self._texto!r})"


class NodoRespuesta(Nodo):
    """Hoja del árbol: una posible respuesta final (por ejemplo, «Perro»)."""

    def es_hoja(self):
        return True


class NodoPregunta(Nodo):
    """Nodo interno: una pregunta con una rama para Sí y otra para No."""

    def __init__(self, texto, si, no):
        super().__init__(texto)
        if not isinstance(si, Nodo) or not isinstance(no, Nodo):
            raise ErrorValidacion("Una pregunta necesita dos hijos (Sí y No).")
        self._si = si
        self._no = no

    @property
    def si(self):
        return self._si

    @property
    def no(self):
        return self._no

    def es_hoja(self):
        return False

    def hijo(self, respuesta):
        """Devuelve el hijo correspondiente a la respuesta (True=Sí, False=No)."""
        return self._si if respuesta else self._no

    def asignar_hijo(self, respuesta, nodo):
        """Reemplaza el hijo de la rama indicada (True=Sí, False=No)."""
        if not isinstance(nodo, Nodo):
            raise ErrorValidacion("El hijo debe ser un nodo válido.")
        if respuesta:
            self._si = nodo
        else:
            self._no = nodo
