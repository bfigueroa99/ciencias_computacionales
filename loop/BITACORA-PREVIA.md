# Bitácora del loop (método skillsf99)

Una entrada por iteración: qué se hizo, por qué y cómo se verificó.

## 2026-12-11 · Iteración 1 · Higiene: artefactos de compilación fuera del repo

- **Qué:** se dejaron de versionar `book/main.lof` y `book/main.lot` (los genera LaTeX en cada compilación) y se
  amplió `book/.gitignore` con el resto de auxiliares habituales (`*.lof`, `*.lot`, `*.lol`, `*.bbl`, `*.blg`,
  `*.idx`, `*.nav`, `*.bcf`, `*.run.xml`, etc.).
- **Por qué:** al estar versionados, cada compilación ensuciaba el árbol y generaba diffs sin contenido real.
- **Verificación:** `git status` limpio tras el cambio; `git check-ignore book/main.lof book/main.lot` los reconoce.

## 2026-12-11 · Iteración 2 · Bug: acentos y signos de apertura dentro del código

- **Qué:** el estilo `beautifulStyle` de `listings` ahora lleva `extendedchars` y un mapa `literate` para vocales
  con tilde, ñ, ü, ¡, ¿, € y comillas latinas. La definición del lenguaje JavaScript dejó de repetir palabras en
  `keywords` y `ndkeywords` (`class`, `export`, `import`, `this`, `throw`), sacó `boolean`/`implements` (no son
  palabras de JS), sumó `async`, `await`, `of`, `static`, `undefined` y las plantillas de texto con acento grave.
  Los ejemplos de Hola Mundo pasan a `"¡Hola, Mundo!"`.
- **Por qué:** con pdfLaTeX, `listings` trata cada byte por separado; un comentario como `# índice` o una cadena
  `"¡Hola!"` dentro de un `lstlisting` corta la compilación con «Invalid UTF-8 byte sequence» o desordena el texto.
  En un libro de notas en español eso pasa en el primer ejemplo con comentarios.
- **Verificación:** este entorno no tiene TeX instalado, así que no se compiló el PDF. Se revisó a mano que cada
  entrada de `literate` use comandos válidos en T1 (`\'a`, `\~n`, `\textexclamdown`, `\texteuro`,
  `\guillemotleft`). Pendiente: compilar con `latexmk -pdf main.tex` donde haya TeX.

## 2026-12-11 · Iteración 3 · Contenido con código ejecutable y probado: ordenamiento

- **Qué:** se llenó la sección «Algoritmos de Ordenamiento» (antes un comentario vacío) con burbuja, inserción y
  mezcla, estabilidad y una tabla de costos (la primera tabla del libro, así `\listoftables` deja de salir vacía).
  El código vive en `book/code/python/{burbuja,insercion,mezcla}.py` y el capítulo lo incluye con
  `\lstinputlisting`, así lo que se lee es lo mismo que se prueba. Pruebas en
  `book/code/python/test_ordenamiento.py`; `.gitignore` en la raíz para `__pycache__` y `.pytest_cache`.
- **Por qué:** es un libro de estudio; los ejemplos que no se ejecutan se desfasan o traen errores sin que nadie lo
  note. Skill: `test-driven-development` de skillsf99 (prueba primero).
- **Verificación:** rojo primero (`ModuleNotFoundError: No module named 'burbuja'`), luego
  `python3 -m pytest book/code` → 36 passed (casos borde, 200 listas aleatorias por algoritmo contra `sorted`,
  no modifica la entrada, estabilidad con clave). `ruff check book/code` sin avisos. PDF no compilado (sin TeX).

## 2026-12-11 · Iteración 4 · Estructuras lineales probadas y corrección del capítulo de Python

- **Qué (commit 1):** se llenó «Estructuras de Datos Lineales» (antes un comentario): listas como arreglo dinámico,
  pila (`book/code/python/pila.py`, con verificación de paréntesis como uso típico), cola sobre
  `collections.deque` (`book/code/python/cola.py`) y una tabla de costos. Pruebas en
  `book/code/python/test_estructuras_lineales.py`.
- **Qué (commit 2):** el capítulo de Python decía que el lenguaje «soporta parcialmente la orientación a objetos»,
  lo que es incorrecto (todo valor es un objeto). Se reescribió el párrafo: paradigmas con ejemplos, tipado dinámico
  y fuerte, y que CPython compila a bytecode que interpreta una máquina virtual.
- **Verificación:** rojo primero (`ModuleNotFoundError: No module named 'cola'`), luego
  `python3 -m pytest book/code` → 49 passed; `ruff check book/code` sin avisos. PDF no compilado (sin TeX).

## 2026-12-11 · Iteración 5 · Chequeo del libro sin TeX y README

- **Qué:** `tests/test_libro.py` revisa los `.tex` sin compilar: que `\input`, `\include` y `\lstinputlisting`
  apunten a archivos existentes, que `\begin`/`\end` y las llaves estén balanceados (ignorando comentarios y el
  interior de `lstlisting`/`verbatim`), que no haya `\label` repetidos y que todo ejemplo de `book/code` se muestre
  en el libro. `book/README.md` (estaba vacío) explica cómo compilar, cómo probar y cómo agregar un ejemplo.
- **Por qué:** en este entorno (y en muchos donde trabaja un agente) no hay TeX; los errores típicos al agregar
  notas (ruta mal escrita, entorno sin cerrar, llave de más) se detectan así sin compilar.
- **Verificación:** `python3 -m pytest` → 69 passed. Prueba de mutación en una copia (sin remoto): ruta de
  `\lstinputlisting` mal escrita, `\end{tabular}` borrado, etiqueta repetida, ejemplo suelto y llave sin cerrar →
  las 5 fallan como corresponde. `ruff check tests book/code` sin avisos.
