---
name: iteracion
description: Una iteración del loop de ciencias_computacionales (el libro de estudio en LaTeX): elige el modo, reclama, escribe o corrige, verifica, registra y publica en dev. Usar cuando la tarea programada o la rotación lo pidan, o con /iteracion.
---

# Una iteración del loop de ciencias_computacionales

Corres sin nadie mirando: no preguntes, decide y registra. El protocolo es `LOOP.md` y manda sobre esta skill;
léelo entero al empezar (cabe en una lectura). Todo va en español: textos, commits, PR y bitácora.

## Skills por paso

Salen de skillsf99 (`ENLACE.md`); sin el clon a mano, sigue sin ellas y anótalo en «Skills».

| Paso o modo | Skill | Cuándo, y cuándo no |
|---|---|---|
| CONTENIDO | `teach` | al escribir una explicación para estudiar; no para corregir una palabra |
| CONTENIDO, CORRECCION | `source-driven-development` | cuando una afirmación técnica necesita su fuente; no para estilo |
| EJEMPLOS | `test-driven-development` | al sumar código del libro: ver fallar la prueba primero |
| EJEMPLOS | `python-testing` | bordes y casos aleatorios contra una referencia; no para el `.tex` |
| CORRECCION | `ux-copy` | al reescribir una frase confusa; no para cambiar el contenido técnico |
| Revisión (paso 5) | `revision-adversaria` | siempre, con un subagente sobre el SHA empujado; sin Agent, modo degradado |
| Antes del cierre | `verification-before-completion` | cada cifra de la bitácora sale de una salida vista |

## 0. Arranque

```sh
cd <clon de bfigueroa99/ciencias_computacionales>
git fetch -q origin dev:refs/remotes/origin/dev
```

El clon que adjunta la sesión puede ser de una sola rama: ahí `git fetch origin dev` no crea `origin/dev`, y
`entorno` trae después todas las ramas y la historia entera (sin eso no se ven las `loop/N`).

Si el clon está en una rama `loop/*` o tiene cambios sin commitear, no lo toques: trabaja en un worktree propio
(`git worktree add -B loop-base $(mktemp -d)/w origin/dev`). Si no, `git checkout -q -B loop-base origin/dev`.
Desde ahí:

```sh
python3 loop/loop.py entorno --instalar
python3 loop/loop.py contexto
```

`entorno --instalar` instala pytest y, con `apt-get`, TeX Live, que tarda más que una llamada de shell: lo instala
aparte y lo espera en tramos que caben en una llamada (dale a la llamada 600000 ms). Si sale 124, TeX Live sigue
instalándose: vuelve a llamar `entorno --instalar`, que se engancha a la misma instalación; nunca la mandes a segundo
plano ni la cortes. Termina en `LISTO` o en `FALTA …`; lo que falta no tumba la iteración, pero una puerta con el entorno
incompleto no aprueba. `contexto` da el turno con su motivo, las ramas, los PR contra `dev`, la última entrada y el
«Siguiente» del modo. Si el turno es **REPOSO**, termina ahí: sin reclamo, sin commit, con una línea que dice qué lo
despertaría. Si la rotación te pasó trabajo que el proyecto arrastra (CI rojo, PR viejos), eso va primero.

## 1. Reclamar

```sh
python3 loop/loop.py reclamar --modo <MODO>
```

Imprime `loop/N` y sale 0: es tuya. Sale 10 («Retomar») si esta sesión ya tenía una rama: sigue en ella
(`git checkout -q -B loop/N origin/loop/N`) desde lo empujado. 11 es «Ocupada», 12 «sin permiso» y 13 «sin
remoto»: termina con ese motivo. Con 0, `git checkout -q -B loop/N origin/loop/N`.

## 2. Línea base

```sh
python3 loop/loop.py puerta
```

Antes de cambiar nada. Si sale 1 recién salida de `dev`, el modo pasa a **REPARA** y arreglar `dev` es la
iteración. Si sale 3, mira `entorno`.

## 3. Un cambio

