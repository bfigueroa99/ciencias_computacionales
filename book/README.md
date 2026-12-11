# Compendio de ciencias de la computación

El documento principal es `main.tex`. Los capítulos están en `chapters/` y
los estilos compartidos, en `structure/`.

## Compilar

Desde `book/`, con una instalación de TeX Live que incluya LaTeX, paquetes
recomendados y extra, español para Babel y fuentes recomendadas:

```sh
latexmk -pdf -halt-on-error main.tex
```

Se genera `main.pdf`. `latexmk` repite las pasadas necesarias para completar
el índice; no hace falta habilitar la ejecución de comandos desde LaTeX.
