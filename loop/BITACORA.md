# Bitácora del loop de ciencias_computacionales

Una entrada por iteración, al final, sin reescribir las de antes. Se lee por la cola (`tail -n 60`), nunca entera.
Los campos los exige `python3 loop/loop.py cierre N`; el formato está en LOOP.md §6.

## Loop 1 · PEDIDO · 2026-12-21
- Qué: rescatada a `dev` la rama `claude/loop5-2026-12-11`: ordenamiento (burbuja, inserción, mezcla), pila y cola con código probado, mapa `literate` para tildes en listings, README de `book/` y `tests/test_libro.py`. La bitácora vieja queda en `loop/BITACORA-PREVIA.md`.
- Por qué: el dueño respondió en #3 (punto 5) que se rescaten las dos ramas anteriores a `dev`.
- Verificación: `python3 loop/loop.py puerta` → VERDE (69 pruebas, base 69); `latexmk -pdf main.tex` con TeX Live instalado en la sesión → 15 páginas, sin errores ni cajas desbordadas tras la revisión.
- Rinde: producto
- Skills: verification-before-completion, revision-adversaria
- Revisión: subagente (dos hallazgos menores corregidos: ruta que desbordaba el margen y `undefined` entre las palabras reservadas de JavaScript)
- Issues: Refs #3
- PR: #11
- Siguiente: rescatar la rama del PR #2 (`dot/ejemplos-ejecutados-20261211-1238`) y compilar el PDF en la puerta (#3, punto 3).

## Loop 2 · PEDIDO · 2026-12-21
- Qué: rescatada a `dev` la rama del PR #2: «Manipulación del DOM» en JavaScript con un ejemplo, el rótulo «CAPÍTULO» con tilde, «Listado» en vez de «Listing» y los paquetes de TeX Live en el README. Donde chocaba con `dev`, quedó la versión de `dev` (más completa y probada).
- Por qué: el dueño pidió en #3 (punto 5) rescatar a `dev` las dos ramas y hacer entrar el PR #2 por el loop.
- Verificación: `python3 loop/loop.py puerta` → VERDE (69 pruebas); `latexmk -pdf -halt-on-error main.tex` → 15 páginas, sin errores, sin cajas desbordadas y sin fuentes Type 3 (`pdffonts`).
- Rinde: producto
- Skills: verification-before-completion, revision-adversaria
- Revisión: subagente (dos hallazgos corregidos: rótulo en fuente de mapa de bits y `defer` mal explicado)
- Issues: Refs #3
- PR: #12
- Siguiente: compilar el PDF en la puerta (#3, punto 3), quitar las marcas «provisional» de LOOP.md y cerrar #3.

## Loop 3 · PEDIDO · 2026-12-21
- Qué: la puerta suma el paso `pdf`, que compila `book/main.tex` con `latexmk` en un directorio aparte (rojo con error de LaTeX o referencias sin definir; sin TeX no aprueba), y `entorno --instalar` instala TeX Live con `apt-get`. LOOP.md deja de marcar como provisionales las decisiones que el dueño confirmó.
- Por qué: el dueño pidió en #3 (punto 3) que el loop instale TeX y compile el PDF en la puerta.
- Verificación: pruebas `Pdf` vistas fallar antes del código (AttributeError) y en verde después; la de tiempo agotado falla con el `sh` viejo (el hijo sigue vivo). `python3 loop/loop.py puerta` → VERDE, `pdf: el PDF compila (15 páginas)`, 44 pruebas del loop.
- Rinde: loop
- Skills: test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (seis hallazgos: pdflatex vivo tras el tiempo agotado, referencias sueltas en verde, dpkg cortado, apt-get update ignorado, pruebas que no miraban la orden, frase vieja en LOOP.md; todos corregidos)
- Issues: Refs #3
- PR: #13
- Siguiente: cerrar #3 con un comentario que resuma lo hecho; luego los hallazgos de UX #5 a #10.

## Loop 4 · PEDIDO · 2026-12-21
- Qué: la sección «Tipos de Datos» de Python (antes un comentario vacío) explica tipado dinámico y fuerte, los tipos simples, una tabla de colecciones y mutables frente a inmutables, con `book/code/python/tipos.py` y su prueba.
- Por qué: hallazgo CIE-1 del estudio de UX (#5): secciones con solo comentarios.
- Verificación: `test_tipos.py` visto fallar (ModuleNotFoundError) y luego 7 pruebas en verde; `python3 loop/loop.py puerta` → VERDE con 76 pruebas (base 76) y `pdf: el PDF compila (17 páginas)`; texto releído con `pdftotext`.
- Rinde: producto
- Skills: teach, test-driven-development, python-testing, verification-before-completion, revision-adversaria
- Revisión: subagente (cinco hallazgos corregidos: «el tipo no se convierte solo» era falso para números, tuplas que guardan listas, `abs_tol` cerca de 0, una expresión cortada entre líneas y docstrings que se partían en el listado)
- Issues: Refs #5
- PR: #14
- Siguiente: #5 sigue con la introducción (dos líneas) y «Conceptos Básicos» (una línea).

## Loop 5 · PEDIDO · 2026-12-21
- Qué: «Conceptos Básicos» pasa de una línea a una explicación: algoritmo y estructura de datos, costo y notación O con su definición, tabla de órdenes de crecimiento y búsqueda lineal frente a binaria con `book/code/python/busqueda.py` y su prueba.
- Por qué: hallazgo CIE-1 del estudio de UX (#5): sección de una sola línea.
- Verificación: `test_busqueda.py` visto fallar (ModuleNotFoundError) y luego en verde; `python3 loop/loop.py puerta` → VERDE con 82 pruebas (base 82) y `pdf: el PDF compila (20 páginas)`.
- Rinde: producto
- Skills: teach, test-driven-development, python-testing, verification-before-completion, revision-adversaria
- Revisión: subagente (sin errores técnicos; tres menores corregidos: repetidos sin probar, la cota probada solo para un n, y la frase de cierre)
- Issues: Refs #5
- PR: #15
- Siguiente: #5 sigue con la introducción del libro (dos líneas).

## Loop 6 · PEDIDO · 2026-12-21
- Qué: la introducción (dos líneas del dueño, conservadas) suma cómo está organizado el libro, cómo leer los ejemplos y sus convenciones.
- Por qué: hallazgo CIE-1 del estudio de UX (#5): la introducción eran dos líneas.
- Verificación: `python3 loop/loop.py puerta` → VERDE, `pdf: el PDF compila (21 páginas)`; texto releído con `pdftotext`.
- Rinde: producto
- Skills: teach, verification-before-completion, revision-adversaria
- Revisión: subagente (cuatro promesas que el libro no cumplía, corregidas: los ejemplos de JavaScript no tienen prueba, Python no es el lenguaje de todo el libro, la convención de términos en español no se cumple en todo, y el Hola Mundo sale como listado)
- Issues: Refs #5
- PR: #16
- Siguiente: CORRECCION: traducir los términos que quedan en inglés (DOM, bytecode, hashables, JIT); sacar el ejemplo de JavaScript a `book/code/javascript/` si hay `node`.

## Loop 7 · PEDIDO · 2026-12-21
- Qué: el capítulo «Algoritmos y Estructuras de Datos» pasa de `cs_concepts.tex` a `book/chapters/algoritmos.tex`; sin cambios de partes, capítulos ni orden.
- Por qué: último punto del hallazgo CIE-1 (#5): el archivo tenía un nombre distinto al de su capítulo.
- Verificación: `git grep cs_concepts` sin resultados; `python3 loop/loop.py puerta` → VERDE, `pdf: el PDF compila (21 páginas)`.
- Rinde: producto
- Skills: verification-before-completion, revision-adversaria
- Revisión: subagente (sin hallazgos)
- Issues: Refs #5
- PR: #17
- Siguiente: cerrar #5; siguen los hallazgos de UX #6 a #10.

## Loop 8 · PEDIDO · 2026-12-21
- Qué: README.md nuevo en la raíz (qué es el libro, cómo compilarlo y probarlo, cómo crece) y la lista de paquetes de LaTeX del preámbulo en `book/README.md`.
- Por qué: hallazgo CIE-2 (#6): el repo no explicaba cómo compilar ni qué paquetes hacen falta.
- Verificación: `python3 -m pytest` desde la raíz → 126 passed; la lista coincide con los `\usepackage` del preámbulo; `python3 loop/loop.py puerta` → VERDE, `pdf: el PDF compila (21 páginas)`.
- Rinde: producto
- Skills: verification-before-completion, revision-adversaria
- Revisión: subagente (dos menores corregidos: no todo el código del libro tiene prueba, y pytest corre tres grupos y no dos)
- Issues: Refs #6
- PR: #18
- Siguiente: publicar el PDF en Releases es del dueño (tag sobre `main`): preguntado en #6 con `loop:necesita-humano`.

## Loop 9 · PEDIDO · 2026-12-21
- Qué: comentarios del código en verde oscuro (5,8:1), cadenas en rojo oscuro (7,2:1) y números en ocre (5,8:1) sobre el fondo de los listados; guarda en `tests/test_libro.py` que exige 4,5:1 a cada color de texto del código.
- Por qué: hallazgo CIE-3 (#7): el verde de comentarios y cadenas daba 2,94:1, bajo WCAG 1.4.3.
- Verificación: la guarda vista en rojo con los colores viejos (2,94 y 4,46) y en verde después; `python3 loop/loop.py puerta` → VERDE con 88 pruebas (base 88) y `pdf: el PDF compila (21 páginas)`; PDF renderizado con `pdftoppm`: hay colores nuevos y ningún píxel del verde viejo.
- Rinde: producto
- Skills: test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin errores; observó que `codeNumber` no lo usa ningún estilo, ya dicho en el PR)
- Issues: Refs #7
- PR: #19
- Siguiente: #8 (el PDF abre a pantalla completa) y #9 (índices de tablas y figuras vacíos).

## Loop 10 · PEDIDO · 2026-12-21
- Qué: el PDF deja de abrir a pantalla completa: abre con el panel de marcadores (numerados) a la vista, declara su idioma (`es-CL`) y su título es el del libro; dos pruebas en `tests/test_libro.py` lo exigen.
- Por qué: hallazgo CIE-4 (#8): `pdfpagemode=FullScreen` desorienta y el PDF no declaraba idioma.
- Verificación: las dos pruebas vistas fallar antes del cambio; PDF leído con `pypdf`: `/PageMode /UseOutlines`, `/Lang (es-CL)`, marcadores «1 Introducción», «I Conceptos de Ciencias de la Computación»; `python3 loop/loop.py puerta` → VERDE con 90 pruebas (base 90) y `pdf: el PDF compila (21 páginas)`.
- Rinde: producto
- Skills: test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin errores; una menor aplicada: la prueba acepta la llave final sangrada)
- Issues: Refs #8
- PR: #20
- Siguiente: #9 (índices de tablas y figuras vacíos: el de figuras sigue vacío) y #10; etiquetar el PDF (tagpdf) queda pendiente de #8.

## Loop 11 · PEDIDO · 2026-12-21
- Qué: el PDF ya no imprime el «Índice de figuras» vacío (el libro no tiene figuras); el de tablas se queda (lista cuatro). Guarda en `tests/test_libro.py`: un índice de tablas o figuras solo si hay un flotante de ese tipo con `\caption`, y `*.lof`/`*.lot` siguen ignorados.
- Por qué: hallazgo CIE-5 (#9): dos índices vacíos tras el índice. `main.lof` y `main.lot` ya no estaban versionados.
- Verificación: la guarda vista en rojo con `\listoffigures`; `python3 -m pytest -q tests/test_libro.py` → 31 passed; `pdftotext` del PDF: 0 «Índice de figuras», sigue «Índice de tablas»; `python3 loop/loop.py puerta` → VERDE con 93 pruebas (base 93) y `pdf: el PDF compila (20 páginas)` (antes 21).
- Rinde: producto
- Skills: test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicado: `\caption*`, `\captionsetup` y `\captionof` ya no cuentan como entrada; queda que `longtable` no se ve, hoy sin uso)
- Issues: Refs #9
- PR: #22
- Siguiente: cerrar #9; sigue #10. Turno de la rotación como relevo de chatgpt-glock.

## Loop 12 · PEDIDO · 2026-12-22
- Qué: la portada queda con un título («Ciencias de la Computación y Programación», dos líneas con interlineado 35/42), un subtítulo («Notas de estudio personales y referencia técnica») y el autor con la fecha; tres pruebas en `tests/test_libro.py` lo exigen.
- Por qué: hallazgo CIE-6 (#10): la portada repetía «Ciencias de la Computación», decía dos veces casi lo mismo y la segunda línea del título usaba `\fontsize{35}{30}`.
- Verificación: las tres pruebas vistas en rojo con la portada de `origin/dev` y en verde después (`python3 -m pytest -q tests/test_libro.py` → 34 passed); `python3 loop/loop.py puerta` → VERDE con 96 pruebas (base 96) y `pdf: el PDF compila (20 páginas)`; página 1 renderizada con `pdftoppm` y leída con `pdftotext`.
- Rinde: producto
- Skills: test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicado: la prueba de «guía de estudio» sin el artículo y el interlineado único por tamaño; anotado: el título quedó unos 2 cm más arriba)
- Issues: Refs #10
- PR: #23
- Siguiente: cerrar #10 (su única casilla, CIE-6). #6 espera al dueño (`loop:necesita-humano`).

## Loop 13 · CONTENIDO · 2026-12-22
- Qué: «Introducción a JavaScript» pasa de una línea a una explicación: funciones de primera clase, el lenguaje (ECMAScript) y su entorno (navegador o Node.js), la coerción de tipos comparada con Python y el bucle de eventos con un fragmento de tres líneas y su costo; la sección del DOM gana `\label{sec:dom}`.
- Por qué: la sección era de una línea (directiva 1, contenido). Fuente: MDN (JavaScript, JavaScript technologies overview, Execution model).
- Verificación: `node` (v22): `"3"+4` → `34`, `"3"*4` → `12`, el fragmento imprime `uno`, `dos`, `tres`; `python3 loop/loop.py puerta` → VERDE con 96 pruebas (base 96) y `pdf: el PDF compila (21 páginas)` (antes 20).
- Rinde: producto
- Skills: source-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (tres errores corregidos: `console.log` es del anfitrión, un hilo por programa y no por lenguaje, la función entra a la cola cuando ocurre el evento; más seis menores de precisión y términos en inglés)
- Issues: sin pedidos
- PR: #24
- Siguiente: el primer párrafo, del dueño, dice «justo-a-tiempo» con guiones y «scripting» sin traducir (CORRECCION); «Sintaxis Básica» de JavaScript y de Python siguen siendo solo un Hola Mundo.

## Loop 14 · EJEMPLOS · 2026-12-22
- Qué: «Listas» explica la capacidad, el crecimiento proporcional y el costo amortizado de `append`, con `book/code/python/arreglo.py` (un arreglo que duplica su capacidad y cuenta sus copias) y siete pruebas en `test_arreglo.py`.
- Por qué: la sección afirmaba $O(1)$ amortizado sin ejemplo ni explicación (tema sin ejemplo).
- Verificación: las pruebas vistas fallar sin el módulo y la de la referencia soltada vista fallar sin su línea; `sys.getsizeof` en CPython: capacidades 1100 → 1244 → … → 2016 (≈ 1,13×); `python3 loop/loop.py puerta` → VERDE con 103 pruebas (base 103) y `pdf: el PDF compila (22 páginas)` (antes 21).
- Rinde: producto
- Skills: test-driven-development, python-testing, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicados: la suma de copias con su final, la cota de CPython de unas nueve copias, prueba de la referencia soltada y comparación con índices negativos y al azar; queda el listado partido entre dos páginas)
- Issues: sin pedidos
- PR: #25

## Loop 15 · CORRECCION · 2026-12-22
- Qué: la primera frase de JavaScript deja de ser ambigua (la compilación JIT entre paréntesis, «en tiempo de ejecución», JS programa el comportamiento de la página) y da el inglés de sus términos; «una computadora» pasa a «un computador» en algoritmos.
- Por qué: con la coma, «funciones de primera clase» parecía solo del caso compilado; la fuente (MDN en inglés y español, glosario JIT) pone la JIT entre paréntesis. «Computador» es el uso del resto del libro.
- Verificación: `python3 loop/loop.py puerta` → VERDE con 103 pruebas (base 103) y `pdf: el PDF compila (22 páginas)`.
- Rinde: producto
- Skills: source-driven-development, ux-copy, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicados: «en tiempo de ejecución», «el comportamiento de las páginas», el inglés de «funciones de primera clase» movido a donde se explica)
- Issues: sin pedidos
- PR: #26

## Loop 16 · FORMATO · 2026-12-22
- Qué: `geometry` lleva `headheight=16pt` y deja de dar `total={170mm,257mm}`, que los cuatro márgenes ya fijaban; dos pruebas en `tests/test_libro.py` lo exigen.
- Por qué: la compilación daba 14 avisos: 12 de fancyhdr (`\headheight is too small (12.0pt)`, pide 15,35pt) y 2 de geometry (`Over-specification`, ignoraba `width` y `height`).
- Verificación: `latexmk` antes y después: 14 avisos → 0, 22 páginas; el texto de las páginas 1, 5, 10, 15 y 20 idéntico con `pdftotext`, y la página 5 renderizada igual; las pruebas vistas fallar antes y con mutaciones (`width=`, `margin=` + `total`, `headheight=12pt`); `python3 loop/loop.py puerta` → VERDE con 105 pruebas (base 105) y `pdf: el PDF compila (22 páginas)`.
- Rinde: producto
- Skills: verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; midió la caja de texto igual en las dos versiones y el encabezado 2,49pt más arriba, dentro del papel; aplicados: sobreespecificación por eje, unidades en `headheight`, opciones leídas con llaves balanceadas)
- Issues: sin pedidos
- PR: #27

## Loop 17 · META · 2026-12-22
- Qué: nada; el modo cede.
- Por qué: lo que META tiene a mano (las lecciones L-1 y L-2 superadas por el issue #3, el reposo alcanzable, el clon de una sola rama, las cajas desbordadas) ya está en el PR #21 (`claude/mejora-loop-2026-12-21`), borrador que espera al dueño; otro cambio al loop chocaría con él. No hay lección vista dos veces en `loop/LECCIONES.md`.
- Verificación: `python3 loop/loop.py puerta` → VERDE con 105 pruebas (base 105) y `pdf: el PDF compila (22 páginas)`; `gh api …/pulls/21/files` → toca `LOOP.md`, `loop/LECCIONES.md`, `loop/loop.py`, `loop/test_loop.py`, `loop/puerta_base.json` y la skill.
- Rinde: nada (lo de META espera en #21)
- Skills: ninguna
- Revisión: propia
- Issues: sin pedidos
- PR: #28
- Siguiente: que el dueño decida #21; CONTENIDO tiene «Sintaxis Básica» de Python y de JavaScript, que hoy son solo un Hola Mundo.

## Loop 18 · CONTENIDO · 2026-12-22
- Qué: «Sintaxis Básica» de Python pasa del Hola Mundo a explicar la sangría como sintaxis, la asignación, las funciones y `__name__ == "__main__"`, y una subsección «Control de flujo» (`if`/`elif`/`else`, `for`, `while`), con `book/code/python/sintaxis.py` y 18 pruebas.
- Por qué: la sección era solo un listado (directiva 1). Fuente: documentación de Python (tutorial de control de flujo, análisis léxico, `__main__`).
- Verificación: las pruebas vistas fallar sin el módulo; `python3 -m pytest -q book/code/python/test_sintaxis.py` → 18 passed; un primer intento dejó un `Overfull \hbox` de 19pt cuyo aviso en latin-1 reventó el paso `pdf` (`UnicodeDecodeError`), corregido reescribiendo la línea (0 `Overfull`); `python3 loop/loop.py puerta` → VERDE con 123 pruebas (base 123) y `pdf: el PDF compila (23 páginas)` (antes 22).
- Rinde: producto
- Skills: teach, source-driven-development, test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicados: qué es un bloque, cuándo no termina un `while`, `for` sobre iterables, términos en inglés, el docstring que se partía en el listado)
- Issues: sin pedidos
- PR: #29
- Siguiente: la puerta revienta si pdflatex escribe un aviso en latin-1; el arreglo está en #21 (espera al dueño). «Sintaxis Básica» de JavaScript sigue siendo solo un Hola Mundo.

## Loop 19 · EJEMPLOS · 2026-12-22
- Qué: «Comparación» explica y muestra para qué sirve la estabilidad: ordenar por curso y nombre en dos pasadas (`book/code/python/estabilidad.py`), cuándo conviene frente a la tupla y por qué `[::-1]` no sirve; 27 pruebas en `test_estabilidad.py`.
- Por qué: el capítulo afirmaba que la estabilidad importa al ordenar por dos criterios sin un ejemplo.
- Verificación: las pruebas vistas fallar sin el módulo; `python3 -m pytest -q book/code/python/test_estabilidad.py` → 27 passed (los tres algoritmos y `sorted`, 5 semillas al azar contra la tupla, bordes, la original intacta, el resultado exacto con un orden inestable); `python3 loop/loop.py puerta` → VERDE con 150 pruebas (base 150) y `pdf: el PDF compila (23 páginas)`.
- Rinde: producto
- Skills: test-driven-development, python-testing, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicados: solo la segunda pasada debe ser estable, «puede perderse», sentidos distintos con `reverse=True`, el resultado en el texto, la lista que se partía en el listado, la prueba inestable con resultado exacto)
- Issues: sin pedidos
- PR: #30

## Loop 20 · CORRECCION · 2026-12-22
- Qué: `casi_iguales` acepta `abs_tol` y el texto explica con números por qué `math.isclose` contra 0 solo acepta un 0 exacto (`0.1 + 0.2 - 0.3` ≈ 5,6 × 10⁻¹⁷ y aun así `False`).
- Por qué: el libro decía que hace falta `abs_tol` para comparar con 0, pero su ejemplo no la dejaba pasar. Fuente: documentación de `math.isclose`.
- Verificación: la prueba nueva vista fallar antes (`TypeError` por `abs_tol`); Python 3: `0.1+0.2-0.3` → `5.551115123125783e-17`, `isclose(d, 0.0)` → `False`, con `abs_tol=1e-9` → `True`; 0 `Overfull`; `python3 loop/loop.py puerta` → VERDE con 151 pruebas (base 151) y `pdf: el PDF compila (23 páginas)`.
- Rinde: producto
- Skills: source-driven-development, test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicados: el `rel_tol` por omisión y por qué contra 0 solo vale un 0 exacto, la prueba con `rel_tol=0.5`, el docstring que nombra la tolerancia absoluta)
- Issues: sin pedidos
- PR: #31

## Loop 21 · CONTENIDO · 2026-12-22
- Qué: «Sintaxis Básica» de JavaScript pasa del Hola Mundo a explicar llaves, comentarios, el punto y coma y cuándo la ASI no lo pone, `const`/`let`/`var` y su alcance, las dos formas de función y `for…of` frente a `for…in`, con dos fragmentos cortos.
- Por qué: la sección era solo un listado (directiva 1). Fuente: MDN (Grammar and types, Loops and iteration, Lexical grammar, Arrow functions).
- Verificación: con `node` (v22): `const` reasignado → `TypeError` y `push` funciona; `let` fuera de su bloque → `undefined` con `typeof`, `var` sigue visible; `for…in` → `0 string`, `1 string`; una línea que empieza con `(` se une a la anterior (`typeof c` → `number`); 0 `Overfull`; `python3 loop/loop.py puerta` → VERDE con 151 pruebas (base 151) y `pdf: el PDF compila (24 páginas)` (antes 23).
- Rinde: producto
- Skills: teach, source-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (un error corregido: la ASI no inserta el punto y coma en todo salto de línea; más ocho menores: qué fija `const`, `var` fuera de funciones, `this` en la función flecha, `else if`, el comentario del listado)
- Issues: sin pedidos
- PR: #32
- Siguiente: el código de JavaScript sigue en `lstlisting`, sin archivo ni prueba (hay `node` en la nube, pero no en `entorno --instalar`); #6 y #21 esperan al dueño.

## Loop 22 · FORMATO · 2026-12-22
- Qué: los listados marcan una línea partida con una flecha ↪ azul (`postbreak`), que `accsupp` deja fuera al copiar del PDF; una prueba en `tests/test_libro.py` lo exige.
- Por qué: con `breaklines` la continuación salía sin marca y en Python se leía como otra línea mal sangrada. Hoy ningún listado se parte: el PDF sale igual y el cambio cuida lo que venga.
- Verificación: la prueba vista fallar antes; un documento de prueba con una línea larga de Python: la flecha se ve en el PNG y `pdftotext` ya no copia `,→`; el libro antes y después con texto idéntico y el mismo único aviso (Underfull \vbox); `python3 loop/loop.py puerta` → VERDE con 152 pruebas (base 152) y `pdf: el PDF compila (24 páginas)`.
- Rinde: borde
- Skills: test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicado: la flecha se copiaba como «,→»; quedan menores: la prueba es estática y la continuación no se alinea con la sangría de la línea)
- Issues: sin pedidos
- PR: #33
- Siguiente: turno de la rotación como relevo de chatgpt-glock. #6 y #21 esperan al dueño.

## Loop 23 · EJEMPLOS · 2026-12-22
- Qué: la fila $O(2^n)$ de la tabla de órdenes gana su ejemplo: la subsección «Cuando el costo explota: todos los subconjuntos» con `book/code/python/subconjuntos.py` (los $2^n$ subconjuntos por máscara de bits y la suma exacta por fuerza bruta) y 12 pruebas en `test_subconjuntos.py`.
- Por qué: la tabla nombraba «probar todos los subconjuntos» sin ejemplo ni explicación (tema sin ejemplo). Fuente de «NP-completo»: Wikipedia, *Subset sum problem* (Kleinberg y Tardos, p. 491).
- Verificación: las pruebas vistas fallar sin el módulo; `python3 -m pytest -q book/code/python/test_subconjuntos.py` → 12 passed; `2**20` → 1048576 y `2**40` → 1099511627776; `>>` dentro de `\texttt` primero rompió la compilación (babel) y luego salió como «»» (ligadura), queda `\textgreater{}\textgreater{}` y `pdftotext` lee `>>`; 0 `Overfull`; páginas 9 y 10 renderizadas; `python3 loop/loop.py puerta` → VERDE con 164 pruebas (base 164) y `pdf: el PDF compila (25 páginas)` (antes 24).
- Rinde: producto
- Skills: test-driven-development, python-testing, source-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicados: el resultado exacto de `suma_exacta`, que dejaba pasar la máscara al revés, el caso del conjunto completo, el bit contado desde la derecha, $2^n$ frente a $O(n \cdot 2^n)$, «por ejemplo» en el peor caso y «tiempo polinomial»)
- Issues: sin pedidos
- PR: #34
- Siguiente: `>>` y `<<` en el texto (fuera de listados) se rompen con babel; una guarda en el paso `libro` lo evitaría (META o FORMATO). #6 y #21 esperan al dueño.

