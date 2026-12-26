# Notas de estudio: Ciencias de la Computación y Programación

Libro de estudio personal en LaTeX: conceptos de ciencias de la computación (algoritmos, notación O, ordenamiento,
estructuras de datos, grafos, programación dinámica), Python y JavaScript, con ejemplos de Python (en `book/code/`) y de JavaScript que se ejecutan y tienen prueba.

## Leer el libro

El PDF ya compilado se baja de la [última Release](https://github.com/bfigueroa99/ciencias_computacionales/releases/latest);
sale de `main`, así que puede ir atrás de `dev`. El fuente está en [`book/`](book/) y su entrada es `book/main.tex`. El
PDF no se versiona: para tener el de hoy, se compila.

## Compilar el PDF

Hace falta TeX Live con `latexmk`. En Debian o Ubuntu:

```sh
sudo apt-get install latexmk texlive-latex-recommended texlive-latex-extra \
  texlive-lang-spanish texlive-fonts-recommended texlive-fonts-extra
cd book
latexmk -pdf -halt-on-error main.tex   # deja book/main.pdf
latexmk -c                             # borra los auxiliares; el PDF queda
```

Más detalle (qué paquetes usa el libro y cómo sumar un ejemplo) en [`book/README.md`](book/README.md).

## Probar los ejemplos

Desde la raíz, con Python 3.10 o posterior y pytest:

```sh
python3 -m pytest
```

Prueba el código de `book/code/`, el `.tex` (`tests/test_libro.py`), los listados de JavaScript si está `node`
(`tests/test_javascript.py`) y la herramienta del loop.

## Cómo crece

Un loop de mejora continua escribe, corrige y prueba el libro de a un cambio por iteración; cada cambio llega a la
rama `dev` por un PR con su puerta en verde (que compila el PDF), y el dueño promueve `dev` a `main`. El protocolo
está en [`LOOP.md`](LOOP.md) y la bitácora en [`loop/BITACORA.md`](loop/BITACORA.md).
