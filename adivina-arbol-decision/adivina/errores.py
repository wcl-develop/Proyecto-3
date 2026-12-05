"""Excepciones propias del proyecto.

Todas heredan de ErrorArbol, de modo que la interfaz gráfica pueda capturar
una sola clase base y mostrar un mensaje claro en lugar de cerrarse.
"""


class ErrorArbol(Exception):
    """Error base de la aplicación."""


class ErrorValidacion(ErrorArbol):
    """Datos ingresados por el usuario que no son válidos (campos vacíos, etc.)."""


class ErrorArchivo(ErrorArbol):
    """Problemas al cargar o guardar un archivo (no existe, dañado, sin permisos...)."""


class ErrorEstado(ErrorArbol):
    """Se intentó una acción que no corresponde al estado actual de la partida."""
