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
