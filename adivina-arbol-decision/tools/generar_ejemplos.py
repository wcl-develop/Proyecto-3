"""Genera los 5 archivos de ejemplo de la carpeta `ejemplos/`.

Cada árbol se describe de forma compacta con tuplas:
    (pregunta, subárbol_si, subárbol_no)   -> nodo de pregunta
    "Texto"                                -> hoja (respuesta)
y luego se convierte a objetos NodoPregunta/NodoRespuesta y se guarda con el
mismo RepositorioArbol que usa la aplicación (así el formato es idéntico).

Uso (desde la raíz del proyecto):   python tools/generar_ejemplos.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from adivina.archivos import RepositorioArbol
from adivina.arbol import ArbolDecision
from adivina.nodos import NodoPregunta, NodoRespuesta

ANIMALES = ("¿Es un mamífero?",
    ("¿Vive en el agua?",
        ("¿Es más grande que un automóvil?", "Ballena", "Delfín"),
        ("¿Es un animal doméstico?",
            ("¿Maúlla?", "Gato", "Perro"),
            ("¿Tiene trompa?", "Elefante",
                ("¿Tiene melena?", "León", "Mono")))),
    ("¿Puede volar?",
        ("¿Es un insecto?", "Mariposa",
            ("¿Es un ave de presa?", "Águila", "Loro")),
        ("¿Tiene caparazón?", "Tortuga",
            ("¿Tiene patas?", "Rana", "Serpiente"))))

COMIDAS = ("¿Es dulce?",
    ("¿Se sirve frío?",
        ("¿Se sirve en cono?", "Helado", "Gelatina"),
        ("¿Se hornea?",
            ("¿Es redonda y plana?", "Galleta", "Pastel"),
            ("¿Es una fruta?", "Mango", "Chocolate"))),
    ("¿Lleva carne?",
        ("¿Va dentro de un pan?",
            ("¿Lleva salchicha?", "Perro caliente", "Hamburguesa"),
            ("¿Se sirve en una tortilla?", "Taco", "Pollo frito")),
        ("¿Lleva queso derretido?", "Pizza",
            ("¿Lleva arroz?", "Gallo pinto",
                ("¿Está hecha de papa?", "Papas fritas", "Ensalada")))))

DEPORTES = ("¿Se juega con pelota?",
    ("¿Se juega en equipo?",
        ("¿Se juega principalmente con los pies?", "Fútbol",
            ("¿Se anota en un aro?", "Baloncesto",
                ("¿Se juega sobre una red?", "Voleibol", "Béisbol"))),
        ("¿Se usa raqueta?",
            ("¿Se juega sobre una mesa?", "Ping pong", "Tenis"),
            ("¿Se juega sobre césped con palos?", "Golf", "Boliche"))),
    ("¿Se practica en el agua?",
        ("¿Se usa una tabla sobre las olas?", "Surf", "Natación"),
        ("¿Se usa una bicicleta?", "Ciclismo",
            ("¿Es un deporte de combate?",
                ("¿Se golpea con guantes?", "Boxeo", "Karate"),
                ("¿Consiste en correr?", "Atletismo", "Gimnasia")))))

TRANSPORTES = ("¿Va por el aire?",
    ("¿Tiene hélices en la parte superior?", "Helicóptero",
        ("¿Transporta pasajeros?", "Avión",
            ("¿Se infla con aire caliente?", "Globo aerostático", "Cohete"))),
    ("¿Va por el agua?",
        ("¿Va por debajo del agua?", "Submarino",
            ("¿Tiene velas?", "Velero",
                ("¿Es muy grande?", "Crucero", "Lancha"))),
        ("¿Va sobre rieles?",
            ("¿Es subterráneo?", "Metro", "Tren"),
            ("¿Tiene dos ruedas?",
                ("¿Tiene motor?", "Motocicleta", "Bicicleta"),
                ("¿Transporta muchos pasajeros?", "Autobús",
                    ("¿Es para carga pesada?", "Camión", "Automóvil"))))))

OBJETOS = ("¿Es electrónico?",
    ("¿Tiene pantalla?",
        ("¿Cabe en el bolsillo?", "Celular",
            ("¿Se usa para ver series?", "Televisor", "Computadora")),
        ("¿Enfría alimentos?", "Refrigerador",
            ("¿Produce sonido?", "Parlante",
                ("¿Calienta comida?", "Microondas", "Licuadora")))),
    ("¿Es un mueble?",
        ("¿Sirve para dormir?", "Cama",
            ("¿Sirve para sentarse?", "Silla", "Mesa")),
        ("¿Se usa en la cocina?",
            ("¿Sirve para cortar?", "Cuchillo",
                ("¿Sirve para beber?", "Taza", "Sartén")),
            ("¿Sirve para escribir?", "Lápiz",
                ("¿Sirve para abrir puertas?", "Llave", "Libro")))))

ARBOLES = {
    "animales.json": ("Animales", ANIMALES),
    "comidas.json": ("Comidas", COMIDAS),
    "deportes.json": ("Deportes", DEPORTES),
    "medios_de_transporte.json": ("Medios de transporte", TRANSPORTES),
    "objetos_del_hogar.json": ("Objetos del hogar", OBJETOS),
}


def construir(descripcion):
    """Convierte la descripción en tuplas a nodos del árbol."""
    if isinstance(descripcion, str):
        return NodoRespuesta(descripcion)
    pregunta, si, no = descripcion
    return NodoPregunta(pregunta, construir(si), construir(no))


def main():
    carpeta = Path(__file__).resolve().parent.parent / "ejemplos"
    repositorio = RepositorioArbol()
    for nombre, (tema, descripcion) in ARBOLES.items():
        arbol = ArbolDecision(construir(descripcion), tema=tema)
        repositorio.guardar(arbol, carpeta / nombre)
        nodos, preguntas, hojas = arbol.contar()
        print(f"{nombre:28s} tema={tema:22s} nodos={nodos:3d} preguntas={preguntas:2d} respuestas={hojas:2d}")


if __name__ == "__main__":
    main()