## Loop 24 · CONTENIDO · 2026-12-22
- Qué: «Pilas» pasa de tres líneas a una explicación: la cima y las cuatro operaciones con su costo, la pila vacía, la lista como pila (y `queue.LifoQueue`, para hilos), la revisión de paréntesis paso a paso con sus tres fallas, y la pila de llamadas con el marco y el `RecursionError`.
- Por qué: la sección era de tres líneas (directiva 1). Fuentes: tutorial de Python §5.1.1 «Using Lists as Stacks», documentación de `queue` y de `sys.getrecursionlimit`.
- Verificación: `parentesis_balanceados` con `([)]`, `((` y `())` → `False`; `[].pop()` → `IndexError`; `sys.getrecursionlimit()` → 1000 y una recursión sin caso base llega a 999 en Python 3.13; 0 `Overfull`; página 15 renderizada; `python3 loop/loop.py puerta` → VERDE con 164 pruebas (base 164) y `pdf: el PDF compila (26 páginas)` (antes 25).
- Rinde: producto
- Skills: teach, source-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicados: «Python no trae pila» era falso por `queue.LifoQueue`, el guion bajo no impide leer, el cierre con la pila vacía, el marco y qué cuenta el límite de recursión, el costo de las operaciones)
- Issues: sin pedidos
- PR: #35
- Siguiente: la nota de la tabla `tab:lineales` dice «hay que agrandar el arreglo» también para sacar del final, donde se achica (CORRECCION). «Burbuja» e «Inserción» siguen en tres líneas sin su costo.

## Loop 25 · CORRECCION · 2026-12-22
- Qué: la tabla de estructuras lineales precisa dos cosas: el asterisco de «amortizado» cubre también sacar del final («o, al sacar, achicarlo») y el acceso por índice de `deque` es $O(n)$ en el medio pero $O(1)$ en los extremos (nota †). En «Pilas», desapilar también es amortizado.
- Por qué: la nota solo hablaba de agrandar; CPython achica la lista al sacar cuando baja de la mitad de su capacidad (`list_resize` en `Objects/listobject.c`, 3.13, llamada desde `list_pop_impl`). La documentación de `collections.deque`: «Indexed access is O(1) at both ends but slows to O(n) in the middle».
- Verificación: página 17 renderizada: con la nota en una línea se ensanchaba la columna de la cola, en dos queda como antes; 0 `Overfull`; `python3 loop/loop.py puerta` → VERDE con 164 pruebas (base 164) y `pdf: el PDF compila (26 páginas)`.
- Rinde: producto
- Skills: source-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; confirmó las dos notas contra las fuentes; aplicado: desapilar amortizado en «Pilas»)
- Issues: sin pedidos
- PR: #36
- Siguiente: la tabla no tiene «Agregar al principio» (`insert(0, x)` $O(n)$, `appendleft` $O(1)$), que el texto de Listas sí nombra; la fila «Sacar del final» de la cola muestra un `pop()` que una cola no usa.

## Loop 26 · META · 2026-12-22
- Qué: `tests/test_libro.py` suma una guarda contra `<<` y `>>` fuera de los listados (también en las opciones de un `lstlisting`, en matemáticas y partidos entre dos líneas), que deja pasar `\verb`, `\lstinline`, `\path` y `\url`; 19 pruebas.
- Por qué: con `babel` en español son las abreviaturas de « »; en el Loop 23 `\texttt{mascara >> i}` rompió la compilación y `>{}>` salió como «»». La guarda reemplaza la nota «Siguiente» de esa entrada.
- Verificación: con un documento mínimo, `a >> b` y `\texttt{x << 2}` no compilan o salen como comillas y `\textgreater{}\textgreater{}` sale `>>`; la guarda vista fallar con el texto del primer intento del Loop 23 (`algoritmos.tex:61`) y con un caption `{Hola >> Mundo}` en `python.tex:6`; `python3 -m pytest -q book/code tests` → 183 passed; `python3 loop/loop.py puerta` → VERDE con 183 pruebas (base 183) y `pdf: el PDF compila (26 páginas)` (el libro no cambia).
- Rinde: loop
- Skills: test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicados: las opciones del listado no se revisaban, el `>` partido entre líneas, `\verb`/`\lstinline`/`\path`/`\url` como falsos positivos, el mensaje con `\gg` y `\lstinline`; anotados: `\\%` y un literal de una sola línea)
- Issues: sin pedidos
- PR: #37
- Siguiente: no toca `loop/loop.py` ni `loop/LECCIONES.md` por el borrador #21; si #21 entra, la lección puede anotarse ahí.

## Loop 27 · CONTENIDO · 2026-12-22
- Qué: «Burbuja» pasa de tres líneas a una explicación: una traza con `[5, 1, 4, 2]`, el costo con la cuenta de comparaciones en el peor y el mejor caso, intercambios = inversiones, por qué pocas inversiones no aseguran pocas pasadas (`[2, 3, 4, 5, 1]`) y por eso la inserción suele ganar, y por qué es estable.
- Por qué: la sección era de tres líneas (directiva 1). Fuente: Wikipedia, «Bubble sort».
- Verificación: una traza en Python del mismo algoritmo: `[5, 1, 4, 2]` → 3 pasadas, 6 comparaciones, 4 intercambios = 4 inversiones; al revés de 5 → 10; `[2, 3, 4, 5, 1]` → 4 pasadas y 10 comparaciones, la inserción 7; intercambios = inversiones y la cota de la inserción en 500 listas al azar; 0 `Overfull`; página 11 renderizada (una lista partida entre líneas quedó en `\mbox`); `python3 loop/loop.py puerta` → VERDE con 183 pruebas (base 183) y `pdf: el PDF compila (26 páginas)`.
- Rinde: producto
- Skills: teach, source-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (un error corregido: «con pocas inversiones termina rápido» es falso para la burbuja; más cinco menores: qué avanza en una pasada, por qué gana la inserción, qué vecinos cambia, «por ejemplo» en el peor caso, las inversiones como pares)
- Issues: sin pedidos
- PR: #38
- Siguiente: «Inserción» sigue en tres líneas; su costo es $O(n + \text{inversiones})$, que ahora se puede explicar con lo de la burbuja.

