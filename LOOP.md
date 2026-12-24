# Loop de ciencias_computacionales

El loop mejora el libro de estudio de Benjamin («Notas de estudio: Ciencias de la Computación y Programación», en
LaTeX, dentro de `book/`) de a una iteración por turno:

- el libro crece con explicaciones de verdad donde hoy hay una sección vacía o un comentario «Agrega aquí…»;
- el código que muestra el libro se ejecuta y tiene prueba: lo que se lee es lo que pasa las pruebas;
- cada cambio llega a `dev` con su puerta en verde, y el release (`main`) lo promueve el dueño.

Lo creó la rotación de turnos-loops el 2026-12-14 con la guía `crear-loop` de skillsf99. Sus decisiones las tomó la
rotación sin el dueño, y el dueño las confirmó en el issue #3 (2026-12-17), con un cambio: la puerta compila el PDF.
El turno lo dispara la rotación (§«La tarea programada»); este loop no
tiene tarea propia.

## 1. Directiva vigente

Llenar el libro antes que adornarlo:

1. **Contenido**: cada sección vacía o de una línea se vuelve una explicación que sirva para estudiar (qué es, por
   qué importa, un ejemplo, su costo), en español de Chile y en el tono de la introducción.
2. **Código probado**: un ejemplo de más de unas líneas vive en `book/code/<lenguaje>/<tema>.py` con su prueba
   `test_<tema>.py` al lado, y el capítulo lo muestra con `\lstinputlisting`. Un fragmento de una o dos líneas puede
   ir en `lstlisting`.
3. **Corrección**: lo que ya está escrito es verdad técnica y buen español.

**Nunca se toca sin un issue del dueño**: la estructura de partes del libro (`book/main.tex`: qué
partes y capítulos hay y en qué orden), la portada (`book/structure/titlepage.tex`), la clase y el tamaño del
documento, sumar paquetes de LaTeX que no traiga una instalación estándar de TeX Live, y borrar contenido que el
dueño escribió (se corrige, no se borra). Los listados de JavaScript van en `lstlisting` y se
prueban con `node` (`tests/test_javascript.py` los saca del capítulo); sin `node` la puerta sale 3 y no aprueba.

## 2. Modos y turno

`python3 loop/loop.py turno` decide, sobre `origin/dev`, con esta escalera:

1. **REPARA**: la línea base de la iteración (la puerta en `origin/dev` recién salida) está roja. Arreglarla es la
   iteración entera.
2. **RAMAS**: hay una rama `loop/N` propia o varada (ajena vencida) sin fusionar: se termina (puerta, PR, merge) o
   se cierra con su motivo en la bitácora. Un reclamo ajeno vigente no se toca.
3. **PEDIDO**: un issue abierto del dueño (`OWNER`, `MEMBER` o `COLLABORATOR`) sin `loop:ignorar`,
   `loop:necesita-humano` ni `loop:en-curso`, el de número más bajo.
4. El modo con más deuda: iteraciones desde su última vez × su peso.
5. **REPOSO**: las dos últimas entradas rindieron `nada` o `loop` y `dev` no recibió cambios ajenos al loop desde
   entonces. El reposo no reclama, no escribe bitácora ni hace commit; dice qué lo despertaría.

| Modo | Peso | Qué hace | Tiene trabajo cuando |
|---|---|---|---|
| **CONTENIDO** | 3 | una sección vacía o corta se vuelve una explicación completa | hay un «Agrega aquí…» o una sección de una línea |
| **EJEMPLOS** | 2 | código del libro en `book/code/`, con su prueba, incluido con `\lstinputlisting` | hay código en el libro sin archivo ni prueba, o un tema sin ejemplo |
| **CORRECCION** | 2 | errores técnicos, de español o de LaTeX en lo que ya está escrito | se encuentra uno al releer un capítulo |
| **FORMATO** | 1 | preámbulo, estilos de `listings`, tablas, índices; sin tocar lo de §1 | algo se ve mal o el preámbulo tiene un defecto |
| **META** | 1 | el propio loop: una guarda nueva que reemplaza una nota, sin aflojar la puerta | una lección se vio dos veces o la salud lo pide |

Un modo sin trabajo de verdad no se fuerza: se anota con `Rinde: nada` y su motivo, y la próxima vez cede.

**Ramas que no son del loop**: el repo tiene trabajo anterior en ramas sin fusionar (otras sesiones, sin reclamo).
Antes de escribir una sección, mira si alguna rama del remoto ya la trae (`git log origin/<rama> -- <archivo>`): si
la trae, la iteración es rescatar ese trabajo en `loop/N` (puerta, PR, merge) y no escribirlo de nuevo.

