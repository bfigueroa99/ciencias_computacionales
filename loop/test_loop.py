"""Pruebas de loop/loop.py y de la guardia. Cada guarda se prueba inyectándole la violación que dice ver.

No leen el reloj real (pasan --ahora / LOOP_AHORA) ni el entorno de quien las corre, y no dejan basura.
"""
import argparse
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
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


if __name__ == "__main__":
    unittest.main()
