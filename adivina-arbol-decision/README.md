# Adivina en qué estoy pensando — Árbol de Decisión Interactivo

Juego en Python (Tkinter) que adivina lo que piensas con preguntas de **Sí/No** usando un
**árbol binario de decisión**. Si falla, le enseñas una pregunta nueva, el árbol crece y se
guarda automáticamente en un archivo JSON.

## Requisitos y ejecución

- Python 3.9 o superior con **Tkinter** (viene con el instalador oficial de Python en Windows y macOS;
  en Ubuntu/Debian: `sudo apt install python3-tk`). No hay dependencias externas.

```bash
python main.py
```

## Cómo se usa

1. En la pantalla inicial puedes **cargar un árbol** (por ejemplo, de la carpeta `ejemplos/`) o
   **iniciar con el árbol por defecto** («¿Es un animal?» → Perro / Computadora).
2. Pulsa **Iniciar partida** y responde Sí o No.
3. Al llegar a una respuesta, el sistema pregunta «¿Estabas pensando en X?».
   - **Sí:** gana; puedes jugar otra partida.
   - **No:** te pide la respuesta correcta, una pregunta que la diferencie y si para ella la respuesta es Sí o No.
     El árbol se actualiza y **se guarda solo**.
4. Botones útiles: *Reiniciar partida*, *Ver árbol*, *Guardar*, *Guardar como…*.

Si no cargas ningún archivo, lo aprendido se guarda en `datos/arbol_guardado.json`
(carga ese archivo la próxima vez para conservar lo aprendido). Si cargas un archivo, los cambios
se guardan en ese mismo archivo (y se deja una copia `.bak` de la versión anterior).

## Estructura

```
main.py                     punto de entrada
adivina/
  nodos.py                  Nodo, NodoPregunta, NodoRespuesta
  arbol.py                  ArbolDecision (estructura + regla de aprendizaje)
  partida.py                Partida (recorrido del árbol, máquina de estados)
  archivos.py               RepositorioArbol (cargar/guardar JSON + validaciones)
  juego.py                  Juego (controlador que usa la interfaz)
  errores.py                excepciones propias
  gui/                      interfaz Tkinter (ventana, pantallas, visor del árbol)
ejemplos/                   5 árboles de ejemplo (13 a 16 respuestas cada uno)
tests/                      pruebas automáticas (unittest)
tools/generar_ejemplos.py   regenera los archivos de ejemplo
DISENO.md                   documento de diseño orientado a objetos
```

## Pruebas

```bash
python -m unittest discover -s tests -v
```

Cubren la «Prueba guiada» del anexo (seis partidas, N = 2R − 1), aprendizaje con respuesta Sí y No,
validaciones de campos vacíos, persistencia entre ejecuciones y archivos inexistentes, vacíos,
dañados o con formato incorrecto.