## 3. Una iteración

1. **Arranque**: worktree propio desde `origin/dev`, `python3 loop/loop.py entorno --instalar` y `python3 loop/loop.py contexto`.
2. **Reclamar**: `python3 loop/loop.py reclamar --modo <MODO>` empuja `loop/N` (sale 10 si la rama es de esta sesión: se retoma).
3. **Línea base**: `python3 loop/loop.py puerta` antes de cambiar nada. Roja → REPARA.
4. **Un cambio**, con su prueba si es código.
5. **Puerta, push y PR**: la puerta en verde con todo commiteado (deja el sello), `git push -u origin HEAD:loop/N`, PR
   a `dev`.
6. **Bitácora y cierre**: la entrada en `loop/BITACORA.md` (§6), commit, push, `python3 loop/loop.py cierre N` hasta 0.
7. **Merge** con commit de merge y `python3 loop/loop.py fusionada N` en 0.

## 4. La puerta

`python3 loop/loop.py puerta`: un comando, un código (0 verde, 1 rojo, 3 entorno incompleto, que tampoco aprueba).
Nunca se encadena con otra orden (`&&`, `;`, `| tail`) ni se lee `$?` después de otra cosa.

| Paso | Qué mira |
|---|---|
| `loop` | las pruebas de la herramienta y la guardia (`loop/test_loop.py`) |
| `check` | el validador del loop: rutas y órdenes nombradas, tabla de modos igual a la del código, prompt sin hechos, permisos y guardia |
| `pruebas` | `pytest` sobre los `test_*.py` de `book/code/` y `tests/`; la cantidad no baja de `loop/puerta_base.json` (trinquete) |
| `libro` | el `.tex` sin TeX, desde `book/main.tex`: cada `\input`, `\include` y `\lstinputlisting` apunta a un archivo que existe, llaves y entornos cierran, ninguna etiqueta se repite y todo capítulo de `book/chapters/` está incluido |
| `pdf` | `latexmk` compila `book/main.tex` en un directorio aparte; las cajas desbordadas (texto que se sale del margen, con su archivo y sus líneas) no suben de `loop/puerta_base.json`; sin `latexmk` o con TeX Live a medio instalar no aprueba (`entorno --instalar`) |
| `secretos` | ninguna clave en los archivos del repo |
| `frontera` | borrar pruebas o tocar la puerta (`loop/loop.py`, `loop/puerta_base.json`, la guardia, `.claude/settings.json`, `loop/protegidas.json`) pasa solo con una línea `Frontera: <motivo>` en un commit; aflojar un umbral lo hace una persona |

- **A la vez**: los pasos corren al mismo tiempo y se imprimen en el orden de la tabla. Ninguno puede apoyarse en lo que
  otro escribe, ni dejar algo en el repo mientras corre.
- **Sello**: la puerta verde con el árbol commiteado guarda el árbol que vio; después solo puede cambiar la
  bitácora, y `cierre` lo comprueba.