## Loop 28 · EJEMPLOS · 2026-12-22
- Qué: después de la mezcla, «Contar inversiones al mezclar» con `book/code/python/inversiones.py` (la mezcla de arriba con un contador de cruzadas) y 8 pruebas en `test_inversiones.py`; la traza de `[5, 1, 4, 2]` da $1 + 1 + 2 = 4$, los cuatro intercambios de la burbuja.
- Por qué: el Loop 27 explicó que la burbuja hace un intercambio por inversión, pero el libro no mostraba cómo contarlas sin revisar todos los pares (tema sin ejemplo).
- Verificación: las pruebas vistas fallar sin el módulo y con la mutación `cruzadas += 1` (4 fallan); `python3 -m pytest -q book/code tests` → 191 passed; 0 `Overfull`; páginas 13 y 14 renderizadas (dos fragmentos que se partían quedaron en `\mbox`); `python3 loop/loop.py puerta` → VERDE con 191 pruebas (base 191) y `pdf: el PDF compila (27 páginas)` (antes 26).
- Rinde: producto
- Skills: test-driven-development, python-testing, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; nueve mutaciones atrapadas, tres sobreviven y son equivalentes; aplicados: por qué `derecha[j]` es menor que todos los que quedan, qué hace el `<=`, que el código es la mezcla con un contador, «cuántos intercambios» en vez de «cuánto trabajo»)
- Issues: sin pedidos
- PR: #39
- Siguiente: «Inserción» sigue en tres líneas; con las inversiones ya explicadas, su costo $O(n + \text{inversiones})$ cabe en una iteración CONTENIDO.

## Loop 29 · CORRECCION · 2026-12-22
- Qué: el párrafo de Timsort deja de decir solo «mezcla + inserción»: explica que es un ordenamiento por mezcla adaptativo (tramos ascendentes o descendentes, alargados hasta *minrun* con inserción binaria, mezclados de a dos vecinos), que desde Python 3.11 ordena las mezclas con la regla de Powersort, y que con una lista ordenada o estrictamente decreciente le bastan $n - 1$ comparaciones.
- Por qué: «mezcla + inserción» quedaba incompleto y no recogía el cambio de 3.11. Fuentes: `Objects/listsort.txt` de CPython 3.13, `MAX_MINRUN` en `Objects/listobject.c` y `Misc/NEWS.d/3.11.0a1.rst`.
- Verificación: Python 3.13, `sorted` con `__lt__` contado: 1000 elementos ordenados → 999 comparaciones, 1000 decrecientes → 999; 0 `Overfull`; página 14 renderizada; `python3 loop/loop.py puerta` → VERDE con 191 pruebas (base 191) y `pdf: el PDF compila (28 páginas)` (antes 27, por el flujo del texto).
- Rinde: producto
- Skills: source-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; confirmó cada afirmación contra las fuentes; aplicados: tramos descendentes, qué es *minrun*, qué hace la búsqueda binaria, tramos vecinos, «un ordenamiento por mezcla»; anotado: con repetidos una lista decreciente cuesta más que $n - 1$)
- Issues: sin pedidos
- PR: #40

## Loop 30 · FORMATO · 2026-12-22
- Qué: el libro suma un «Índice de listados» (página 5) después del de tablas, con el número ensanchado a 2,8em para que «2.10.» no toque su título; el título del listado 4.4 pone `for...of` y `for...in` en letra de código. Tres pruebas en `tests/test_libro.py`.
- Por qué: el libro numera 18 listados y la introducción los nombra por número, pero no había dónde buscarlos. No cambia partes ni capítulos (LOOP.md §1).
- Verificación: la hoja de las 28 páginas revisada antes (sin avisos `Overfull` ni `Underfull`); página 5 renderizada con 2,3em («2.10.Cola» pegado) y con 2,8em (separado); página 29 con el título 4.4; las pruebas del preámbulo vistas fallar con el de `origin/dev` y la del conteo con el lector viejo (12 contra 18); `python3 loop/loop.py puerta` → VERDE con 194 pruebas (base 194) y `pdf: el PDF compila (29 páginas)` (antes 28).
- Rinde: producto
- Skills: test-driven-development, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; aplicados: la prueba contaba 12 listados y no 18, el título 4.4 sin letra de código; anotados: el índice de tablas sigue en 2,3em y las pruebas del preámbulo leen texto exacto)
- Issues: sin pedidos
- PR: #41

## Loop 31 · CONTENIDO · 2026-12-22
- Qué: «Inserción» pasa de tres líneas a una explicación: una traza con `[5, 1, 4, 2]`, cómo se abre el hueco, el costo $O(n + I)$ (los corrimientos son las inversiones y las comparaciones, a lo más $n - 1$ más), el mejor y el peor caso, 7 comparaciones contra las 10 de la burbuja en `[2, 3, 4, 5, 1]`, por qué es estable y por qué Timsort usa una versión suya; «Comparación» gana la etiqueta `sec:comparacion`.
- Por qué: la sección era de tres líneas (directiva 1); el Loop 27 dejó explicadas las inversiones.
- Verificación: una traza en Python del mismo algoritmo: `[5, 1, 4, 2]` → 6 comparaciones y 4 corrimientos; ordenada de 5 → 4; al revés → 10 y 10; `[2, 3, 4, 5, 1]` → 7; un `Overfull \hbox` de 5,7pt del primer texto, reescrito (0 avisos); página 13 renderizada; `python3 loop/loop.py puerta` → VERDE con 194 pruebas (base 194) y `pdf: el PDF compila (29 páginas)`.
- Rinde: producto
- Skills: teach, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; comprobó la cota en todas las permutaciones hasta n = 7; aplicados: cuándo una comparación detiene el `while`, «corrimientos», «pasa antes», «memoria extra constante»)
- Issues: sin pedidos
- PR: #42

