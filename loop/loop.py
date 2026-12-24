#!/usr/bin/env python3
"""Herramienta del loop de ciencias_computacionales (el libro de estudio en LaTeX). Solo biblioteca estándar.

Órdenes: contexto, turno, issues, reclamar, puerta, cierre, fusionada, check, entorno.
Lo que decide lee la rama de integración remota (origin/dev); la puerta y el cierre leen el árbol de trabajo.
El protocolo es LOOP.md; esta herramienta es su parte ejecutable.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INTEGRACION = "dev"
RELEASE = "main"
DUENO_REPO = "bfigueroa99/ciencias_computacionales"
BITACORA = "loop/BITACORA.md"
BASE_PUERTA = "loop/puerta_base.json"
VENCE_H = 6  # un reclamo vence antes del disparo siguiente que podría tomar el proyecto (la rotación da por perdida una corrida a las 6 h)

# La tabla de modos. LOOP.md §2 la repite y `check` comprueba que digan lo mismo.
MODOS = {
    "CONTENIDO": 3,   # llenar una sección vacía o corta del libro con una explicación de verdad
    "EJEMPLOS": 2,    # código del libro en book/code/, con su prueba, incluido con \lstinputlisting
    "CORRECCION": 2,  # errores técnicos, de español o de LaTeX en lo que ya está escrito
    "FORMATO": 1,     # preámbulo, portada, estilos de listings, estructura del libro
    "META": 1,        # el propio loop
}
ESPECIALES = ("REPARA", "RAMAS", "PEDIDO", "REPOSO")
CAMPOS = ("Qué", "Por qué", "Verificación", "Rinde", "Skills", "Revisión", "Issues", "PR")
RINDE = ("producto", "evidencia", "borde", "loop", "nada")
REVISION = ("subagente", "propia")
CONFIABLES = ("OWNER", "MEMBER", "COLLABORATOR")
ETIQ_FRENO = ("loop:ignorar", "loop:necesita-humano", "loop:en-curso")
PODRIDOS = (r"\btrig_\w+", r"\bsession_\w+", r"\bcron\b", r"cada \d+ ?h", r"\bloop/\d+\b", r"\bLoop \d+\b")
TOPE_PROMPT = 2500

# Códigos de salida
OK, ROJO, ENTORNO, SIGUE = 0, 1, 3, 124
RETOMAR, OCUPADA, SIN_PERMISO, SIN_REMOTO = 10, 11, 12, 13


# ---------------------------------------------------------------- utilidades

HIJOS: set[subprocess.Popen] = set()  # las órdenes de `sh` que están corriendo
CORTE = threading.Event()  # se cortó la puerta: no se deja correr ninguna orden más


def matar_grupo(p: subprocess.Popen) -> None:
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def sh(*args: str, cwd: Path | None = None, timeout: int = 120) -> subprocess.CompletedProcess:
    """Corre una orden; si se pasa del tiempo mata su grupo entero (latexmk deja hijos como pdflatex)."""
    p = subprocess.Popen(list(args), cwd=cwd or RAIZ, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         errors="replace", start_new_session=True)  # pdflatex escribe en latin-1 el texto que desborda
    HIJOS.add(p)
    try:
        if CORTE.is_set():
            matar_grupo(p)
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        matar_grupo(p)
        p.communicate()
        raise
    finally:
        HIJOS.discard(p)
    return subprocess.CompletedProcess(list(args), p.returncode, out, err)


def git(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return sh("git", *args, cwd=cwd)


def ahora(a) -> dt.datetime:
    v = getattr(a, "ahora", None) or os.environ.get("LOOP_AHORA")
    if v:
        return dt.datetime.fromisoformat(v.replace("Z", "+00:00"))
    return dt.datetime.now(dt.timezone.utc)


def ref(nombre: str, cwd: Path | None = None) -> str | None:
    r = git("rev-parse", "--verify", "-q", nombre + "^{commit}", cwd=cwd)
    return r.stdout.strip() if r.returncode == 0 else None


def es_ancestro(a: str, b: str, cwd: Path | None = None) -> bool:
    return git("merge-base", "--is-ancestor", a, b, cwd=cwd).returncode == 0


TODAS = "+refs/heads/*:refs/remotes/origin/*"


def traer(cwd: Path | None = None) -> subprocess.CompletedProcess:
    """Trae todas las ramas del remoto, con su historia entera.

    El clon que adjunta la sesión (add_repo) es de una sola rama y superficial: `git fetch origin` no trae origin/dev
    ni las loop/N (sin ellas no hay ramas propias, varadas ni número libre), y sin historia la ancestría falla.
    """
    try:
        # El clon queda con el refspec de todas las ramas: así `git push` también pone al día origin/loop/N (en uno de
        # una sola rama no lo hace, y `cierre` diría que la rama no está empujada) y un `git fetch` suelto las trae.
        if git("config", "--get-all", "remote.origin.fetch", cwd=cwd).stdout.split() != [TODAS]:
            git("config", "--replace-all", "remote.origin.fetch", TODAS, cwd=cwd)
        args = ["fetch", "-q", "--prune", "origin", TODAS]
        if git("rev-parse", "--is-shallow-repository", cwd=cwd).stdout.strip() == "true":
            args.insert(2, "--unshallow")
        return git(*args, cwd=cwd)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(["git", "fetch"], 124, "", "git fetch: tiempo agotado (el remoto no responde)")


def traer_o_avisar() -> bool:
    """Trae, y si no puede lo dice: lo que sigue se decide con las ramas que ya tiene este clon."""
    r = traer()
    if r.returncode != 0:
        print("aviso: no pude traer las ramas del remoto; decido con las que ya tiene este clon:",
              (r.stderr or r.stdout).strip()[:200])
    return r.returncode == 0


def leer_remoto(ruta: str, cwd: Path | None = None) -> str:
    r = git("show", f"origin/{INTEGRACION}:{ruta}", cwd=cwd)
    return r.stdout if r.returncode == 0 else ""


def hay_pytest() -> bool:
    return sh(sys.executable, "-c", "import pytest").returncode == 0


def gh_api(ruta: str) -> tuple[object | None, str]:
    if not shutil.which("gh"):
        return None, "no hay gh"
    try:
        r = sh("gh", "api", ruta, timeout=60)
    except subprocess.TimeoutExpired:
        return None, f"gh api {ruta}: tiempo agotado"
    if r.returncode != 0:
        return None, f"gh api {ruta}: {(r.stderr or r.stdout).strip()[:200]}"
    try:
        return json.loads(r.stdout), ""
    except json.JSONDecodeError:
        return None, f"gh api {ruta}: respuesta que no es JSON"


# ---------------------------------------------------------------- bitácora

ENCABEZADO = re.compile(r"^## Loop (\d+) · ([A-ZÁÉÍÓÚ]+(?: \(retoma\))?) · (\d{4}-\d{2}-\d{2})\s*$", re.M)


def entradas(texto: str) -> list[dict]:
    """Las entradas de la bitácora, en orden, con sus campos."""
    res = []
    marcas = list(ENCABEZADO.finditer(texto))
    for i, m in enumerate(marcas):
        fin = marcas[i + 1].start() if i + 1 < len(marcas) else len(texto)
        cuerpo = texto[m.end():fin]
        campos = {}
        for c in re.finditer(r"^- ([^:\n]+): ?(.*)$", cuerpo, re.M):
            campos[c.group(1).strip()] = c.group(2).strip()
        res.append({"n": int(m.group(1)), "modo": m.group(2).split(" ")[0], "fecha": m.group(3), "campos": campos})
    return res


def faltas_entrada(e: dict) -> list[str]:
    f = []
    for c in CAMPOS:
        if not e["campos"].get(c):
            f.append(f"falta el campo «{c}»")
    r = e["campos"].get("Rinde", "")
    if r and r.split()[0].strip(".,;") not in RINDE:
        f.append(f"«Rinde» tiene que empezar por uno de: {', '.join(RINDE)}")
    v = e["campos"].get("Revisión", "")
    if v and v.split()[0].strip(".,;") not in REVISION:
        f.append(f"«Revisión» tiene que empezar por uno de: {', '.join(REVISION)}")
    pr = e["campos"].get("PR", "")
    if pr and not re.match(r"^#\d+\b", pr):
        f.append("«PR» tiene que ser #K")
    if e["modo"] not in MODOS and e["modo"] not in ESPECIALES:
        f.append(f"modo desconocido: {e['modo']}")
    return f


# La misma forma que lee `rotar` (skillsf99, loop/rotar.py): si aquí pasara otra, la rotación no la vería.
SKILL_DE_TURNO = re.compile(r"^Skill-de-turno:[ \t]*`?(?!ninguna\b)[a-z0-9][a-z0-9-]*`?", re.M)
SIN_SKILL_DE_TURNO = re.compile(r"\bsin skill de turno: *\w", re.I)  # «<motivo>» sin llenar no es un motivo


def falta_skill_de_turno(mensajes: str, campo_skills: str) -> str:
    """Lo que falta de la rotación de skills, o "" si está: la línea en un commit de la rama o el motivo en «Skills».

    `rotar` lee lo usado de los commits: sin la línea, vuelve a nombrar la misma skill y la rotación no avanza.
    """
    if SKILL_DE_TURNO.search(mensajes) or SIN_SKILL_DE_TURNO.search(campo_skills):
        return ""
    return ("ningún commit de la rama lleva «Skill-de-turno: <nombre> (<qué cambió por ella>)» y el campo «Skills» "
            "no dice «sin skill de turno: <motivo>»")


# ---------------------------------------------------------------- turno

def elegir_modo(ents: list[dict], ramas_propias: list[str], pedidos: list[dict], hay_cambios_ajenos: bool) -> tuple[str, str]:
    """La escalera de LOOP.md §2, sin la base roja (eso lo decide la línea base de la iteración)."""
    if ramas_propias:
        return "RAMAS", "rama propia sin fusionar: " + ", ".join(ramas_propias)
    if pedidos:
        p = pedidos[0]
        return "PEDIDO", f"issue #{p['number']} del dueño: {p['title']}"
    ult = [e["campos"].get("Rinde", "").split(" ")[0].strip(".,;") for e in ents[-2:]]
    if len(ult) == 2 and all(r in ("nada", "loop") for r in ult) and not hay_cambios_ajenos:
        return "REPOSO", "las dos últimas iteraciones no rindieron hacia fuera y dev no cambió desde entonces; despierta con un issue del dueño o un cambio en dev"
    total = len(ents)
    mejor, deuda_mejor = None, -1
    for m, peso in MODOS.items():
        idx = [i for i, e in enumerate(ents) if e["modo"] == m]
        desde = total - idx[-1] - 1 if idx else total + len(MODOS)
        deuda = desde * peso
        if deuda > deuda_mejor:
            mejor, deuda_mejor = m, deuda
    return mejor, f"el modo con más deuda (iteraciones desde su última vez × peso = {deuda_mejor})"


def pedidos_abiertos(issues: list[dict]) -> list[dict]:
    res = []
    for i in issues:
        if "pull_request" in i:
            continue
        if i.get("author_association") not in CONFIABLES:
            continue
        etiquetas = {l["name"] if isinstance(l, dict) else l for l in i.get("labels", [])}
        if etiquetas & set(ETIQ_FRENO):
            continue
        res.append(i)
    return sorted(res, key=lambda i: i["number"])


def listar_issues() -> tuple[list[dict] | None, str]:
    datos, err = gh_api(f"repos/{DUENO_REPO}/issues?state=open&per_page=100")
    if datos is None:
        return None, err
    if not datos:
        control, err2 = gh_api(f"repos/{DUENO_REPO}/issues?state=all&per_page=1")
        if not control:
            return None, "listado vacío y el control (state=all) también: no comprobado" + (f" ({err2})" if err2 else "")
    return datos, ""


def ramas_loop(cwd: Path | None = None) -> list[tuple[int, str, str]]:
    """(N, rama, sha) de las ramas loop/N del remoto."""
    r = git("for-each-ref", "--format=%(refname:short) %(objectname)", "refs/remotes/origin/loop/", cwd=cwd)
    res = []
    for linea in r.stdout.splitlines():
        nombre, sha = linea.split()
        m = re.fullmatch(r"origin/loop/(\d+)", nombre)
        if m:
            res.append((int(m.group(1)), nombre[len("origin/"):], sha))
    return sorted(res)


def reclamo_de(sha_rama: str, cwd: Path | None = None) -> tuple[str, dt.datetime | None]:
    """La sesión y la hora del reclamo de una rama: el commit «loop N: reclamo» más reciente fuera de dev."""
    r = git("log", "--format=%H%x00%cI%x00%B%x01", f"origin/{INTEGRACION}..{sha_rama}", cwd=cwd)
    sesion, hora = "", None
    for bloque in r.stdout.split("\x01"):
        partes = bloque.strip().split("\x00")
        if len(partes) < 3:
            continue
        cuando = dt.datetime.fromisoformat(partes[1].replace("Z", "+00:00"))
        if hora is None or cuando > hora:
            hora = cuando
        m = re.search(r"^Sesión: (\S+)", partes[2], re.M)
        if m and not sesion:
            sesion = m.group(1)
    return sesion, hora


def clasificar_ramas(a, cwd: Path | None = None) -> dict:
    """Las ramas loop/N sin fusionar: propias, ajenas vigentes y varadas (ajenas vencidas)."""
    yo = sesion_actual()
    res = {"propias": [], "vigentes": [], "varadas": []}
    for n, rama, sha in ramas_loop(cwd):
        if es_ancestro(sha, f"origin/{INTEGRACION}", cwd):
            continue
        sesion, hora = reclamo_de(sha, cwd)
        if yo and sesion == yo:
            res["propias"].append(rama)
        elif hora and (ahora(a) - hora).total_seconds() < VENCE_H * 3600:
            res["vigentes"].append(f"{rama} ({sesion or 'sin sesión'}, desde {hora:%Y-%m-%d %H:%M}Z)")
        else:
            res["varadas"].append(rama)
    return res


def sesion_actual() -> str:
    return os.environ.get("LOOP_SESION") or os.environ.get("CLAUDE_CODE_SESSION_ID") or ""


def cambios_ajenos_desde(ent: dict, cwd: Path | None = None) -> bool:
    """¿dev recibió algo ajeno al loop desde que se fusionó la entrada `ent`?

    Solo cuenta la primera línea de padres de dev (los merges y lo que entró directo): los commits de una rama loop/N
    fusionada («Bitácora: loop N», el cambio, la revisión) son del loop aunque su asunto no lo diga. Contarlos dejaba
    el reposo inalcanzable: cada iteración traía los suyos. Se recorre desde la punta hasta el merge de `ent`; si ese
    merge no aparece (otro título, squash), se mira desde el día de la entrada.
    """
    n = ent["n"]
    del_n = re.compile(rf"^(Loop {n}\b|Merge (pull request #\d+ from \S+/)?(branch ')?loop/{n}\b)")
    r = git("log", "--first-parent", "--format=%s", f"origin/{INTEGRACION}", cwd=cwd)
    vistos = []
    for asunto in r.stdout.splitlines():
        if del_n.match(asunto):
            return any(not es_del_loop(s) for s in vistos)
        vistos.append(asunto)
    r = git("log", "--first-parent", "--format=%s", f"--since={ent['fecha']}T00:00:00Z", f"origin/{INTEGRACION}", cwd=cwd)
    return any(not es_del_loop(s) for s in r.stdout.splitlines())


def es_del_loop(asunto: str) -> bool:
    """Un commit del loop: los de sus iteraciones y el merge de una rama loop/N. El merge de otra rama es ajeno."""
    return bool(re.match(r"^(Loop \d+|loop \d+)\b", asunto) or re.match(r"^Merge (pull request #\d+ from \S+/)?(branch ')?loop/\d+\b", asunto))


def calcular_turno(a) -> tuple[str, str, list[str]]:
    avisos = []
    ents = entradas(leer_remoto(BITACORA))
    ramas = clasificar_ramas(a)
    issues, err = listar_issues()
    if issues is None:
        avisos.append(f"issues: no comprobado ({err})")
        issues = []
    ajenos = cambios_ajenos_desde(ents[-2]) if len(ents) >= 2 else True
    modo, motivo = elegir_modo(ents, ramas["propias"] + ramas["varadas"], pedidos_abiertos(issues), ajenos)
    return modo, motivo, avisos


def cmd_turno(a) -> int:
    traer_o_avisar()
    modo, motivo, avisos = calcular_turno(a)
    print(f"{modo}: {motivo}")
    for x in avisos:
        print("aviso:", x)
    return OK


def cmd_issues(a) -> int:
    issues, err = listar_issues()
    if issues is None:
        print("issues: no comprobado:", err)
        return ENTORNO
    pedidos = pedidos_abiertos(issues)
    otros = [i for i in issues if "pull_request" not in i and i not in pedidos]
    print(f"pedidos tomables: {len(pedidos)}")
    for i in pedidos:
        print(f"  #{i['number']} {i['title']}")
    for i in otros:
        etiquetas = ",".join(l["name"] for l in i.get("labels", []))
        if i.get("author_association") in CONFIABLES:
            print(f"  frenado #{i['number']} [{etiquetas}] {i['title']}")
        else:
            print(f"  de afuera #{i['number']} (no se abre)")
    return OK


def cmd_contexto(a) -> int:
    traer_o_avisar()
    modo, motivo, avisos = calcular_turno(a)
    print(f"Turno: {modo}: {motivo}")
    ramas = clasificar_ramas(a)
    print("Ramas propias sin fusionar:", ", ".join(ramas["propias"]) or "ninguna")
    print("Reclamos ajenos vigentes:", ", ".join(ramas["vigentes"]) or "ninguno")
    print("Varadas (ajenas vencidas):", ", ".join(ramas["varadas"]) or "ninguna")
    prs, err = gh_api(f"repos/{DUENO_REPO}/pulls?state=open&base={INTEGRACION}&per_page=100")
    if prs is None:
        print("PR abiertos contra dev: no comprobado:", err)
    else:
        print("PR abiertos contra dev:", ", ".join(f"#{p['number']} {p['head']['ref']}" for p in prs) or "ninguno")
    ents = entradas(leer_remoto(BITACORA))
    if ents:
        e = ents[-1]
        print(f"Última: Loop {e['n']} · {e['modo']} · {e['fecha']} · rinde {e['campos'].get('Rinde', '?')}")
        sig = next((x["campos"]["Siguiente"] for x in reversed(ents) if x["modo"] == modo and x["campos"].get("Siguiente")), "")
        if sig:
            print("Siguiente de la última de este modo:", sig)
        seguidas = 0
        for x in reversed(ents):
            if x["campos"].get("Revisión", "").startswith("propia"):
                seguidas += 1
            else:
                break
        if seguidas >= 3:
            print(f"Revisión propia en las últimas {seguidas}: si tienes Agent, revisa también esos merges")
    else:
        print("Última: ninguna (primera iteración)")
    for x in avisos:
        print("Aviso:", x)
    faltas = faltas_entorno()
    print("Entorno:", "LISTO" if not faltas else "FALTA " + "; ".join(faltas))
    return OK


# ---------------------------------------------------------------- reclamar

def siguiente_numero(cwd: Path | None = None) -> int:
    ns = [n for n, _, _ in ramas_loop(cwd)] + [e["n"] for e in entradas(leer_remoto(BITACORA, cwd))]
    return max(ns, default=0) + 1


def cmd_reclamar(a) -> int:
    cwd = Path(a.repo) if getattr(a, "repo", None) else None
    yo = sesion_actual()
    if not yo:
        print("reclamar: falta la sesión (CLAUDE_CODE_SESSION_ID o LOOP_SESION)")
        return ENTORNO
    f = traer(cwd)
    if f.returncode != 0:
        print("reclamar: sin remoto:", f.stderr.strip()[:200])
        return SIN_REMOTO
    ramas = clasificar_ramas(a, cwd)
    if ramas["propias"]:
        print(f"Retomar: {ramas['propias'][0]} es de esta sesión")
        return RETOMAR
    for _ in range(3):
        n = siguiente_numero(cwd)
        rama = f"loop/{n}"
        msj = f"loop {n}: reclamo\n\nSesión: {yo}\nModo: {a.modo}\n"
        arbol = git("rev-parse", f"origin/{INTEGRACION}^{{tree}}", cwd=cwd).stdout.strip()
        c = sh("git", "commit-tree", arbol, "-p", f"origin/{INTEGRACION}", "-m", msj, cwd=cwd)
        if c.returncode != 0:
            print("reclamar: no pude crear el commit:", c.stderr.strip())
            return ROJO
        sha = c.stdout.strip()
        p = git("push", "-q", "origin", f"{sha}:refs/heads/{rama}", cwd=cwd)
        if p.returncode == 0:
            git("branch", "-f", rama, sha, cwd=cwd)
            print(rama)
            return OK
        err = p.stderr
        if re.search(r"403|denied|not allowed|permission", err, re.I):
            print("reclamar: sin permiso:", err.strip()[:200])
            return SIN_PERMISO
        if not re.search(r"rejected|already exists|fetch first|stale", err, re.I):
            print("reclamar: sin remoto:", err.strip()[:200])
            return SIN_REMOTO
        traer(cwd)
    print("reclamar: Ocupada (tres choques seguidos)")
    return OCUPADA


# ---------------------------------------------------------------- puerta

CARPETAS_PRUEBA = ("book/code", "tests")


def archivos_prueba(raiz: Path | None = None) -> list[str]:
    raiz = raiz or RAIZ
    res = []
    for c in CARPETAS_PRUEBA:
        d = raiz / c
        if d.is_dir():
            res += [str(p.relative_to(raiz)) for p in d.glob("**/test_*.py")]
    return sorted(res)


# Cada proceso carga todas las pruebas con el cargador de unittest (respeta `load_tests`, subclases y clases generadas) y
# corre las clases que le tocan: el conjunto es el mismo que con un solo proceso, y no se arma leyendo el texto.
PARTE_DE_PRUEBAS = """
import sys, unittest
i, n = int(sys.argv[1]), int(sys.argv[2])
def casos(s):
    for x in s:
        yield from casos(x) if isinstance(x, unittest.TestSuite) else [x]
