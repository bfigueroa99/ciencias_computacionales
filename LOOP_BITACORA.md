# Bitácora del loop (método skillsf99)

Una entrada por iteración: qué se hizo, por qué y cómo se verificó.

## 2026-12-11 · Iteración 1 · Higiene: artefactos de compilación fuera del repo

- **Qué:** se dejaron de versionar `book/main.lof` y `book/main.lot` (los genera LaTeX en cada compilación) y se
  amplió `book/.gitignore` con el resto de auxiliares habituales (`*.lof`, `*.lot`, `*.lol`, `*.bbl`, `*.blg`,
  `*.idx`, `*.nav`, `*.bcf`, `*.run.xml`, etc.).
- **Por qué:** al estar versionados, cada compilación ensuciaba el árbol y generaba diffs sin contenido real.
- **Verificación:** `git status` limpio tras el cambio; `git check-ignore book/main.lof book/main.lot` los reconoce.