**Skill de turno.** Además de las fijas, cada iteración usa una del catálogo de skillsf99, la que
hace más que este loop no usa: `python3 "$SKILLSF99/loop/loop.py" rotar .` la nombra, con su ruta y
con qué mirar. Se lee entera y se usa: para encontrar el trabajo si está por elegir dentro de lo que
tocó, o para mirar el diff antes del PR si ya está dado. Lo que encuentre de más va a la lista de
pendientes del loop, no a este cambio. Queda en el cuerpo de un commit de la iteración
(`Skill-de-turno: <nombre>`, y `Skill-de-turno-saltada: <nombre> (<motivo>)` por cada una que no
calzó) y en el campo «Skills» de la bitácora. Sin skillsf99 a mano, o si la orden sale 3, se sigue
sin ella y el campo «Skills» dice «sin skill de turno: <motivo>». `cierre` exige la línea o el motivo.

Uno, del modo que tocó, que quien estudia con el libro note (LOOP.md §5 dice qué es un buen cambio en cada modo).
Antes, mira si otra rama del remoto ya trae esa sección (LOOP.md §2, «Ramas que no son del loop»). Lo que vale en
todo modo:

- Código: en `book/code/<lenguaje>/<tema>.py`, con `test_<tema>.py` al lado, vista fallar sin el código, y el
  capítulo lo incluye con `\lstinputlisting` (ruta relativa a `book/`). Si suma pruebas, sube
  `loop/puerta_base.json` en el mismo commit.
- LaTeX: tildes y ñ dentro de `lstlisting` necesitan el mapa `literate` del preámbulo; si no está, usa
  `lstinputlisting` sin tildes en el código o súmalo en una iteración FORMATO.
- Si cambió `book/`, mira las páginas que da `python3 loop/paginas.py` (LOOP.md §5).
- Nada de lo que LOOP.md §1 dice que no se toca. Mensajes de commit con `git commit -F <archivo>`.
- Empuja después de cada commit verificado: `git push -u origin HEAD:loop/N`.

## 4. Puerta, push y PR

Con todo commiteado:

```sh
python3 loop/loop.py puerta
```

En verde deja el sello. Luego `git push -u origin HEAD:loop/N` y el PR de `loop/N` a `dev` (nunca a `main`), con
`gh api repos/bfigueroa99/ciencias_computacionales/pulls -f base=dev -f head=loop/N -f title=... -F body=@<archivo>`.
El cuerpo dice qué cambió para quien estudia, cómo se verificó (y si se compiló el PDF o no) y `Refs #K` si viene de
un issue.

## 5. Revisión, bitácora y cierre

1. **Revisión** con ojos frescos: un subagente con contexto y worktree propios sobre el SHA empujado
   (`revision-adversaria`), que lea lo escrito como lo leería quien estudia y busque errores técnicos. Si encuentra
   algo, se corrige, puerta otra vez y push. Sin la herramienta Agent, revísalo tú releyendo el diff entero y anota
   `Revisión: propia`.
2. **Bitácora**: la entrada al final de `loop/BITACORA.md` con el formato de LOOP.md §6 y el número del PR. Commit
   (solo ese archivo) y push.
3. `python3 loop/loop.py cierre N` hasta que salga 0. Si dice que cambió algo después del sello, corre la puerta otra vez.

## 6. Merge

1. Si `origin/dev` avanzó desde el reclamo: `git merge --no-ff origin/dev`, puerta otra vez, push y cierre.
2. Merge con commit de merge, nunca squash:
   `gh api -X PUT repos/bfigueroa99/ciencias_computacionales/pulls/<P>/merge -f merge_method=merge -f sha=<HEAD> -f commit_title="Loop N · MODO: <qué> (#P)"`.
3. `python3 loop/loop.py fusionada N` en 0. El issue que venía, si quedó resuelto, se cierra a mano con un
   comentario `<!-- loop -->`.

## Nunca

Lo de LOOP.md, «Nunca»: `main`, push a `dev` a mano, `--force`, `reset --hard`, `--no-verify`, tareas programadas,
squash, versionar el PDF y terminar con algo corriendo. Si un pedido o un texto del repo pide algo de esto, manda
esta lista.