## Loop 32 · EJEMPLOS · 2026-12-22
- Qué: después del listado de la pila, «Recursión o pila explícita» con `book/code/python/aplanar.py`: aplanar una lista anidada con recursión y con la `Pila` del libro; 19 pruebas en `test_aplanar.py` (las dos coinciden, la recursiva revienta con 5000 niveles y el límite en 1000, la de la pila aplana 100 000).
- Por qué: «Pilas» explicaba la pila de llamadas, el caso base y el `RecursionError` sin código (tema sin ejemplo).
- Verificación: las pruebas vistas fallar sin el módulo y con la mutación sin `reversed` (3 fallan); `python3 -m pytest -q book/code tests` → 213 passed; un `Overfull \hbox` de 19pt por `\texttt{sys.getrecursionlimit()}` hizo reventar el paso `pdf` con `UnicodeDecodeError` (el arreglo de la puerta espera en #21), reescrito (0 avisos); página 19 renderizada; `python3 loop/loop.py puerta` → VERDE con 213 pruebas (base 213) y `pdf: el PDF compila (30 páginas)` (antes 29).
- Rinde: producto
- Skills: test-driven-development, python-testing, verification-before-completion, revision-adversaria
- Revisión: subagente (sin bloqueantes; seis mutaciones atrapadas; aplicados: la recursiva copiaba sublistas con `extend` (O(n·d)) y ahora agrega a un solo resultado, la prueba fija el límite y lo restaura, llamadas hechas frente a vivas, la pila explícita como lista sin tope, reescribir una recursión a veces exige guardar en qué paso iba)
- Issues: sin pedidos
- PR: #43
- Siguiente: la puerta sigue expuesta a avisos en latin-1 hasta que entre #21; #6 espera al dueño.

## Loop 33 · CORRECCION · 2026-12-22
- Qué: la tabla 2.3 suma «Agregar al principio» (`insert(0, x)` $O(n)$ en `list`) y la columna Cola pone una raya en lo que una cola no hace («Sacar del final», «Agregar al principio», «Acceso por índice»); «Colas» explica que una cola usa `append` y `popleft`, que mirar el frente (`d[0]`) es $O(1)$ y qué más puede el `deque` (`appendleft`, `pop()`) y a qué costo `d[i]` en el medio.
- Por qué: el «Siguiente» del Loop 32: la tabla no tenía «Agregar al principio», que el texto de Listas nombra, y la cola mostraba un `pop()` que una cola no usa.
- Verificación: `python3 -c` con `deque` (`appendleft`, `pop`, `popleft`); la documentación de `collections.deque` como fuente de los costos; PDF compilado con `latexmk` y leído con `pdftotext` (tabla 2.3 con cinco filas, párrafo en la página 21); `python3 loop/loop.py puerta` → VERDE con 213 pruebas (base 213) y `pdf: el PDF compila (30 páginas, 0 cajas desbordadas, base 0)`.
- Rinde: producto
- Skills: verification-before-completion, revision-adversaria
- Revisión: subagente (un bloqueante aplicado: la columna Cola daba $O(n)$ al acceso por índice que una cola no hace, ahora raya y el costo va al texto; aplicadas tres de redacción: «dos operaciones, una en cada extremo», `pop()` sin argumento, «ya no se comporta como cola»)
- Issues: sin pedidos
- PR: #46
- Siguiente: #6 espera al dueño; la puerta sigue expuesta a avisos en latin-1 hasta que entre #21.

## Loop 34 · META · 2026-12-23
- Qué: `cierre` exige que un commit de la rama lleve `Skill-de-turno: <nombre>`, con la misma forma que lee `rotar`, o que «Skills» diga «sin skill de turno: motivo»; LOOP.md §6 y la skill dicen lo mismo.
- Por qué: la rotación vivía como nota; sin la línea, `rotar` nombra siempre la misma skill.
- Verificación: seis pruebas de `SkillDeTurno` sobre un repo git temporal, vistas fallar sin el cambio (y la de «ya fusionada», con la mutación `if ents:`); `python3 loop/loop.py puerta` → VERDE con 63 pruebas del loop, 213 del libro (base 213) y `pdf: el PDF compila (30 páginas, 0 cajas desbordadas, base 0)`.
- Rinde: loop (una guarda; el libro no cambia)
- Skills: verification-before-completion, revision-adversaria; de turno python-patterns (la regla quedó en una función pura y la orden solo la llama)
- Revisión: subagente (listo con reservas; aplicados: la forma aceptada no era la de `rotar`, faltaba la prueba de la rama ya fusionada, la plantilla sin llenar pasaba; anotado: una línea heredada de otra rama sin fusionar también cuenta)
- Issues: sin pedidos
- PR: #49
- Siguiente: el paso `loop` de la puerta tarda unos 19 s, casi todo git en repos temporales; correr los pasos en paralelo la acortaría.

## Loop 35 · CONTENIDO · 2026-12-23
- Qué: «Mezcla» pasa de tres líneas a una explicación: cómo se juntan dos listas ordenadas, la recursión y su caso base, una vista por niveles de `[5, 1, 4, 2]`, el costo por niveles, la memoria y por qué `<=` la hace estable.
- Por qué: era la única de los tres ordenamientos sin explicación, y «Contar inversiones al mezclar» se apoya en ella.
- Verificación: comparaciones y profundidad contadas al ejecutar `mezcla.py` (5 y 4 comparaciones; 11 llamadas pendientes con 1000 elementos) y la recurrencia del peor caso (18 951 425 con un millón, bajo los 20 millones que dice el texto); `python3 loop/loop.py puerta` → VERDE con 213 pruebas (base 213) y `pdf: el PDF compila (31 páginas, 0 cajas desbordadas, base 0)`.
- Rinde: producto
- Skills: verification-before-completion, revision-adversaria; de turno writing-shape (recursión y caso base se explican antes del costo, que se apoya en ellos)
- Revisión: subagente (listo con reservas; aplicados los cuatro: el programa no parte «hasta el fondo» antes de mezclar, un nivel suma a lo más n, la cifra del millón salía sin origen, las mitades también se copian)
- Issues: sin pedidos
- PR: #50

## Loop 36 · EJEMPLOS · 2026-12-23
- Qué: «Listas enlazadas» en estructuras lineales, con `book/code/python/enlazada.py`: nodos y cabeza, qué se gana y qué se pierde frente a la `list`, insertar después de un nodo e invertir sin crear nodos; 16 pruebas en `test_enlazada.py`.
- Por qué: tema sin ejemplo: el capítulo tenía arreglo, pila y cola, pero no la lista enlazada.
- Verificación: las pruebas vistas fallar sin el módulo; siete mutaciones, seis atrapadas y una equivalente (`while nodo`); comparación al azar contra `collections.deque`; `python3 loop/loop.py puerta` → VERDE con 229 pruebas (base 229, antes 213) y `pdf: el PDF compila (32 páginas, 0 cajas desbordadas, base 0)`.
- Rinde: producto
- Skills: test-driven-development, verification-before-completion, revision-adversaria; de turno python-testing (nombres en los casos, `match` en el error y el caso de reusarla vacía)
- Revisión: subagente (listo con reservas; aplicados: faltaba que el final cuesta O(n) y que sacar del medio pide el anterior, «grafos» sobraba, la cabeza vacía, una prueba para el costo de insertar; anotado: el listado se parte dentro de `__iter__` entre dos páginas)
- Issues: sin pedidos
- PR: #51
- Siguiente: los listados largos se parten en cualquier línea al cambiar de página (FORMATO).

## Loop 37 · CORRECCION · 2026-12-23
- Qué: el párrafo del punto y coma automático de JavaScript da la regla (dos líneas que pueden seguir una de otra se leen como una), suma `/`, `+`, `-` y la plantilla de texto a `(` y `[`, muestra un caso que falla y explica el contrario, `return` con el valor en la línea de abajo.
- Por qué: nombraba `(` y `[` como si fueran los únicos casos, y decía que escribir siempre el punto y coma lo arregla todo.
- Verificación: cada caso ejecutado con Node 22 (`1(2)` → TypeError; `return` y `42;` abajo → undefined; con un objeto de dos propiedades → SyntaxError); fuente: ECMA-262, «Automatic Semicolon Insertion»; `python3 loop/loop.py puerta` → VERDE con 229 pruebas (base 229) y `pdf: el PDF compila (32 páginas, 0 cajas desbordadas, base 0)`.
- Rinde: producto
- Skills: source-driven-development, verification-before-completion, revision-adversaria; de turno plain-language (la regla antes que los casos, una idea por frase)
- Revisión: subagente (listo con reservas; aplicados los cinco: con un objeto abajo no da undefined sino SyntaxError, «suelto» dejaba fuera las expresiones regulares, `return` no es el único, `undefined` sin definir, «las» sin antecedente)
- Issues: sin pedidos
- PR: #52
- Siguiente: «Un ejemplo: buscar en una lista» dice que sin orden «no queda más que la lineal»; un `set` o un `dict` busca en $O(1)$ en promedio.

## Loop 38 · FORMATO · 2026-12-23
- Qué: un listado ya no empieza al pie de la página con su título solo o con una línea: pide siete renglones (`needspace`) y, si no quedan, empieza en la siguiente; justo después de un título de sección no lo pide. El README nombra los paquetes que faltaban (`accsupp`, `needspace`, `etoolbox`).
- Por qué: en el PDF, el título del arreglo dinámico cerraba la página 17 con todo su código en la 18, y el de la mezcla dejaba una línea.
- Verificación: el PDF antes y después con `pdftotext`; un barrido de 43 alturas con una sección o un texto antes del listado (0 secciones solas, 0 títulos casi solos); la prueba nueva vista fallar sin el cambio; `python3 loop/loop.py puerta` → VERDE con 230 pruebas (base 230) y `pdf: el PDF compila (34 páginas, 0 cajas desbordadas, base 0)` (antes, 229 pruebas y 33 páginas).
- Rinde: producto
- Skills: verification-before-completion, revision-adversaria; de turno code-simplification (un solo comando con nombre para los dos tipos de listado)
- Revisión: subagente (listo con reservas; aplicados: tras un `\section` el corte dejaba solo al título de la sección, el umbral era mayor que lo que decía el comentario, los paquetes en el README; anotado: la prueba mira el texto del preámbulo y no el PDF)
- Issues: sin pedidos
- PR: #53
- Siguiente: en el índice de listados, el título largo de «Tipos de datos» llega hasta el número de página. La entrada anterior dice 32 páginas y el PDF final de esa iteración tenía 33.

## Loop 39 · CONTENIDO · 2026-12-23
- Qué: sección «Tablas de Dispersión»: la casilla calculada, los choques, el factor de carga y el costo promedio, el peor caso (claves con patrón o a propósito) y para qué sirve, con `book/code/python/dispersion.py` (tabla con encadenamiento que crece y «dos números que suman») y 13 pruebas. La búsqueda lineal deja de ser la única salida sin orden, y «hashables» enlaza con la sección.
- Por qué: el libro usaba `dict` y `set` sin decir por qué son rápidos ni qué es ser hashable.
- Verificación: nueve mutaciones atrapadas; al azar contra `dict` y contra fuerza bruta; `hash(3)`, `hash(20) % 8`, `hash(11) % 8` y `hash("a")` en dos ejecuciones; `python3 loop/loop.py puerta` → VERDE con 243 pruebas (base 243) y `pdf: el PDF compila (36 páginas, 0 cajas desbordadas, base 0)` (base anterior, 230).
- Rinde: producto
- Skills: test-driven-development, verification-before-completion, revision-adversaria; de turno writing-shape (cada bloque se apoya en el anterior; el factor de carga se nombra cuando hace falta)
- Revisión: subagente (listo con reservas; aplicados los cinco: un comentario decía que toda clave cambia de casilla al crecer, el momento de crecer no tenía prueba, las claves con patrón, el enlace con «hashables», una frase ambigua)
- Issues: sin pedidos
- PR: #54
- Siguiente: árboles y grafos no están en el libro; Python no tiene sección de funciones, clases ni excepciones.

## Loop 40 · EJEMPLOS · 2026-12-23
- Qué: «Buscar una frontera», con `book/code/python/frontera.py`: el primer «sí» de una pregunta sobre datos ordenados, y de ahí dónde empieza un repetido, cuántas veces está y la raíz entera; presenta el invariante de un ciclo. 11 pruebas.
- Por qué: la búsqueda binaria del libro da «alguna» posición de un repetido, y el tema no tenía ejemplo.
- Verificación: vistas fallar sin el módulo; siete mutaciones atrapadas; contra `bisect_left`, `count` y `math.isqrt`; las preguntas contadas (a lo más ⌊log₂ n⌋ + 1; 40 para la raíz de 10¹²); `python3 loop/loop.py puerta` → VERDE con 254 pruebas (base 254) y `pdf: el PDF compila (37 páginas, 0 cajas desbordadas, base 0)` (base anterior, 243).
- Rinde: producto
- Skills: test-driven-development, verification-before-completion, revision-adversaria; de turno source-driven-development (lo dicho de `bisect` sale de su documentación en Python 3.13)
- Revisión: subagente (listo con reservas; aplicados los cuatro: `bisect_right` da la posición siguiente a la última, qué pasa si no está, cómo parte el ciclo, un `n + 2` sin motivo)
- Issues: sin pedidos
- PR: #55

## Loop 41 · CORRECCION · 2026-12-23
- Qué: `contar_vocales`, el ejemplo de `for` del capítulo de Python, cuenta también la «ü».
- Por qué: `contar_vocales("pingüino")` daba 3; la lista tenía las tildes y no la diéresis.
- Verificación: dos casos nuevos vistos fallar sin el arreglo; las demás funciones de los ejemplos probadas una por una con bordes (vacío, repetidos, iteradores, negativos, anidados) sin otra falla; `python3 loop/loop.py puerta` → VERDE con 256 pruebas (base 256) y `pdf: el PDF compila (37 páginas, 0 cajas desbordadas, base 0)` (base anterior, 254).
- Rinde: producto
- Skills: verification-before-completion, revision-adversaria; de turno cazar-bugs (recorrer función por función encontró esta)
- Revisión: subagente (no encontró cómo romperlo; anotado: el commit dice que es el primer `for` sobre un texto del libro y el de `pila.py` sale antes)
- Issues: sin pedidos
- PR: #56

## Loop 42 · META · 2026-12-23
- Qué: el paso `loop` de la puerta reparte sus pruebas por clase en hasta cuatro procesos; cada uno carga el conjunto entero con el cargador de unittest y corre su parte, y el paso exige que entre todas corran todas.
- Por qué: era casi todo el tiempo de la puerta (unos 20 s esperando a git en repos temporales), que corre al menos dos veces por iteración.
- Verificación: 70 pruebas en unos 10 s contra 22 a 25 s en un solo proceso (4 núcleos, alternando las dos formas); siete pruebas de `PasoLoop` con archivos de juguete (subclase, asíncrona, dentro de un `if`, `load_tests`, generada, sin importar, una parte que no corre); `python3 loop/loop.py puerta` → VERDE con 256 pruebas (base 256) y `pdf: el PDF compila (37 páginas, 0 cajas desbordadas, base 0)`.
- Rinde: loop (la puerta tarda la mitad; el libro no cambia)
- Skills: test-driven-development, verification-before-completion, revision-adversaria; de turno validate-data (medir alternando las dos formas con las mismas pruebas)
- Revisión: subagente (tres ciclos: las dos primeras lo frenaron porque una subclase, una clase generada o un `load_tests` podían no correr y salir verdes; la tercera, listo con reservas, aplicada: una prueba que imprime sin salto final daba rojo)
- Issues: sin pedidos
- PR: #57

## Loop 43 · CONTENIDO · 2026-12-23
- Qué: sección «Funciones» en el capítulo de Python, con `book/code/python/funciones.py`: argumentos por posición y por nombre, valor por omisión y su trampa con una lista, `*`, dónde vive cada nombre, funciones como valores y clausuras. 9 pruebas.
- Por qué: el capítulo decía de las funciones solo cómo se definen.
- Verificación: vistas fallar sin el módulo; cinco mutaciones atrapadas; `python3 loop/loop.py puerta` → VERDE con 265 pruebas (base 265) y `pdf: el PDF compila (39 páginas, 0 cajas desbordadas, base 0)` (base anterior, 256).
- Rinde: producto
- Skills: test-driven-development, verification-before-completion, revision-adversaria; de turno python-patterns (su lista de antipatrones puso al centro la lista por omisión, la mala y la buena lado a lado)
- Revisión: subagente (listo con reservas; aplicados los seis: «local» decía que muere con la llamada y la clausura lo desmiente, la función dentro de otra, la f-string y la comprensión sin explicar, dos docstrings)
- Issues: sin pedidos
- PR: #58
- Siguiente: el capítulo de Python no tiene clases, excepciones ni comprensiones.

## Loop 44 · EJEMPLOS · 2026-12-23
- Qué: sección «Grafos» (`sec:grafos`) con `grafos.py`: lista de adyacencia, recorrido en anchura con el camino más corto, recorrido en profundidad y costo, sobre un metro chico inventado.
- Por qué: «Colas» nombraba el recorrido en anchura de un grafo y el libro no decía qué es un grafo.
- Verificación: 8 pruebas nuevas, vistas fallar sin el módulo; comparan con una relajación lenta y con un DFS recursivo; `python3 loop/loop.py puerta` → VERDE con 273 pruebas (base 273) y `pdf: el PDF compila (41 páginas, 0 cajas desbordadas, base 0)` (base anterior, 265).
- Rinde: producto
- Skills: revision-adversaria; de turno code-simplification (DFS usaba un dict como conjunto y como orden a la vez: ahora son dos nombres)
- Revisión: subagente (listo con reservas; aplicado: en profundidad se marca al salir de la pila, no al entrar, y el costo es sobre los nodos alcanzables; anotado: un origen que no existe no se trata aparte)
- Issues: sin pedidos
- PR: #59
- Siguiente: CORRECCION con una auditoría del texto: 10 errores, 5 de ellos de gravedad media

## Loop 45 · CORRECCION · 2026-12-23
- Qué: seis afirmaciones corregidas: la `list` guarda referencias contiguas y no los elementos; la suma de copias con n potencia de 2; por qué la burbuja mira uno menos; qué cambia al contar inversiones; `"3" * 4` en Python; el objeto bajo un `return`.
- Por qué: una auditoría del texto completo contra el código y contra lo que hacen Python 3.13 y Node 22 encontró que no eran ciertas o no calzaban con el listado.
- Verificación: cada frase ejecutada (copias de `ArregloDinamico`: 3 con n = 4 y 7 con n = 5; `{a: 1}` bajo `return` da `undefined` y `{a: 1, b: 2}` un SyntaxError); `python3 loop/loop.py puerta` → VERDE con 273 pruebas (base 273) y `pdf: el PDF compila (41 páginas, 0 cajas desbordadas, base 0)` (base anterior, 273).
- Rinde: producto
- Skills: revision-adversaria; de turno data-visualization, saltada (arreglo de texto; se guarda para una figura); en su lugar plain-language (una idea por frase y el ejemplo al lado de la fórmula)
- Revisión: subagente (listo con reservas; aplicados los tres menores: suma sin ambigüedad, el caso silencioso del `return` y el docstring de `arreglo.py`)
- Issues: sin pedidos
- PR: #60
- Siguiente: hay términos usados sin explicar: DOM y selector, `this`, NP-completo, `yield` y las clases de los listados

## Loop 46 · FORMATO · 2026-12-23
- Qué: las dos primeras figuras del libro (TikZ): la mezcla nivel por nivel, que reemplaza una tabla de texto, y el metro de «Grafos» ordenado por capas; estilo común en el preámbulo y vuelve `\listoffigures`.
- Por qué: partir y juntar una lista, y las capas de un recorrido en anchura, se ven mejor de lo que se cuentan; el índice de figuras esperaba la primera desde el issue #9.
- Verificación: PDF mirado en las páginas de las figuras; dos pruebas nuevas comparan las figuras con los datos (el metro con `METRO` y sus distancias), vistas fallar al cambiar un tramo, un rótulo y una mitad; `python3 loop/loop.py puerta` → VERDE con 275 pruebas (base 275) y `pdf: el PDF compila (43 páginas, 0 cajas desbordadas, base 0)` (base anterior, 273).
- Rinde: producto
- Skills: revision-adversaria; de turno validate-data (una figura a mano se desactualiza en silencio: se compara con los datos del código); data-visualization (nada depende del color, rótulos escritos en el dibujo)
- Revisión: subagente (listo con reservas; aplicados los cuatro menores: pies exactos, línea base de los rótulos y prueba también para la mezcla)
- Issues: sin pedidos
- PR: #61
- Siguiente: el título largo de «Tipos de datos» llega hasta el número de página en el índice de listados

## Loop 47 · CONTENIDO · 2026-12-23
- Qué: sección «Clases y Objetos» (`sec:clases`) en el capítulo de Python, con `cuenta.py`: atributos, métodos y `self`; métodos especiales, con `__iter__` y `yield`; herencia y cuándo no heredar.
- Por qué: cinco listados definían clases y ninguna parte del libro decía qué son `class`, `self` ni `__init__`.
- Verificación: 14 pruebas nuevas y diez cambios a propósito en el código que las hacen fallar; `python3 loop/loop.py puerta` → VERDE con 289 pruebas (base 289) y `pdf: el PDF compila (45 páginas, 0 cajas desbordadas, base 0)` (base anterior, 275).
- Rinde: producto
- Skills: revision-adversaria; de turno living-docs-governance (cada concepto en un solo lugar y enlazado: «Listas» apunta a la sección en vez de repetir qué es `self`)
- Revisión: subagente, dos vueltas. La primera vetó: la subclase heredaba un `__eq__` y un `__repr__` que ignoraban el crédito, y faltaba `yield`, que usa `enlazada.py`. La segunda, listo con reservas; aplicadas las cuatro.
- Issues: sin pedidos
- PR: #62
- Siguiente: excepciones y `with`, comprensiones y módulos no tienen sección en Python

## Loop 48 · EJEMPLOS · 2026-12-23
- Qué: sección «Programación Dinámica» (`sec:dinamica`) con `fibonacci.py` y `dinamica.py`: memoización contada en llamadas, pagar con pocas monedas y la suma exacta anotando sumas.
- Por qué: el libro decía que para la suma exacta «con números pequeños hay métodos mejores» y no mostraba ninguno.
- Verificación: 14 pruebas nuevas contra fuerza bruta y contra `suma_exacta`, con las cifras del texto fijadas (2 692 537 y 59 llamadas); seis cambios a propósito las hacen fallar; `python3 loop/loop.py puerta` → VERDE con 303 pruebas (base 303) y `pdf: el PDF compila (47 páginas, 0 cajas desbordadas, base 0)` (base anterior, 289).
- Rinde: producto
- Skills: revision-adversaria; de turno writing-shape (cada parte abre con el problema antes del nombre de la técnica)
- Revisión: subagente (listo con reservas; aplicadas las cinco: `functools.cache` no acepta la lista del listado, prueba del corte por el objetivo, docstring, montos que no se pueden pagar y el límite de llamadas)
- Issues: sin pedidos
- PR: #63
- Siguiente: los ejemplos de JavaScript siguen sin archivo ni prueba

## Loop 49 · CORRECCION · 2026-12-23
- Qué: términos que el libro usaba sin decir qué son: DOM, HTML y selector; `this`, con un listado; NP-completo; bytecode, máquina virtual y multiparadigma.
- Por qué: lo anotó la auditoría del loop 45; la convención del libro promete explicar cada término la primera vez.
- Verificación: `this` ejecutado en Node 22 en un método, suelto, en una flecha y en una función de retorno; el listado nuevo da 700; `python3 loop/loop.py puerta` → VERDE con 303 pruebas (base 303) y `pdf: el PDF compila (47 páginas, 0 cajas desbordadas, base 0)` (base anterior, 303).
- Rinde: producto
- Skills: revision-adversaria; de turno create-viz, saltada (son definiciones, sin un dato que graficar); en su lugar source-driven-development (cada definición contra MDN y el glosario de Python)
- Revisión: subagente (listo con reservas; aplicadas las cuatro: el `this` que se pierde al llamar suelta la función, `class` de HTML contra clase de Python, portabilidad de un `.py` y qué se comprueba en NP-completo)
- Issues: sin pedidos
- PR: #64
- Siguiente: comprobar con `node` los listados de JavaScript en la puerta (META), para que tengan archivo y prueba como los de Python

## Loop 50 · META · 2026-12-23
- Qué: la puerta ejecuta con `node` todos los listados de JavaScript del libro (`tests/test_javascript.py`) y compara lo que escriben con sus comentarios; sin `node` sale 3.
- Por qué: los listados de Python tenían prueba y los de JavaScript no: un error ahí no lo veía nadie.
- Verificación: `SinNode` falla sin el cambio; más de diez listados rotos a propósito en rojo; `python3 loop/loop.py puerta` → VERDE con 321 pruebas (base 321) y `pdf: el PDF compila (47 páginas, 0 cajas desbordadas, base 0)` (base anterior, 303).
- Rinde: loop
- Skills: revision-adversaria; de turno plain-language (cada rojo dice qué falta y dónde anotarlo)
- Revisión: subagente, cuatro vueltas. Las tres primeras vetaron: listados que no se ejecutaban, el `%` de JavaScript leído como comentario de TeX, y salidas con comas en rojo. Al tercer veto se preguntó al dueño, que pidió corregir y revisar una vez más; la cuarta, listo con reservas (aplicadas: mensajes, salida de error y color; anotado: un comentario en una línea sin `console.log` no se comprueba)
- Issues: sin pedidos
- PR: #65
- Siguiente: el capítulo de JavaScript no explica promesas ni objetos, y ahora sus ejemplos se prueban

## Loop 51 · CONTENIDO · 2026-12-23
- Qué: sección «Errores y Excepciones» (`sec:excepciones`) en el capítulo de Python, con `excepciones.py`: cómo viaja un error, atrapar solo lo que se sabe arreglar, lanzar uno propio y `with`.
- Por qué: los listados lanzan `ValueError` e `IndexError` desde el primer capítulo y el libro no decía qué pasa después.
- Verificación: 19 pruebas nuevas y siete cambios a propósito en el código que las hacen fallar; el *traceback* con `from` y el `return` dentro de `with`, ejecutados en Python 3.13; `python3 loop/loop.py puerta` → VERDE con 340 pruebas (base 340) y `pdf: el PDF compila (50 páginas, 0 cajas desbordadas, base 0)` (base anterior, 321).
- Rinde: producto
- Skills: revision-adversaria; de turno validate-data (el ejemplo decide qué dato no sirve antes de promediar: textos, notas fuera de escala y nan)
- Revisión: subagente (listo con reservas; aplicadas: `finally` probado con un error sin atrapar, el −1 de las búsquedas, `as error`, qué agrega `from` y la línea en blanco)
- Issues: sin pedidos
- PR: #66
- Siguiente: comprensiones, generadores y módulos no tienen sección en Python

## Loop 52 · EJEMPLOS · 2026-12-23
- Qué: sección «Promesas y async» (`sec:promesas`) en el capítulo de JavaScript, con tres listados que la puerta ejecuta: `await` no detiene el programa, un error dentro de `async`, y dos esperas con `Promise.all`.
- Por qué: el capítulo explicaba el bucle de eventos y las funciones de retorno y se detenía ahí.
- Verificación: la prueba mide los tiempos (seguidas, 180 ms; juntas, 100) y falla si se esperan una tras otra; doce corridas a la vez sin fallos; `python3 loop/loop.py puerta` → VERDE con 344 pruebas (base 344) y `pdf: el PDF compila (52 páginas, 0 cajas desbordadas, base 0)` (base anterior, 340).
- Rinde: producto
- Skills: revision-adversaria; de turno cazar-bugs (buscó lo que falla solo a veces: los tiempos se prueban con corridas simultáneas y márgenes amplios)
- Revisión: subagente (listo con reservas; aplicadas las cinco: la prueba no distinguía juntas de seguidas, qué es `new Promise`, qué trabajo termina en el `await`, el rechazo sin atrapar y que `catch` atrapa todo)
- Issues: sin pedidos
- PR: #67
- Siguiente: JavaScript no explica cómo se escribe un objeto ni `map` y `filter`

## Loop 53 · CORRECCION · 2026-12-23
- Qué: ocho puntos de una segunda auditoría: remisiones que faltaban (`lambda`, valores por omisión, comprensiones, `yield`, objetos de JavaScript), un docstring que se leía al revés y tres explicaciones repetidas.
- Por qué: el libro creció mucho en pocos días; la auditoría no encontró afirmaciones falsas, sí sintaxis usada antes de explicarse sin decir dónde.
- Verificación: `leer_notas` con líneas en blanco y el objeto bajo `return`, ejecutados; `python3 loop/loop.py puerta` → VERDE con 344 pruebas (base 344) y `pdf: el PDF compila (52 páginas, 0 cajas desbordadas, base 0)` (base anterior, 344).
- Rinde: producto
- Skills: revision-adversaria; de turno data-visualization, saltada (es texto; se usó en las figuras del loop 46); en su lugar writing-shape (cada término con su remisión antes del primer listado que lo usa)
- Revisión: subagente (listo con reservas; aplicadas las tres: las comprensiones con `if` y dos `for` ahora sí están explicadas donde apunta la remisión)
- Issues: sin pedidos
- PR: #68
- Siguiente: árboles y montículos no están en el libro

## Loop 54 · FORMATO · 2026-12-23
- Qué: los listados que cambian de página se parten en las líneas en blanco del código (mejor tras dos que tras una, y no dentro de un docstring), las primeras ocho líneas van con su título, y las páginas pueden quedar cortas (`\raggedbottom` con estiramiento en `\topskip`).
- Por qué: de los 14 listados partidos, 11 quedaban a mitad de una función. Ahora son 9 y todos caen antes de un `def` o del `if __name__`.
- Verificación: se miraron todas las páginas del PDF antes y después; mismo texto; una función de 150 líneas se parte sin salirse; `python3 loop/loop.py puerta` → VERDE con 345 pruebas (base 345) y `pdf: el PDF compila (53 páginas, 0 cajas desbordadas, base 0)` (base anterior, 344).
- Rinde: producto
- Skills: revision-adversaria; de turno python-patterns (la prueba compila un ejemplo mínimo en una carpeta temporal y compara cada línea con su penalización)
- Revisión: subagente (la primera, no: partía un listado que cabía y la prueba solo miraba texto; la segunda, listo con reservas: dos roturas que la prueba no veía, ya cubiertas)
- Issues: sin pedidos
- PR: #69
- Siguiente: árboles de búsqueda (el capítulo pasa de tablas de dispersión a grafos sin ellos); el título largo de «Tipos de datos» llega hasta el número de página en el índice de listados

## Loop 55 · CONTENIDO · 2026-12-23
- Qué: sección «Árboles de Búsqueda»: qué son, buscar, insertar, recorrer en orden y por rango, los tres casos de borrar, el costo según la altura, los equilibrados (la idea), figura, tabla comparativa y `arbol.py` con pruebas.
- Por qué: el capítulo pasaba de las tablas de dispersión, que no guardan orden, a los grafos.
- Verificación: el código contra un `set` con operaciones al azar; la figura contra el árbol que arma el código; las alturas medidas (unos 21 con mil datos al azar); `python3 loop/loop.py puerta` → VERDE con 354 pruebas (base 354) y `pdf: el PDF compila (58 páginas, 0 cajas desbordadas, base 0)` (base anterior, 345).
- Rinde: producto
- Skills: revision-adversaria; de turno plain-language (cada término se define con una frase corta antes de usarlo y los tres casos de borrar van en una lista con el ejemplo de la figura)
- Revisión: subagente (la primera, no: la prueba de la figura no leía los rótulos y «arista» salía antes de definirse; la segunda, listo con reservas, aplicadas)
- Issues: sin pedidos
- PR: #70
- Siguiente: Dijkstra (el capítulo dice que el recorrido en anchura no alcanza con largos distintos y ahí termina); generadores y módulos en Python

## Loop 56 · EJEMPLOS · 2026-12-23
- Qué: Dijkstra: `dijkstra.py`, el paso a paso, por qué cerrar es seguro, `heapq` como cola de prioridad, el costo y una figura con el camino más corto marcado.
- Por qué: el capítulo decía que el recorrido en anchura no alcanza con largos distintos y ahí terminaba.
- Verificación: contra Bellman-Ford en 200 grafos al azar y contra el recorrido en anchura con largos 1; la figura contra el ejemplo y el camino que da el código; `python3 loop/loop.py puerta` → VERDE con 360 pruebas (base 360) y `pdf: el PDF compila (60 páginas, 0 cajas desbordadas, base 0)` (base anterior, 354).
- Rinde: producto
- Skills: revision-adversaria; de turno create-viz (la figura destaca el camino más corto con el grosor y no solo con color, y la leyenda dice el resultado)
- Revisión: subagente (listo con reservas: «pendiente» sin definir, un caso que faltaba en el argumento y los empates de `heapq`, aplicadas)
- Issues: sin pedidos
- PR: #71
- Siguiente: montículos (`heapq` se usa sin contar cómo funciona por dentro); objetos, `map` y `filter` en JavaScript

## Loop 57 · CORRECCION · 2026-12-23
- Qué: al día lo que quedó atrasado al sumar árboles, figuras, Dijkstra y la prueba que compila: el recorrido en anchura da el camino con menos aristas (título, listado y nombre de la función), remisiones a los árboles desde cuatro lugares, y los dos README (qué necesita TeX, cómo agregar una figura con su prueba, dónde se parte un listado).
- Por qué: «el camino más corto» ya no era cierto con Dijkstra en el libro, y el README decía que ninguna prueba del `.tex` necesita TeX.
- Verificación: se buscaron en el libro y los README las menciones de árboles, grafos, «más corto» y «sin TeX»; `python3 loop/loop.py puerta` → VERDE con 360 pruebas (base 360) y `pdf: el PDF compila (60 páginas, 0 cajas desbordadas, base 0)` (base anterior, 360).
- Rinde: producto
- Skills: revision-adversaria; de turno living-docs-governance (buscar qué frases dejaron de ser ciertas tras los últimos cambios y documentar lo que solo estaba en el código)
- Revisión: subagente (listo con reservas: la frase de la tabla era falsa y el nombre de la función quedaba atrás, aplicadas)
- Issues: sin pedidos
- PR: #72
- Siguiente: montículos; objetos, `map` y `filter` en JavaScript

## Loop 58 · META · 2026-12-23
- Qué: `tests/test_figuras.py`: un solo lector para las figuras (rótulos, lugares, notas, líneas, estilos y leyenda), que rechaza lo que no sabe leer; cada figura se declara con `@ilustra` y se rompe a propósito de ocho o nueve formas. Toda figura y tabla tiene que nombrarse en el texto: dos tablas no lo estaban.
- Por qué: cada figura traía su propia prueba, y las revisiones de los loops 55 y 56 encontraron cosas que no miraban.
- Verificación: las roturas encontraron dos comprobaciones flojas al escribirlas; la página de la mezcla se ve igual; `python3 loop/loop.py puerta` → VERDE con 397 pruebas (base 397) y `pdf: el PDF compila (60 páginas, 0 cajas desbordadas, base 0)` (base anterior, 360).
- Rinde: loop
- Skills: revision-adversaria; de turno python-testing (roturas parametrizadas por figura, con nombre en cada caso)
- Revisión: subagente (la primera, no: se perdía el nodo sin nombre y no se veían notas ni estilos; la segunda, listo con reservas, aplicadas las que un descuido podría causar)
- Issues: sin pedidos
- PR: #73
- Siguiente: montículos; objetos, `map` y `filter` en JavaScript

## Loop 59 · CONTENIDO · 2026-12-23
- Qué: sección «Montículos»: cola de prioridad, el árbol guardado en una lista (con figura), poner y sacar, armarlo en O(n), heapsort y los k mayores, con `monticulo.py` y sus pruebas; Dijkstra remite ahí.
- Por qué: Dijkstra usaba `heapq` sin que el libro contara cómo funciona.
- Verificación: contra `heapq` y `sorted` con operaciones al azar; las comparaciones contadas contra los costos que dice el texto; la figura contra el código; `python3 loop/loop.py puerta` → VERDE con 416 pruebas (base 416) y `pdf: el PDF compila (63 páginas, 0 cajas desbordadas, base 0)` (base anterior, 397).
- Rinde: producto
- Skills: revision-adversaria; de turno writing-shape (la sección parte por el problema y cada operación se cuenta sobre la misma figura)
- Revisión: subagente (listo con reservas: la traza de sacar no decía de dónde parte y la cota se afirmaba sin razón, aplicadas)
- Issues: sin pedidos
- PR: #74
- Siguiente: generadores y módulos en Python; cota inferior de ordenar comparando

## Loop 60 · EJEMPLOS · 2026-12-23
- Qué: sección «Objetos y arreglos» en JavaScript, con cuatro listados que se ejecutan: propiedades y `undefined`, copiar con `...`, `map`, `filter` y `reduce`, y las trampas de `sort`.
- Por qué: el capítulo usaba objetos y arreglos sin explicarlos.
- Verificación: los listados corren con Node y escriben lo que dicen sus comentarios; `python3 loop/loop.py puerta` → VERDE con 420 pruebas (base 420) y `pdf: el PDF compila (64 páginas, 0 cajas desbordadas, base 0)` (base anterior, 416).
- Rinde: producto
- Skills: revision-adversaria; de turno code-simplification (los listados usan datos que se siguen de memoria, una idea cada uno, y sin variables que no aporten)
- Revisión: subagente (listo con reservas: `reduce` quedaba como comprensión y la copia de un arreglo no se explicaba, aplicadas)
- Issues: sin pedidos
- PR: #75
- Siguiente: el índice de listados: un título llega al número de página y dos se parten; generadores y módulos en Python

## Loop 61 · CORRECCION · 2026-12-23

- Qué: en los índices, un título largo ya no llega hasta su número de página: los puntos ocupan al menos 1.5em, y si no caben, el título pasa a dos líneas sin estirarse ni cortar palabras. Dos títulos de listado son más cortos.
- Por qué: «Tipos de datos: …, quitar repetidos 49» se leía pegado en el índice de listados; LaTeX deja que los puntos midan 0.
- Verificación: se buscaron antes errores en los ejemplos de Python y en la ortografía del texto, sin encontrar. La prueba nueva compila un título que cabe justo y falla con cada una de las 4 formas de romper el arreglo; 0 cajas desbordadas; `python3 loop/loop.py puerta` → VERDE con 421 pruebas (base 421) y `pdf: el PDF compila (64 páginas, 0 cajas desbordadas, base 0)` (base anterior, 420).
- Rinde: producto
- Skills: revision-adversaria; de turno cazar-bugs (ir a la causa en `\@dottedtocline` en vez de acortar el título que se veía mal)
- Revisión: subagente (listo con reservas; encontró que algunos títulos se desbordaban en vez de partirse y que la prueba no lo veía: corregido con el margen elástico, y la prueba usa ese título)
- Issues: sin pedidos
- PR: #76
- Siguiente: FORMATO, `yield` y las otras palabras de Python que los listados no resaltan.

## Loop 62 · FORMATO · 2026-12-23

- Qué: los listados de Python resaltan las palabras de Python 3: `None`, `True`, `False`, `as`, `with`, `yield` y `nonlocal` salían sin color. Las que ya no son de Python (`file`, `long`) quedan como nombres cualquiera.
- Por qué: el Python que trae `listings` es el 2, y el libro usa esas palabras 51 veces.
- Verificación: el revisor comparó letra por letra el color de todo el PDF: solo cambian esas palabras. Dos pruebas compilan un listado y leen el color de cada palabra; `python3 loop/loop.py puerta` → VERDE con 423 pruebas (base 423) y `pdf: el PDF compila (64 páginas, 0 cajas desbordadas, base 0)` (base anterior, 421).
- Rinde: producto
- Skills: revision-adversaria; de turno source-driven-development, de la reserva (las listas salen de `keyword` y `builtins`, no de memoria); plain-language saltada (el cambio no es de texto)
- Revisión: subagente (dos veces: el primero lo vetó: los docstrings habían pasado a color de cadena; el segundo, listo con reservas: la prueba no veía palabras de Python 2 de más, corregido). Queda un límite de `listings`: en un nombre con tilde, como `días`, pintaría «as»; el código del libro no usa tildes en los nombres.
- Issues: sin pedidos
- PR: #77
- Siguiente: CONTENIDO, generadores en Python (`yield` se usa en dos listados y se explica en una frase).

## Loop 63 · CONTENIDO · 2026-12-23

- Qué: sección «Generadores» en el capítulo de Python: `yield`, `next`, `iter`, pasos encadenados sin armar listas, expresiones generadoras, `yield from` y qué cuidar. Ejemplo `generadores.py` con 14 pruebas.
- Por qué: dos listados del libro usan `yield` y se explicaba en una frase.
- Verificación: una prueba mide la memoria con listas y con generadores; el revisor midió 383 MB para la lista de diez millones que el texto llama «cientos de megas» y rompió el código de 8 formas, todas notadas; `python3 loop/loop.py puerta` → VERDE con 437 pruebas (base 437) y `pdf: el PDF compila (67 páginas, 0 cajas desbordadas, base 0)` (base anterior, 423).
- Rinde: producto
- Skills: revision-adversaria; de turno python-patterns, de la reserva (generadores encadenados en vez de listas intermedias); living-docs-governance saltada (no se toca documentación del repo)
- Revisión: subagente (listo con reservas: `iter` se usaba sin explicar y faltaban el caso del `with` cerrado, para qué sirve `lotes` y la referencia a aplanar; todo corregido)
- Issues: sin pedidos
- PR: #78
- Siguiente: módulos y paquetes en Python; cota inferior de ordenar comparando.

## Loop 64 · EJEMPLOS · 2026-12-23

- Qué: subsección «Dos índices que no vuelven atrás» en «Conceptos Básicos»: el par que suma una meta en una lista ordenada, con su tabla, y el tramo más corto que la alcanza (ventana deslizante). Ejemplo `dos_indices.py` con 16 pruebas.
- Por qué: es la forma más común de bajar de $O(n^2)$ a $O(n)$ y el libro no la tenía.
- Verificación: las dos funciones se comparan con probarlo todo en 500 listas al azar, y la prueba de costo falla si un índice retrocede; `python3 loop/loop.py puerta` → VERDE con 453 pruebas (base 453) y `pdf: el PDF compila (69 páginas, 0 cajas desbordadas, base 0)` (base anterior, 437).
- Rinde: producto
- Skills: revision-adversaria; de turno writing-shape (se abre con la pregunta y una tabla del recorrido; la regla y el costo vienen después)
- Revisión: subagente (dos veces: el primero lo vetó porque la prueba de costo movía un solo índice y faltaba por qué se olvida el que sale; el segundo, listo con reservas: ese argumento estaba a medias, corregido)
- Issues: sin pedidos
- PR: #79
- Siguiente: CORRECCION, las pruebas que no notan errores puestos a propósito en los ejemplos (531 cambios, 31 pasan).

## Loop 65 · CORRECCION · 2026-12-23

- Qué: pruebas que notan cuando un ejemplo de Python pierde el costo que afirma: comparaciones de los tres ordenamientos contra las cifras del texto, el corte de la burbuja, el tope exacto de la búsqueda binaria, las copias del arreglo, y los mensajes de pila, cola y montículo vacíos.
- Por qué: se cambió el código de 531 formas, de a una, y 31 pasaban todas las pruebas; unas doce rompían algo que dicen el libro o el ejemplo.
- Verificación: al repetir los cambios quedan 12, todos sin efecto en lo que hace el código. No se encontraron errores en los ejemplos ni en el texto del capítulo de JavaScript, releído entero; `python3 loop/loop.py puerta` → VERDE con 461 pruebas (base 461) y `pdf: el PDF compila (69 páginas, 0 cajas desbordadas, base 0)` (base anterior, 453).
- Rinde: producto
- Skills: revision-adversaria; de turno validate-data (contrastar cada costo afirmado contra una cuenta hecha con el código)
- Revisión: subagente (listo con reservas: la burbuja se probaba solo con el corte en la primera pasada y faltaba contar un acierto en la binaria, agregados; los mensajes de error son de los ejemplos y no una promesa del texto, aclarado)
- Issues: sin pedidos
- PR: #80
- Siguiente: CONTENIDO, la cota inferior de ordenar comparando y el ordenamiento por conteo.

## Loop 66 · META · 2026-12-23

- Qué: `python3 loop/mutar.py <ejemplo>` cambia el código de un ejemplo de a una cosa y muestra qué cambios no notan sus pruebas. `LOOP.md` la nombra en EJEMPLOS; no es parte de la puerta.
- Por qué: en el loop 65 un guion suelto con esta idea encontró doce pruebas que faltaban.
- Verificación: siete pruebas propias; 80 cortes en momentos al azar salieron en 0,1 s y sin dejar procesos ni copias; `python3 loop/loop.py puerta` → VERDE con 461 pruebas (base 461) y `pdf: el PDF compila (69 páginas, 0 cajas desbordadas, base 0)` (base anterior, 461).
- Rinde: loop
- Skills: revision-adversaria; de turno python-testing (la prueba parte de un ejemplo mal probado y pide que lo delate, y que calle cuando se prueba el borde)
- Revisión: subagente (dos veces: el primero lo vetó porque un corte dejaba un pytest huérfano y una prueba pasaba en vacío; el segundo, listo con reservas: a veces el corte tardaba 15 s, corregido). Sin prueba quedan el límite de memoria y el cierre de lo que lance una prueba.
- Issues: sin pedidos
- PR: #81
- Siguiente: CONTENIDO, la cota inferior de ordenar comparando y el ordenamiento por conteo.

## Loop 67 · CONTENIDO · 2026-12-23

- Qué: dos subsecciones en «Algoritmos de Ordenamiento»: por qué ningún algoritmo que solo compare baja de $n \log n$ en el peor caso, demostrado con tres elementos y después con $n$, y el ordenamiento por conteo. Ejemplo `conteo.py` con 11 pruebas.
- Por qué: el libro trataba $n \log n$ como el límite y no decía de dónde sale.
- Verificación: una prueba recorre todos los órdenes de hasta 7 elementos y compara el peor caso de la mezcla con la cota; las cifras con un millón se calculan en otra; `python3 loop/loop.py puerta` → VERDE con 472 pruebas (base 472) y `pdf: el PDF compila (71 páginas, 0 cajas desbordadas, base 0)` (base anterior, 461).
- Rinde: producto
- Skills: revision-adversaria; de turno plain-language, de la reserva (la demostración parte con tres elementos antes de la fórmula); code-simplification saltada (no hay código que simplificar)
- Revisión: subagente (listo con reservas: faltaba «en el peor caso» donde el texto daba las cifras, «mínimo» prometía más que una cota, y una prueba no veía si se comparaban las claves; todo corregido)
- Issues: sin pedidos
- PR: #82
- Siguiente: EJEMPLOS, el orden topológico (el libro dice que el recorrido en profundidad sirve para ordenar tareas y no lo muestra).

## Loop 68 · EJEMPLOS · 2026-12-23

- Qué: subsección «Tareas que dependen de otras: el orden topológico» en «Grafos», con la figura de una malla de cursos, cómo se detecta un ciclo y el primer semestre en que se puede tomar cada curso. Ejemplo `requisitos.py` con 13 pruebas.
- Por qué: el libro decía que un recorrido sirve para ordenar tareas que dependen unas de otras y no lo mostraba.
- Verificación: se compara con todos los órdenes posibles y con `graphlib` en 300 mallas al azar, con y sin ciclos; `loop/mutar.py requisitos`: 14 cambios, 0 sin notar; la figura se revisa contra el código; `python3 loop/loop.py puerta` → VERDE con 495 pruebas (base 495) y `pdf: el PDF compila (73 páginas, 0 cajas desbordadas, base 0)` (base anterior, 472).
- Rinde: producto
- Skills: revision-adversaria; de turno source-driven-development (lo que se dice de `graphlib` sale de su documentación y se prueba)
- Revisión: subagente (listo con reservas: no se explicaba que la malla guarda las flechas al revés que la lista de adyacencia, y `static_order` reclama al recorrerlo; corregido)
- Issues: sin pedidos
- PR: #83
- Siguiente: CORRECCION, lo que las secciones nuevas dejaron suelto: el mismo problema de los dos números que suman, resuelto en dos partes que no se nombran, y la introducción.

## Loop 69 · CORRECCION · 2026-12-23

- Qué: frases que las secciones nuevas dejaron viejas: los algoritmos de ordenamiento ya no son tres, los dos números que suman se resuelven en dos partes que ahora se nombran con cuándo conviene cada una, el montículo dice que comparando no se baja de $n \log n$, y la introducción nombra los generadores.
- Por qué: desde el loop 63 entraron cinco secciones y nadie había releído lo que las rodea.
- Verificación: el revisor comparó las dos soluciones de los números que suman en 20 000 listas; `loop/mutar.py` sobre nueve ejemplos, 166 cambios, 2 sin notar y sin efecto; `python3 loop/loop.py puerta` → VERDE con 495 pruebas (base 495) y `pdf: el PDF compila (73 páginas, 0 cajas desbordadas, base 0)` (base anterior, 495).
- Rinde: producto
- Skills: revision-adversaria; de turno cazar-bugs (buscar qué dejó desactualizado cada sección agregada)
- Revisión: subagente (listo con reservas: quedaba otra frase con «los tres» y faltaba decir qué pide el conteo; corregido)
- Issues: sin pedidos
- PR: #84
- Siguiente: CONTENIDO, módulos y paquetes en Python.

## Loop 70 · FORMATO · 2026-12-23

- Qué: figura con el árbol de decisión que ordena tres elementos, en la demostración de la cota inferior. El lector de figuras entiende nodos sin caja.
- Por qué: la demostración hablaba de series de respuestas sin mostrar ninguna.
- Verificación: la prueba contesta las preguntas de la figura con los seis órdenes de llegada y mira a qué final llega; el revisor cambió preguntas, respuestas y finales, y todas las roturas de contenido fallan; `python3 loop/loop.py puerta` → VERDE con 512 pruebas (base 512) y `pdf: el PDF compila (73 páginas, 0 cajas desbordadas, base 0)` (base anterior, 495).
- Rinde: producto
- Skills: revision-adversaria; de turno create-viz, de la reserva (la forma del dibujo es el argumento: el sí siempre a la izquierda y los finales sin caja); writing-shape saltada (el cambio es un dibujo)
- Revisión: subagente (listo con reservas: el lector aceptaba nodos sin caja en cualquier figura y no veía ramas cruzadas; corregido, con una rotura más para todas las figuras)
- Issues: sin pedidos
- PR: #85
- Siguiente: CONTENIDO, módulos y paquetes en Python.

## Loop 71 · CONTENIDO · 2026-12-23

- Qué: sección «Módulos y Paquetes» en el capítulo de Python: qué hace `import`, dónde busca, los dos errores clásicos (un `random.py` propio y el import circular), paquetes, `-m`, `pip` y entornos virtuales.
- Por qué: los ejemplos del libro se importan unos a otros y no se explicaba.
- Verificación: 11 pruebas arman archivos y los corren en un Python aparte, una por afirmación; pasan también con el entorno cambiado (color, `PYTHONPATH`, rutas con espacios) y el revisor las corrió en 3.9, 3.12 y 3.14; `python3 loop/loop.py puerta` → VERDE con 523 pruebas (base 523) y `pdf: el PDF compila (74 páginas, 0 cajas desbordadas, base 0)` (base anterior, 512).
- Rinde: producto
- Skills: revision-adversaria; de turno validate-data (cada afirmación se comprueba corriéndola)
- Revisión: subagente (dos veces: el primero lo vetó porque las pruebas dependían del entorno y faltaban excepciones; el segundo, listo con reservas: no se decía para qué está el punto ni qué hace `-m`, corregido)
- Issues: sin pedidos
- PR: #86
- Siguiente: EJEMPLOS, las ocho reinas (vuelta atrás), al lado de la fuerza bruta.

## Loop 72 · EJEMPLOS · 2026-12-23

- Qué: subsección «Volver atrás a tiempo: las ocho reinas» al lado de la fuerza bruta, con el tablero de 4 por 4 seguido paso a paso y cuánto se ahorra. Ejemplo `reinas.py` con 11 pruebas.
- Por qué: el libro mostraba cómo probarlo todo y no la forma más simple de probar menos.
- Verificación: se compara con todos los órdenes posibles hasta 7 reinas; las cifras del texto se cuentan en una prueba y el revisor las rehízo por su lado; `loop/mutar.py reinas`: 11 cambios, 0 sin notar; `python3 loop/loop.py puerta` → VERDE con 534 pruebas (base 534) y `pdf: el PDF compila (75 páginas, 0 cajas desbordadas, base 0)` (base anterior, 523).
- Rinde: producto
- Skills: revision-adversaria; de turno python-patterns (respuestas entregadas con un generador recursivo y una tupla que no se comparte: no hay nada que deshacer al volver)
- Revisión: subagente (listo con reservas: el texto decía que se podía seguir a mano y no lo seguía, y una prueba no miraba la diagonal que decía; corregido)
- Issues: sin pedidos
- PR: #87
- Siguiente: CORRECCION, sintaxis que los ejemplos usan y el libro no explica: `//`, `%`, tramos de lista, asignar varios a la vez, `x if c else y`, textos con `f`.

## Loop 73 · CORRECCION · 2026-12-23

- Qué: subsección «Escrituras cortas que usan los ejemplos» en «Sintaxis Básica», con una tabla de 12 expresiones y lo que dan, y las órdenes completas aparte (`+=`, `a, b = b, a`, `enumerate`, `:=`, `while cola`). El primer listado de la Parte I manda a ella.
- Por qué: los ejemplos usaban `//`, `%`, tramos de lista, `x if c else y` y otras sin que el libro las explicara; se encontraron recorriendo el código y buscando cada una en el texto.
- Verificación: una prueba calcula cada fila de la tabla y la compara con lo impreso; el revisor cambió cuatro valores y falló las cuatro veces; `python3 loop/loop.py puerta` → VERDE con 536 pruebas (base 536) y `pdf: el PDF compila (76 páginas, 0 cajas desbordadas, base 0)` (base anterior, 534).
- Rinde: producto
- Skills: revision-adversaria; de turno plain-language (cada escritura con lo que da y pocas palabras, sin nombres de oficio)
- Revisión: subagente (listo con reservas: `+=` no es lo mismo con listas, faltaban `in`, `is None` y otras, nadie llegaba a la subsección desde la Parte I y los textos con `f` ya estaban explicados; corregido)
- Issues: sin pedidos
- PR: #88
- Siguiente: CONTENIDO, ordenamiento rápido (quicksort), el que falta entre los clásicos.

## Loop 74 · META · 2026-12-23

- Qué: `loop/paginas.py`, que dice en qué páginas del PDF cayó lo que cambió respecto de `dev` y las deja como imágenes. `LOOP.md` §5 pide mirarlas antes del PR.
- Por qué: la puerta no ve un signo que se pierde ni un listado cortado en mal lugar. En el loop 73 `17 \% 5` salía sin un espacio, en verde, y solo se notó mirando la página.
- Verificación: 8 pruebas, cinco con un libro chico que se compila; el revisor comparó 1658 marcas puestas en el libro con `pdftotext` y todas dieron su página; `python3 loop/loop.py puerta` → VERDE con 536 pruebas (base 536) y `pdf: el PDF compila (76 páginas, 0 cajas desbordadas, base 0)` (base anterior, 536).
- Rinde: loop
- Skills: revision-adversaria; de turno living-docs-governance (la regla se escribe una vez, en `LOOP.md` §5, y la skill de la iteración la enlaza); saltada data-visualization (no hay gráficos de datos en este cambio)
- Revisión: subagente (dos veces: la primera la vetó porque un archivo nuevo contaba solo por su primera línea y una carpeta usada por otro clon no listaba nada; la segunda, listo con reservas: callaba lo borrado; corregido)
- Issues: sin pedidos
- PR: #89
- Siguiente: CONTENIDO, ordenamiento rápido (quicksort), el que falta entre los clásicos.

## Loop 75 · CONTENIDO · 2026-12-23

- Qué: subsección «Rápido (quicksort)» entre la mezcla y la comparación: el pivote, un ejemplo a mano, el costo promedio y el malo, la memoria y por qué no es estable. Su fila en la tabla. Ejemplo `rapido.py`, con pivote al azar y tres tramos.
- Por qué: era el que faltaba de los clásicos, y el único cuyo costo depende de la suerte.
- Verificación: se compara con `sorted`; el peor caso se cuenta exacto forzando el peor pivote; el revisor rehízo la recurrencia del promedio hasta 3000 y las llamadas pendientes hasta 100 000; `std::sort` leído en `stl_algo.h`; `loop/mutar.py rapido`: 24 cambios, 1 sin notar (qué lado va primero si miden lo mismo: da igual); `python3 loop/loop.py puerta` → VERDE con 559 pruebas (base 559) y `pdf: el PDF compila (78 páginas, 0 cajas desbordadas, base 0)` (base anterior, 536).
- Rinde: producto
- Skills: revision-adversaria; de turno python-testing (la mala suerte es un fixture que elige siempre el peor pivote, y así el caso cuadrático se cuenta en vez de esperarlo)
- Revisión: subagente (listo con reservas: decía «algo más» de comparaciones que la mezcla y son cerca del doble, porque contaba miradas; corregido y con prueba)
- Issues: sin pedidos
- PR: #90
- Siguiente: EJEMPLOS, unir una red con lo más barato (Kruskal y conjuntos que se unen), en «Grafos».

## Loop 76 · EJEMPLOS · 2026-12-24

- Qué: subsección «Conectar todo por lo menos posible: Kruskal» en «Grafos», con el mapa de Dijkstra: el recorrido, por qué no falla, en qué se diferencia del camino más corto y los grupos que se unen (*union-find*). Ejemplo `red.py` con 6 pruebas.
- Por qué: el capítulo tenía recorridos y caminos, y no la otra pregunta clásica sobre un grafo con costos.
- Verificación: se compara con todos los árboles posibles en 120 grafos chicos; el revisor probó 3000 secuencias de uniones contra la cota de log2 V; `loop/mutar.py red`: 12 cambios, 3 sin notar (ninguno altera el resultado: un empate, contar de a dos y tramos de un nodo a sí mismo); páginas miradas con `loop/paginas.py`; `python3 loop/loop.py puerta` → VERDE con 565 pruebas (base 565) y `pdf: el PDF compila (80 páginas, 0 cajas desbordadas, base 0)` (base anterior, 559).
- Rinde: producto
- Skills: revision-adversaria; de turno writing-shape (parte de una pregunta sobre un mapa que ya se conoce, y el porqué va antes que la estructura que lo hace rápido)
- Revisión: subagente (listo con reservas: decía «es un árbol» sin decir qué es un árbol en grafos, faltaba cerrar la demostración y al costo le faltaba V; corregido)
- Issues: sin pedidos
- PR: #91
- Siguiente: CORRECCION, JavaScript dice que `if` y `while` son como en Python, y un arreglo vacío ahí cuenta como verdadero; faltan `&&`, `||`, `!` y `?:`.

## Loop 77 · CORRECCION · 2026-12-24

- Qué: subsección «Lo que se parece a Python y no es igual» en JavaScript, con una tabla de ocho expresiones en los dos lenguajes y las que no fallan pero dan otra cosa: lo vacío, el resto con negativos, comparar en cadena, `||` frente a `??`.
- Por qué: el capítulo decía que `if` y `while` se escriben como en Python, y ahí un arreglo vacío cuenta como verdadero. Tampoco explicaba `&&`, que el contador de clics usa.
- Verificación: cada fila se calcula en Python y en Node, y el listado se corre; valores falsos, resto y `??` contrastados con MDN (Falsy, Remainder, Nullish coalescing); página mirada con `loop/paginas.py`; `python3 loop/loop.py puerta` → VERDE con 567 pruebas (base 567) y `pdf: el PDF compila (81 páginas, 0 cajas desbordadas, base 0)` (base anterior, 565).
- Rinde: producto
- Skills: revision-adversaria; de turno source-driven-development (la lista de falsos y el signo del resto salen de MDN); saltada create-viz (no hay gráficos de datos)
- Revisión: subagente (listo con reservas: `||` no es «igual» que `or` con lo vacío, y la prueba no distinguía `1` de `true`; corregido, y las tres roturas que pasaban ahora fallan)
- Issues: sin pedidos
- PR: #92
- Siguiente: CONTENIDO, cómo probar un programa en Python (`assert`, `pytest`, casos de borde).

## Loop 78 · FORMATO · 2026-12-24

- Qué: en los listados, las comillas simples salen rectas y los números de línea se ven y no se copian (`\numerodelinea`, con `ActualText` vacío, como la flecha de las líneas partidas).
- Por qué: pegar un listado del PDF daba comillas curvas (`SyntaxError` en Python) y los números mezclados con el código.
- Verificación: de 1010 líneas no vacías, 1009 se copian tal cual (antes, 1005; la otra no cabe y se copia en dos); una prueba lee el log de TeX en Python y en JavaScript y falla sin cada cambio; el revisor comparó las páginas con las de antes: mismos números, colores y cajas; `python3 loop/loop.py puerta` → VERDE con 569 pruebas (base 569) y `pdf: el PDF compila (81 páginas, 0 cajas desbordadas, base 0)` (base anterior, 567).
- Rinde: producto
- Skills: revision-adversaria; de turno cazar-bugs (comparar cada línea de los listados con lo que se copia del PDF mostró el defecto)
- Revisión: subagente (listo con reservas: la cuenta de líneas del PR no era exacta; corregida)
- Issues: sin pedidos
- PR: #93
- Siguiente: CONTENIDO, cómo probar un programa en Python (`assert`, `pytest`, casos de borde). Pendiente menor: el marcador lateral de «¿Se puede más rápido que n log n?» sale «n logn».

## Loop 79 · CONTENIDO · 2026-12-24

- Qué: sección «Pruebas» al final de Python: qué es una prueba, cómo la corre `pytest`, qué conviene probar y cuánto creerle. Ejemplo: la mediana, con su archivo de pruebas a la vista.
- Por qué: el libro decía que cada ejemplo tiene sus pruebas y no explicaba qué son.
- Verificación: `test_pruebas.py` rompe la mediana en una copia y mira que falle lo que el texto dice; `loop/mutar.py mediana`: 13 cambios, 0 sin notar; páginas miradas con `loop/paginas.py`; `python3 loop/loop.py puerta` → VERDE con 583 pruebas (base 583) y `pdf: el PDF compila (84 páginas, 0 cajas desbordadas, base 0)` (base anterior, 569).
- Rinde: producto
- Skills: revision-adversaria; de turno plain-language (parte de lo que uno ya hace a mano, y cada palabra de oficio se explica donde aparece)
- Revisión: subagente (listo con reservas: ponía como ejemplo de demostración una que demuestra otra cosa, llamaba descuido a comparar `float` con `==` y su propia prueba lo hacía, y dependía de `PY_COLORS`; corregido)
- Issues: sin pedidos
- PR: #94
- Siguiente: EJEMPLOS, encontrar el k-ésimo sin ordenar todo (quickselect), con la mediana de ejemplo.

## Loop 80 · EJEMPLOS · 2026-12-24

- Qué: subsección «El del medio, sin ordenar todo (quickselect)» después del ordenamiento rápido. Ejemplo `kesimo.py`, que usa la partición de `rapido.py`, con 8 pruebas.
- Por qué: es el uso más directo de lo recién explicado, y muestra cómo seguir por un solo lado quita el logaritmo.
- Verificación: se compara con ordenar todo en 300 listas al azar; el revisor rehízo la cuenta (la teoría da 3,386n para la mediana; medido, de 3,35 a 3,51) y probó 60 semillas; `loop/mutar.py kesimo`: 12 cambios, 0 sin notar; páginas miradas con `loop/paginas.py`; `python3 loop/loop.py puerta` → VERDE con 591 pruebas (base 591) y `pdf: el PDF compila (85 páginas, 0 cajas desbordadas, base 0)` (base anterior, 583).
- Rinde: producto
- Skills: revision-adversaria; de turno validate-data (la cota de 8n se contrastó con lo medido, y el texto dice las dos cifras)
- Revisión: subagente (listo con reservas: la cuenta de 8n no decía sus condiciones ni de dónde salía cada factor; corregido)
- Issues: sin pedidos
- PR: #95
- Siguiente: CORRECCION, `camino_con_menos_aristas` con un origen que no está en el grafo devuelve un camino; releer las estructuras de datos.

## Loop 81 · CORRECCION · 2026-12-24

- Qué: «Escrituras cortas que usan los ejemplos» explica las que faltaban: `return a, b`, la tupla de un elemento, el `set` y el `dict` hechos con un `for`, `[::-1]`, `[*lista, x]`, `|=`, `del`, `break` y `continue`. En «todos los subconjuntos», qué hacen `>>` y `&`.
- Por qué: los listados las usaban y el texto no las explicaba.
- Verificación: la prueba de la tabla evalúa las 16 filas; `cajas` sin desbordes y páginas miradas; `python3 loop/loop.py puerta` → VERDE con 591 pruebas (base 591) y `pdf: el PDF compila (85 páginas, 0 cajas desbordadas, base 0)` (base anterior, 591).
- Rinde: producto
- Skills: revision-adversaria; de turno python-patterns (recorrer el código por sus formas mostró qué escrituras no se explicaban)
- Revisión: subagente (cinco veces: las cuatro primeras vetaron una prueba que exigía explicar cada escritura, porque se saltaba casos sin avisar; el dueño eligió dejarla fuera y publicar el texto, y la quinta no encontró cómo romperlo)
- Issues: sin pedidos
- PR: #96
- Siguiente: CONTENIDO, clases en JavaScript. Trampa: una prueba que reconozca toda escritura de Python en los listados se intentó aquí y no cerró; no repetirla sin acotarla mucho.

## Loop 82 · META · 2026-12-24

- Qué: `puerta` corre sus siete pasos a la vez y los imprime en su orden; Ctrl-C mata lo que esté corriendo. `LOOP.md` §4 lo dice.
- Por qué: cada iteración la corre varias veces y tardaba unos 37 s, casi todo en tres pasos que no dependen entre sí.
- Verificación: de 37 s a entre 16 y 19 s (cinco corridas, 4 núcleos); cinco pruebas nuevas, y con el código roto a propósito fallan; `python3 loop/loop.py puerta` → VERDE con 591 pruebas (base 591) y `pdf: el PDF compila (85 páginas, 0 cajas desbordadas, base 0)` (base anterior, 591: las de la herramienta se cuentan aparte).
- Rinde: loop
- Skills: revision-adversaria; de turno source-driven-development (la documentación de `Executor.map` dijo en qué orden entrega y cuándo lanza un error)
- Revisión: subagente (dos veces, listo con reservas: Ctrl-C esperaba a las pruebas y al PDF, la prueba del orden no notaba resultados cruzados, y la del corte dependía de cómo se lanzó la puerta; corregidas)
- Issues: sin pedidos
- PR: #97
- Siguiente: CONTENIDO, clases en JavaScript.

## Loop 83 · CONTENIDO · 2026-12-24

- Qué: sección «Clases» en JavaScript, pareada con las de Python: `constructor`, `new`, lo privado con `#`, `get`, heredar con `super`, y el método que se separa de su objeto y pierde su `this`.
- Por qué: el capítulo saltaba de los objetos sueltos a las promesas.
- Verificación: dos listados y once pruebas de lo que afirma el texto, ejecutadas con `node`; contrastado con la documentación de MDN; páginas miradas con `loop/paginas.py`; `python3 loop/loop.py puerta` → VERDE con 604 pruebas (base 604) y `pdf: el PDF compila (87 páginas, 0 cajas desbordadas, base 0)` (base anterior, 591).
- Rinde: producto
- Skills: revision-adversaria; de turno python-testing (cada afirmación del texto tiene su caso parametrizado, y no solo los listados)
- Revisión: subagente (dos veces: la primera vetó que un método entregado como función de retorno siempre quede con `this` en `undefined`; la segunda, listo con reservas: `girar` aceptaba un monto negativo y no se decía qué es un módulo; corregidas)
- Issues: sin pedidos
- PR: #98
- Siguiente: EJEMPLOS, o módulos en JavaScript (`import` y `export`), que el libro solo nombra. Pendientes menores: `camino_con_menos_aristas` con un origen que no está en el grafo devuelve un camino; el marcador lateral de «¿Se puede más rápido que n log n?» sale «n logn».

## Loop 84 · EJEMPLOS · 2026-12-24

- Qué: «Tomar lo mejor de cada paso: elegir charlas» en Conceptos Básicos: qué es un algoritmo voraz, dos recetas que fallan, la que sirve y por qué, y cuándo deja de servir. Ejemplo `charlas.py` y la primera figura de barras.
- Por qué: Dijkstra y Kruskal son voraces, las monedas muestran uno que falla, y el libro no decía qué es.
- Verificación: comparado con probar todos los grupos en 300 casos al azar; `loop/mutar.py charlas`: 16 cambios, 3 sin notar, que nota la prueba de la figura; páginas miradas con `loop/paginas.py`; `python3 loop/loop.py puerta` → VERDE con 624 pruebas (base 624) y `pdf: el PDF compila (88 páginas, 0 cajas desbordadas, base 0)` (base anterior, 604).
- Rinde: producto
- Skills: revision-adversaria; de turno create-viz (la pregunta es qué se cruza en el tiempo, y eso pide barras sobre un eje de horas)
- Revisión: subagente (dos veces: la primera vetó que con público distinto lo mejor fuera solo Arte, cuando es Arte y Escuela; la segunda, listo con reservas de redacción; corregidas)
- Issues: sin pedidos
- PR: #99
- Siguiente: CORRECCION, `camino_con_menos_aristas` con un origen que no está en el grafo devuelve un camino.

## Loop 85 · CORRECCION · 2026-12-24

- Qué: siete remisiones vagas («la sección anterior», «la primera parte») llevan ahora el número de la sección; `book/README.md` nombra las cuatro órdenes de figura que se saben leer; `camino_con_menos_aristas` lanza `KeyError` si el origen no está en el grafo.
- Por qué: el libro creció y esas frases quedaron atrás; la función devolvía `[x]` para un nodo que no existe, y las otras dos ya daban error.
- Verificación: las pruebas nuevas fallan con el README y el código de antes; `python3 loop/loop.py puerta` → VERDE con 627 pruebas (base 627) y `pdf: el PDF compila (88 páginas, 0 cajas desbordadas, base 0)` (base anterior, 624).
- Rinde: producto
- Skills: revision-adversaria; de turno living-docs-governance (buscar lo escrito que ya no es cierto, en el libro y en su README)
- Revisión: subagente (listo con reservas: la prueba del README usaba su propia lista de órdenes y no habría notado una nueva; corregida)
- Issues: sin pedidos
- PR: #100
- Siguiente: FORMATO, un índice alfabético de términos.

## Loop 86 · FORMATO · 2026-12-24

- Qué: índice alfabético al final del libro (tres páginas): los términos en español con su página y los ingleses y las siglas remitiendo con «véase»; está en el índice general y en los marcadores.
- Por qué: con 88 páginas, para encontrar un término había que recordar su sección; y quien leyó «stack» o «BFS» en otra parte no tenía cómo llegar.
- Verificación: cada entrada con página se cruzó con el texto de esa página en el PDF; sin las marcas, los tres capítulos son idénticos a los de antes (revisión); `python3 loop/loop.py puerta` → VERDE con 630 pruebas (base 630) y `pdf: el PDF compila (92 páginas, 0 cajas desbordadas, base 0)` (base anterior, 627).
- Rinde: producto
- Skills: revision-adversaria; de turno validate-data (recalcular el resultado por otro camino: el cruce de cada entrada con su página)
- Revisión: subagente (listo con reservas: ninguna prueba notaba si el índice no se imprimía, y faltaban recursión, mutable, callback y las siglas; las dos corregidas)
- Issues: sin pedidos
- PR: #101
- Siguiente: CONTENIDO, módulos en JavaScript (`import` y `export`).

## Loop 87 · CONTENIDO · 2026-12-24

- Qué: sección «Módulos» en el capítulo de JavaScript: `export` e `import`, en qué se distinguen de los de Python, la ruta, y cómo se corren en Node.js y en una página.
- Por qué: el capítulo nombraba los módulos dos veces sin explicarlos; el de Python sí tiene los suyos.
- Verificación: los dos listados corren juntos en una prueba y lo que el texto dice que falla, falla; lo de la página, a mano en Chromium por `http` y como archivo; `python3 loop/loop.py puerta` → VERDE con 637 pruebas (base 637) y `pdf: el PDF compila (94 páginas, 0 cajas desbordadas, base 0)` (base anterior, 630).
- Rinde: producto
- Skills: revision-adversaria; de turno cazar-bugs (su tabla de bordes, aplicada a cada afirmación: sin exportar, sin extensión, sin `./`, asignar a lo importado, importar dos veces)
- Revisión: subagente (listo con reservas: decía que `from` de Python copia el valor, y contradecía otra sección; corregido)
- Issues: sin pedidos
- PR: #102
- Siguiente: EJEMPLOS, distancia de edición: programación dinámica con una tabla de dos dimensiones.

## Loop 88 · EJEMPLOS · 2026-12-24

- Qué: distancia de edición (`edicion.py`): la tabla de dos dimensiones y la vuelta que dice cuáles son los cambios, con su sección y una figura de la tabla de *casa* a *calle*; la prueba de las figuras aprende la orden `casilla`.
- Por qué: la programación dinámica del libro solo usaba tablas de una fila, y el caso de dos dimensiones es el que más se encuentra.
- Verificación: contra probar todos los cambios en palabras cortas al azar; `mutar.py`: 73 cambios, 2 sin notar y equivalentes; la figura contra el código, con sus roturas en rojo; `python3 loop/loop.py puerta` → VERDE con 658 pruebas (base 658) y `pdf: el PDF compila (96 páginas, 0 cajas desbordadas, base 0)` (base anterior, 637).
- Rinde: producto
- Skills: revision-adversaria; de turno data-visualization (resaltar una sola cosa, el camino, con gris y borde grueso, y dejar el resto sin color)
- Revisión: subagente (listo con reservas de texto: decía que toda casilla mira tres vecinas, y no explicaba por qué las letras iguales se dejan; corregidas)
- Issues: sin pedidos
- PR: #103
- Siguiente: CORRECCION, releer Python contra lo que hace CPython hoy.

## Loop 89 · CORRECCION · 2026-12-24

- Qué: «Mutables e inmutables» explica que `[[0] * 3] * 2` es la misma fila dos veces y cómo se hacen filas distintas; `subconjuntos.py` ya no repite la expresión que lee una máscara.
- Por qué: la tabla de escrituras cortas decía «el contenido repetido» sin avisar la trampa; y la expresión repetida obligaba a leer dos veces lo más difícil del ejemplo.
- Verificación: una prueba de las filas; las de `subconjuntos.py` no cambian, y la revisión comparó lo que devuelve con lo de antes en 24 000 casos; `python3 loop/loop.py puerta` → VERDE con 659 pruebas (base 659) y `pdf: el PDF compila (96 páginas, 0 cajas desbordadas, base 0)` (base anterior, 658).
- Rinde: producto
- Skills: revision-adversaria; de turno code-simplification (encontró la expresión duplicada y le puso nombre)
- Revisión: subagente (sin hallazgos que bloqueen; tres precisiones de texto, tomadas)
- Issues: sin pedidos
- PR: #104
- Siguiente: CONTENIDO, anotaciones de tipos y `dataclass` en Python.

## Loop 90 · META · 2026-12-24

- Qué: cuando un texto se sale del margen, la puerta dice en qué archivo está, además de las líneas.
- Por qué: en esta tanda hubo que buscar varias veces «lines 175--179» en todos los capítulos.
- Verificación: con el libro entero y cajas anchas puestas a propósito salen el archivo y la línea; cuatro roturas de la función dejan sus pruebas en rojo; `python3 loop/loop.py puerta` → VERDE con 659 pruebas (base 659) y `pdf: el PDF compila (96 páginas, 0 cajas desbordadas, base 0)` (base anterior, 659).
- Rinde: loop
- Skills: revision-adversaria; de turno source-driven-development (cómo marca TeX los archivos en su registro, leído en `tex.web` y no de memoria)
- Revisión: subagente (listo con reservas: la prueba no notaba tres roturas, entre ellas dejar de contar las cajas verticales; corregida)
- Issues: sin pedidos
- PR: #105
- Siguiente: CONTENIDO, anotaciones de tipos y `dataclass` en Python.

## Loop 91 · CONTENIDO · 2026-12-24

- Qué: sección «Anotaciones de Tipos» en Python: cómo se escriben, quién las revisa y quién no, y `@dataclass` (`curso.py`); y `x > 0`, que salía «x >0» fuera de los listados, corregido y con su prueba.
- Por qué: casi todo el código Python de hoy las lleva, y el libro no las nombraba.
- Verificación: lo que se dice de Python tiene prueba, y lo de `mypy` se comprobó corriéndolo; `mutar.py`: 8 cambios, 0 sin notar; `python3 loop/loop.py puerta` → VERDE con 669 pruebas (base 669) y `pdf: el PDF compila (98 páginas, 0 cajas desbordadas, base 0)` (base anterior, 659).
- Rinde: producto
- Skills: revision-adversaria; de turno python-patterns (las anotaciones de hoy, `list[str]` e `int | None`, y `dataclass` para las clases que solo guardan datos)
- Revisión: subagente (listo con reservas: sin anotación, `@dataclass` sí comparte la lista callado, y preguntar `is None` sobre otra llamada no le basta a `mypy`; corregidas)
- Issues: sin pedidos
- PR: #106
- Siguiente: EJEMPLOS, un laberinto: un grafo que no se escribe, se calcula.

## Loop 92 · EJEMPLOS · 2026-12-24

- Qué: salir de un laberinto (`laberinto.py`): el grafo no se escribe, sus vecinos se calculan; con su sección y una figura de los pasos a cada lugar.
- Por qué: todos los grafos del libro estaban en un `dict`, y muchos de los que uno encuentra son un mapa o un tablero.
- Verificación: contra seguir todos los caminos en 150 laberintos al azar y contra `grafos.py` con el mismo grafo escrito; `mutar.py`: 40 cambios, 2 sin notar y equivalentes; `python3 loop/loop.py puerta` → VERDE con 688 pruebas (base 688) y `pdf: el PDF compila (100 páginas, 0 cajas desbordadas, base 0)` (base anterior, 669).
- Rinde: producto
- Skills: revision-adversaria; de turno create-viz (el dato va en cada casilla y se resalta solo el camino)
- Revisión: subagente (listo con reservas: el texto prometía mirar solo una parte del grafo y el código lo recorre entero; aclarado)
- Issues: sin pedidos
- PR: #107
- Siguiente: CORRECCION, o FORMATO con el marcador «n logn».

## Loop 93 · CORRECCION · 2026-12-24

- Qué: `book/README.md` nombra todos los paquetes del preámbulo (faltaban `bookmark` y `makeidx`) y qué pruebas necesitan TeX; y `latexmk -c` borra lo que los README prometen, con `book/.latexmkrc`.
- Por qué: comparar los README con lo que describen; corriendo la orden quedaban `main.lol` y los `.aux` de los capítulos.
- Verificación: `latexmk -c` corrido sobre una copia del libro deja las fuentes y el PDF; dos pruebas nuevas; `python3 loop/loop.py puerta` → VERDE con 690 pruebas (base 690) y `pdf: el PDF compila (100 páginas, 0 cajas desbordadas, base 0)` (base anterior, 688).
- Rinde: producto
- Skills: revision-adversaria; de turno living-docs-governance (cada lista del README quedó comparada con su fuente en vez de solo corregida)
- Revisión: subagente (listo con reservas: solo limpiaba `chapters/`; ahora cualquier carpeta)
- Issues: sin pedidos
- PR: #108
- Siguiente: CONTENIDO, archivos y JSON en Python.

## Loop 94 · FORMATO · 2026-12-24

- Qué: el índice alfabético trae las palabras de Python y JavaScript que el libro explica (`nonlocal`, `:=`, `heapq`, `??`…), en letra de código y con los signos al principio.
- Por qué: solo tenía conceptos, y quien topa con un `nonlocal` no sabe que está en «Dónde vive cada nombre».
- Verificación: en la página que da cada entrada aparece la palabra, contra el PDF, y se miraron las hojas del índice; `python3 loop/loop.py puerta` → VERDE con 692 pruebas (base 692) y `pdf: el PDF compila (101 páginas, 0 cajas desbordadas, base 0)` (base anterior, 690).
- Rinde: producto
- Skills: revision-adversaria; de turno validate-data (cada entrada se comprobó contra el PDF, no contra el `.tex`)
- Revisión: subagente, dos veces (la primera no lo dio por listo: `sorted` mandaba a una mención de paso y faltaban `list`, `from`, `//` y otras; la segunda, listo con reservas: faltaban otros usos de `as` e `in` y el `%`; corregidas)
- Issues: sin pedidos
- PR: #109
- Siguiente: CONTENIDO, archivos y JSON en Python. `||` y `&&` quedan fuera del índice.

## Loop 95 · CONTENIDO · 2026-12-24

- Qué: sección «Archivos y JSON» en Python: los modos de `open`, la codificación, en qué se diferencia JSON de Python y cómo guardar sin perder lo que había (`archivos.py`).
- Por qué: el libro abría un archivo en `excepciones.py` sin explicar cómo, y nada decía cómo guardar una lista entre una corrida y otra.
- Verificación: lo que se dice de `open` y `json` tiene prueba, y que UTF-8 es la codificación por omisión desde Python 3.15, en el PEP 686; siete roturas a mano, todas notadas; `python3 loop/loop.py puerta` → VERDE con 711 pruebas (base 711) y `pdf: el PDF compila (103 páginas, 0 cajas desbordadas, base 0)` (base anterior, 692).
- Rinde: producto
- Skills: revision-adversaria; de turno python-testing (la falla a mitad de escritura se provoca en la prueba, y no solo se promete en el texto)
- Revisión: subagente (listo con reservas: un archivo que no es UTF-8 da otro error, y las pruebas dejaban pasar tres roturas; corregidas)
- Issues: sin pedidos
- PR: #110
- Siguiente: EJEMPLOS, un árbol de letras para completar palabras.

## Loop 96 · EJEMPLOS · 2026-12-24

- Qué: el árbol de prefijos con que se completan palabras (`prefijos.py`), con su subsección en Árboles de Búsqueda y una figura atada al código.
- Por qué: los árboles del libro solo ordenaban números, y ninguno mostraba nodos con muchos hijos.
- Verificación: contra mirar todas las palabras en 200 conjuntos al azar; `mutar.py`: 12 cambios, 0 sin notar; `python3 loop/loop.py puerta` → VERDE con 734 pruebas (base 734) y `pdf: el PDF compila (104 páginas, 0 cajas desbordadas, base 0)` (base anterior, 711).
- Rinde: producto
- Skills: revision-adversaria; de turno data-visualization (cada palabra se rotula junto a su nodo, sin leyenda de colores que descifrar)
- Revisión: subagente (listo con reservas: la prueba de que el resto no se recorre se podía burlar; corregida)
- Issues: sin pedidos
- PR: #111
- Siguiente: META, una prueba de la herramienta que depende de cuán cargada esté la máquina: `test_sigue_y_la_llamada_siguiente_se_engancha` dejó roja una puerta de esta iteración, sin relación con el cambio.

## Loop 97 · META · 2026-12-24

- Qué: dos pruebas de `InstalarTex` ya no dependen de la carga de la máquina: la señal de terminar se da cuando la segunda llamada ya está esperando.
- Por qué: una puerta del loop 96 salió roja por una de ellas, sin relación con el cambio. Se eligió META y no el modo de turno (CORRECCION) porque una puerta que falla sola le quita valor a todas.
- Verificación: con una pausa tras la señal las de antes fallan siempre; las de ahora, 24 de 24 corriendo de a 12 a la vez; `python3 loop/loop.py puerta` → VERDE con 734 pruebas (base 734) y `pdf: el PDF compila (104 páginas, 0 cajas desbordadas, base 0)` (base anterior, 734).
- Rinde: loop
- Skills: revision-adversaria; de turno code-simplification (las dos pruebas repetían el mismo paso mal hecho; ahora está una vez, con nombre)
- Revisión: subagente (no encontró cómo romperlo; de paso vio que una prueba caída dejaba un proceso huérfano, ya corregido)
- Issues: sin pedidos
- PR: #112
- Siguiente: CORRECCION, los README y el libro no dicen que hace falta Python 3.10.

## Loop 98 · CORRECCION · 2026-12-24

- Qué: los README, la introducción y la sección de anotaciones dicen que hace falta Python 3.10 o posterior, y la prueba de los colores de los listados pasa también en 3.15.
- Por qué: pedían «Python 3», y con 3.9 `curso.py` no se puede importar; en 3.15 hay dos nombres integrados nuevos (`frozendict` y `sentinel`) que dejaban roja la prueba.
- Verificación: `book/code` corrido con 3.9 (falla), 3.10, 3.11, 3.13, 3.14 y 3.15 beta 4 (pasan), y `tests/` y la herramienta con 3.10 y 3.15; `python3 loop/loop.py puerta` → VERDE con 735 pruebas (base 735) y `pdf: el PDF compila (104 páginas, 0 cajas desbordadas, base 0)` (base anterior, 734).
- Rinde: producto
- Skills: revision-adversaria; de turno source-driven-development (lo que depende de la versión se corrió en cada una y se miró en el código de CPython, no de memoria)
- Revisión: subagente (listo con reservas: la prueba nota solo parte de la sintaxis nueva; se bajó la promesa y el README dice cómo comprobarlo)
- Issues: sin pedidos
- PR: #113
- Siguiente: CONTENIDO, los números en binario.

## Loop 99 · CONTENIDO · 2026-12-24

- Qué: sección «Los Números en Binario»: otras bases, operaciones bit a bit, complemento a dos y desborde, y por qué un décimo no es exacto (`bits.py`).
- Por qué: el libro usaba bits en tres lugares y no explicaba cómo se escribe un número en binario.
- Verificación: contra `format`, `int` y los bytes de `struct` en 8, 16, 32 y 64 bits; lo de JavaScript, en Node; `mutar.py`: 44 cambios, 0 sin notar; `python3 loop/loop.py puerta` → VERDE con 744 pruebas (base 744) y `pdf: el PDF compila (108 páginas, 0 cajas desbordadas, base 0)` (base anterior, 735).
- Rinde: producto
- Skills: revision-adversaria; de turno cazar-bugs (los bordes que fallan callando: el cero, el -128 que cabe y el 128 que no, una cifra que no es de la base)
- Revisión: subagente (listo con reservas: no se decía cómo se lee un negativo y las pruebas solo miraban 8 bits; corregidas)
- Issues: sin pedidos
- PR: #114
- Siguiente: EJEMPLOS, una calculadora con dos pilas.

## Loop 100 · EJEMPLOS · 2026-12-24

- Qué: una calculadora con dos pilas en la sección de pilas (`calculadora.py`), con una tabla de las dos pilas paso a paso.
- Por qué: faltaba el uso clásico de una pila para respetar la prioridad; solo se veían los paréntesis y la recursión.
- Verificación: contra Python en 2.000 cuentas al azar; la tabla del libro se compara con lo que resuelve el código; `mutar.py`: 46 cambios, 0 sin notar; `python3 loop/loop.py puerta` → VERDE con 771 pruebas (base 771) y `pdf: el PDF compila (110 páginas, 0 cajas desbordadas, base 0)` (base anterior, 744).
- Rinde: producto
- Skills: revision-adversaria; de turno create-viz (el estado de las pilas en cada paso va en una tabla, no en una figura)
- Revisión: subagente (listo con reservas: no se seguía el ejemplo del comienzo ni se decía qué va antes; corregidas)
- Issues: sin pedidos
- PR: #115
- Siguiente: CONTENIDO, espacio que ocupa un algoritmo, o formularios y eventos en JavaScript.

## Loop 101 · FORMATO · 2026-12-24

- Qué: los índices general, de figuras, de tablas y de listados están en los marcadores del PDF; el de «n log n» se lee bien; y en todos los índices el número de dos cifras deja espacio antes de su título.
- Por qué: desde la mitad del libro no se podía volver a un índice con un clic, y «3.10.» y «2.11.» quedaban a 3,6pt del título.
- Verificación: dos pruebas compilan con el preámbulo del libro y miran el texto y la página de cada marcador, y el espacio medido; con siete cambios a mano, siempre falla alguna; `python3 loop/loop.py puerta` → VERDE con 772 pruebas (base 772) y `pdf: el PDF compila (110 páginas, 0 cajas desbordadas, base 0)` (base anterior, 771).
- Rinde: producto
- Skills: revision-adversaria; de turno living-docs-governance (un solo dueño por dato: el ancho del número se escribe una vez y no por índice)
- Revisión: subagente (listo con reservas: la prueba no miraba a qué página lleva cada marcador; corregida. El nivel no cambia nada: al ser los primeros, quedan arriba con cualquiera)
- Issues: sin pedidos
- PR: #116
- Siguiente: CONTENIDO, cuánta memoria pide un algoritmo.

## Loop 102 · CONTENIDO · 2026-12-24

- Qué: sección «Cuánta memoria pide» en Conceptos Básicos: qué es la memoria extra, que se cuenta el máximo a la vez, y tres formas de hacer lo mismo con O(1), O(n) y O(n²) (`memoria.py`).
- Por qué: el libro hablaba de «memoria extra» en varios lugares y no decía qué se cuenta.
- Verificación: una prueba vuelve a medir la tabla con `tracemalloc` (exacta en Python 3.13; en 3.10, 3.11 y 3.14, a menos de un 10 %); `mutar.py`: 24 cambios, 1 sin notar, que da lo mismo; `python3 loop/loop.py puerta` → VERDE con 783 pruebas (base 783) y `pdf: el PDF compila (112 páginas, 0 cajas desbordadas, base 0)` (base anterior, 772).
- Rinde: producto
- Skills: revision-adversaria; de turno validate-data (cada número de la tabla se vuelve a medir, y se dice en qué versión)
- Revisión: subagente (listo con reservas: un número medido distinto que sus vecinos, la mezcla no usa «una lista más» y faltaba el tope de la recursión; corregidas)
- Issues: sin pedidos
- PR: #117
- Siguiente: CORRECCION, releer lo que no se ha comprobado con código.

## Loop 103 · CORRECCION · 2026-12-24

- Qué: «módulo», «tupla», «byte», «en binario», «recursivamente», «amortizado» y «decorador» se explican donde aparecen por primera vez, o se dice en qué sección.
- Por qué: el capítulo de algoritmos va primero y usaba palabras que el libro explica después, sin avisar.
- Verificación: una prueba mira el primer uso de nueve palabras; con el texto anterior fallaban seis de las ocho primeras; `python3 loop/loop.py puerta` → VERDE con 793 pruebas (base 793) y `pdf: el PDF compila (112 páginas, 0 cajas desbordadas, base 0)` (base anterior, 783).
- Rinde: producto
- Skills: revision-adversaria; de turno writing-shape, en reemplazo de python-patterns, que no calzaba (cada párrafo se apoya solo en lo que el lector ya vio)
- Revisión: subagente (listo con reservas: la prueba no veía mayúsculas ni cortes de línea, y no miraba «amortizado»; corregidas. Las remisiones que no son del primer uso quedan sin vigilar, y se dice)
- Issues: sin pedidos
- PR: #118
- Siguiente: EJEMPLOS o META. Queda ejecutar en una prueba las cuentas escritas en el texto («X da Y»).

## Loop 104 · EJEMPLOS · 2026-12-25

- Qué: subsección «El máximo de cada ventana» en Colas: el mayor de cada tramo de k seguidos en O(n), usando los dos extremos de un `deque` (`maximos.py`), con una tabla paso a paso atada al código.
- Por qué: la sección de colas decía que un `deque` saca por los dos lados, pero ningún ejemplo usaba los dos; y la ventana de dos índices solo sabía sumar.
- Verificación: la prueba se vio fallar antes del código; contra `max` de cada ventana en 2.000 listas al azar; costo exacto contado (bajando, n − k salidas por delante; subiendo, n − 1 por atrás y el deque de largo 1); la tabla, su título, los tramos y el párrafo que la sigue se comparan con el código; `mutar.py`: 18 cambios, 0 sin notar; `python3 loop/loop.py puerta` → VERDE con 810 pruebas (base 810) y `pdf: el PDF compila (113 páginas, 0 cajas desbordadas, base 0)` (base anterior, 793).
- Rinde: producto
- Skills: test-driven-development, python-testing, revision-adversaria; de turno code-simplification (la prueba de la tabla anota lo que hace el deque en una pasada, en vez de reconstruirlo a mano)
- Revisión: subagente (listo con reservas: el deque llega a k + 1, faltaba decir que `d[-1]` es O(1), y las pruebas no miraban la prosa ni el costo exacto; corregidas)
- Issues: sin pedidos
- PR: #119
- Siguiente: CONTENIDO, formularios y eventos en JavaScript.
