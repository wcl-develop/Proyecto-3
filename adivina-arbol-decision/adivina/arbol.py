"""ArbolDecision: la estructura de datos y la regla de aprendizaje.

Esta clase no sabe nada de interfaz gráfica ni de archivos: solo mantiene la
raíz, permite recorrer/contar los nodos y modifica el árbol cuando el sistema
falla (método `aprender`).
"""

from .errores import ErrorValidacion
from .nodos import Nodo, NodoPregunta, NodoRespuesta, limpiar_texto, normalizar_pregunta


class ArbolDecision:
    """Árbol binario de decisión con nodos de pregunta y nodos de respuesta."""

    TEMA_POR_DEFECTO = "Animales y objetos"

    def __init__(self, raiz, tema=TEMA_POR_DEFECTO):
        if not isinstance(raiz, Nodo):
            raise ErrorValidacion("La raíz del árbol debe ser un nodo válido.")
        self._raiz = raiz
        self.tema = limpiar_texto(tema) or self.TEMA_POR_DEFECTO

    @classmethod
    def por_defecto(cls):
        """Árbol inicial del enunciado: ¿Es un animal? Sí->Perro / No->Computadora."""
        raiz = NodoPregunta(
            "¿Es un animal?",
            si=NodoRespuesta("Perro"),
            no=NodoRespuesta("Computadora"),
        )
        return cls(raiz)

    @property
    def raiz(self):
        return self._raiz

    # ------------------------------------------------------------------
    # Recorridos y estadísticas
    # ------------------------------------------------------------------
    def recorrer_preorden(self):
        """Genera tuplas (nodo, padre, rama, profundidad) en preorden (Sí antes que No).

        `rama` es True/False según la rama del padre por la que se llega al nodo
        (None para la raíz). Es iterativo para no depender del límite de
        recursión de Python en árboles muy profundos.
        """
        pila = [(self._raiz, None, None, 0)]
        while pila:
            nodo, padre, rama, profundidad = pila.pop()
            yield nodo, padre, rama, profundidad
            if not nodo.es_hoja():
                pila.append((nodo.no, nodo, False, profundidad + 1))
                pila.append((nodo.si, nodo, True, profundidad + 1))

    def contar(self):
        """Devuelve (total_nodos, preguntas, hojas)."""
        preguntas = hojas = 0
        for nodo, _, _, _ in self.recorrer_preorden():
            if nodo.es_hoja():
                hojas += 1
            else:
                preguntas += 1
        return preguntas + hojas, preguntas, hojas

    def respuestas(self):
        """Lista con el texto de todas las hojas (respuestas posibles)."""
        return [n.texto for n, _, _, _ in self.recorrer_preorden() if n.es_hoja()]

    # ------------------------------------------------------------------
    # Aprendizaje
    # ------------------------------------------------------------------
    def aprender(self, padre, rama, hoja_incorrecta, respuesta_correcta, pregunta, respuesta_si):
        """Reemplaza `hoja_incorrecta` por una pregunta nueva con dos ramas.

        - `padre` / `rama`: de quién cuelga la hoja fallida y por qué rama
          (padre=None si la hoja es la raíz).
        - `respuesta_si`: True si, para la respuesta correcta, la contestación
          a la nueva pregunta es Sí; False si es No; None si no se indicó.

        Todas las validaciones se hacen ANTES de tocar el árbol, así un dato
        inválido nunca lo deja a medio modificar.
        """
        if not isinstance(hoja_incorrecta, NodoRespuesta):
            raise ErrorValidacion("Solo se puede reemplazar una respuesta (hoja) del árbol.")

        correcta = limpiar_texto(respuesta_correcta)
        if not correcta:
            raise ErrorValidacion("La respuesta correcta no puede estar vacía.")

        nueva_pregunta = normalizar_pregunta(pregunta)
        if not nueva_pregunta:
            raise ErrorValidacion("La nueva pregunta no puede estar vacía.")

        if respuesta_si is None:
            raise ErrorValidacion(
                f"Indica si para «{correcta}» la respuesta a la pregunta es Sí o No."
            )

        if correcta.casefold() == hoja_incorrecta.texto.casefold():
            raise ErrorValidacion(
                f"«{correcta}» es la misma respuesta que acabo de proponer; "
                "escribe en qué estabas pensando realmente."
            )

        # Comprobar que la posición recibida es coherente con el árbol real.
        if padre is None:
            if hoja_incorrecta is not self._raiz:
                raise ErrorValidacion("La hoja indicada no es la raíz del árbol.")
        elif padre.hijo(rama) is not hoja_incorrecta:
            raise ErrorValidacion("La hoja indicada no cuelga de ese padre y esa rama.")

        # --- Modificación del árbol ---
        hoja_nueva = NodoRespuesta(correcta)
        if respuesta_si:
            nodo_pregunta = NodoPregunta(nueva_pregunta, si=hoja_nueva, no=hoja_incorrecta)
        else:
            nodo_pregunta = NodoPregunta(nueva_pregunta, si=hoja_incorrecta, no=hoja_nueva)

        if padre is None:
            self._raiz = nodo_pregunta
        else:
            padre.asignar_hijo(rama, nodo_pregunta)
        return nodo_pregunta
