"""Ventana auxiliar que muestra el árbol completo como una lista jerárquica."""

import tkinter as tk
from tkinter import ttk

from . import estilos


class VisorArbol(tk.Toplevel):
    """Muestra un ArbolDecision con un ttk.Treeview (solo lectura)."""

    def __init__(self, ventana, arbol):
        super().__init__(ventana)
        self.title(f"Árbol de decisión: {arbol.tema}")
        self.geometry("560x520")
        self.configure(background=estilos.FONDO)

        marco = ttk.Frame(self, padding=10)
        marco.pack(fill="both", expand=True)
        marco.rowconfigure(0, weight=1)
        marco.columnconfigure(0, weight=1)

        self._vista = ttk.Treeview(marco, show="tree", selectmode="browse")
        barra = ttk.Scrollbar(marco, orient="vertical", command=self._vista.yview)
        self._vista.configure(yscrollcommand=barra.set)
        self._vista.grid(row=0, column=0, sticky="nsew")
        barra.grid(row=0, column=1, sticky="ns")
        self._vista.tag_configure("pregunta", foreground=estilos.AZUL)
        self._vista.tag_configure("respuesta", foreground=estilos.VERDE)

        nodos, preguntas, hojas = arbol.contar()
        ttk.Label(
            marco, style="Pie.TLabel",
            text=f"{nodos} nodos · {preguntas} preguntas (azul) · {hojas} respuestas (verde)",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))

        self._llenar(arbol)

    def _llenar(self, arbol):
        """Inserta los nodos en preorden; cada hijo cuelga del iid de su padre."""
        iids = {}
        for nodo, padre, rama, _ in arbol.recorrer_preorden():
            iid_padre = iids.get(id(padre), "")
            prefijo = "" if rama is None else ("Sí → " if rama else "No → ")
            texto = nodo.texto if not nodo.es_hoja() else f"[ {nodo.texto} ]"
            etiqueta = "respuesta" if nodo.es_hoja() else "pregunta"
            iids[id(nodo)] = self._vista.insert(
                iid_padre, "end", text=f"{prefijo}{texto}", open=True, tags=(etiqueta,)
            )
