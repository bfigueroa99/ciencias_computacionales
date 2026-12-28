# Bitácora de avances

Revisión de avances para leer de corrido. El detalle por iteración está en `loop/BITACORA.md`.
Las fechas son las de fusión del PR, en hora UTC. Entrada nueva arriba.

## 2026-12-28 · Revisión general

**En qué va:** el libro explica conceptos de computación, algoritmos, Python y JavaScript, con ejemplos que se prueban
antes de entrar. En `main`, detenido el 22 de diciembre, tiene 30 páginas; en `dev` ya va en 113, según la última
compilación anotada (#119). Falta publicarlo: el PDF todavía no se puede descargar.

### Avances desde el 14 de diciembre
- 2026-12-14: se monta el ciclo de mejora continua del libro (#4).
- 2026-12-21: dejan de estar vacías las partes de ordenamiento, pilas, colas y manipulación de páginas (#11, #12).
- 2026-12-21: cada cambio compila el PDF antes de entrar, así un error no llega al libro (#13).
- 2026-12-21: «Conceptos Básicos» explica qué es un algoritmo, una estructura de datos y cómo se mide el costo (#15).
- 2026-12-22: introducción y sintaxis de JavaScript (#24, #32), y sintaxis de Python (#29).
- 2026-12-23: funciones, clases, errores y módulos en Python (#58, #62, #66, #86).
- 2026-12-23: grafos, camino más corto y árboles de búsqueda (#59, #71, #70), con las primeras figuras (#61).
- 2026-12-23: programación dinámica, montículos y ocho reinas (#63, #74, #87).
- 2026-12-23: los ejemplos de JavaScript también se ejecutan en la revisión (#65), y se explica cómo esperar una
  respuesta sin detener el programa (#67).
- 2026-12-24: ordenamiento rápido (#90), algoritmos voraces (#99) y distancia de edición (#103).
- 2026-12-24: clases y módulos en JavaScript (#98, #102), archivos y JSON en Python (#110), y cómo probar el código (#94).
- 2026-12-24: el libro suma un índice alfabético (#101) y explica cada palabra técnica la primera vez que aparece (#118).
- 2026-12-25: el máximo de cada ventana de una lista, el último ejemplo agregado (#119).

### Hecho en una rama, todavía sin fusionar
- #47, en borrador: el README enlaza el PDF publicado. No debe fusionarse hasta que exista la versión `v0.1.0`.

### En dev, todavía sin pasar a main
Son 392 commits desde la promoción del 2026-12-22 (#45). Es la mayor parte del libro: clases, errores y módulos en
Python, promesas y clases en JavaScript, grafos, programación dinámica, las figuras y el índice alfabético.

### Trabado o a la espera de una decisión
- #6: publicar el PDF para descargar. Hace falta que el dueño cree la versión `v0.1.0`; hoy no hay ninguna.
- Pasar `dev` a `main`: lo decide el dueño.

### Lo que sigue
- Formularios y eventos en JavaScript.
- Que una prueba revise también las cuentas que están escritas en el texto, no solo el código.

## Hitos anteriores
- 2026-12: se escriben cuatro apartados con ejemplos probados, que entraron a `dev` el día 21 (#11).
- 2026-01: primera estructura del libro, el día 2.
