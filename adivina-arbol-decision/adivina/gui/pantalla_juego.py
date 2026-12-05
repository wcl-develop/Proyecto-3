"""Pantalla de juego: pregunta actual, botones Sí/No, formulario de aprendizaje
y mensajes de resultado/error (RF-04 a RF-14).

Esta clase SOLO dibuja y recoge datos. Las reglas del juego están en
`Juego`/`Partida`/`ArbolDecision`; aquí cada botón llama a un método del
controlador y luego se redibuja según el estado de la partida.
"""

import tkinter as tk
from tkinter import ttk

from ..errores import ErrorArbol, ErrorValidacion
from ..partida import Estado
from . import estilos


class PantallaJuego(ttk.Frame):
    def __init__(self, padre, ventana):
        super().__init__(padre, padding=14)
        self.ventana = ventana
        self.juego = ventana.juego
        self._texto_aprendido = ""      # mensaje que se muestra tras aprender
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self._construir_barra_superior()
        self._construir_zona_central()
        self._construir_panel_recorrido()
        self._construir_pie()

    # ------------------------------------------------------------------
    # Construcción de widgets
    # ------------------------------------------------------------------
    def _construir_barra_superior(self):
        barra = ttk.Frame(self)
        barra.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        ttk.Button(barra, text="← Menú principal",
                   command=lambda: self.ventana.mostrar("inicio")).pack(side="left", padx=(0, 6))
        ttk.Button(barra, text="Reiniciar partida", command=self._reiniciar).pack(side="left", padx=6)
        ttk.Button(barra, text="Ver árbol", command=self.ventana.ver_arbol).pack(side="left", padx=6)
        ttk.Button(barra, text="Guardar como…", command=self.ventana.guardar_arbol_como).pack(side="right")
        ttk.Button(barra, text="Guardar", command=self.ventana.guardar_arbol).pack(side="right", padx=6)

    def _construir_zona_central(self):
        self.zona = ttk.Frame(self, style="Tarjeta.TFrame", padding=24)
        self.zona.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        self.zona.columnconfigure(0, weight=1)
        self.zona.bind("<Configure>", self._ajustar_texto)

        self.lbl_pregunta = ttk.Label(self.zona, style="Pregunta.TLabel", anchor="center",
                                      justify="center", wraplength=420)
        self.lbl_pregunta.grid(row=0, column=0, sticky="ew", pady=(10, 24))

        self._construir_panel_botones()
        self._construir_panel_resultado()
        self._construir_panel_formulario()

    def _construir_panel_botones(self):
        self.panel_botones = ttk.Frame(self.zona, style="Tarjeta.TFrame")
        self.panel_botones.grid(row=1, column=0)
        self.panel_botones.configure(borderwidth=0)
        ttk.Button(self.panel_botones, text="Sí", style="Si.TButton", width=10,
                   command=lambda: self._contestar(True)).grid(row=0, column=0, padx=12)
        ttk.Button(self.panel_botones, text="No", style="No.TButton", width=10,
                   command=lambda: self._contestar(False)).grid(row=0, column=1, padx=12)

    def _construir_panel_resultado(self):
        self.panel_resultado = ttk.Frame(self.zona, style="Tarjeta.TFrame")
        self.panel_resultado.configure(borderwidth=0)
        self.panel_resultado.grid(row=1, column=0, sticky="ew")
        self.panel_resultado.columnconfigure(0, weight=1)
        self.lbl_resultado = ttk.Label(self.panel_resultado, style="Resultado.TLabel",
                                       anchor="center", justify="center", wraplength=420)
        self.lbl_resultado.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        botones = ttk.Frame(self.panel_resultado, style="Tarjeta.TFrame")
        botones.configure(borderwidth=0)
        botones.grid(row=1, column=0)
        ttk.Button(botones, text="Nueva partida", style="Accion.TButton",
                   command=self._reiniciar).grid(row=0, column=0, padx=6)
        ttk.Button(botones, text="Menú principal",
                   command=lambda: self.ventana.mostrar("inicio")).grid(row=0, column=1, padx=6)
        ttk.Button(botones, text="Salir", command=self.ventana.salir).grid(row=0, column=2, padx=6)

    def _construir_panel_formulario(self):
        f = self.panel_formulario = ttk.Frame(self.zona, style="Tarjeta.TFrame")
        f.configure(borderwidth=0)
        f.grid(row=1, column=0, sticky="ew")
        f.columnconfigure(0, weight=1)

        self.var_correcta = tk.StringVar()
        self.var_pregunta = tk.StringVar()
        self.var_si = tk.StringVar(value="")     # "" = todavía no eligió Sí/No
        self.var_correcta.trace_add("write", lambda *_: self._refrescar_etiquetas_formulario())

        ttk.Label(f, text="¿En qué estabas pensando?", style="Campo.TLabel").grid(row=0, column=0, sticky="w")
        self.ent_correcta = ttk.Entry(f, textvariable=self.var_correcta, font=(estilos.FUENTE, 12))
        self.ent_correcta.grid(row=1, column=0, sticky="ew", pady=(2, 12))

        self.lbl_f_pregunta = ttk.Label(f, style="Campo.TLabel", wraplength=420, justify="left")
        self.lbl_f_pregunta.grid(row=2, column=0, sticky="w")
        self.ent_pregunta = ttk.Entry(f, textvariable=self.var_pregunta, font=(estilos.FUENTE, 12))
        self.ent_pregunta.grid(row=3, column=0, sticky="ew", pady=(2, 12))

        self.lbl_f_sino = ttk.Label(f, style="Campo.TLabel", wraplength=420, justify="left")
        self.lbl_f_sino.grid(row=4, column=0, sticky="w")
        radios = ttk.Frame(f, style="Tarjeta.TFrame")
        radios.configure(borderwidth=0)
        radios.grid(row=5, column=0, sticky="w", pady=(2, 14))
        ttk.Radiobutton(radios, text="Sí", value="si", variable=self.var_si).grid(row=0, column=0, padx=(0, 20))
        ttk.Radiobutton(radios, text="No", value="no", variable=self.var_si).grid(row=0, column=1)

        ttk.Button(f, text="Aprender y guardar", style="Accion.TButton",
                   command=self._enviar_aprendizaje).grid(row=6, column=0)

        self.ent_correcta.bind("<Return>", lambda _e: self.ent_pregunta.focus_set())
        self.ent_pregunta.bind("<Return>", lambda _e: self._enviar_aprendizaje())

    def _construir_panel_recorrido(self):
        marco = ttk.LabelFrame(self, text="Recorrido de esta partida", padding=8)
        marco.grid(row=1, column=1, sticky="ns")
        self.txt_recorrido = tk.Text(marco, width=30, height=14, wrap="word", state="disabled",
                                     relief="flat", background=estilos.FONDO,
                                     font=(estilos.FUENTE, 10))
        self.txt_recorrido.pack(fill="both", expand=True)

    def _construir_pie(self):
        self.lbl_mensaje = ttk.Label(self, style="Info.TLabel", wraplength=780)
        self.lbl_mensaje.grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))
        self.lbl_estadisticas = ttk.Label(self, style="Pie.TLabel")
        self.lbl_estadisticas.grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))

    # ------------------------------------------------------------------
    # Acciones (solo delegan en Juego y redibujan)
    # ------------------------------------------------------------------
    def al_mostrar(self):
        """Se llama cada vez que esta pantalla se hace visible."""
        self._mostrar_mensaje("")
        self._actualizar()

    def _contestar(self, si):
        try:
            self.juego.contestar(si)
        except ErrorArbol as e:
            self._mostrar_mensaje(str(e), error=True)
        else:
            self._mostrar_mensaje("")
            if self.juego.partida.estado is Estado.APRENDIENDO:
                self._preparar_formulario()
        self._actualizar()

    def _reiniciar(self):
        self.juego.nueva_partida()
        self._mostrar_mensaje("")
        self._actualizar()

    def _enviar_aprendizaje(self):
        respuesta_si = {"si": True, "no": False}.get(self.var_si.get())   # None si no eligió
        try:
            resultado = self.juego.aprender(
                self.var_correcta.get(), self.var_pregunta.get(), respuesta_si
            )
        except ErrorValidacion as e:
            self._mostrar_mensaje(str(e), error=True)       # campos vacíos, etc. (RF-14)
            return
        except ErrorArbol as e:
            self._mostrar_mensaje(str(e), error=True)
            return

        self._texto_aprendido = (
            f"Ahora sé distinguir «{resultado.respuesta_nueva}» de «{resultado.respuesta_anterior}» "
            f"con la pregunta {resultado.pregunta}"
        )
        if resultado.guardado:
            self._actualizar()
            self._mostrar_mensaje(f"Árbol guardado automáticamente en «{resultado.ruta.name}».")
        else:
            self._actualizar()
            self._mostrar_mensaje(
                "Aprendí la respuesta, pero no se pudo guardar el archivo: "
                f"{resultado.error}\nPuedes intentar con «Guardar como…».", error=True)

    # ------------------------------------------------------------------
    # Dibujo según el estado de la partida
    # ------------------------------------------------------------------
    def _actualizar(self):
        partida = self.juego.partida
        estado = partida.estado
        for panel in (self.panel_botones, self.panel_resultado, self.panel_formulario):
            panel.grid_remove()

        if estado in (Estado.PREGUNTANDO, Estado.ADIVINANDO):
            self.lbl_pregunta.configure(text=partida.texto_actual)
            self.panel_botones.grid()
        elif estado is Estado.GANADA:
            self.lbl_pregunta.configure(text="¡Adiviné! Gané esta partida.")
            self.lbl_resultado.configure(
                text=f"Estabas pensando en «{partida.respuesta_propuesta}».\nEl árbol no cambió.")
            self.panel_resultado.grid()
        elif estado is Estado.APRENDIENDO:
            self.lbl_pregunta.configure(text="No logré adivinar. ¡Enséñame!")
            self.panel_formulario.grid()
        elif estado is Estado.APRENDIDA:
            self.lbl_pregunta.configure(text="¡Gracias! Aprendí algo nuevo.")
            self.lbl_resultado.configure(text=self._texto_aprendido)
            self.panel_resultado.grid()

        self._actualizar_recorrido()
        nodos, preguntas, hojas = self.juego.arbol.contar()
        self.lbl_estadisticas.configure(
            text=f"Árbol «{self.juego.arbol.tema}»: {nodos} nodos · {preguntas} preguntas · "
                 f"{hojas} respuestas · {self.juego.origen}")

    def _actualizar_recorrido(self):
        lineas = [f"{texto}  →  {'Sí' if r else 'No'}" for texto, r in self.juego.partida.recorrido]
        self.txt_recorrido.configure(state="normal")
        self.txt_recorrido.delete("1.0", "end")
        self.txt_recorrido.insert("1.0", "\n".join(lineas) if lineas else "(aún sin respuestas)")
        self.txt_recorrido.configure(state="disabled")

    def _preparar_formulario(self):
        """Deja el formulario de aprendizaje limpio al empezar a aprender."""
        self.var_correcta.set("")
        self.var_pregunta.set("")
        self.var_si.set("")
        self._refrescar_etiquetas_formulario()
        self.ent_correcta.focus_set()

    def _refrescar_etiquetas_formulario(self):
        nueva = self.var_correcta.get().strip() or "tu respuesta"
        anterior = self.juego.partida.respuesta_propuesta or "la anterior"
        self.lbl_f_pregunta.configure(text=f"Escribe una pregunta que diferencie «{nueva}» de «{anterior}»:")
        self.lbl_f_sino.configure(text=f"Para «{nueva}», ¿la respuesta a esa pregunta es Sí o No?")

    def _mostrar_mensaje(self, texto, error=False):
        self.lbl_mensaje.configure(text=texto, style="Error.TLabel" if error else "Info.TLabel")

    def _ajustar_texto(self, evento):
        """Hace que los textos largos se ajusten al ancho disponible."""
        ancho = max(evento.width - 70, 200)
        for etiqueta in (self.lbl_pregunta, self.lbl_resultado, self.lbl_f_pregunta, self.lbl_f_sino):
            etiqueta.configure(wraplength=ancho)
