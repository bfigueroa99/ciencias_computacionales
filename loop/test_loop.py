"""Pruebas de loop/loop.py y de la guardia. Cada guarda se prueba inyectándole la violación que dice ver.

No leen el reloj real (pasan --ahora / LOOP_AHORA) ni el entorno de quien las corre, y no dejan basura.
"""
import argparse
import importlib.util
import io
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


loop = cargar("loop_cc", AQUI / "loop.py")
mutar = cargar("mutar_cc", AQUI / "mutar.py")
paginas = cargar("paginas_cc", AQUI / "paginas.py")
guardia = cargar("guardia_cc", RAIZ / ".claude/hooks/guardia.py")

AHORA = "2026-12-14T12:00:00Z"
ENV_GIT = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV_GIT.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
               GIT_COMMITTER_DATE="2026-12-14T11:00:00Z", GIT_AUTHOR_DATE="2026-12-14T11:00:00Z")


def g(cwd, *args):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=ENV_GIT)
    if r.returncode != 0:
        raise AssertionError(f"git {args}: {r.stderr}")
    return r.stdout.strip()


def entrada(n, modo, rinde="producto", revision="subagente", fecha="2026-12-10", **extra):
    campos = {"Qué": "x", "Por qué": "y", "Verificación": "z", "Rinde": rinde, "Skills": "ninguna",
              "Revisión": revision, "Issues": "sin pedidos", "PR": f"#{n}"}
    campos.update(extra)
    return {"n": n, "modo": modo, "fecha": fecha, "campos": campos}


class Bitacora(unittest.TestCase):
    TEXTO = """# Bitácora

## Loop 1 · CONTENIDO · 2026-12-14
- Qué: algo
- Por qué: porque
- Verificación: python3 loop/loop.py puerta → VERDE
- Rinde: producto
- Skills: ninguna
- Revisión: subagente
- Issues: sin pedidos
- PR: #12

## Loop 2 · EJEMPLOS (retoma) · 2026-12-15
- Qué: otro
- Rinde: nada
"""

    def test_lee_entradas_y_campos(self):
        es = loop.entradas(self.TEXTO)
        self.assertEqual([e["n"] for e in es], [1, 2])
        self.assertEqual(es[1]["modo"], "EJEMPLOS")
        self.assertEqual(es[0]["campos"]["PR"], "#12")
        self.assertEqual(loop.faltas_entrada(es[0]), [])

    def test_entrada_incompleta_se_rechaza(self):
        faltas = loop.faltas_entrada(loop.entradas(self.TEXTO)[1])
        self.assertTrue(any("Verificación" in f for f in faltas))
        self.assertTrue(any("PR" in f for f in faltas))

    def test_valores_fuera_de_lista(self):
        e = entrada(3, "CONTENIDO", rinde="mucho", revision="ninguna", PR="12")
        faltas = " ".join(loop.faltas_entrada(e))
        self.assertIn("Rinde", faltas)
        self.assertIn("Revisión", faltas)
        self.assertIn("#K", faltas)
        self.assertIn("modo desconocido", " ".join(loop.faltas_entrada(entrada(4, "INVENTADO"))))


