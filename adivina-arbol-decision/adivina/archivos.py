"""RepositorioArbol: cargar y guardar el árbol en archivos JSON.

Formato del archivo (legible y fácil de revisar a mano):

    {
      "formato": "arbol-decision",
      "version": 1,
      "tema": "Animales",
      "raiz": {
        "tipo": "pregunta",
        "texto": "¿Es un animal?",
        "si": {"tipo": "respuesta", "texto": "Perro"},
        "no": {"tipo": "respuesta", "texto": "Computadora"}
      }
    }

El árbol se guarda de forma anidada: cada pregunta contiene sus dos hijos, de
modo que las relaciones entre nodos quedan explícitas. Al leer, TODO se valida
y se reconstruyen objetos NodoPregunta / NodoRespuesta (no se usan diccionarios
como estructura del árbol en memoria).
"""

import json
import os
import shutil
from pathlib import Path

from .arbol import ArbolDecision
from .errores import ErrorArchivo, ErrorValidacion
from .nodos import NodoPregunta, NodoRespuesta

FORMATO = "arbol-decision"
VERSION = 1


class RepositorioArbol:
    """Convierte entre ArbolDecision y archivos en disco."""

    # ------------------------------------------------------------------
    # Carga
    # ------------------------------------------------------------------
    def cargar(self, ruta):
        """Lee `ruta` y devuelve un ArbolDecision. Lanza ErrorArchivo con un
        mensaje claro si el archivo no existe, no se puede leer, está vacío,
        está dañado o no describe un árbol válido."""
        ruta = Path(ruta)
        if not ruta.exists():
            raise ErrorArchivo(f"El archivo no existe:\n{ruta}")
        if not ruta.is_file():
            raise ErrorArchivo(f"La ruta seleccionada no es un archivo:\n{ruta}")

        try:
            contenido = ruta.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            raise ErrorArchivo("El archivo no es un texto UTF-8 válido (¿está dañado o es de otro tipo?).")
        except OSError as e:
            raise ErrorArchivo(f"No se pudo leer el archivo: {e.strerror or e}")

        if not contenido.strip():
            raise ErrorArchivo("El archivo está vacío.")

        try:
            datos = json.loads(contenido)
        except (json.JSONDecodeError, RecursionError) as e:
            detalle = f" (línea {e.lineno}, columna {e.colno})" if isinstance(e, json.JSONDecodeError) else ""
            raise ErrorArchivo(f"El archivo está dañado o no tiene formato JSON válido{detalle}.")

        try:
            return self._reconstruir(datos)
        except ErrorArchivo:
            raise
        except (ErrorValidacion, RecursionError) as e:
            raise ErrorArchivo(f"El contenido no permite reconstruir el árbol: {e}")

    def _reconstruir(self, datos):
        if not isinstance(datos, dict):
            raise ErrorArchivo("Formato incorrecto: se esperaba un objeto JSON con la clave «raiz».")
        if datos.get("formato") not in (None, FORMATO):
            raise ErrorArchivo("Formato incorrecto: el archivo no es un árbol de decisión de esta aplicación.")
        if "raiz" not in datos:
            raise ErrorArchivo("Formato incorrecto: falta la clave «raiz».")
        tema = datos.get("tema", ArbolDecision.TEMA_POR_DEFECTO)
        if not isinstance(tema, str):
            tema = ArbolDecision.TEMA_POR_DEFECTO
        raiz = self._nodo_desde_dict(datos["raiz"], "raiz")
        return ArbolDecision(raiz, tema=tema)

    def _nodo_desde_dict(self, d, ubicacion):
        """Reconstruye (recursivamente) un nodo y sus hijos, validando cada paso."""
        if not isinstance(d, dict):
            raise ErrorArchivo(f"Formato incorrecto en «{ubicacion}»: se esperaba un nodo.")
        tipo = d.get("tipo")
        texto = d.get("texto")
        if not isinstance(texto, str) or not texto.strip():
            raise ErrorArchivo(f"Formato incorrecto en «{ubicacion}»: el nodo no tiene texto.")

        if tipo == "respuesta":
            if "si" in d or "no" in d:
                raise ErrorArchivo(f"Formato incorrecto en «{ubicacion}»: una respuesta no puede tener hijos.")
            return NodoRespuesta(texto)

        if tipo == "pregunta":
            for rama in ("si", "no"):
                if rama not in d:
                    raise ErrorArchivo(
                        f"Formato incorrecto en «{ubicacion}»: la pregunta «{texto}» no tiene la rama «{rama}»."
                    )
            hijo_si = self._nodo_desde_dict(d["si"], f"{ubicacion} > Sí")
            hijo_no = self._nodo_desde_dict(d["no"], f"{ubicacion} > No")
            return NodoPregunta(texto, si=hijo_si, no=hijo_no)

        raise ErrorArchivo(f"Formato incorrecto en «{ubicacion}»: tipo de nodo desconocido ({tipo!r}).")

    # ------------------------------------------------------------------
    # Guardado
    # ------------------------------------------------------------------
    def guardar(self, arbol, ruta):
        """Escribe el árbol en `ruta`.

        El guardado es seguro: primero se escribe un archivo temporal y luego
        se reemplaza el original; además se conserva una copia `.bak` de la
        versión anterior. Si algo falla lanza ErrorArchivo (nunca cierra el programa).
        """
        ruta = Path(ruta)
        try:
            datos = {
                "formato": FORMATO,
                "version": VERSION,
                "tema": arbol.tema,
                "raiz": self._nodo_a_dict(arbol.raiz),
            }
            texto = json.dumps(datos, ensure_ascii=False, indent=2) + "\n"
            ruta.parent.mkdir(parents=True, exist_ok=True)
            if ruta.exists():
                shutil.copy2(ruta, ruta.with_name(ruta.name + ".bak"))
            temporal = ruta.with_name(ruta.name + ".tmp")
            temporal.write_text(texto, encoding="utf-8")
            os.replace(temporal, ruta)
        except RecursionError:
            raise ErrorArchivo("El árbol es demasiado profundo para guardarse.")
        except OSError as e:
            raise ErrorArchivo(f"No se pudo guardar el archivo «{ruta}»: {e.strerror or e}")

    def _nodo_a_dict(self, nodo):
        if nodo.es_hoja():
            return {"tipo": "respuesta", "texto": nodo.texto}
        return {
            "tipo": "pregunta",
            "texto": nodo.texto,
            "si": self._nodo_a_dict(nodo.si),
            "no": self._nodo_a_dict(nodo.no),
        }
