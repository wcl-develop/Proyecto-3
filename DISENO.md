# Diseño de la orientacion a objetos

**Proyecto III** Árbol de Decisión Interactivo ("Adivina en qué estoy pensando")
**Taller de programacion S2 2026**  · **Integrantes: Wesner Campos Lopez**

## 1. Idea general

El árbol se representa con **objetos nodo enlazados** (no con listas ni diccionarios). Hay dos tipos de nodo: la **pregunta** (nodo interno, siempre con dos hijos: Sí y No) y la **respuesta** (hoja). El programa está dividido en tres capas que no se mezclan (RT-06):

| Capa         | Clases                                                              | Sabe de…                                                         |
|              |                                                                     |                                                                  |
| Lógica       | `Nodo`, `NodoPregunta`, `NodoRespuesta`, `ArbolDecision`, `Partida` | solo del árbol y del juego (no importa Tkinter ni archivos)      |
| Archivos     | `RepositorioArbol`                                                  | convertir árbol ⇄ archivo JSON y validarlo                       |
| Interfaz     | `VentanaPrincipal`, `PantallaInicio`, `PantallaJuego`, `VisorArbol` | dibujar y recoger datos; cada botón llama a un método de `Juego` |
| Coordinación | `Juego` (controlador)                                               | une árbol + partida + archivos; es lo único que usa la interfaz  |

## 2. Clases, responsabilidades, atributos y métodos principales

**`Nodo` (abstracta)** – base común. Atributo: `texto` (no vacío, sin espacios sobrantes). Método abstracto `es_hoja()`.

**`NodoRespuesta(Nodo)`** – hoja: una posible respuesta final. `es_hoja()` → `True`.

**`NodoPregunta(Nodo)`** – nodo interno. Atributos: `si` y `no` (siempre dos nodos, nunca `None`). Métodos: `hijo(respuesta)` devuelve el hijo de la rama Sí/No; `asignar_hijo(respuesta, nodo)` reemplaza un hijo; `es_hoja()` → `False`.

**`ArbolDecision`** – dueño de la raíz. Atributos: `raiz`, `tema`. Métodos: `por_defecto()` (árbol «¿Es un animal?» → Perro / Computadora), `recorrer_preorden()` (generador iterativo), `contar()` → (nodos, preguntas, hojas), `respuestas()`, y **`aprender(...)`**, que implementa la regla de crecimiento.

**`Partida`** – una partida = un recorrido desde la raíz. Es una pequeña máquina de estados (`Estado`: `PREGUNTANDO`, `ADIVINANDO`, `GANADA`, `APRENDIENDO`, `APRENDIDA`). Atributos: nodo actual, **padre** y **rama** por la que se llegó (para poder reemplazar la hoja luego), y el `recorrido` (preguntas y respuestas dadas). Métodos: `responder(si)`, `confirmar_adivinanza(acerto)`, `aprender(correcta, pregunta, si)`, `reiniciar()`. Si se llama a una acción fuera de turno lanza `ErrorEstado`.

**`RepositorioArbol`** – `cargar(ruta)` y `guardar(arbol, ruta)`. Toda la validación de archivos vive aquí.

**`Juego`** – controlador. Atributos: `arbol`, `partida`, `ruta_actual`. Métodos: `cargar_archivo`, `usar_arbol_por_defecto`, `guardar`, `nueva_partida`, `contestar(si)` (decide si el Sí/No responde una pregunta o confirma la adivinanza) y `aprender(...)` (aprende **y guarda automáticamente**; devuelve un `ResultadoAprendizaje`).

**Excepciones** (`errores.py`): `ErrorArbol` (base) → `ErrorValidacion`, `ErrorArchivo`, `ErrorEstado`. La interfaz captura `ErrorArbol` y muestra un mensaje, por eso el programa no se cierra por errores esperables.

**Interfaz:** `VentanaPrincipal` (ventana, navegación y diálogos de archivo), `PantallaInicio` (RF-01), `PantallaJuego` (pregunta, botones Sí/No, formulario de aprendizaje, recorrido, mensajes) y `VisorArbol` (muestra el árbol completo en un `Treeview`).

## 3. Relaciones entre clases

