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