todas = list(casos(unittest.defaultTestLoader.loadTestsFromName("loop.test_loop")))
clases = list(dict.fromkeys(type(x) for x in todas))
mias = [x for x in todas if clases.index(type(x)) % n == i]
r = unittest.TextTestRunner(verbosity=0).run(unittest.TestSuite(mias))
print()  # una prueba pudo imprimir sin salto final
print("PARTE", len(mias), len(todas))
sys.exit(not r.wasSuccessful())
"""


def paso_loop(raiz: Path | None = None) -> tuple[str, str]:
    """Las pruebas de la herramienta, repartidas por clase en procesos: casi todo su tiempo es esperar a git.

    Una clase no puede apoyarse en lo que otra dejó en el módulo: pueden correr en procesos distintos.
    """
    from concurrent.futures import ThreadPoolExecutor
    n = max(2, min(4, os.cpu_count() or 1))

    def correr(i: int) -> subprocess.CompletedProcess:
        return sh(sys.executable, "-c", PARTE_DE_PRUEBAS, str(i), str(n), cwd=raiz or RAIZ, timeout=300)

    with ThreadPoolExecutor(max_workers=n) as grupo:
        partes = list(grupo.map(correr, range(n)))
    rojas = [r.stderr for r in partes if r.returncode != 0]
    if rojas:  # primero los nombres: la puerta corta un detalle largo
        nombres = re.findall(r"^(?:FAIL|ERROR|UNEXPECTED SUCCESS): .*", "\n".join(rojas), re.M)
        return "rojo", "\n".join(["pruebas en rojo:", *nombres, *(r[-700:] for r in rojas)])
    cuentas = [re.findall(r"^PARTE (\d+) (\d+)$", r.stdout, re.M) for r in partes]
    if not all(cuentas):
        return "rojo", "una parte terminó sin decir cuántas pruebas corrió"
    corrieron, todas = sum(int(c[-1][0]) for c in cuentas), int(cuentas[0][-1][1])
    if corrieron != todas or not todas:
        return "rojo", f"corrieron {corrieron} pruebas de {todas}"
    return "verde", f"{corrieron} pruebas"


def paso_check() -> tuple[str, str]:
    errores = validar()
    return ("verde", "ok") if not errores else ("rojo", "\n".join(errores))


PRUEBAS_JS = "tests/test_javascript.py"
FALTA_NODE = "no hay node, y los listados de JavaScript se prueban con él (versión 18 o más, de nodejs.org)"


def paso_pruebas(base: dict) -> tuple[str, str]:
    arch = archivos_prueba()
    if not arch:
        if base.get("pruebas", 0) > 0:
            return "rojo", f"no hay pruebas y la base dice {base['pruebas']}"
        return "verde", "0 pruebas (base 0)"
    if not hay_pytest():
        return "entorno", "no hay pytest (python3 loop/loop.py entorno --instalar)"
    if PRUEBAS_JS in arch and not shutil.which("node"):
        return "entorno", FALTA_NODE  # se saltarían, y lo que no corrió no aprueba
    r = sh(sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *arch, timeout=600)
    m = re.search(r"(\d+) passed", r.stdout)
    n = int(m.group(1)) if m else 0
    if r.returncode != 0:
        fallas = [l for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR", "E "))][:30]
        return "rojo", "\n".join(fallas) or r.stdout[-1500:]
    if n < base.get("pruebas", 0):
        return "rojo", f"{n} pruebas, menos que la base ({base['pruebas']})"
    return "verde", f"{n} pruebas (base {base.get('pruebas', 0)})"


# ---------------------------------------------------------------- el libro sin TeX

LIBRO = "book"
PRINCIPAL = "book/main.tex"
ENTRADA_TEX = re.compile(r"\\(input|include)\{([^}]+)\}")
LISTADO = re.compile(r"\\lstinputlisting(?:\[[^\]]*\])?\{([^}]+)\}")
ETIQUETA = re.compile(r"\\label\{([^}]+)\}")
VERBATIM = ("lstlisting", "verbatim", "minted", "comment")


def sin_comentarios(linea: str) -> str:
    """La línea sin su comentario: el primer % que no va escapado."""
    m = re.search(r"(?<!\\)%", linea)
    return linea[:m.start()] if m else linea


def faltas_tex(texto: str, nombre: str) -> list[str]:
    """Llaves y entornos que no cierran en un .tex. El contenido de lstlisting y verbatim no se mira."""
    f = []
    pila: list[tuple[str, int]] = []
    llaves = 0
    en_verbatim = None
    for n, linea in enumerate(texto.splitlines(), 1):
        if en_verbatim:
            if re.search(r"\\end\{" + re.escape(en_verbatim) + r"\}", linea):
                pila.pop()
                en_verbatim = None
            continue
        linea = sin_comentarios(linea)
        limpia = re.sub(r"\\[{}]", "", linea)
        llaves += limpia.count("{") - limpia.count("}")
        if llaves < 0:
            f.append(f"{nombre}:{n}: una llave cierra sin haber abierto")
            llaves = 0
        for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", linea):
            tipo, env = m.groups()
            if tipo == "begin":
                pila.append((env, n))
                if env in VERBATIM and not re.search(r"\\end\{" + re.escape(env) + r"\}", linea[m.end():]):
                    en_verbatim = env
                    break
            elif not pila:
                f.append(f"{nombre}:{n}: \\end{{{env}}} sin \\begin")
            elif pila[-1][0] != env:
                f.append(f"{nombre}:{n}: \\end{{{env}}} cierra \\begin{{{pila[-1][0]}}} de la línea {pila[-1][1]}")
                pila.pop()
            else:
                pila.pop()
    if llaves > 0:
        f.append(f"{nombre}: quedan {llaves} llaves sin cerrar")
    for env, n in pila:
        f.append(f"{nombre}:{n}: \\begin{{{env}}} sin \\end")
    return f


def revisar_libro(raiz: Path | None = None) -> list[str]:
    """Lo que se puede comprobar del libro sin TeX: entradas que existen, llaves y entornos, etiquetas únicas."""
    raiz = raiz or RAIZ
    libro = raiz / LIBRO
    principal = raiz / PRINCIPAL
    if not principal.exists():
        return [f"falta {PRINCIPAL}"]
    faltas, etiquetas = [], {}
    pendientes, vistos = [principal], set()
    while pendientes:
        p = pendientes.pop(0)
        if p in vistos:
            continue
        vistos.add(p)
        nombre = str(p.relative_to(raiz))
        texto = p.read_text(encoding="utf-8")
        faltas += faltas_tex(texto, nombre)
        codigo = "\n".join(sin_comentarios(l) for l in texto.splitlines())
        for m in ENTRADA_TEX.finditer(codigo):
            destino = libro / m.group(2)
            if destino.suffix != ".tex":
                destino = destino.with_name(destino.name + ".tex")
            if destino.exists():
                pendientes.append(destino)
            else:
                faltas.append(f"{nombre}: \\{m.group(1)}{{{m.group(2)}}} apunta a un archivo que no existe")
        for m in LISTADO.finditer(codigo):
            if not (libro / m.group(1)).exists():
                faltas.append(f"{nombre}: \\lstinputlisting{{{m.group(1)}}} apunta a un archivo que no existe")
        for m in ETIQUETA.finditer(codigo):
            if m.group(1) in etiquetas:
                faltas.append(f"{nombre}: la etiqueta {m.group(1)} ya está en {etiquetas[m.group(1)]}")
            etiquetas.setdefault(m.group(1), nombre)
    for p in sorted(libro.glob("chapters/*.tex")):
        if p not in vistos:
            faltas.append(f"{p.relative_to(raiz)} no lo incluye el libro")
    return faltas


def paso_libro() -> tuple[str, str]:
    faltas = revisar_libro()
    if faltas:
        return "rojo", "\n".join(faltas)
    return "verde", "entradas, llaves, entornos y etiquetas en orden"


# Los paquetes de TeX Live (Debian/Ubuntu) con que compila el libro; book/README.md los repite.
PAQUETES_TEX = ("latexmk", "texlive-latex-recommended", "texlive-latex-extra", "texlive-lang-spanish",
                "texlive-fonts-recommended", "texlive-fonts-extra")


TOPE_PDF_S = 600


def con_su_archivo(texto: str) -> list[str]:
    """Las cajas desbordadas de un main.log, cada una con el archivo que se leía: TeX solo dice las líneas.

    TeX escribe «(ruta» al abrir un archivo y «)» al cerrarlo (tex.web §537 y §362). El trozo de párrafo que sigue a
    un aviso de caja puede traer paréntesis del libro, que no abren ni cierran nada.
    """
    desbordes, abiertos, en_caja = [], [], False
    for linea in texto.splitlines():
        if re.match(r"(Over|Under)full \\[hv]box ", linea):
            en_caja = True
            if linea.startswith("Overfull"):
                ruta = next((a for a in reversed(abiertos) if a), "main.tex")
                desbordes.append(f"{Path(ruta).name if Path(ruta).is_absolute() else ruta.removeprefix('./')}: {linea}")
            continue
        if en_caja and linea.strip():
            continue
        en_caja = False
        for m in re.finditer(r"\((\S*?\.\w+(?=[\s()]|$))?|\)", linea):
            if m[0] != ")":
                abiertos.append(m[1])
            elif abiertos:
                abiertos.pop()
    return desbordes


def paso_pdf(libro: Path | None = None, base: dict | None = None) -> tuple[str, str]:
    """Compila book/main.tex en un directorio aparte (no ensucia book/). Pedido del dueño en el issue #3.

    Una caja desbordada es texto que se sale del margen en el PDF (una ruta larga, una línea de código): la cantidad no
    sube de la base (`cajas_desbordadas` en loop/puerta_base.json), igual que las pruebas.
    """
    libro = libro or RAIZ / "book"
    if not shutil.which("latexmk"):
        return "entorno", "no hay latexmk (python3 loop/loop.py entorno --instalar)"
    if instalando(dir_instalacion()):
        return "entorno", "TeX Live todavía se instala (python3 loop/loop.py entorno --instalar)"
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        try:
            r = sh("latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", f"-outdir={d}", "main.tex",
                   cwd=libro, timeout=TOPE_PDF_S)
        except subprocess.TimeoutExpired:
            return "rojo", f"latexmk no terminó en {TOPE_PDF_S} s"
        log = Path(d, "main.log")
        texto = log.read_text(encoding="utf-8", errors="replace") if log.exists() else (r.stdout + r.stderr)
        if r.returncode != 0:
            errores = [l for l in texto.splitlines() if l.startswith(("!", "l."))] or texto.splitlines()[-10:]
            return "rojo", "latexmk falló:\n" + "\n".join(errores[:20])
        sueltas = sorted(set(re.findall(r"LaTeX Warning: (?:Reference|Citation) `([^']+)'[^\n]*undefined", texto)))
        if sueltas or "There were undefined references" in texto:
            return "rojo", "referencias sin definir (salen «??» en el PDF): " + (", ".join(sueltas) or "ver main.log")
        m = re.search(r"Output written on \S+ \((\d+) pages?", texto)
        paginas = f"{m.group(1)} páginas" if m else "sin el número de páginas"
        desbordes = con_su_archivo(texto)
        tope = (base or {}).get("cajas_desbordadas", 0)
        if len(desbordes) > tope:
            return "rojo", (f"{len(desbordes)} cajas desbordadas, más que la base ({tope}): texto que se sale del margen\n"
                            + "\n".join(desbordes[:20]))
        return "verde", f"el PDF compila ({paginas}, {len(desbordes)} cajas desbordadas, base {tope})"


SECRETOS = re.compile(r"(ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9_-]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")


def paso_secretos() -> tuple[str, str]:
    r = git("ls-files")
    hallados = []
    for ruta in r.stdout.splitlines():
        p = RAIZ / ruta
        if not p.is_file() or p.stat().st_size > 2_000_000 or ruta.startswith("loop/test_"):
            continue
        try:
            texto = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if SECRETOS.search(texto):
            hallados.append(ruta)
    return ("verde", "sin secretos") if not hallados else ("rojo", "posibles secretos en: " + ", ".join(hallados))


SENSIBLES = ("loop/loop.py", "loop/puerta_base.json", ".claude/hooks/guardia.py", ".claude/settings.json", "loop/protegidas.json")


def es_prueba(ruta: str) -> bool:
    return bool(re.search(r"(^|/)test_[\w-]*\.py$", ruta))


def paso_frontera() -> tuple[str, str]:
    """Borrar pruebas o tocar la puerta pasa solo con una línea «Frontera: <motivo>» en un commit propio."""
    base = git("merge-base", "HEAD", f"origin/{INTEGRACION}").stdout.strip()
    if not base:
        return "entorno", f"no encuentro la base con origin/{INTEGRACION}"
    diff = git("diff", "--name-status", base).stdout.splitlines()
    sin_commit = git("status", "--porcelain").stdout.splitlines()
    tocados = []
    for linea in diff:
        estado, *rutas = linea.split("\t")
        for ruta in rutas:
            if ruta in SENSIBLES or (estado.startswith("D") and es_prueba(ruta)):
                tocados.append(ruta)
    for linea in sin_commit:
        ruta = linea[3:]
        if ruta in SENSIBLES or (linea[:2].strip() == "D" and es_prueba(ruta)):
            tocados.append(ruta + " (sin commitear)")
    if not tocados:
        return "verde", "nada en la frontera"
    msjs = git("log", "--format=%B", f"{base}..HEAD").stdout
    if re.search(r"^Frontera: \S", msjs, re.M) and not any("sin commitear" in t for t in tocados):
        return "verde", "frontera declarada: " + ", ".join(sorted(set(tocados)))
    return "rojo", "toca la frontera sin «Frontera: <motivo>» en un commit: " + ", ".join(sorted(set(tocados)))


def ruta_sello() -> Path:
    """El sello vive en el directorio git del worktree (no se commitea), resuelto desde RAIZ y no desde el cwd."""
    r = git("rev-parse", "--git-path", "loop-sello")
    return (RAIZ / (r.stdout.strip() or ".git/loop-sello")).resolve()


def cmd_puerta(a) -> int:
    try:
        base = json.loads((RAIZ / BASE_PUERTA).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"puerta: no pude leer {BASE_PUERTA}: {e}")
        return ROJO
    pasos = [("loop", paso_loop), ("check", paso_check), ("pruebas", lambda: paso_pruebas(base)),
             ("libro", paso_libro), ("pdf", lambda: paso_pdf(base=base)), ("secretos", paso_secretos), ("frontera", paso_frontera)]

    def evaluar(fn) -> tuple[str, str]:
        try:
            return fn()
        except Exception as e:  # una puerta que no se pudo evaluar no está aprobada
            return "rojo", f"el paso reventó: {e!r}"

    from concurrent.futures import ThreadPoolExecutor
    peor = OK
    with ThreadPoolExecutor(max_workers=len(pasos)) as grupo:
        try:
            resultados = list(grupo.map(evaluar, [fn for _, fn in pasos]))  # corren a la vez; `map` los devuelve en su orden
        except KeyboardInterrupt:  # sin esto, Ctrl-C esperaría a que terminen las pruebas y el PDF
            CORTE.set()
            for p in list(HIJOS):
                matar_grupo(p)
            raise
    for (nombre, _), (estado, detalle) in zip(pasos, resultados):
        print(f"{nombre}: {estado}: {detalle.splitlines()[0] if detalle else ''}")
        if estado != "verde":
            for l in detalle.splitlines()[1:40]:
                print("   ", l)
        if estado == "rojo":
            peor = ROJO
        elif estado == "entorno" and peor == OK:
            peor = ENTORNO
    limpio = not git("status", "--porcelain", "--untracked-files=no").stdout.strip()
    if peor == OK:
        if limpio:
            arbol = git("rev-parse", "HEAD^{tree}").stdout.strip()
            ruta_sello().write_text(arbol + "\n", encoding="utf-8")
            print(f"puerta: VERDE (sello {arbol[:12]})")
        else:
            print("puerta: VERDE sin sello (hay cambios sin commitear; commitea y vuelve a correrla para sellar)")
    else:
        print("puerta: " + ("ROJO" if peor == ROJO else "ENTORNO INCOMPLETO (no aprueba)"))
    return peor


# ---------------------------------------------------------------- cierre y fusionada

def cmd_cierre(a) -> int:
    n = a.n
    faltas = []
    if git("status", "--porcelain").stdout.strip():
        faltas.append("el árbol tiene cambios sin commitear")
    ents = [e for e in entradas((RAIZ / BITACORA).read_text(encoding="utf-8")) if e["n"] == n]
    if not ents:
        faltas.append(f"no hay entrada «## Loop {n} · MODO · AAAA-MM-DD» en {BITACORA}")
    else:
        faltas += faltas_entrada(ents[-1])
    sello = ruta_sello()
    if not sello.exists():
        faltas.append("no hay sello: corre la puerta en verde con el árbol commiteado")
    else:
        arbol = sello.read_text(encoding="utf-8").strip()
        otros = [x for x in git("diff", "--name-only", arbol, "HEAD^{tree}").stdout.splitlines() if x != BITACORA]
        if otros:
            faltas.append("cambió después del sello, además de la bitácora: " + ", ".join(otros))
    cabeza = ref("HEAD")
    remota = ref(f"origin/loop/{n}")
    en_dev = cabeza and es_ancestro(cabeza, f"origin/{INTEGRACION}")
    if ents and not en_dev:  # ya fusionada, el rango contra dev queda vacío y no hay nada que mirar
        mensajes = git("log", "--format=%B", f"origin/{INTEGRACION}..HEAD").stdout
        falta = falta_skill_de_turno(mensajes, ents[-1]["campos"].get("Skills", ""))
        if falta:
            faltas.append(falta)
    if not en_dev and remota != cabeza:
        faltas.append(f"loop/{n} no está empujada con este HEAD (git push -u origin HEAD:loop/{n})")
    if faltas:
        for f in faltas:
            print("FALTA", f)
        return ROJO
    print(f"cierre {n}: listo" + (" (ya en dev)" if en_dev else ""))
    return OK


def cmd_fusionada(a) -> int:
    traer_o_avisar()
    for r in (f"origin/loop/{a.n}", f"loop/{a.n}"):
        sha = ref(r)
        if sha:
            if es_ancestro(sha, f"origin/{INTEGRACION}"):
                print(f"fusionada: {r} ({sha[:12]}) está en origin/{INTEGRACION}")
                return OK
            print(f"no fusionada: {r} ({sha[:12]}) no está en origin/{INTEGRACION}")
            return ROJO
    print(f"no encuentro loop/{a.n} ni en el remoto ni local")
    return ROJO


# ---------------------------------------------------------------- check (validador del loop)

def prompt_canonico(texto: str) -> str | None:
    m = re.search(r"## La tarea programada.*?```text\n(.*?)```", texto, re.S)
    return m.group(1) if m else None


def modos_de_loop_md(texto: str) -> dict[str, int]:
    m = re.search(r"## 2\. Modos y turno(.*?)\n## ", texto, re.S)
    res = {}
    if m:
        for fila in re.finditer(r"^\| \*\*([A-Z]+)\*\* \| (\d+) \|", m.group(1), re.M):
            res[fila.group(1)] = int(fila.group(2))
    return res


def validar(raiz: Path = RAIZ) -> list[str]:
    errores = []
    loop_md = (raiz / "LOOP.md").read_text(encoding="utf-8") if (raiz / "LOOP.md").exists() else ""
    skill = raiz / ".claude/skills/iteracion/SKILL.md"
    skill_md = skill.read_text(encoding="utf-8") if skill.exists() else ""
    if not loop_md:
        errores.append("falta LOOP.md")
    if not skill_md:
        errores.append("falta .claude/skills/iteracion/SKILL.md")
    for nombre, texto, tope in (("LOOP.md", loop_md, 28_000), ("SKILL.md", skill_md, 20_000)):
        if len(texto.encode()) > tope:
            errores.append(f"{nombre} pasa de {tope} bytes: ya no cabe en una lectura")
    p = prompt_canonico(loop_md)
    if p is None:
        errores.append("LOOP.md no trae el prompt en «## La tarea programada» (bloque ```text)")
    else:
        if len(p.encode()) > TOPE_PROMPT:
            errores.append(f"el prompt pasa de {TOPE_PROMPT} bytes")
        for pat in PODRIDOS:
            if re.search(pat, p):
                errores.append(f"el prompt trae un hecho que se pudre: /{pat}/")
        if ".claude/skills/iteracion/SKILL.md" not in p:
            errores.append("el prompt no manda leer .claude/skills/iteracion/SKILL.md")
    tabla = modos_de_loop_md(loop_md)
    if tabla != MODOS:
        errores.append(f"la tabla de modos de LOOP.md §2 {tabla} no es la del código {MODOS}")
    # Rutas y órdenes que nombran el protocolo y la skill
    for nombre, texto in (("LOOP.md", loop_md), ("SKILL.md", skill_md)):
        for ruta in set(re.findall(r"`((?:loop|book|tests|\.claude)/[\w./-]+\.\w+)`", texto)):
            if not (raiz / ruta).exists() and not ruta.startswith(("tests/", "book/code/")):
                errores.append(f"{nombre} nombra {ruta}, que no existe")
        for orden in set(re.findall(r"loop/loop\.py (\w+)", texto)):
            if orden not in ORDENES:
                errores.append(f"{nombre} nombra la orden «{orden}», que loop.py no tiene")
    # Permisos y guardia
    try:
        cfg = json.loads((raiz / ".claude/settings.json").read_text(encoding="utf-8"))
        hooks = json.dumps(cfg.get("hooks", {}))
        if "guardia.py" not in hooks:
            errores.append(".claude/settings.json no registra la guardia")
        deny = " ".join(cfg.get("permissions", {}).get("deny", []))
        for d in ("--force", RELEASE, "create_trigger", "update_trigger", "delete_trigger"):
            if d not in deny:
                errores.append(f".claude/settings.json no niega «{d}»")
    except (OSError, json.JSONDecodeError) as e:
        errores.append(f".claude/settings.json ilegible: {e}")
    if not (raiz / ".claude/hooks/guardia.py").exists():
        errores.append("falta .claude/hooks/guardia.py")
    # Skills por paso: si hay skillsf99 a mano, cada skill nombrada en la tabla existe
    sf = os.environ.get("SKILLSF99")
    m = re.search(r"## Skills por paso(.*?)\n## ", skill_md, re.S)
    if m and sf and Path(sf, "skills").is_dir():
        for s in set(re.findall(r"^\| [^|]+ \| `([\w-]+)` \|", m.group(1), re.M)):
            if not Path(sf, "skills", s).is_dir() and not (raiz / ".claude/skills" / s).is_dir():
                errores.append(f"la tabla de skills nombra «{s}», que no está en skillsf99 ni en el repo")
    return errores


def cmd_check(a) -> int:
    errores = validar()
    for e in errores:
        print("ERROR", e)
    if not os.environ.get("SKILLSF99"):
        print("aviso: sin SKILLSF99, la tabla de skills no se comprobó contra el catálogo")
    print("check: ok" if not errores else f"check: {len(errores)} errores")
    return OK if not errores else ROJO


# ---------------------------------------------------------------- entorno

# La instalación de TeX Live tarda más de lo que dura una llamada de shell (la herramienta corta a los 600 s en
# primer plano) y cortarla deja dpkg a medias: corre desacoplada, en su propia sesión, y `entorno --instalar` la espera
# en tramos. Si vuelve con SIGUE (124), la llamada siguiente se engancha a la misma instalación (crear-loop §7).
TRAMO_S = 540
INSTALACION = "loop-tex"


def dir_instalacion() -> Path:
    """En el directorio git común: no ensucia el árbol y la ven todos los worktrees del clon."""
    r = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=RAIZ, capture_output=True, text=True, timeout=60)
    d = Path(r.stdout.strip() or ".git")
    return (d if d.is_absolute() else RAIZ / d) / INSTALACION


def orden_instalar_tex() -> list[str]:
    pre = "" if os.geteuid() == 0 else ("sudo -n " if shutil.which("sudo") else "")
    return ["sh", "-c", f"export DEBIAN_FRONTEND=noninteractive; "
            f"{pre}dpkg --configure -a; "  # una instalación cortada a la mitad deja dpkg interrumpido
            f"{pre}apt-get update -qq || echo 'aviso: apt-get update falló'; "
            f"exec {pre}apt-get install -y -qq --no-install-recommends {' '.join(PAQUETES_TEX)}"]


def boot_id() -> str:
    try:
        return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except OSError:
        return ""


def vivo(pid: int, boot: str) -> bool:
    """Un PID que existe, no es zombi y es de este arranque de la máquina (otro arranque pudo reusar el número)."""
    if not pid or (boot and boot != boot_id()):
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, IndexError):
        return True


def leer_archivo(p: Path) -> str:
    return p.read_text(errors="replace").strip() if p.exists() else ""


# Lanza la orden en una sesión nueva, anota su PID y sale: la orden queda huérfana y nadie la deja zombi.
LANZADOR = ("import os, subprocess, sys; "
            "p = subprocess.Popen(sys.argv[2:], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, "
            "stderr=subprocess.DEVNULL, start_new_session=True); "
            "open(sys.argv[1], 'w').write(str(p.pid) + chr(10)); os._exit(0)")


def instalando(d: Path) -> int:
    """El PID de una instalación que todavía corre, o 0. Con dpkg a medias, `latexmk` puede existir sin que TeX sirva."""
    pid = int(leer_archivo(d / "pid") or 0)
    return pid if pid and not (d / "fin").exists() and vivo(pid, leer_archivo(d / "boot")) else 0


def instalar_tex(d: Path, orden: list[str], tramo: float = TRAMO_S) -> int:
    """Lanza la orden desacoplada, o se engancha a la que ya corre, y la espera hasta `tramo` segundos.

    0 o el código con que terminó; SIGUE si todavía corre (se vuelve a llamar). El código queda en `d/fin`, que lo
    escribe la propia sesión desacoplada, así que vale aunque nadie la esté esperando cuando termina.
    """
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "candado", "w") as candado:
        fcntl.flock(candado, fcntl.LOCK_EX)  # dos llamadas a la vez no lanzan dos instalaciones
        pid = instalando(d)
        if pid:
            print(f"TeX Live: enganchada a la instalación en curso (pid {pid})")
        else:
            pid = int(leer_archivo(d / "pid") or 0)
            if pid and not (d / "fin").exists():
                print(f"TeX Live: la instalación anterior (pid {pid}) murió sin terminar; la lanzo de nuevo")
            for nombre in ("fin", "pid", "log"):
                (d / nombre).unlink(missing_ok=True)
            guion = f'{{ "$@"; }} > "{d}/log" 2>&1 < /dev/null; echo $? > "{d}/fin.tmp"; mv "{d}/fin.tmp" "{d}/fin"'
            (d / "boot").write_text(boot_id() + "\n")
            subprocess.run([sys.executable, "-c", LANZADOR, str(d / "pid"), "sh", "-c", guion, "sh", *orden],
                           check=True, timeout=60)
            pid = int(leer_archivo(d / "pid") or 0)
            print(f"TeX Live: instalación lanzada aparte (pid {pid}); se espera hasta {tramo:g} s por llamada")
    limite = time.monotonic() + tramo
    while not (d / "fin").exists():
        if not vivo(pid, leer_archivo(d / "boot")):
            if (d / "fin").exists():
                break
            print(f"TeX Live: la instalación (pid {pid}) murió sin terminar; vuelve a llamar para lanzarla de nuevo")
            return ROJO
        if time.monotonic() >= limite:
            print(f"TeX Live: sigue instalándose (pid {pid}); el registro está en {d / 'log'}")
            return SIGUE
        time.sleep(1)
    codigo = int(leer_archivo(d / "fin") or 1)
    if codigo != 0:
        print(f"TeX Live: la instalación terminó con {codigo}:")
        for linea in leer_archivo(d / "log").splitlines()[-15:]:
            print("   ", linea)
        return ROJO if codigo == SIGUE else codigo
    print("TeX Live: instalado")
    return OK


def faltas_entorno() -> list[str]:
    f = []
    if not shutil.which("git"):
        f.append("no hay git")
    if not hay_pytest():
        f.append("no hay pytest (python3 loop/loop.py entorno --instalar)")
    if (RAIZ / PRUEBAS_JS).exists() and not shutil.which("node"):
        f.append(FALTA_NODE)
    if not shutil.which("latexmk"):
        f.append("no hay latexmk (python3 loop/loop.py entorno --instalar)")
    elif instalando(dir_instalacion()):
        f.append("TeX Live todavía se instala (python3 loop/loop.py entorno --instalar)")
    if not ref(f"origin/{INTEGRACION}"):
        f.append(f"no hay origin/{INTEGRACION} (python3 loop/loop.py entorno: trae todas las ramas)")
    return f


def cmd_entorno(a) -> int:
    inicio = time.monotonic()
    t = traer()
    if t.returncode != 0:
        print("aviso: no pude traer las ramas del remoto:", (t.stderr or t.stdout).strip()[:200])
    if a.instalar and not hay_pytest():
        try:
            r = sh(sys.executable, "-m", "pip", "install", "-q", "pytest", timeout=300)
            print("pip install pytest:", "ok" if r.returncode == 0 else (r.stderr or r.stdout)[-500:])
        except subprocess.TimeoutExpired:
            print("pip install pytest: tiempo agotado")
    if a.instalar and (not shutil.which("latexmk") or instalando(dir_instalacion())):
        if shutil.which("apt-get"):
            # Lo que esta llamada ya gastó (traer, pip) sale del tramo, para que la llamada entera quepa en la del shell.
            tramo = max(30.0, TRAMO_S - (time.monotonic() - inicio))
            codigo = instalar_tex(dir_instalacion(), orden_instalar_tex(), tramo)
            if codigo == SIGUE:
                print("TeX Live sigue instalándose aparte: vuelve a llamar `python3 loop/loop.py entorno --instalar`")
                return SIGUE
        else:
            print("aviso: no hay apt-get; instala TeX Live con latexmk a mano (book/README.md)")
    if ref(f"origin/{INTEGRACION}"):
        r = git("fetch", "-q", ".", f"refs/remotes/origin/{INTEGRACION}:refs/heads/{INTEGRACION}")
        if r.returncode != 0:
            print(f"aviso: la rama local {INTEGRACION} no se pudo adelantar (tiene commits propios o es la de un worktree); no se tocó")
    faltas = faltas_entorno()
    print("LISTO" if not faltas else "FALTA " + "; ".join(faltas))
    return OK if not faltas else ENTORNO


# ---------------------------------------------------------------- main

ORDENES = {"contexto", "turno", "issues", "reclamar", "puerta", "cierre", "fusionada", "check", "entorno"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="loop.py", description=__doc__)
    ap.add_argument("--ahora", help="fecha fija (ISO, UTC) para lo que depende del reloj")
    sub = ap.add_subparsers(dest="orden", required=True)
    sub.add_parser("contexto", help="el parte de arranque").set_defaults(fn=cmd_contexto)
    sub.add_parser("turno", help="qué modo toca, o REPOSO").set_defaults(fn=cmd_turno)
    sub.add_parser("issues", help="issues abiertos, por confianza y estado").set_defaults(fn=cmd_issues)
    p = sub.add_parser("reclamar", help="numera la iteración y empuja loop/N")
    p.add_argument("--modo", required=True)
    p.add_argument("--repo", help=argparse.SUPPRESS)
    p.set_defaults(fn=cmd_reclamar)
    sub.add_parser("puerta", help="la puerta: un comando, un código; deja el sello").set_defaults(fn=cmd_puerta)
    p = sub.add_parser("cierre", help="¿la iteración N está lista para fusionar?")
    p.add_argument("n", type=int)
    p.set_defaults(fn=cmd_cierre)
    p = sub.add_parser("fusionada", help="¿loop/N ya está en dev?")
    p.add_argument("n", type=int)
    p.set_defaults(fn=cmd_fusionada)
    sub.add_parser("check", help="el validador del loop").set_defaults(fn=cmd_check)
    p = sub.add_parser("entorno", help="trae las ramas; LISTO o qué falta (--instalar instala pytest y TeX Live; 124: sigue, vuelve a llamar)")
    p.add_argument("--instalar", action="store_true")
    p.set_defaults(fn=cmd_entorno)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
