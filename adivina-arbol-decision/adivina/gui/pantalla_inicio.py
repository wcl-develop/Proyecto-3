"""Pantalla inicial: título, instrucciones y botones principales (RF-01)."""

from tkinter import ttk


class PantallaInicio(ttk.Frame):
    INSTRUCCIONES = (
        "Piensa en algo (un animal, una comida, un deporte, un objeto...) y no me lo digas.\n"
        "Yo te haré preguntas y tú solo puedes responder Sí o No.\n"
        "Si no logro adivinarlo, me enseñarás una pregunta nueva para la próxima vez: "
        "¡así aprendo y mi árbol de decisión crece!"
    )

    def __init__(self, padre, ventana):
        super().__init__(padre, padding=30)
        self.ventana = ventana
        self.columnconfigure(0, weight=1)

        ttk.Label(self, text="Adivina en qué estoy pensando", style="Titulo.TLabel",
                  anchor="center").grid(row=0, column=0, pady=(10, 4), sticky="ew")
        ttk.Label(self, text="Juego de preguntas Sí/No con un árbol de decisión que aprende",
                  style="Subtitulo.TLabel", anchor="center").grid(row=1, column=0, pady=(0, 20), sticky="ew")
        ttk.Label(self, text=self.INSTRUCCIONES, wraplength=620, justify="center",
                  anchor="center").grid(row=2, column=0, pady=(0, 20))

        botones = ttk.Frame(self)
        botones.grid(row=3, column=0)
        ttk.Button(botones, text="Iniciar partida", style="Accion.TButton", width=30,
                   command=ventana.iniciar_partida).grid(row=0, column=0, pady=5)
        ttk.Button(botones, text="Cargar árbol desde archivo…", style="Grande.TButton", width=30,
                   command=ventana.cargar_arbol).grid(row=1, column=0, pady=5)
        ttk.Button(botones, text="Usar el árbol por defecto", width=30,
                   command=ventana.usar_arbol_por_defecto).grid(row=2, column=0, pady=5)
        ttk.Button(botones, text="Ver el árbol actual", width=30,
                   command=ventana.ver_arbol).grid(row=3, column=0, pady=5)
        ttk.Button(botones, text="Salir", width=30,
                   command=ventana.salir).grid(row=4, column=0, pady=5)

        self.lbl_estado = ttk.Label(self, style="Subtitulo.TLabel", anchor="center", wraplength=620)
        self.lbl_estado.grid(row=4, column=0, pady=(20, 2), sticky="ew")
        self.lbl_mensaje = ttk.Label(self, style="Info.TLabel", anchor="center", wraplength=620)
        self.lbl_mensaje.grid(row=5, column=0, sticky="ew")

    def al_mostrar(self):
        """Se llama cada vez que esta pantalla se hace visible."""
        self.actualizar_estado()

    def actualizar_estado(self):
        juego = self.ventana.juego
        _, _, hojas = juego.arbol.contar()
        self.lbl_estado.configure(
            text=f"Árbol en uso: «{juego.arbol.tema}» · {hojas} respuestas posibles · {juego.origen}"
        )

    def mostrar_mensaje(self, texto, error=False):
        self.lbl_mensaje.configure(text=texto, style="Error.TLabel" if error else "Info.TLabel")
