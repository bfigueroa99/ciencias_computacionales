# ciencias_computacionales: notas para el agente

El libro de estudio de Benjamin («Notas de estudio: Ciencias de la Computación y Programación», en LaTeX, en
`book/`; entrada `book/main.tex`). Todo va en español.

- **Ramas**: `dev` es la de integración; `main` es el release y solo lo promueve el dueño. Nadie empuja a `main`, y
  a `dev` se llega por PR fusionado con commit de merge.
- **El loop**: `LOOP.md` (protocolo, directiva y lo que no se toca) y `.claude/skills/iteracion/SKILL.md`
  (`/iteracion`). Su herramienta es `loop/loop.py`; la bitácora, `loop/BITACORA.md` (se lee por la cola).
- **Puerta**: `python3 loop/loop.py puerta`, antes de cada PR. Un comando, un código: 0 verde. Revisa el `.tex`,
  corre las pruebas del código del libro con `pytest` y compila el PDF con `latexmk` (`python3 loop/loop.py entorno
  --instalar` instala TeX Live si falta).
- **El PDF** se compila con `latexmk -pdf main.tex` desde `book/`; ni el PDF ni los auxiliares se versionan.

<!-- skillsf99:enlace -->
## Skills y herramientas: skillsf99 y supermcp

Las skills de este repo salen de [skillsf99](https://github.com/bfigueroa99/skillsf99) y sus herramientas de
[supermcp](https://github.com/bfigueroa99/supermcp), los dos de la cuenta. Los comandos están en `ENLACE.md` de
skillsf99. Esto es para el agente que trabaja en el repo: las reglas de este archivo sobre ramas, puerta y
vendorizado siguen mandando, y lo que el proyecto construye (sus propios conectores, servidores MCP o skills para
quien lo usa) sigue sus reglas.

- **Buscar y elegir** una skill, también para un paso del loop: `elegir-skills` de skillsf99, y el modelo y el
  esfuerzo de cada paso con `elegir-modelo`. skillsf99 va primero; buscar afuera (`find-skills`, skills.sh) es solo
  para lo que su catálogo no tiene, y lo que sirva se anota para que entre a skillsf99.
- **Rotar**: cada iteración del loop suma, a las skills fijas de su tabla, una de turno: la que hace más que este repo
  no usa. La nombra `python3 "$SKILLSF99/loop/loop.py" rotar .` (`SKILLSF99` es el clon, en `dev`), con lo que hay que
  mirar y su ruta. Se lee entera, se usa en el trabajo y queda en el cuerpo de un commit de la iteración como
  `Skill-de-turno: <nombre>`. Si no se puede correr, sigue con la tabla y dilo.
- **Guardar** una skill nueva o mejorada: la que sirve a otros proyectos va a skillsf99 (PR a su `dev`, o un issue
  allí si esta sesión no puede) y vuelve aquí con `elegir.py copiar`; la que es solo de este repo vive en su carpeta
  de skills y skillsf99 la guarda en `propias/`. Nunca una instalación global ni `npx skills update`.
- **Herramientas**: un servidor MCP, una API o un programa de terminal se conecta como conector de supermcp, con
  versión fija y su aprobación, no suelto en este repo (`.mcp.json`) ni con la clave en el repo.
- **Sin los repos a mano**: en Claude Code en la nube, adjunta `bfigueroa99/skillsf99` (y `bfigueroa99/supermcp`
  si hace falta) con `add_repo`, de solo lectura. Si no se puede, sigue con lo que hay y dilo.
<!-- /skillsf99:enlace -->