```mermaid
classDiagram
    Nodo <|-- NodoPregunta
    Nodo <|-- NodoRespuesta
    NodoPregunta o-- "2" Nodo : si / no
    ArbolDecision o-- Nodo : raiz
    Partida --> ArbolDecision : recorre / modifica
    RepositorioArbol ..> ArbolDecision : carga y guarda
    Juego *-- ArbolDecision
    Juego *-- Partida
    Juego --> RepositorioArbol
    VentanaPrincipal --> Juego
    PantallaInicio --> VentanaPrincipal
    PantallaJuego --> Juego
```

## 4. Cómo se representa el árbol

Cada `NodoPregunta` guarda referencias a sus dos hijos (`si`, `no`), que pueden ser otra pregunta o una respuesta. Como una pregunta *siempre* tiene los dos hijos, el árbol es estrictamente binario y cumple N = 2R − 1 (R = hojas), igual que la tabla del anexo.

## 5. Cómo se recorre

`Partida` empieza en la raíz. Con cada Sí/No hace `actual = actual.hijo(respuesta)` y recuerda `padre` y `rama`. Si el nuevo nodo es una pregunta, el estado es `PREGUNTANDO`; si es hoja, `ADIVINANDO` y la interfaz muestra «¿Estabas pensando en X?». El recorrido completo del árbol (para contar, listar y mostrar) es un preorden iterativo con pila, sin recursión.

## 6. Cómo se agrega una pregunta y una respuesta nuevas

Cuando el usuario dice que la hoja propuesta no era, `ArbolDecision.aprender` (1) valida todo **antes** de tocar el árbol: respuesta no vacía, pregunta no vacía, Sí/No elegido y respuesta distinta de la propuesta; (2) crea una `NodoRespuesta` nueva; (3) crea un `NodoPregunta` con la hoja nueva y la hoja vieja como hijos (la nueva en **Sí** si el usuario indicó Sí; en **No** si indicó No, conservando la vieja en la otra rama); (4) cuelga ese nodo del `padre` en la misma `rama` donde estaba la hoja vieja (o lo hace raíz si la hoja era la raíz). Resultado: +1 pregunta, +1 hoja (+2 nodos). Si el usuario omite ¿ o ?, se agregan automáticamente.

## 7. Cómo se guarda

`RepositorioArbol.guardar` convierte el árbol a un JSON **anidado** (cada pregunta contiene a sus hijos), con `ensure_ascii=False` para conservar tildes y signos ¿?:

```json
{ "formato": "arbol-decision", "version": 1, "tema": "Animales",
  "raiz": { "tipo": "pregunta", "texto": "¿Es un animal?",
            "si": { "tipo": "respuesta", "texto": "Perro" },
            "no": { "tipo": "respuesta", "texto": "Computadora" } } }
```

El guardado es seguro: se escribe un archivo temporal y luego se reemplaza el original, y se deja una copia `.bak` de la versión anterior. `Juego.aprender` guarda automáticamente después de cada aprendizaje, en el archivo cargado o, si se usa el árbol por defecto, en `datos/arbol_guardado.json`. Si guardar falla (permisos, disco…), el árbol queda aprendido en memoria, se avisa al usuario y puede usar «Guardar como…».

## 8. Cómo se carga

`RepositorioArbol.cargar` valida en orden: que el archivo **exista** y sea un archivo, que **se pueda leer** (UTF-8, permisos), que **no esté vacío**, que sea **JSON válido** y que el contenido **reconstruya un árbol** (cada nodo con texto y tipo conocido; toda pregunta con ramas `si` y `no`; las respuestas sin hijos). Después reconstruye objetos `NodoPregunta`/`NodoRespuesta`. Cualquier problema lanza `ErrorArchivo` con un mensaje claro; `Juego.cargar_archivo` no cambia el árbol actual hasta que la carga haya salido bien, así el usuario puede seguir jugando con el árbol anterior o con el árbol por defecto.

## 9. Justificación del diseño

- **Jerarquía de nodos** en lugar de un solo tipo con campos opcionales: «una pregunta siempre tiene dos hijos» y «una respuesta nunca tiene hijos» quedan garantizados por las clases.
- **`Partida` separada de `ArbolDecision`:** el árbol es conocimiento (persiste); la partida es un recorrido temporal. Así reiniciar es crear/reiniciar una `Partida` sin tocar el árbol.
- **`Juego` como único punto de contacto de la GUI:** los botones no tienen lógica de negocio (RT-06) y toda la lógica se puede probar sin ventana (`tests/`).
- **`RepositorioArbol` aparte:** cambiar el formato de archivo no afecta ni al árbol ni a la interfaz.
