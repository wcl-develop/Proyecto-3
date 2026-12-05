"""Punto de entrada: python main.py"""

import sys


def main():
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("Esta aplicación necesita Tkinter.\n"
              "  Windows/macOS: viene con el instalador oficial de Python.\n"
              "  Ubuntu/Debian: sudo apt install python3-tk")
        return 1

    from adivina.gui.ventana_principal import VentanaPrincipal
    from adivina.juego import Juego

    VentanaPrincipal(Juego()).mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
