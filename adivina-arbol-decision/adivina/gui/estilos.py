"""Colores, fuentes y estilos ttk compartidos por todas las pantallas."""

from tkinter import ttk
import tkinter as tk

FONDO = "#f4f7fb"
TARJETA = "#ffffff"
AZUL = "#1f4e79"
AZUL_CLARO = "#dbe9fd"
VERDE = "#2e7d32"
VERDE_CLARO = "#dcf8e4"
ROJO = "#b3261e"
ROJO_CLARO = "#fdeaea"
GRIS = "#5f6b7a"

FUENTE = "Helvetica"


def aplicar_estilos(ventana):
    """Configura el tema y los estilos con nombre que usan las pantallas."""
    estilo = ttk.Style(ventana)
    try:
        estilo.theme_use("clam")
    except tk.TclError:
        pass  # si el tema no existe se usa el predeterminado del sistema

    ventana.configure(background=FONDO)
    estilo.configure("TFrame", background=FONDO)
    estilo.configure("Tarjeta.TFrame", background=TARJETA, relief="solid", borderwidth=1)
    estilo.configure("TLabelframe", background=FONDO)
    estilo.configure("TLabelframe.Label", background=FONDO, foreground=AZUL, font=(FUENTE, 10, "bold"))
    estilo.configure("TLabel", background=FONDO, font=(FUENTE, 11))

    estilo.configure("Titulo.TLabel", font=(FUENTE, 28, "bold"), foreground=AZUL)
    estilo.configure("Subtitulo.TLabel", font=(FUENTE, 13), foreground=GRIS)
    estilo.configure("Pregunta.TLabel", font=(FUENTE, 20, "bold"), foreground=AZUL, background=TARJETA)
    estilo.configure("Resultado.TLabel", font=(FUENTE, 12), background=TARJETA)
    estilo.configure("Campo.TLabel", font=(FUENTE, 11, "bold"), background=TARJETA)
    estilo.configure("Info.TLabel", foreground=VERDE, font=(FUENTE, 11))
    estilo.configure("Error.TLabel", foreground=ROJO, font=(FUENTE, 11, "bold"))
    estilo.configure("Pie.TLabel", foreground=GRIS, font=(FUENTE, 9))

    estilo.configure("TButton", font=(FUENTE, 11), padding=8)
    estilo.configure("Grande.TButton", font=(FUENTE, 13, "bold"), padding=12)
    estilo.configure("Accion.TButton", font=(FUENTE, 12, "bold"), padding=10,
                     background=AZUL, foreground="white")
    estilo.map("Accion.TButton", background=[("active", "#2a6aa8")])
    estilo.configure("Si.TButton", font=(FUENTE, 16, "bold"), padding=14,
                     background=VERDE_CLARO, foreground=VERDE)
    estilo.map("Si.TButton", background=[("active", "#c3efd0")])
    estilo.configure("No.TButton", font=(FUENTE, 16, "bold"), padding=14,
                     background=ROJO_CLARO, foreground=ROJO)
    estilo.map("No.TButton", background=[("active", "#f9d3d0")])
    estilo.configure("TRadiobutton", background=TARJETA, font=(FUENTE, 12))
