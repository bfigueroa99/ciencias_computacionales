# Notas de estudio: Ciencias de la Computación y Programación

Libro en LaTeX con notas, explicaciones y ejemplos de código. El punto de entrada es `main.tex`; los capítulos
están en `chapters/`, el preámbulo y la portada en `structure/`, y los ejemplos ejecutables en `code/`.

## Compilar el PDF

Hace falta una distribución de TeX (TeX Live o MiKTeX) con `latexmk`. En Debian o Ubuntu bastan los paquetes
`latexmk texlive-latex-recommended texlive-latex-extra texlive-lang-spanish texlive-fonts-recommended
texlive-fonts-extra` (este último trae `beramono`, la fuente del código); `python3 loop/loop.py entorno --instalar`
los instala. La puerta del loop compila el libro en cada cambio.

El preámbulo (`structure/preamble.tex`) usa estos paquetes de LaTeX, todos de TeX Live: `babel` (español),
`inputenc`, `fontenc`, `mathpazo` (Palatino), `beramono` (la fuente del código), `geometry`, `fancyhdr`, `fncychap`,
`parskip`, `xcolor`, `graphicx`, `tikz`, `listings`, `accsupp`, `caption`, `needspace`, `etoolbox`, `hyperref`,
`bookmark` (los marcadores del PDF) y `makeidx` (el índice alfabético).
Desde esta carpeta (`book/`):

```sh
latexmk -pdf -halt-on-error main.tex   # compila las veces necesarias (índice, tablas, referencias)
latexmk -c                 # borra los auxiliares, con lo que dice .latexmkrc; el PDF queda
```

Los auxiliares (`*.aux`, `*.toc`, `*.lof`, `*.lot`, el PDF…) están en `.gitignore`: no se versionan.

## Probar los ejemplos y el libro

Desde la raíz del repo, con Python 3.10 o posterior y pytest:

```sh
python3 -m pytest
```

Corre cinco grupos de pruebas:

- `book/code/python/test_*.py`: los ejemplos de código del libro (ordenamiento, pila, cola…).
- `tests/test_libro.py`: chequeos del `.tex`: que cada `\input`, `\include` y `\lstinputlisting` apunte a un archivo
  que existe, que los entornos y las llaves cierren, que no se repitan etiquetas y que todo ejemplo de `code/`
  aparezca en el libro. Los marcados con `@con_tex` compilan un documento mínimo (dónde se parte un listado, qué
  colores lleva, si se copia como se escribió, los títulos largos del índice, qué borra `latexmk -c`); sin `pdflatex` se
  saltan.
- `tests/test_figuras.py`: las figuras contra el código que ilustran, leídas del `.tex`. Cada una se rompe además a
  propósito de varias formas, para comprobar que la prueba lo nota.
- `tests/test_javascript.py`: los listados de JavaScript, sacados del capítulo y ejecutados con `node`. Sin `node` se
  saltan. Cada `console.log` termina en un comentario con lo que escribe (`// 3`), y la prueba lo comprueba; un listado
  que no pueda llevarlo se anota ahí en SALIDA, y uno que necesite una página, en APARTE con su prueba. Si una línea
  escribe varias veces, dentro de un ciclo, el comentario las separa con «, ».
- `loop/test_loop.py`: la herramienta del loop que mejora el libro (`LOOP.md`).

Un ejemplo que use algo más nuevo que Python 3.10 pasa en un Python nuevo sin que nada avise (una prueba nota solo parte
de la sintaxis). Para saberlo se corren con ese: `uv run --no-project --python 3.10 --with pytest python -m pytest book/code`.

## Agregar una figura

Se dibujan con TikZ dentro del capítulo, en un entorno `figure`, con los estilos `nodo`, `arista`, `nota`, `barra` y `casilla` del
preámbulo. La `\caption[corto]{largo}` lleva un título corto para el índice de figuras. Si la figura muestra lo que hace
un ejemplo, una prueba la lee del `.tex` y la compara con el código: así no quedan distintos cuando uno cambia. Se
declara en `tests/test_figuras.py` con `@ilustra("fig:…")`; una figura sin declarar deja la prueba en rojo. Esa prueba
sabe leer cinco órdenes, sueltas o en un `\foreach`: `\node[nodo] (nombre) at (x, y) {rótulo};`,
`\node[nota] at (x, y) {texto};`, `\draw[arista] (a) -- (b);`, esta con un número en medio si se escribe
`-- node[largo] {4} (b)`, `\draw[barra] (x, y) rectangle node {rótulo} (x2, y2);`, de 0,6 de alto (`[barra, elegida]`,
en gris), y `\node[casilla] at (x, y) {rótulo};`, de una tabla (`[casilla, elegida]`, en gris). Si la figura necesita otra, se le enseña ahí. El texto
tiene que nombrar cada figura y cada tabla con `\ref`.

## Agregar un término al índice alfabético

Al presentar un término se marca para el índice alfabético, justo después:
`\textbf{árbol}\index{arbol@árbol}\index{tree|see{árbol}} (\emph{tree})`. La clave de antes de la `@` va sin tildes, y el
término en inglés remite al español. Una palabra del lenguaje va como código, con la clave en minúsculas:
`\texttt{lambda}\index{lambda@\texttt{lambda}}`. `latexmk` corre `makeindex` solo.

## Agregar un ejemplo de código

1. Escribe el código en `code/<lenguaje>/<tema>.py` y su prueba en `code/<lenguaje>/test_<tema>.py`.
2. Inclúyelo en el capítulo con `\lstinputlisting[language=Python, caption={...}]{code/python/<tema>.py}`
   (la ruta es relativa a `book/`). Así el libro muestra exactamente el código que pasa las pruebas.
3. Corre `python3 -m pytest`.

Deja dos líneas en blanco entre funciones y clases, y una entre métodos: si el listado no cabe en la página, se
prefiere partirlo ahí.

Para fragmentos muy cortos (un `print`), basta un entorno `lstlisting`; también se ejecuta, así que tiene que correr
solo. Las tildes, la
ñ y los signos ¡ ¿ dentro del código funcionan gracias al mapa `literate` de `structure/preamble.tex`.
