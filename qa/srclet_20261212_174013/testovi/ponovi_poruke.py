"""Zasebno ispitaj poruke nakon oštećenja komponenti i poruke starijeg panela.

Izvodi dva kruga za svaki jezik. Rezultati pripadaju dodatku G75 i G61.
"""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from ponovi_uzorak import BASE, JEZICI, treba, podaci, suma, csv_redovi


def pokreni(source, parent):
    from paket import tools
    source = source.resolve()
    dest = (parent or source / "qa").resolve()
    if not (source / "srclet.py").is_file() or (
        dest.is_relative_to(source) and not dest.is_relative_to((source / "qa").resolve())
    ):
        raise ValueError("Neodgovarajuća izvorna ili izlazna putanja")
    dest.mkdir(exist_ok=True, parents=True)
    out = dest / time.strftime("srclet_%Y%m%d_%H%M%S_poruke")
    out.mkdir(mode=0o700)
    print("IZLAZ", out, flush=True)
    with tempfile.TemporaryDirectory(prefix="srclet-paket-", dir=os.environ.get("QA_TMPDIR", "/var/tmp")) as d:
        with (out / "alati.log").open("w") as log:
            tools(Path(d), log)
        env = dict(os.environ, QA_SOURCE=str(source), QA_TEMP=d, QA_PRATI="1",
                   OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1")
        for var in ("QA_LOCK_FD", "PYTHONPATH", "PYTHONHOME", "QA_CASE"):
            env.pop(var, None)
        for naziv in ("prvi", "ponovo"):
            fld = out / naziv
            fld.mkdir()
            for jezik in JEZICI:
                ime = "poruke_rub_" + jezik
                subprocess.run([sys.executable, "-B", str(BASE / "testovi/izvrsi.py"), ime,
                                "poruke_rub.py", "--size", "1920x1080", "--scale", "1", "--lang", jezik,
                                "--offline", "--cold", "--timeout", "300"],
                               cwd=fld, env=dict(env, QA_OUT=str(fld)), check=True)
    return out


def provjeri(out):
    statusi = {}
    snimci = {}
    for naziv in ("prvi", "ponovo"):
        fld = out / naziv
        testovi = csv_redovi(fld / "MATRICA_TESTOVA.csv")
        tab = {r["ID"]: r for r in testovi}
        treba(len(tab) == len(testovi) == 30, naziv)
        for lang in JEZICI:
            case = "poruke_rub_" + lang
            proces = podaci(fld / "logovi" / (case + "_proces.json"))
            treba(proces["izlaz"] == 0 and proces["neovisan_profil"] and proces["bez_mreze"], case)
            tr = podaci(fld / "logovi" / (case + "_redovi.json"))
            treba({152, 156} <= set(tr["widgets/formula_editor.py"]), case)
            treba({167, 179, 190, 192, 274, 291, 308} <= set(tr["windows/project/calculations.py"]), case)
            raw = (fld / "logovi" / (case + "_slucajevi.jsonl")).read_text(encoding="utf-8")
            redovi = [json.loads(l) for l in raw.splitlines()]
            treba(len(redovi) == len({r["ID"] for r in redovi}) == 10, case)
            for z in redovi:
                k = z["ID"]
                r = tab[k]
                oznaka = k.removeprefix(f"DP-{lang}-")
                s = z["sadržaj"]
                treba(k.startswith(f"DP-{lang}-") and r["Jezik"] == lang and r["Scenarij"] == case, k)
                treba(r["Vrsta provjere"] == z["vrsta"] and r["Dokaz"] == z["snimak"] and
                      suma(fld / z["snimak"]) == z["sha256"], k)
                gui = oznaka in ("parser", "prazno", "oporavak", "objasnjenje")
                treba(gui == r["Vrsta provjere"].startswith("GUI"), k)
                if oznaka == "parser":
                    ok = s[:2] == ["undefined", "5+7"] and bool(s[2]) and s[3:] == [None, True]
                elif oznaka == "objasnjenje":
                    ok = bool(s[0]) and "ReferenceError" not in s[0] and "LatexSyntax" not in s[0]
                elif oznaka == "prazno":
                    ok = not s[0].strip() and s[1] == " " and s[2] == s[5] and s[3:5] == [None, True]
                elif oznaka == "oporavak":
                    ok = s[0] == "5+7" and s[2] == 12
                elif oznaka == "simbol":
                    ok = "QAodsutna" in s[0] and s[1] is False
                elif oznaka == "vjetar":
                    ok = s[0] == 0 and bool(s[1]) and s[2] is False
                elif oznaka == "formula":
                    ok = bool(s[0]) and s[1:] == [True, False]
                elif oznaka == "rezultat":
                    ok = bool(s[0]) and s[1:] == [0, True]
                elif oznaka == "racun":
                    ok = s[0] == 1 and abs(s[1] - 340000 / (31*86400)) < 1e-11
                elif oznaka == "status":
                    ok = s[2] and s[1] != s[0]
                else:
                    raise ValueError(k)
                treba(r["Status"] == ("PASS" if ok else "FAIL"), k)
                snimci[naziv, lang, oznaka] = z
        statusi[naziv] = {k: v["Status"] for k, v in tab.items()}
    treba(statusi["prvi"] == statusi["ponovo"], "Različiti ishodi")
    return {"prvi": dict(Counter(statusi["prvi"].values())),
            "ponovo": dict(Counter(statusi["ponovo"].values())), "stavke": len(snimci)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--source", type=Path, default=BASE.parents[1])
    parser.add_argument("--provjeri", type=Path)
    args = parser.parse_args()
    print(json.dumps(provjeri(args.provjeri or pokreni(args.source, args.parent)), ensure_ascii=False, indent=2))