class SkillDeTurno(unittest.TestCase):
    """`cierre` exige la línea que `rotar` lee, en un repo de verdad: el camino es el de la orden, no la función sola."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        g(t, "init", "-q", "--bare", "-b", "dev", str(t / "r.git"))
        self.w = t / "w"
        g(t, "clone", "-q", str(t / "r.git"), str(self.w))
        (self.w / "loop").mkdir()
        self.escribir("ninguna")
        g(self.w, "add", ".")
        g(self.w, "commit", "-q", "-m", "inicio\n\nSkill-de-turno: vieja (de otra iteración, ya en dev)")
        g(self.w, "push", "-q", "origin", "HEAD:dev")
        g(self.w, "fetch", "-q", "origin")

    def tearDown(self):
        self.tmp.cleanup()

    def escribir(self, skills):
        campos = entrada(1, "META", Skills=skills)["campos"]
        lineas = "".join(f"- {c}: {v}\n" for c, v in campos.items())
        (self.w / "loop/BITACORA.md").write_text(f"# B\n\n## Loop 1 · META · 2026-12-14\n{lineas}", encoding="utf-8")

    def cierre(self, mensaje):
        g(self.w, "commit", "-q", "--allow-empty", "-am", mensaje)
        g(self.w, "push", "-q", "origin", "HEAD:loop/1")
        sello = self.w / ".git/loop-sello"
        sello.write_text(g(self.w, "rev-parse", "HEAD^{tree}") + "\n")
        salida = io.StringIO()
        with mock.patch.object(loop, "RAIZ", self.w), mock.patch.dict(os.environ, ENV_GIT), redirect_stdout(salida):
            codigo = loop.cmd_cierre(argparse.Namespace(n=1))
        return codigo, salida.getvalue()

    def test_sin_la_linea_no_cierra_y_la_de_dev_no_cuenta(self):
        codigo, salida = self.cierre("Loop 1 · META: algo")
        self.assertEqual(codigo, loop.ROJO)
        self.assertIn("Skill-de-turno", salida)
        self.assertEqual(salida.count("FALTA"), 1, salida)

    def test_con_la_linea_en_un_commit_cierra(self):
        self.assertEqual(self.cierre("x\n\nSkill-de-turno: teach (nada que cambiar)")[0], loop.OK)

    def test_una_saltada_o_una_mencion_no_bastan(self):
        for m in ("x\n\nSkill-de-turno-saltada: teach (no calza)", "x\n\nSkill-de-turno: ", "falta la Skill-de-turno: teach",
                  "x\n\nSkill-de-turno: Teach", "x\n\nSkill-de-turno: -", "x\n\nSkill-de-turno: ninguna"):
            with self.subTest(m):
                self.assertEqual(self.cierre(m)[0], loop.ROJO)

    def test_sin_skillsf99_basta_el_motivo_en_la_bitacora(self):
        self.escribir("ninguna; sin skill de turno: no se pudo clonar skillsf99")
        self.assertEqual(self.cierre("x")[0], loop.OK)
        for vacio in ("sin skill de turno:", "ninguna; sin skill de turno: <motivo>"):
            self.assertTrue(loop.falta_skill_de_turno("", vacio))

    def test_entre_comillas_invertidas_tambien_la_lee_rotar(self):
        self.assertEqual(self.cierre("x\n\nSkill-de-turno: `teach` (algo)")[0], loop.OK)

    def test_ya_fusionada_no_la_pide(self):
        g(self.w, "commit", "-q", "--allow-empty", "-m", "Loop 1 sin la línea")
        g(self.w, "push", "-q", "origin", "HEAD:dev")
        g(self.w, "fetch", "-q", "origin")
        (self.w / ".git/loop-sello").write_text(g(self.w, "rev-parse", "HEAD^{tree}") + "\n")
        salida = io.StringIO()
        with mock.patch.object(loop, "RAIZ", self.w), mock.patch.dict(os.environ, ENV_GIT), redirect_stdout(salida):
            self.assertEqual(loop.cmd_cierre(argparse.Namespace(n=1)), loop.OK, salida.getvalue())


class Turno(unittest.TestCase):
    def test_rama_propia_va_primero(self):
        modo, _ = loop.elegir_modo([], ["loop/3"], [{"number": 1, "title": "t"}], True)
        self.assertEqual(modo, "RAMAS")

    def test_pedido_antes_que_la_deuda(self):
        modo, motivo = loop.elegir_modo([], [], [{"number": 7, "title": "Suma un capítulo de grafos"}], True)
        self.assertEqual(modo, "PEDIDO")
        self.assertIn("#7", motivo)

    def test_primera_iteracion_toma_el_de_mas_peso(self):
        self.assertEqual(loop.elegir_modo([], [], [], True)[0], "CONTENIDO")

    def test_deuda_rota_los_modos(self):
        ents = [entrada(1, "CONTENIDO"), entrada(2, "EJEMPLOS"), entrada(3, "CORRECCION")]
        # FORMATO y META nunca: deuda (3+5)*1 = 8; CONTENIDO: 2 desde × 3 = 6; EJEMPLOS: 1 × 2 = 2
        self.assertEqual(loop.elegir_modo(ents, [], [], True)[0], "FORMATO")

    def test_reposo_tras_dos_sin_valor_y_sin_cambios(self):
        ents = [entrada(1, "CONTENIDO", rinde="nada"), entrada(2, "EJEMPLOS", rinde="loop")]
        self.assertEqual(loop.elegir_modo(ents, [], [], False)[0], "REPOSO")
        self.assertNotEqual(loop.elegir_modo(ents, [], [], True)[0], "REPOSO")
        self.assertNotEqual(loop.elegir_modo(ents, [], [{"number": 2, "title": "t"}], False)[0], "REPOSO")

    def test_merge_ajeno_despierta_el_reposo(self):
        self.assertTrue(loop.es_del_loop("Loop 4 · EJEMPLOS: la pila con su prueba (#20)"))
        self.assertTrue(loop.es_del_loop("Merge pull request #20 from bfigueroa99/loop/4"))
        self.assertTrue(loop.es_del_loop("loop 5: reclamo"))
        self.assertFalse(loop.es_del_loop("Merge pull request #2 from bfigueroa99/dot/ejemplos-ejecutados-20261211-1238"))
        self.assertFalse(loop.es_del_loop("Reorganiza la portada"))

    def test_los_commits_de_una_rama_del_loop_no_despiertan_el_reposo(self):
        with tempfile.TemporaryDirectory() as d:
            w = Path(d)
            g(w, "init", "-q", "-b", "dev")
            minutos = iter(range(60))

            def c(*args):  # cada commit un minuto después del anterior, como en un repo de verdad
                fecha = f"2026-12-14T11:{next(minutos):02d}:00Z"
                r = subprocess.run(["git", *args], cwd=w, capture_output=True, text=True,
                                   env=dict(ENV_GIT, GIT_COMMITTER_DATE=fecha, GIT_AUTHOR_DATE=fecha))
                self.assertEqual(r.returncode, 0, r.stderr)

            c("commit", "-q", "--allow-empty", "-m", "inicio")
            c("commit", "-q", "--allow-empty", "-m", "Reorganiza la portada")  # ajeno, pero antes de la entrada

            def iteracion(n, titulo):
                g(w, "checkout", "-q", "-b", f"loop/{n}")
                for asunto in (f"loop {n}: reclamo", "Libro: un cambio", "Revisión: un arreglo", f"Bitácora: loop {n}"):
                    c("commit", "-q", "--allow-empty", "-m", asunto)
                g(w, "checkout", "-q", "dev")
                c("merge", "-q", "--no-ff", f"loop/{n}", "-m", titulo)

            iteracion(1, "Loop 1 · CORRECCION: algo (#5)")
            iteracion(2, "Merge pull request #6 from bfigueroa99/loop/2")
            g(w, "update-ref", "refs/remotes/origin/dev", "dev")
            ent1 = entrada(1, "CONTENIDO", rinde="nada", fecha="2026-12-14")
            self.assertFalse(loop.cambios_ajenos_desde(ent1, cwd=w))
            g(w, "checkout", "-q", "-b", "dot/x")
            c("commit", "-q", "--allow-empty", "-m", "Libro: algo de otra sesión")
            g(w, "checkout", "-q", "dev")
            c("merge", "-q", "--no-ff", "dot/x", "-m", "Merge pull request #7 from bfigueroa99/dot/x")
            g(w, "update-ref", "refs/remotes/origin/dev", "dev")
            self.assertTrue(loop.cambios_ajenos_desde(ent1, cwd=w))
            # Sin el merge de la entrada (otro título), se mira desde su día por la primera línea de padres
            self.assertTrue(loop.cambios_ajenos_desde(entrada(9, "EJEMPLOS", fecha="2026-12-14"), cwd=w))
            self.assertFalse(loop.cambios_ajenos_desde(entrada(9, "EJEMPLOS", fecha="2026-12-15"), cwd=w))

    def test_pedidos_solo_de_confianza_y_sin_freno(self):
        issues = [
            {"number": 1, "title": "a", "author_association": "NONE", "labels": []},
            {"number": 2, "title": "b", "author_association": "OWNER", "labels": [{"name": "loop:necesita-humano"}]},
            {"number": 3, "title": "c", "author_association": "OWNER", "labels": [], "pull_request": {}},
            {"number": 5, "title": "e", "author_association": "COLLABORATOR", "labels": []},
            {"number": 4, "title": "d", "author_association": "OWNER", "labels": []},
        ]
        self.assertEqual([i["number"] for i in loop.pedidos_abiertos(issues)], [4, 5])


class Validador(unittest.TestCase):
    def test_el_repo_pasa(self):
        with mock.patch.dict(os.environ, {"SKILLSF99": ""}):
            self.assertEqual(loop.validar(RAIZ), [])

    def copia(self, d):
        for ruta in ("LOOP.md", ".claude/skills/iteracion/SKILL.md", ".claude/settings.json", ".claude/hooks/guardia.py",
                     "loop/loop.py", "loop/BITACORA.md", "loop/LECCIONES.md", "loop/puerta_base.json",
                     "loop/protegidas.json", "loop/test_loop.py"):
            p = Path(d, ruta)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((RAIZ / ruta).read_bytes())

    def test_ve_la_tabla_de_modos_distinta(self):
        with tempfile.TemporaryDirectory() as d:
            self.copia(d)
            p = Path(d, "LOOP.md")
            p.write_text(p.read_text(encoding="utf-8").replace("| **META** | 1 |", "| **META** | 4 |"), encoding="utf-8")
            self.assertTrue(any("tabla de modos" in e for e in loop.validar(Path(d))))

    def test_ve_el_prompt_podrido(self):
        with tempfile.TemporaryDirectory() as d:
            self.copia(d)
            p = Path(d, "LOOP.md")
            t = p.read_text(encoding="utf-8").replace("Nadie mira:", "Corre cada 6 h (trig_abc). Nadie mira:")
            p.write_text(t, encoding="utf-8")
            errores = " ".join(loop.validar(Path(d)))
            self.assertIn("se pudre", errores)

    def test_ve_la_guardia_sin_registrar_y_permisos_flojos(self):
        with tempfile.TemporaryDirectory() as d:
            self.copia(d)
            Path(d, ".claude/settings.json").write_text(json.dumps({"permissions": {"deny": []}}), encoding="utf-8")
            errores = " ".join(loop.validar(Path(d)))
            self.assertIn("guardia", errores)
            self.assertIn("--force", errores)

    def test_ve_una_ruta_y_una_orden_que_no_existen(self):
        with tempfile.TemporaryDirectory() as d:
            self.copia(d)
            p = Path(d, ".claude/skills/iteracion/SKILL.md")
            p.write_text(p.read_text(encoding="utf-8") + "\nLee `loop/NOEXISTE.md` y corre `python3 loop/loop.py volar`.\n", encoding="utf-8")
            errores = " ".join(loop.validar(Path(d)))
            self.assertIn("NOEXISTE", errores)
            self.assertIn("volar", errores)

    def test_ve_una_skill_que_no_esta_en_el_catalogo(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as sf:
            self.copia(d)
            Path(sf, "skills").mkdir()
            with mock.patch.dict(os.environ, {"SKILLSF99": sf}):
                self.assertTrue(any("tabla de skills" in e for e in loop.validar(Path(d))))


class Reclamar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.remoto = t / "remoto.git"
        g(t, "init", "-q", "--bare", "-b", "dev", str(self.remoto))
        self.a = t / "a"
        g(t, "clone", "-q", str(self.remoto), str(self.a))
        Path(self.a, "x").write_text("x")
        g(self.a, "add", "x")
        g(self.a, "commit", "-q", "-m", "inicio")
        g(self.a, "push", "-q", "origin", "HEAD:dev")
        self.b = t / "b"
        g(t, "clone", "-q", str(self.remoto), str(self.b))

    def tearDown(self):
        self.tmp.cleanup()

    def reclamar(self, repo, sesion):
        a = argparse.Namespace(modo="EJEMPLOS", repo=str(repo), ahora=AHORA)
        out = io.StringIO()
        with mock.patch.dict(os.environ, {**ENV_GIT, "LOOP_SESION": sesion}), redirect_stdout(out):
            return loop.cmd_reclamar(a), out.getvalue().strip()

    def test_dos_sesiones_no_comparten_numero(self):
        self.assertEqual(self.reclamar(self.a, "s-a"), (0, "loop/1"))
        self.assertEqual(self.reclamar(self.b, "s-b"), (0, "loop/2"))

    def test_la_propia_se_retoma(self):
        self.reclamar(self.a, "s-a")
        codigo, salida = self.reclamar(self.a, "s-a")
        self.assertEqual(codigo, loop.RETOMAR)
        self.assertIn("loop/1", salida)

    def test_ajena_vigente_y_varada(self):
        self.reclamar(self.a, "s-a")
        g(self.b, "fetch", "-q", "origin")
        with mock.patch.dict(os.environ, {"LOOP_SESION": "s-b"}):
            vigente = loop.clasificar_ramas(argparse.Namespace(ahora=AHORA), self.b)
            vencida = loop.clasificar_ramas(argparse.Namespace(ahora="2026-12-15T12:00:00Z"), self.b)
        self.assertEqual(len(vigente["vigentes"]), 1)
        self.assertEqual(vigente["varadas"], [])
        self.assertEqual(vencida["varadas"], ["loop/1"])

    def test_sin_sesion_no_reclama(self):
        a = argparse.Namespace(modo="EJEMPLOS", repo=str(self.a), ahora=AHORA)
        env = {k: v for k, v in ENV_GIT.items() if k not in ("LOOP_SESION", "CLAUDE_CODE_SESSION_ID")}
        with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(io.StringIO()):
            self.assertEqual(loop.cmd_reclamar(a), loop.ENTORNO)


class Libro(unittest.TestCase):
    """El paso `libro`: cada guarda se prueba con la violación que dice ver."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = Path(self.tmp.name)
        for ruta, texto in {
            "book/main.tex": "\\documentclass{book}\n\\input{structure/preamble}\n\\begin{document}\n\\include{chapters/uno}\n\\end{document}\n",
            "book/structure/preamble.tex": "\\usepackage{listings} % 50% de {llaves\n",
            "book/chapters/uno.tex": "\\chapter{Uno}\\label{cap:uno}\n\\begin{lstlisting}\nif x { print(\"}\") }\n\\begin{itemize}\n\\end{lstlisting}\n\\lstinputlisting[language=Python]{code/python/pila.py}\n",
            "book/code/python/pila.py": "x = 1\n",
        }.items():
            q = self.r / ruta
            q.parent.mkdir(parents=True, exist_ok=True)
            q.write_text(texto, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def escribe(self, ruta, texto):
        (self.r / ruta).write_text(texto, encoding="utf-8")

    def test_el_libro_del_repo_pasa(self):
        self.assertEqual(loop.revisar_libro(RAIZ), [])

    def test_un_libro_sano_pasa_y_lstlisting_no_se_mira(self):
        self.assertEqual(loop.revisar_libro(self.r), [])

    def test_entrada_que_no_existe(self):
        (self.r / "book/code/python/pila.py").unlink()
        self.assertIn("pila.py", " ".join(loop.revisar_libro(self.r)))
        self.escribe("book/main.tex", "\\input{structure/nada}\n\\include{chapters/uno}\n")
        self.assertIn("structure/nada", " ".join(loop.revisar_libro(self.r)))

    def test_una_entrada_comentada_no_cuenta(self):
        self.escribe("book/main.tex", "% \\input{structure/nada}\n\\include{chapters/uno}\n")
        self.assertEqual(loop.revisar_libro(self.r), [])

    def test_llaves_y_entornos_que_no_cierran(self):
        self.escribe("book/chapters/uno.tex", "\\chapter{Uno\n\\begin{itemize}\n\\item a\n\\end{enumerate}\n")
        faltas = " ".join(loop.revisar_libro(self.r))
        self.assertIn("llaves sin cerrar", faltas)
        self.assertIn("\\end{enumerate} cierra \\begin{itemize}", faltas)
        self.escribe("book/chapters/uno.tex", "\\begin{itemize}\n\\item a}\n")
        faltas = " ".join(loop.revisar_libro(self.r))
        self.assertIn("cierra sin haber abierto", faltas)
        self.assertIn("\\begin{itemize} sin \\end", faltas)

    def test_lstlisting_sin_cerrar(self):
        self.escribe("book/chapters/uno.tex", "\\begin{lstlisting}\nprint(1)\n")
        self.assertIn("\\begin{lstlisting} sin \\end", " ".join(loop.revisar_libro(self.r)))

    def test_etiqueta_repetida_y_capitulo_suelto(self):
        self.escribe("book/chapters/uno.tex", "\\label{a}\n\\label{a}\n")
        self.escribe("book/chapters/dos.tex", "\\chapter{Dos}\n")
        faltas = " ".join(loop.revisar_libro(self.r))
        self.assertIn("la etiqueta a ya está", faltas)
        self.assertIn("dos.tex no lo incluye el libro", faltas)


class Pruebas(unittest.TestCase):
    def test_que_cuenta_como_prueba(self):
        self.assertTrue(loop.es_prueba("book/code/python/test_pila.py"))
        self.assertTrue(loop.es_prueba("tests/test_libro.py"))
        self.assertFalse(loop.es_prueba("book/code/python/pila.py"))
        self.assertFalse(loop.es_prueba("loop/protest_x.py"))

    def test_busca_en_book_code_y_tests(self):
        with tempfile.TemporaryDirectory() as d:
            for ruta in ("book/code/python/test_a.py", "tests/test_b.py", "otra/test_c.py", "book/code/python/a.py"):
                q = Path(d, ruta)
                q.parent.mkdir(parents=True, exist_ok=True)
                q.write_text("")
            self.assertEqual(loop.archivos_prueba(Path(d)), ["book/code/python/test_a.py", "tests/test_b.py"])

    def test_sin_pruebas_vale_solo_con_base_cero(self):
        with mock.patch.object(loop, "archivos_prueba", return_value=[]):
            self.assertEqual(loop.paso_pruebas({"pruebas": 0})[0], "verde")
            self.assertEqual(loop.paso_pruebas({"pruebas": 3})[0], "rojo")

    def test_trinquete_y_prueba_roja(self):
        with tempfile.TemporaryDirectory() as d:
            q = Path(d, "tests/test_x.py")
            q.parent.mkdir()
            q.write_text("def test_a():\n    assert True\n\ndef test_b():\n    assert True\n")
            with mock.patch.object(loop, "RAIZ", Path(d)):
                if not loop.hay_pytest():
                    self.assertEqual(loop.paso_pruebas({"pruebas": 0})[0], "entorno")
                    return
                self.assertEqual(loop.paso_pruebas({"pruebas": 2})[0], "verde")
                self.assertEqual(loop.paso_pruebas({"pruebas": 3})[0], "rojo")
                q.write_text("def test_a():\n    assert False\n")
                self.assertEqual(loop.paso_pruebas({"pruebas": 0})[0], "rojo")


class SinNode(unittest.TestCase):
    """Sin node, pytest se salta los listados de JavaScript: la puerta no puede darlos por probados."""

    def probar(self, archivo, paso):
        with tempfile.TemporaryDirectory() as d:
            q = Path(d, archivo)
            q.parent.mkdir()
            q.write_text("def test_a():\n    assert True\n")
            with mock.patch.object(loop, "RAIZ", Path(d)), mock.patch.object(loop, "hay_pytest", return_value=True), \
                    mock.patch.object(loop.shutil, "which", side_effect=lambda p: None if p == "node" else "/usr/bin/" + p):
                return paso()

    def test_la_puerta_no_aprueba(self):
        estado, detalle = self.probar(loop.PRUEBAS_JS, lambda: loop.paso_pruebas({"pruebas": 0}))
        self.assertEqual(estado, "entorno")
        self.assertIn("node", detalle)

    def test_el_entorno_lo_dice(self):
        self.assertIn(loop.FALTA_NODE, self.probar(loop.PRUEBAS_JS, loop.faltas_entorno))

    def test_sin_listados_de_javascript_no_se_pide(self):
        self.assertNotIn(loop.FALTA_NODE, self.probar("tests/test_x.py", loop.faltas_entorno))


class PasoLoop(unittest.TestCase):
    """El paso `loop` reparte sus propias pruebas en procesos: que repartir no esconda una roja ni pierda una."""

    CABEZA = "import unittest\n\n\nclass A(unittest.TestCase):\n    def test_a(self):\n        pass\n"

    def correr(self, resto):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "loop").mkdir()
            Path(d, "loop/test_loop.py").write_text(self.CABEZA + resto, encoding="utf-8")
            return loop.paso_loop(Path(d))

    def test_suma_las_de_todas_las_clases(self):
        otra = "\n\nclass B(unittest.TestCase):\n    def test_b(self):\n        pass\n\n    def test_c(self):\n        pass\n"
        self.assertEqual(self.correr(otra), ("verde", "3 pruebas"))

    def test_una_roja_en_cualquier_clase_es_rojo(self):
        otra = "\n\nclass B(unittest.TestCase):\n    def test_b(self):\n        self.fail('motivo visible')\n"
        estado, detalle = self.correr(otra)
        self.assertEqual(estado, "rojo")
        self.assertIn("motivo visible", detalle)

    def test_ve_las_clases_que_no_se_escriben_en_la_forma_de_siempre(self):
        for nombre, otra in {
            "subclase": "\n\nclass B(A):\n    def setUp(self):\n        self.fail('ROJA')\n",
            "asincrona": "\n\nclass B(unittest.IsolatedAsyncioTestCase):\n    async def test_b(self):\n        self.fail('ROJA')\n",
            "dentro de un if": "\n\nif True:\n    class B(unittest.TestCase):\n        def test_b(self):\n            self.fail('ROJA')\n",
        }.items():
            with self.subTest(nombre):
                estado, detalle = self.correr(otra)
                self.assertEqual(estado, "rojo")
                self.assertIn("ROJA", detalle)

    def test_sin_pruebas_o_sin_poder_importar_es_rojo(self):
        with mock.patch.object(self, "CABEZA", ""):
            self.assertEqual(self.correr("x = 1\n"), ("rojo", "corrieron 0 pruebas de 0"))
            estado, detalle = self.correr("import no_existe\n")
        self.assertEqual(estado, "rojo")
        self.assertIn("no_existe", detalle)

    def test_respeta_load_tests_y_las_clases_generadas(self):
        roja = "\n\nclass B(unittest.TestCase):\n    def __init__(self, m='test_b', v=1):\n        super().__init__(m)\n        self.v = v\n\n    def test_b(self):\n        self.assertEqual(self.v, 1, 'ROJA')\n"
        carga = "\n\ndef load_tests(c, s, p):\n    return unittest.TestSuite([B('test_b', 2)])\n"
        self.assertEqual(self.correr(roja), ("verde", "2 pruebas"))
        estado, detalle = self.correr(roja + carga)
        self.assertEqual(estado, "rojo")
        self.assertIn("ROJA", detalle)
        generada = "\n\nT = type('X', (unittest.TestCase,), {'test_t': lambda self: print('ruido', end='')})\nprint('ruido al importar')\n"
        self.assertEqual(self.correr(generada), ("verde", "2 pruebas"))

    def test_una_parte_que_no_corre_se_nota(self):
        otra = "\n\nclass B(unittest.TestCase):\n    def test_b(self):\n        pass\n"
        solo_la_primera = loop.PARTE_DE_PRUEBAS.replace("% n == i", "% n == i == 0")
        self.assertNotEqual(solo_la_primera, loop.PARTE_DE_PRUEBAS)
        with mock.patch.object(loop, "PARTE_DE_PRUEBAS", solo_la_primera):
            self.assertEqual(self.correr(otra), ("rojo", "corrieron 1 pruebas de 2"))
        self.assertEqual(self.correr("\n\nraise SystemExit(0)\n")[0], "rojo")

    def test_corren_a_la_vez(self):
        # Cada clase espera a que la otra haya empezado: en serie, la primera se cansa y falla.
        clase = ("\n\nclass {0}(unittest.TestCase):\n    def test_x(self):\n        import pathlib, time\n"
                 "        pathlib.Path('{0}').touch()\n        fin = time.monotonic() + 60\n"
                 "        while not pathlib.Path('{1}').exists():\n            self.assertLess(time.monotonic(), fin)\n"
                 "            time.sleep(0.02)\n")
        with mock.patch.object(loop.os, "cpu_count", return_value=2):
            self.assertEqual(self.correr(clase.format("B", "C") + clase.format("C", "B")), ("verde", "3 pruebas"))


