"""Ventana principal: crea las pantallas y atiende los diálogos de archivos."""

import tkinter as tk
from tkinter import filedialog, messagebox

from ..errores import ErrorArchivo
from ..juego import CARPETA_EJEMPLOS
from . import estilos
from .pantalla_inicio import PantallaInicio
from .pantalla_juego import PantallaJuego
from .visor_arbol import VisorArbol

TIPOS_ARCHIVO = [("Árbol de decisión (JSON)", "*.json"), ("Todos los archivos", "*.*")]


class VentanaPrincipal(tk.Tk):
    def __init__(self, juego):
        super().__init__()
        self.juego = juego
        self.title("Adivina en qué estoy pensando")
        self.geometry("900x620")
        self.minsize(820, 580)
        estilos.aplicar_estilos(self)

        contenedor = tk.Frame(self, background=estilos.FONDO)
        contenedor.pack(fill="both", expand=True)
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)

        self._pantallas = {
            "inicio": PantallaInicio(contenedor, self),
            "juego": PantallaJuego(contenedor, self),
        }
        for pantalla in self._pantallas.values():
            pantalla.grid(row=0, column=0, sticky="nsew")

        self.protocol("WM_DELETE_WINDOW", self.salir)
        self.mostrar("inicio")

    # ---- navegación ---------------------------------------------------
    def mostrar(self, nombre):
        pantalla = self._pantallas[nombre]
        pantalla.tkraise()
        pantalla.al_mostrar()

    def iniciar_partida(self):
        self.juego.nueva_partida()
        self.mostrar("juego")

    def salir(self):
        self.destroy()

    # ---- archivos -----------------------------------------------------
    def cargar_arbol(self):
        carpeta = CARPETA_EJEMPLOS if CARPETA_EJEMPLOS.is_dir() else "."
        ruta = filedialog.askopenfilename(
            parent=self, title="Seleccionar árbol de decisión",
            initialdir=carpeta, filetypes=TIPOS_ARCHIVO)
        if not ruta:        # el usuario canceló el diálogo
            return
        inicio = self._pantallas["inicio"]
        try:
            self.juego.cargar_archivo(ruta)
        except ErrorArchivo as e:
            messagebox.showerror(
                "No se pudo cargar el árbol",
                f"{e}\n\nPuedes continuar con el árbol actual ({self.juego.origen}), "
                "elegir otro archivo o usar el árbol por defecto.",
                parent=self)
            inicio.actualizar_estado()
            inicio.mostrar_mensaje("No se cargó el archivo; se mantiene el árbol anterior.", error=True)
            return
        inicio.actualizar_estado()
        inicio.mostrar_mensaje(f"Árbol cargado correctamente desde «{self.juego.ruta_actual.name}».")

    def usar_arbol_por_defecto(self):
        self.juego.usar_arbol_por_defecto()
        inicio = self._pantallas["inicio"]
        inicio.actualizar_estado()
        inicio.mostrar_mensaje("Se restauró el árbol por defecto.")

    def guardar_arbol(self):
        try:
            ruta = self.juego.guardar()
        except ErrorArchivo as e:
            messagebox.showerror("No se pudo guardar", str(e), parent=self)
            return
        messagebox.showinfo("Árbol guardado", f"El árbol se guardó en:\n{ruta}", parent=self)
        self._pantallas["juego"].al_mostrar()

    def guardar_arbol_como(self):
        ruta = filedialog.asksaveasfilename(
            parent=self, title="Guardar árbol como", defaultextension=".json",
            filetypes=TIPOS_ARCHIVO, initialfile="mi_arbol.json")
        if not ruta:
            return
        try:
            ruta = self.juego.guardar(ruta)
        except ErrorArchivo as e:
            messagebox.showerror("No se pudo guardar", str(e), parent=self)
            return
        messagebox.showinfo("Árbol guardado", f"El árbol se guardó en:\n{ruta}", parent=self)
        self._pantallas["juego"].al_mostrar()

    def ver_arbol(self):
        VisorArbol(self, self.juego.arbol)