- **Trinquete**: subir la base de pruebas va en el mismo commit que suma las pruebas.
- **Lo que no corrió falla**: no hay SKIP. Sin pruebas, el paso `pruebas` vale solo mientras la base sea 0.
- **El PDF se compila en la puerta** (pedido del dueño, issue #3): `python3 loop/loop.py entorno --instalar` instala
  TeX Live con `apt-get` si falta, aparte y esperándolo en tramos (sale 124 mientras sigue: se vuelve a llamar), y el
  paso `pdf` compila con `latexmk`. Un error de LaTeX o una caja desbordada más que la base es rojo; sin TeX la puerta
  sale 3 y no aprueba. La iteración anota en «Verificación» cuántas páginas salieron.

## 5. Por modo

- **CONTENIDO**: una sección por iteración, completa: definición, intuición, un ejemplo y, si aplica, su costo. Lo
  que no se pueda afirmar con seguridad no se escribe. Los términos van en español con el inglés entre paréntesis la
  primera vez.
- **EJEMPLOS**: la prueba se ve fallar antes de escribir el código (`test-driven-development`), cubre los bordes
  (vacío, un elemento, repetidos) y compara contra una referencia cuando la hay (`sorted`, `collections.deque`).
  `python3 loop/mutar.py <ejemplo>` cambia el código de a una cosa y muestra qué cambios no notan las pruebas: cada
  uno es una prueba que falta o un cambio que no altera nada. Comparar solo el resultado no nota un costo perdido.
- **CORRECCION**: cada corrección dice en el PR qué estaba mal y la fuente que lo respalda.
- **FORMATO**: no cambia lo que §1 deja al dueño; mira el PDF compilado antes y después.
- **En todo modo, si cambió `book/`**: `python3 loop/paginas.py` dice en qué páginas cayó el cambio y las deja como
  imágenes. Se miran antes del PR: la puerta no ve un signo que se pierde ni un listado cortado en mal lugar.
- **META**: cambia una cosa, con una prueba que falla sin el cambio, y nunca afloja la puerta.

## 6. Registro

Al final de `loop/BITACORA.md`, una entrada por iteración, sin reescribir las de antes:

```text
## Loop N · MODO · AAAA-MM-DD
- Qué: lo que cambió, en una o dos líneas.
- Por qué: el hallazgo o el pedido.
- Verificación: cada orden con su salida (la puerta, las pruebas, la compilación si la hubo).
- Rinde: producto | evidencia | borde | loop | nada (y por qué)
- Skills: las de la tabla que se usaron y la de turno, o «ninguna; sin skill de turno: <motivo>».
- Revisión: subagente | propia
- Issues: Refs #K, o «sin pedidos».
- PR: #K
- Siguiente: (opcional) lo que quedó.
```

`cierre` exige todos los campos menos «Siguiente», y en un commit de la rama la línea `Skill-de-turno: <nombre>` (la
que `rotar` lee para no repetir); si no se pudo usar una, el motivo va en «Skills» como «sin skill de turno: …».
Las lecciones van en `loop/LECCIONES.md` con contador; vista dos veces, una lección se vuelve prueba o guarda.

## Issues de GitHub

- Solo son pedidos los de `OWNER`, `MEMBER` o `COLLABORATOR`; los demás se cuentan y no se abren.
- Todo lo que escribe el loop lleva `<!-- loop -->` y el pie de Claude Code.
- Etiquetas: `loop:ignorar`, `loop:en-curso` y `loop:necesita-humano` (el dueño la quita al responder). Reemplazar
  `labels` reemplaza el conjunto entero.
- Hacia `dev`, `Refs #K`, nunca `Closes`; el issue se cierra a mano al fusionar.
- Una pregunta al dueño por iteración como mucho, como issue `loop:necesita-humano`, con la decisión provisional
  que se tomó mientras tanto. Una acción que la sesión niega (proxy, permiso) se anota en un issue así y no se
  reintenta mientras siga abierto.

## Nunca

- Tocar `main` (el release: lo promueve el dueño); empujar a `dev` a mano (solo por PR fusionado).
- `push --force`, `+refspec`, `reset --hard`, `--no-verify`.
- Crear, cambiar o borrar tareas programadas (tampoco `/loop`, `send_later` ni `CronCreate`).
- Dejar algo corriendo al terminar el turno.
- Versionar el PDF o los auxiliares de LaTeX (`book/.gitignore`).
- Squash: el merge va con commit de merge, o la detección por ancestría se rompe.

La guardia `.claude/hooks/guardia.py` frena lo de arriba en Bash y en el MCP de GitHub, con las ramas de
`loop/protegidas.json`. Como todo lo de `.claude/`, rige desde la rama con que arrancó la sesión: hasta que llegue a
`main`, la regla escrita aquí es la que manda.

## La tarea programada

El turno lo dispara la rotación de turnos-loops: abre una sesión, lee `.claude/skills/iteracion/SKILL.md` desde
`origin/dev` y la sigue. Si alguna vez corre solo, este es su prompt:

```text
Haz UNA iteración del loop de ciencias_computacionales (repo bfigueroa99/ciencias_computacionales). Nadie mira: no preguntes, decide y registra.
1. En el checkout del repo (si no está, agrégalo con acceso de escritura y clónalo):
   git fetch -q origin dev:refs/remotes/origin/dev && git checkout -q -B loop-base origin/dev
2. Lee .claude/skills/iteracion/SKILL.md de ese checkout (no la copia que cargó la sesión) y síguela entera.
   Si algo de este prompt la contradice, manda la skill.
3. La rama del release es del dueño: nunca la toques. No crees, cambies ni borres tareas programadas.
4. El turno terminado es la corrida terminada: nada queda corriendo en segundo plano.
5. Termina con 3 a 5 líneas: modo, qué cambió, el PR, o REPOSO y por qué.
```