class Frontera(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        remoto = t / "r.git"
        g(t, "init", "-q", "--bare", "-b", "dev", str(remoto))
        self.w = t / "w"
        g(t, "clone", "-q", str(remoto), str(self.w))
        (self.w / "loop").mkdir()
        (self.w / "tests").mkdir()
        (self.w / "loop/loop.py").write_text("v1")
        (self.w / "tests/test_a.py").write_text("t")
        g(self.w, "add", ".")
        g(self.w, "commit", "-q", "-m", "inicio")
        g(self.w, "push", "-q", "origin", "HEAD:dev")
        g(self.w, "fetch", "-q", "origin")

    def tearDown(self):
        self.tmp.cleanup()

    def frontera(self):
        with mock.patch.object(loop, "RAIZ", self.w), mock.patch.dict(os.environ, ENV_GIT):
            return loop.paso_frontera()

    def test_sin_tocar_pasa(self):
        self.assertEqual(self.frontera()[0], "verde")

    def test_tocar_la_puerta_pide_frontera(self):
        (self.w / "loop/loop.py").write_text("v2")
        g(self.w, "commit", "-q", "-am", "cambia la puerta")
        self.assertEqual(self.frontera()[0], "rojo")
        g(self.w, "commit", "-q", "--allow-empty", "-m", "nota\n\nFrontera: afloja nada, suma un paso")
        self.assertEqual(self.frontera()[0], "verde")

    def test_borrar_pruebas_pide_frontera_y_lo_sin_commitear_cuenta(self):
        (self.w / "tests/test_a.py").unlink()
        self.assertEqual(self.frontera()[0], "rojo")


def out_de(args):
    return Path([x for x in args if x.startswith("-outdir=")][0].split("=", 1)[1])


class Pdf(unittest.TestCase):
    """El paso pdf compila el libro (pedido del dueño en el issue #3): sin TeX no aprueba, con error es rojo."""

    def setUp(self):
        # Sin instalación en curso: el estado de TeX de quien corre las pruebas no cuenta
        self.tmp = tempfile.TemporaryDirectory()
        parche = mock.patch.object(loop, "dir_instalacion", return_value=Path(self.tmp.name, "loop-tex"))
        parche.start()
        self.addCleanup(parche.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_una_salida_que_no_es_utf8_no_revienta(self):
        # pdflatex copia en latin-1 el texto de la línea que desborda («á» es 0xe1): antes, el paso reventaba
        r = loop.sh(sys.executable, "-c", "import sys; sys.stdout.buffer.write(b'Overfull \\\\hbox ... est\\xe1')")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Overfull", r.stdout)

    def test_una_caja_desbordada_mas_que_la_base_es_roja(self):
        # Loop 1 (4f876ab): una ruta en \texttt salía 25,97 pt del margen con la puerta en verde; la vio el revisor
        log = ("Overfull \\hbox (25.9655pt too wide) in paragraph at lines 15--18\n"
               "Output written on main.pdf (15 pages, 1 bytes).\n")
        with tempfile.TemporaryDirectory() as d:
            def falso(*args, cwd=None, timeout=120):
                out_de(args).joinpath("main.log").write_text(log)
                return subprocess.CompletedProcess(args, 0, "", "")
            with mock.patch.object(loop.shutil, "which", return_value="/usr/bin/latexmk"), \
                 mock.patch.object(loop, "sh", side_effect=falso):
                estado, detalle = loop.paso_pdf(Path(d), {"cajas_desbordadas": 0})
                self.assertEqual(estado, "rojo")
                self.assertIn("25.9655pt too wide", detalle)
                self.assertEqual(loop.paso_pdf(Path(d), {"cajas_desbordadas": 1})[0], "verde")
                self.assertEqual(loop.paso_pdf(Path(d))[0], "rojo")  # sin base, la base es 0

    def test_una_caja_desbordada_dice_su_archivo(self):
        def quien(*lineas):
            return [(d.split(": ")[0], d.split()[-1]) for d in loop.con_su_archivo("\n".join(lineas))]

        caja = "Overfull \\hbox (9.0pt too wide) in paragraph at lines {}"
        capitulo = "(./main.tex (/usr/share/tex/book.cls (x) ) [1", "]) (./chapters/uno.tex [2]"
        self.assertEqual(quien(*capitulo, "(./code/a.py)", caja.format("3--4")), [("chapters/uno.tex", "3--4")])
        self.assertEqual(quien(*capitulo, "(./code/a.py", caja.format("3--4")), [("code/a.py", "3--4")])
        self.assertEqual(quien(*capitulo, ") (./chapters/dos.tex", caja.format("5--6")), [("chapters/dos.tex", "5--6")])
        # El texto del libro que sigue a un aviso no abre ni cierra archivos.
        for texto in ("a) y b)", "(y (./otro.tex"):
            for aviso in ("Underfull \\hbox (badness 10000) in paragraph at lines 1--2", caja.format("1--2")):
                self.assertEqual(quien(*capitulo, aviso, texto, "", caja.format("3--4"))[-1], ("chapters/uno.tex", "3--4"))
        self.assertEqual(quien("(/tmp/tmpx1/main.toc", caja.format("7--7")), [("main.toc", "7--7")])
        self.assertEqual(quien(") )", caja.format("7--7")), [("main.tex", "7--7")])  # un registro raro no la revienta

    def test_ninguna_caja_desbordada_se_pierde(self):
        # La puerta las cuenta: una que no se viera la abriría.
        log = "\n".join(["Overfull \\hbox (1.0pt too wide) in paragraph at lines 1--2", "(texto",
                         "Overfull \\vbox (2.0pt too high) has occurred while \\output is active []",
                         "Overfull \\hbox (3.0pt too wide) detected at line 9", ""])
        self.assertEqual(len(loop.con_su_archivo(log)), 3)

    def test_una_instalacion_en_curso_no_aprueba(self):
        d = Path(self.tmp.name, "loop-tex")
        d.mkdir()
        p = subprocess.Popen(["sleep", "30"])
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        (d / "pid").write_text(f"{p.pid}\n")
        (d / "boot").write_text(loop.boot_id() + "\n")
        with mock.patch.object(loop.shutil, "which", return_value="/usr/bin/latexmk"):
            estado, detalle = loop.paso_pdf()
        self.assertEqual(estado, "entorno")
        self.assertIn("todavía se instala", detalle)

    def test_sin_latexmk_no_aprueba(self):
        with mock.patch.object(loop.shutil, "which", return_value=None):
            estado, detalle = loop.paso_pdf()
        self.assertEqual(estado, "entorno")
        self.assertIn("latexmk", detalle)

    def test_error_de_latex_es_rojo_y_muestra_la_linea(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "main.tex").write_text("\\documentclass{article}\\begin{document}\\nada\\end{document}\n")
            def falso(*args, cwd=None, timeout=120):
                out = Path([x for x in args if x.startswith("-outdir=")][0].split("=", 1)[1])
                (out / "main.log").write_text("! Undefined control sequence.\nl.1 \\nada\n")
                return subprocess.CompletedProcess(args, 12, "", "")
            with mock.patch.object(loop.shutil, "which", return_value="/usr/bin/latexmk"), \
                 mock.patch.object(loop, "sh", side_effect=falso):
                estado, detalle = loop.paso_pdf(Path(d))
        self.assertEqual(estado, "rojo")
        self.assertIn("Undefined control sequence", detalle)

    def test_compila_es_verde_con_las_paginas(self):
        with tempfile.TemporaryDirectory() as d:
            vistos = []
            def falso(*args, cwd=None, timeout=120):
                vistos.append((args, cwd))
                out = Path([x for x in args if x.startswith("-outdir=")][0].split("=", 1)[1])
                (out / "main.log").write_text("Output written on main.pdf (15 pages, 1 bytes).\n")
                return subprocess.CompletedProcess(args, 0, "", "")
            with mock.patch.object(loop.shutil, "which", return_value="/usr/bin/latexmk"), \
                 mock.patch.object(loop, "sh", side_effect=falso):
                estado, detalle = loop.paso_pdf(Path(d))
        self.assertEqual(estado, "verde")
        self.assertIn("15 páginas", detalle)
        args, cwd = vistos[0]
        self.assertIn("-halt-on-error", args)
        self.assertNotEqual(Path(cwd), out_de(args))  # compila fuera del libro: book/ no se ensucia
        self.assertEqual(Path(cwd), Path(d))

    def test_referencia_sin_definir_es_roja(self):
        with tempfile.TemporaryDirectory() as d:
            def falso(*args, cwd=None, timeout=120):
                out_de(args).joinpath("main.log").write_text(
                    "LaTeX Warning: Reference `noexiste' on page 3 undefined on input line 4.\n"
                    "LaTeX Warning: There were undefined references.\nOutput written on main.pdf (15 pages, 1 bytes).\n")
                return subprocess.CompletedProcess(args, 0, "", "")
            with mock.patch.object(loop.shutil, "which", return_value="/usr/bin/latexmk"), \
                 mock.patch.object(loop, "sh", side_effect=falso):
                estado, detalle = loop.paso_pdf(Path(d))
        self.assertEqual(estado, "rojo")
        self.assertIn("noexiste", detalle)

    def test_el_tiempo_agotado_mata_a_los_hijos(self):
        with tempfile.TemporaryDirectory() as d:
            marca = Path(d, "vivo")
            hijo = f"import time,pathlib; time.sleep(2); pathlib.Path({str(marca)!r}).write_text('x')"
            with self.assertRaises(subprocess.TimeoutExpired):
                loop.sh("sh", "-c", f"{sys.executable} -c \"{hijo}\" & wait", cwd=Path(d), timeout=0.5)
            import time
            time.sleep(2.5)
            self.assertFalse(marca.exists(), "el proceso hijo siguió vivo después del tiempo agotado")

    def test_la_puerta_lo_corre(self):
        self.assertIn("paso_pdf", Path(loop.__file__).read_text(encoding="utf-8").split("def cmd_puerta", 1)[1].split("def ", 1)[0])


class PuertaALaVez(unittest.TestCase):
    """Los pasos de la puerta corren a la vez, y lo que se imprime y el código son los de correrlos en fila."""

    PASOS = ("loop", "check", "pruebas", "libro", "pdf", "secretos", "frontera")

    def puerta(self, **cambios):
        pasos = {p: lambda *a, **k: ("verde", "ok") for p in self.PASOS} | cambios
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()) as out, \
                mock.patch.multiple(loop, ruta_sello=lambda: Path(d, "sello"), **{f"paso_{p}": fn for p, fn in pasos.items()}):
            codigo = loop.cmd_puerta(argparse.Namespace())
            return codigo, out.getvalue().splitlines(), Path(d, "sello").exists()

    def test_un_paso_no_espera_al_anterior(self):
        juntos = threading.Barrier(len(self.PASOS), timeout=10)  # si corrieran en fila, el primero se quedaría esperando

        def paso(*a, **k):
            juntos.wait()
            return "verde", "ok"
        codigo, lineas, _ = self.puerta(**{p: paso for p in self.PASOS})
        self.assertEqual(codigo, loop.OK, lineas)

    def test_se_imprime_en_orden_aunque_el_primero_termine_al_final(self):
        # Cada paso espera a que termine el que le sigue: terminan justo al revés de como se imprimen.
        listos = {p: threading.Event() for p in self.PASOS}
        siguiente = dict(zip(self.PASOS, self.PASOS[1:]))

        def paso(nombre):
            def correr(*a, **k):
                esperado = nombre not in siguiente or listos[siguiente[nombre]].wait(10)
                listos[nombre].set()
                return "verde", f"soy {nombre}" if esperado else "nadie más corría"
            return correr
        _, lineas, _ = self.puerta(**{p: paso(p) for p in self.PASOS})
        self.assertEqual(lineas[:-1], [f"{p}: verde: soy {p}" for p in self.PASOS])

    def test_en_verde_deja_sello_solo_si_todo_esta_commiteado(self):
        for cambios, hay in (("", True), (" M LOOP.md\n", False)):
            def git(*args, **k):
                return subprocess.CompletedProcess(args, 0, cambios if args[0] == "status" else "abc\n", "")
            with mock.patch.object(loop, "git", git):
                codigo, lineas, sello = self.puerta()
            self.assertEqual((codigo, sello), (loop.OK, hay), lineas)

    def test_ctrl_c_corta_lo_que_esta_corriendo(self):
        guion = ("import argparse, importlib.util, signal\n"
                 "signal.signal(signal.SIGINT, signal.default_int_handler)\n"  # `puerta &` desde un guion la hereda ignorada
                 f"e = importlib.util.spec_from_file_location('l', {str(AQUI / 'loop.py')!r})\n"
                 "l = importlib.util.module_from_spec(e); e.loader.exec_module(l)\n"
                 "nada = lambda *a, **k: ('verde', 'ok')\n"
                 f"for p in {self.PASOS!r}: setattr(l, 'paso_' + p, nada)\n"
                 "def largo(*a, **k):\n"
                 "    l.sh('true'); assert not l.HIJOS; print('ya', flush=True)\n"
                 "    l.sh('sleep', '30'); l.sh('sleep', '30'); return 'verde', 'ok'\n"
                 "l.paso_pdf = largo\n"
                 "l.cmd_puerta(argparse.Namespace())\n")
        p = subprocess.Popen([sys.executable, "-c", guion], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual(p.stdout.readline(), "ya\n")
        time.sleep(0.3)
        p.send_signal(signal.SIGINT)
        try:
            salida, error = p.communicate(timeout=10)
        finally:
            p.kill()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("KeyboardInterrupt", error)
        self.assertNotIn("puerta:", salida)

    def test_un_rojo_manda_sobre_lo_que_falta_y_ninguno_deja_sello(self):
        def revienta(*a, **k):
            raise ValueError("adrede")
        falta = lambda *a, **k: ("entorno", "no hay node")  # noqa: E731
        for cambios, esperado in (({"pruebas": falta}, loop.ENTORNO), ({"pruebas": falta, "pdf": revienta}, loop.ROJO),
                                  ({"loop": revienta, "frontera": falta}, loop.ROJO)):
            codigo, lineas, sello = self.puerta(**cambios)
            self.assertEqual((codigo, sello), (esperado, False), lineas)
        self.assertIn("loop: rojo: el paso reventó: ValueError('adrede')", lineas)


class InstalarTex(unittest.TestCase):
    """TeX Live tarda más que una llamada de shell (10 min 59 s el 2026-12-21, con la máquina cargada): se instala
    desacoplado y `entorno --instalar` lo espera en tramos, enganchándose a la misma instalación."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name, "loop-tex")

    def instalar(self, orden, tramo):
        with redirect_stdout(io.StringIO()) as out:
            codigo = loop.instalar_tex(self.d, orden, tramo)
        return codigo, out.getvalue()

    def espera_senal(self, texto):
        """Una orden que no termina hasta que la prueba crea la señal: no depende de cuán cargada esté la máquina.
        Si la prueba falla antes, termina al borrarse la carpeta."""
        senal = Path(self.tmp.name, "senal")
        return senal, ["sh", "-c", f'while [ -d "{self.tmp.name}" ] && [ ! -e "{senal}" ]; do sleep 0.05; done; echo {texto}']

    def enganchar(self, senal):
        """Otra llamada mientras la primera corre; la señal se da recién cuando esta ya la está esperando.

        Dada antes de llamar, con la máquina cargada la primera alcanzaba a terminar y esta lanzaba la suya."""
        dormir = time.sleep

        def dar_la_senal(_):
            senal.write_text("ya")
            dormir(0.05)

        with mock.patch.object(loop.time, "sleep", dar_la_senal):
            return self.instalar(["sh", "-c", "echo OTRA"], 20)

    def test_sigue_y_la_llamada_siguiente_se_engancha(self):
        senal, orden = self.espera_senal("hecho")
        codigo, salida = self.instalar(orden, 0.3)
        self.assertEqual(codigo, loop.SIGUE)
        self.assertTrue(loop.instalando(self.d))
        codigo, salida = self.enganchar(senal)
        self.assertIn("enganchada", salida)
        self.assertEqual(codigo, 0)
        self.assertIn("hecho", (self.d / "log").read_text())
        self.assertNotIn("OTRA", (self.d / "log").read_text())
        self.assertFalse(loop.instalando(self.d))

    def test_una_falla_devuelve_su_codigo_y_las_ultimas_lineas(self):
        codigo, salida = self.instalar(["sh", "-c", "echo 'E: sin red'; exit 100"], 20)
        self.assertEqual(codigo, 100)
        self.assertIn("E: sin red", salida)

    def test_una_instalacion_muerta_sin_terminar_se_lanza_de_nuevo(self):
        self.d.mkdir()
        muerto = subprocess.Popen(["true"])
        muerto.wait()
        (self.d / "pid").write_text(f"{muerto.pid}\n")
        (self.d / "boot").write_text(loop.boot_id() + "\n")
        codigo, salida = self.instalar(["sh", "-c", "echo de nuevo"], 20)
        self.assertIn("murió sin terminar", salida)
        self.assertEqual(codigo, 0)

    def test_sobrevive_a_quien_la_lanzo(self):
        # La llamada que vuelve con SIGUE puede morir (la corta la herramienta): la instalación sigue y anota su fin
        senal, orden = self.espera_senal("fin")
        hijo = (f"import importlib.util as u, os, pathlib; "
                f"s = u.spec_from_file_location('l', {loop.__file__!r}); l = u.module_from_spec(s); s.loader.exec_module(l); "
                f"l.instalar_tex(pathlib.Path({str(self.d)!r}), {orden!r}, 0.2); os.killpg(0, 9)")
        # Como la herramienta al cortar la llamada: mata el grupo entero de quien lanzó la instalación
        r = subprocess.run([sys.executable, "-c", hijo], capture_output=True, text=True, timeout=60,
                           start_new_session=True)
        self.assertEqual(r.returncode, -9, r.stderr)
        self.assertTrue(loop.instalando(self.d), "la instalación murió con quien la lanzó")
        codigo, _ = self.enganchar(senal)
        self.assertEqual(codigo, 0)
        self.assertIn("fin", (self.d / "log").read_text())

    def test_entorno_la_usa_y_descuenta_lo_que_ya_tardo_la_llamada(self):
        relojes = iter([1000.0, 1200.0])  # al empezar y antes de instalar: traer y pip tardaron 200 s
        llamadas = []

        def instalar(d, orden, tramo=loop.TRAMO_S):
            llamadas.append((orden, tramo))
            return loop.SIGUE

        ok = subprocess.CompletedProcess([], 0, "", "")
        with mock.patch.object(loop, "traer", return_value=ok), \
                mock.patch.object(loop, "hay_pytest", return_value=False), \
                mock.patch.object(loop, "sh", return_value=ok), \
                mock.patch.object(loop.shutil, "which", side_effect=lambda p: None if p == "latexmk" else "/usr/bin/" + p), \
                mock.patch.object(loop, "dir_instalacion", return_value=self.d), \
                mock.patch.object(loop, "instalar_tex", side_effect=instalar), \
                mock.patch.object(loop.time, "monotonic", side_effect=lambda: next(relojes, 1200.0)), \
                redirect_stdout(io.StringIO()) as out:
            codigo = loop.cmd_entorno(argparse.Namespace(instalar=True))
        self.assertEqual(codigo, loop.SIGUE)
        self.assertEqual(len(llamadas), 1)
        self.assertIn("apt-get", " ".join(llamadas[0][0]))
        self.assertEqual(llamadas[0][1], loop.TRAMO_S - 200)
        self.assertIn("vuelve a llamar", out.getvalue())


class LlamanATraer(unittest.TestCase):
    """Cada orden que decide con las ramas del remoto las trae antes, y si no puede lo dice."""

    def test_cada_orden_trae_antes_de_decidir(self):
        class Traido(Exception):
            pass

        ordenes = (("cmd_turno", {}), ("cmd_contexto", {}), ("cmd_fusionada", {"n": 1}),
                   ("cmd_entorno", {"instalar": False}), ("cmd_reclamar", {"modo": "CORRECCION", "repo": None}))
        for nombre, extra in ordenes:
            with self.subTest(orden=nombre), mock.patch.object(loop, "traer", side_effect=Traido), \
                    mock.patch.dict(os.environ, {"LOOP_SESION": "s1"}), redirect_stdout(io.StringIO()):
                with self.assertRaises(Traido):
                    getattr(loop, nombre)(argparse.Namespace(ahora=AHORA, **extra))

    def test_sin_remoto_el_turno_lo_dice(self):
        fallo = subprocess.CompletedProcess(["git", "fetch"], 128, "", "fatal: unable to access")
        for nombre in ("cmd_turno", "cmd_contexto"):
            with self.subTest(orden=nombre), mock.patch.object(loop, "traer", return_value=fallo), \
                    mock.patch.object(loop, "calcular_turno", return_value=("PEDIDO", "issue #1", [])), \
                    mock.patch.object(loop, "clasificar_ramas", side_effect=RuntimeError("basta")), \
                    redirect_stdout(io.StringIO()) as out:
                try:
                    getattr(loop, nombre)(argparse.Namespace(ahora=AHORA))
                except RuntimeError:
                    pass
            self.assertIn("no pude traer las ramas del remoto", out.getvalue())
            self.assertIn("unable to access", out.getvalue())

    def test_un_remoto_que_no_responde_no_revienta(self):
        def git(*args, cwd=None):
            if args[0] == "fetch":
                raise subprocess.TimeoutExpired(["git", *args], 120)
            return subprocess.CompletedProcess(["git", *args], 0, "false\n", "")

        with mock.patch.object(loop, "git", side_effect=git):
            r = loop.traer()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("tiempo agotado", r.stderr)


class Traer(unittest.TestCase):
    """El clon que adjunta la sesión es de una sola rama y superficial: sin traer(), no se ve origin/dev ni las loop/N."""

    def test_un_clon_de_una_sola_rama_y_superficial_ve_dev_y_las_ramas_del_loop(self):
        with tempfile.TemporaryDirectory() as d:
            t = Path(d)
            remoto = t / "r.git"
            g(t, "init", "-q", "--bare", "-b", "principal", str(remoto))
            w = t / "w"
            g(t, "clone", "-q", str(remoto), str(w))
            g(w, "commit", "-q", "--allow-empty", "-m", "inicio")
            g(w, "push", "-q", "origin", "HEAD:principal", "HEAD:dev")
            g(w, "checkout", "-q", "-b", "l1", "origin/dev")
            g(w, "commit", "-q", "--allow-empty", "-m", "loop 1: reclamo\n\nSesión: s-vieja\nModo: CONTENIDO\n")
            g(w, "commit", "-q", "--allow-empty", "-m", "Bitácora: loop 1")
            g(w, "checkout", "-q", "-b", "d", "origin/dev")
            g(w, "merge", "-q", "--no-ff", "l1", "-m", "Loop 1 · CONTENIDO: algo (#2)")
            g(w, "push", "-q", "origin", "l1:refs/heads/loop/1", "d:refs/heads/dev")
            g(w, "checkout", "-q", "-b", "l2", "d")
            g(w, "commit", "-q", "--allow-empty", "-m", "loop 2: reclamo\n\nSesión: s-vieja\nModo: CONTENIDO\n")
            g(w, "commit", "-q", "--allow-empty", "-m", "Libro: a medias")
            g(w, "push", "-q", "origin", "l2:refs/heads/loop/2")
            c = t / "c"
            g(t, "clone", "-q", "--depth", "1", f"file://{remoto}", str(c))  # como add_repo: superficial, una rama
            self.assertIsNone(loop.ref("origin/dev", cwd=c))
            with mock.patch.dict(os.environ, {**ENV_GIT, "LOOP_SESION": "s-nueva"}):
                self.assertEqual(loop.traer(c).returncode, 0)
                self.assertEqual(g(c, "rev-parse", "--is-shallow-repository"), "false")
                self.assertIsNotNone(loop.ref("origin/dev", cwd=c))
                self.assertEqual([r for _, r, _ in loop.ramas_loop(c)], ["loop/1", "loop/2"])
                ramas = loop.clasificar_ramas(argparse.Namespace(ahora="2026-12-15T12:00:00Z"), c)
                self.assertEqual(ramas["varadas"], ["loop/2"])  # loop/1 está en dev: no es varada
                self.assertEqual(loop.siguiente_numero(c), 3)
                self.assertEqual(loop.traer(c).returncode, 0)  # en un clon completo, sin --unshallow
                # El clon queda con el refspec de todas las ramas: un push pone al día origin/loop/N, y cierre lo ve
                self.assertEqual(g(c, "config", "--get-all", "remote.origin.fetch"), loop.TODAS)
                g(c, "push", "-q", "origin", "origin/dev:refs/heads/loop/3")
                self.assertTrue(loop.ref("origin/loop/3", cwd=c))


class Guardia(unittest.TestCase):
    RAMAS = ["main", "dev"]
    FRENA = [
        "git push --force origin loop/3",
        "git push -f origin loop/3",
        "git push origin +HEAD:loop/3",
        "git push origin HEAD:main",
        "git push origin HEAD:refs/heads/main",
        "git push origin HEAD:heads/dev",
        "git push origin main",
        "git push origin :main",
        "git push --delete origin dev",
        "git push --mirror origin",
        "git push --all origin",
        "git push origin 'HEAD:ma*'",
        "git push origin",
        "git -c alias.p=push p origin main",
        "git -c core.hooksPath=/dev/null commit -m x",
        "git config remote.origin.push HEAD:main",
        "git commit --no-verify -m x",
        "git commit -nm x",
        "git reset --hard origin/dev",
        "bash -lc 'git push origin HEAD:main'",
        "sh -c \"git push -f origin x\"",
        "{ git push origin HEAD:main; }",
        "if true; then git push origin HEAD:main; fi",
        "! git push origin HEAD:dev",
        "echo `git push origin HEAD:main`",
        "echo $(git push -f origin x)",
        "echo origin | xargs git push --force",
        "timeout -k 5 60 git push origin HEAD:main",
        "env A=1 git push origin HEAD:main",
        "cd /tmp && git push origin HEAD:main",
        "true || git push --force origin x",
        "rm -rf /",
        "rm -rf ~",
        "rm -r .git",
        "rm -fr ../x/.git",
        "git push --forc origin x",
        "git push --mirr origin",
        "git push --no-verify origin HEAD:loop/3",
        "git push origin HEAD",
        "git push",
        "gh api -X POST /v1/code/triggers # create_trigger",
    ]
    PASA = [
        "git push -u origin HEAD:loop/3",
        "git push -u origin loop/3",
        "git push --force-with-lease origin HEAD:loop/3",
        "git status",
        "git log --oneline origin/main",
        "git fetch origin main",
        "git checkout -B loop-base origin/dev",
        "git commit -m 'Explica la pila (#12)' -F msg.txt",
        "rm -rf book/_minted",
        "python3 -m pytest -q",
        "echo 'git push --force' > nota.txt",
    ]

    def test_frena(self):
        for c in self.FRENA:
            with self.subTest(c=c):
                self.assertIsNotNone(guardia.motivo(c, self.RAMAS), c)

    def test_pasa(self):
        for c in self.PASA:
            with self.subTest(c=c):
                self.assertIsNone(guardia.motivo(c, self.RAMAS), c)

    def test_tareas_programadas_y_mcp(self):
        self.assertIsNotNone(guardia.revisar({"tool_name": "mcp__claude-code-remote__create_trigger", "tool_input": {}}))
        self.assertIsNotNone(guardia.revisar({"tool_name": "mcp__github__push_files", "tool_input": {"branch": "main"}}))
        self.assertIsNone(guardia.revisar({"tool_name": "mcp__github__push_files", "tool_input": {"branch": "loop/4"}}))

    def test_como_hook(self):
        ruta = RAIZ / ".claude/hooks/guardia.py"
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        env["CLAUDE_PROJECT_DIR"] = str(RAIZ)
        mal = subprocess.run([sys.executable, str(ruta)], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push -f origin x"}}),
                             capture_output=True, text=True, env=env)
        self.assertEqual(mal.returncode, 2)
        self.assertIn("forzado", mal.stderr)
        bien = subprocess.run([sys.executable, str(ruta)], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git status"}}),
                              capture_output=True, text=True, env=env)
        self.assertEqual(bien.returncode, 0)
        rota = subprocess.run([sys.executable, str(ruta)], input="no es json", capture_output=True, text=True, env=env)
        self.assertEqual(rota.returncode, 0)
        self.assertIn("dejo pasar", rota.stderr)


CON_LATEX = unittest.skipUnless(shutil.which("latexmk"), "no hay latexmk")


class Paginas(unittest.TestCase):
    """loop/paginas.py dice en qué páginas del PDF cae lo que cambió."""

    def test_lee_las_lineas_nuevas_de_un_diff(self):
        diff = ("--- a/book/a.tex\n+++ b/book/a.tex\n@@ -3 +3 @@ x\n-v\n+n\n@@ -9,0 +10,3 @@\n+1\n+2\n+3\n"
                "@@ -20,2 +22,0 @@\n-v\n-v\n--- a/book/b.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-v\n")
        self.assertEqual(paginas.lineas_cambiadas(diff), {"book/a.tex": {3, 10, 11, 12, 22, 23}})

    def test_una_linea_que_tex_no_anoto_va_con_la_que_sigue(self):
        anotadas = {5: {1}, 9: {1, 2}, 20: {3}}
        self.assertEqual(paginas.paginas_de({9}, anotadas), {1, 2})
        self.assertEqual(paginas.paginas_de({10}, anotadas), {3})
        self.assertEqual(paginas.paginas_de({99}, anotadas), {3})  # después de la última, la última

    def repo(self, d):
        """Un libro de tres páginas, con origin/dev en su único commit."""
        libro = Path(d, "repo", "book")
        (libro / "chapters").mkdir(parents=True)
        (libro / "structure").mkdir()
        (libro / "structure/preamble.tex").write_text("\\usepackage[T1]{fontenc}\n", encoding="utf-8")
        (libro / "main.tex").write_text("\\documentclass{article}\n\\input{structure/preamble}\n\\begin{document}\n"
                                        "\\input{chapters/uno}\n\\end{document}\n", encoding="utf-8")
        (libro / "chapters/uno.tex").write_text("Primera.\n\\newpage\nSegunda.\n\\newpage\nTercera.\n", encoding="utf-8")
        for orden in (["init", "-q"], ["add", "."],
                      ["-c", "user.name=x", "-c", "user.email=x@x", "-c", "commit.gpgsign=false", "commit", "-qm", "x"],
                      ["update-ref", "refs/remotes/origin/dev", "HEAD"]):
            subprocess.run(["git", *orden], cwd=libro.parent, check=True, capture_output=True)
        return libro

    def correr(self, d, repo="repo", carpeta="fotos"):
        salida = io.StringIO()
        with redirect_stdout(salida):
            rc = paginas.main([str(Path(d, carpeta))], Path(d, repo))
        return rc, salida.getvalue()

    def test_dice_por_que_no_puede(self):
        with tempfile.TemporaryDirectory() as d:
            self.repo(d)
            with mock.patch.object(paginas.shutil, "which", return_value=None):
                rc, salida = self.correr(d)
            self.assertEqual((rc, "no hay latexmk" in salida), (1, True), salida)
            rc, salida = self.correr(d, carpeta="repo/fotos")
            self.assertEqual((rc, "dentro del repo" in salida), (1, True), salida)
            self.assertFalse(Path(d, "repo/fotos").exists())
            rc, salida = self.correr(d, carpeta="repo/book/main.tex")
            self.assertEqual(rc, 1)
            Path(d, "suelto").write_text("", encoding="utf-8")
            rc, salida = self.correr(d, carpeta="suelto")
            self.assertEqual((rc, "no es una carpeta" in salida), (1, True), salida)
            subprocess.run(["git", "update-ref", "-d", "refs/remotes/origin/dev"], cwd=Path(d, "repo"), check=True)
            with mock.patch.object(paginas.shutil, "which", return_value="x"):
                rc, salida = self.correr(d)
            self.assertEqual((rc, "no encuentro origin/dev" in salida), (1, True), salida)

    # Sin latexmk estas no corren, y la puerta no aprueba igual: el paso «pdf» sale «entorno».
    @CON_LATEX
    def test_un_archivo_nuevo_cuenta_entero_y_lo_que_no_sale_se_dice(self):
        with tempfile.TemporaryDirectory() as d:
            libro = self.repo(d)
            uno = libro / "chapters/uno.tex"
            uno.write_text(uno.read_text(encoding="utf-8") + "\\newpage\n\\input{chapters/ñandú}\n", encoding="utf-8")
            (libro / "chapters/ñandú.tex").write_text("Cuarta.\n\\newpage\nQuinta.\n\\newpage\nSexta.\n", encoding="utf-8")
            (libro / "test_x.py").write_text("x = 1\n", encoding="utf-8")
            rc, salida = self.correr(d)
            self.assertEqual(rc, 0, salida)
            self.assertIn("book/chapters/ñandú.tex: 4, 5, 6\n", salida)
            self.assertIn("book/test_x.py: no encuentro su página\n", salida)
            subprocess.run(["git", "add", "."], cwd=libro, check=True, capture_output=True)
            self.assertEqual(self.correr(d), (rc, salida))  # con o sin git add, lo mismo

    @CON_LATEX
    def test_dice_lo_que_se_borro_y_avisa_del_indice(self):
        with tempfile.TemporaryDirectory() as d:
            libro = self.repo(d)
            (libro / "foto.png").write_bytes(b"\0\1")
            (libro / "viejo.py").write_text("x = 1\n", encoding="utf-8")
            for orden in (["add", "."], ["-c", "user.name=x", "-c", "user.email=x@x", "-c", "commit.gpgsign=false",
                                         "commit", "-qm", "x"], ["update-ref", "refs/remotes/origin/dev", "HEAD"]):
                subprocess.run(["git", *orden], cwd=libro.parent, check=True, capture_output=True)
            (libro / "viejo.py").unlink()
            (libro / "foto.png").write_bytes(b"\0\2")
            rc, salida = self.correr(d)
            self.assertEqual(rc, 0, salida)
            self.assertIn("book/viejo.py: se borró\n", salida)
            self.assertIn("book/foto.png: no encuentro su página\n", salida)
            self.assertNotIn("índice", salida)
            uno = libro / "chapters/uno.tex"
            uno.write_text(uno.read_text(encoding="utf-8").replace("Segunda.", "\\section{Otra}"), encoding="utf-8")
            self.assertIn("mira también el índice\n", self.correr(d)[1])

    @CON_LATEX
    def test_la_carpeta_puede_venir_de_otro_clon(self):
        with tempfile.TemporaryDirectory() as d:
            uno = self.repo(d) / "chapters/uno.tex"
            uno.write_text(uno.read_text(encoding="utf-8").replace("Segunda", "Otra"), encoding="utf-8")
            shutil.copytree(Path(d, "repo"), Path(d, "copia"))
            for repo in ("repo", "copia"):
                self.assertIn("book/chapters/uno.tex: 2\n", self.correr(d, repo)[1])

    @CON_LATEX
    def test_encuentra_la_pagina_de_lo_que_esta_sin_commitear(self):
        with tempfile.TemporaryDirectory() as d:
            libro = self.repo(d)
            self.assertEqual(self.correr(d), (0, "nada cambió en book/\n"))
            uno = libro / "chapters/uno.tex"
            uno.write_text(uno.read_text(encoding="utf-8").replace("Segunda", "Otra"), encoding="utf-8")
            rc, salida = self.correr(d)
            self.assertEqual(rc, 0, salida)
            self.assertIn("book/chapters/uno.tex: 2\n", salida)
            uno.write_text("Primera.\n\\newpage\nSegunda.\n\\newpage\nLa tercera.\n", encoding="utf-8")
            (libro / "structure/preamble.tex").write_text("\\usepackage[T1]{fontenc}\n%\n", encoding="utf-8")
            rc, salida = self.correr(d)
            self.assertIn("book/chapters/uno.tex: 3\n", salida)
            self.assertIn("preamble.tex: puede cambiar cualquier página", salida)
            if shutil.which("pdftoppm"):  # y las de la vez anterior no quedan
                self.assertEqual([p.name for p in Path(d, "fotos").glob("*.png")], ["pagina-003.png"])
            self.assertEqual({p.name for p in libro.rglob("*") if p.is_file()}, {"main.tex", "preamble.tex", "uno.tex"})

    @CON_LATEX
    def test_avisa_si_el_libro_no_compila(self):
        with tempfile.TemporaryDirectory() as d:
            (self.repo(d) / "chapters/uno.tex").write_text("\\noexiste\n", encoding="utf-8")
            rc, salida = self.correr(d)
            self.assertEqual(rc, 1)
            self.assertIn("no compila", salida)


class Mutar(unittest.TestCase):
    """loop/mutar.py encuentra lo que las pruebas de un ejemplo no notan."""

    def correr(self, codigo, prueba, *modulos):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "ejemplo.py").write_text(codigo, encoding="utf-8")
            (Path(d) / "test_ejemplo.py").write_text("from ejemplo import f\n" + prueba, encoding="utf-8")
            salida = io.StringIO()
            with redirect_stdout(salida):
                rc = mutar.main(modulos or ["ejemplo"], Path(d))
            self.assertEqual((Path(d) / "ejemplo.py").read_text(encoding="utf-8"), codigo)
            return rc, salida.getvalue()

    def test_dice_que_cambio_no_se_nota_y_calla_si_se_prueba_el_borde(self):
        codigo = "def f(n):\n    return n < 3\n"
        rc, salida = self.correr(codigo, "def test():\n    assert f(0) and not f(9)\n")
        self.assertEqual(rc, 0)
        self.assertIn("2 cambios, 2 sin notar", salida)
        self.assertIn("línea 2, otra comparación: return n < 3", salida)
        self.assertIn("línea 2, 3 por 4: return n < 3", salida)
        self.assertIn("2 cambios, 0 sin notar", self.correr(codigo, "def test():\n    assert f(2) and not f(3)\n")[1])

    def test_un_ciclo_sin_fin_cuenta_como_notado(self):
        codigo = "def f(n):\n    while n != 0:\n        n -= 1\n    return n\n"
        with mock.patch.object(mutar, "SEGUNDOS", 3):
            rc, salida = self.correr(codigo, "def test():\n    assert f(3) == 0\n")
        self.assertEqual(rc, 0)
        self.assertIn("4 cambios, 0 sin notar", salida)  # n += 1 y n -= 2 no terminan

    def test_los_cambios_que_hace(self):
        def cambiado(codigo):
            return [nuevo for _, _, nuevo in mutar.mutantes(codigo)]
        self.assertEqual(cambiado("0 <= i < n"), ["0 < i < n", "0 <= i <= n", "1 <= i < n"])
        self.assertEqual(cambiado("a + b"), ["a - b"])
        self.assertEqual(cambiado("a * b"), ["a + b"])
        self.assertEqual(cambiado("a -= b"), ["a += b"])
        self.assertEqual(cambiado("a and b"), ["a or b"])
        self.assertEqual(cambiado("a or b"), ["a and b"])
        self.assertEqual(cambiado("if a:\n    b"), ["if False:\n    b", "if True:\n    b"])
        self.assertEqual(cambiado("a in b"), ["a not in b"])
        self.assertEqual(cambiado("'texto', True, 1.5, a / b"), [])

    def test_encuentra_las_pruebas_con_from_y_con_import(self):
        with tempfile.TemporaryDirectory() as d:
            for nombre, texto in [("a", "import ejemplo"), ("b", "from ejemplo import f"), ("c", "import otro_ejemplo")]:
                (Path(d) / f"test_{nombre}.py").write_text(texto, encoding="utf-8")
            self.assertEqual(mutar.pruebas_de("ejemplo", Path(d)), ["test_a.py", "test_b.py"])

    def test_si_pytest_muere_no_dice_que_se_noto(self):
        prueba = "import os\ndef test():\n    f(1) == 1 or os.kill(os.getpid(), 9)\n"
        rc, salida = self.correr("def f(n):\n    return n + 0\n", prueba)
        self.assertEqual(rc, 0)
        self.assertIn("0 por 1 (pytest salió con -9)", salida)

    def test_al_cortarla_no_quedan_procesos_ni_copias(self):
        with tempfile.TemporaryDirectory() as d:
            copias, marca = Path(d) / "tmp", Path(d) / "pid"
            copias.mkdir()
            (Path(d) / "ejemplo.py").write_text("def f(n):\n    return n + 0\n", encoding="utf-8")
            (Path(d) / "test_ejemplo.py").write_text(
                "import os, time\nfrom ejemplo import f\ndef test():\n    if f(1) != 1:\n"
                f"        open({str(marca)!r}, 'w').write(str(os.getpid()))\n        time.sleep(60)\n", encoding="utf-8")
            guion = (AQUI / "mutar.py").read_text(encoding="utf-8").replace(
                'Path(__file__).resolve().parent.parent / "book/code/python"', f"Path({d!r})")
            (Path(d) / "guion.py").write_text(guion, encoding="utf-8")
            p = subprocess.Popen([sys.executable, str(Path(d) / "guion.py"), "ejemplo"], stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, env={**os.environ, "TMPDIR": str(copias)})
            limite = time.monotonic() + 30
            while not (marca.exists() and marca.read_text()) and time.monotonic() < limite:
                time.sleep(0.05)
            p.terminate()
            self.assertEqual(p.wait(10), 128 + signal.SIGTERM)
            self.assertEqual(list(copias.iterdir()), [])
            with self.assertRaises(ProcessLookupError):
                os.kill(int(marca.read_text()), 0)

    def test_avisa_si_no_hay_ejemplo_o_ya_falla(self):
        self.assertEqual(self.correr("f = 1\n", "", "otro")[0], 2)
        self.assertEqual(self.correr("f = 1\n", "def test():\n    assert f == 2\n")[0], 1)


if __name__ == "__main__":
    unittest.main()
