"""G53. Mjeseci ponuđeni iz projekta i u izdvojenoj komponenti."""
from collections import Counter
from pathlib import Path
from calendar import monthrange
from fractions import Fraction
import hashlib
import math
import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
import time

BASE = Path(__file__).resolve().parents[1]
JEZICI = ("ba", "en", "fr")
NAZIV = "inventar/uzorak.csv"


def treba(uvjet, problem):
    if not uvjet:
        raise ValueError(problem)


def podaci(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def csv_redovi(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def suma(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pregled(out, source):
    provjere = csv_redovi(out / "MATRICA_TESTOVA.csv")
    tab = {r["ID"]: r for r in provjere}
    podaci_iz_csv = {}
    for oznaka, naziv, sep in [("mliniste", "examples/mliniste.csv", ";"),
                               ("godina", "examples/methods/q24.csv", ",")]:
        with (source / naziv).open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f, delimiter=sep))
        podaci_iz_csv[oznaka] = [(int(r["Year"]), int(r["Month"]), int(r["Deficit"])) for r in rows]
    treba(len(tab) == len(provjere) == len(JEZICI)*20, "Broj zapisa za G53")
    kontrola = []
    for lang in JEZICI:
        case = "uzorak_"+lang
        raw = (out / "logovi" / (case+"_kontrola.jsonl")).read_text(encoding="utf-8")
        snimci = [json.loads(l) for l in raw.splitlines()]
        proces = podaci(out / "logovi" / (case+"_proces.json"))
        treba(proces["izlaz"] == 0 and proces["neovisan_profil"] and proces["bez_mreze"], case)
        tr = podaci(out / "logovi" / (case+"_redovi.json"))
        treba({72, 118, 184, 219} <= set(tr["widgets/formula_editor.py"]), case)
        treba({259, 284}.intersection(tr["windows/project/calculations.py"]), case)
        for z in snimci:
            k, v = z["ID"], z["vrijednost"]
            korak = k.removeprefix("UZ-"+lang+"-")
            r = tab[k]
            treba(k.startswith("UZ-"+lang+"-") and r["Jezik"] == lang and r["Scenarij"] == case and
                  r["Dokaz"] == z["slika"] and suma(out / z["slika"]) == z["sha256"], k)
            gui = korak.endswith(("-prikaz", "-aktivni"))
            treba(gui == z["gui"] == r["Vrsta provjere"].startswith("GUI"), ("Vrsta provjere", k))
            x, y, datum, dani, d = "", "", "", "", ""
            if korak.endswith("-prikaz"):
                ok = v == [False, False, False]
            elif korak.endswith("-aktivni"):
                ok = v["broj"] > 0 and v["vidljiv"]
                treba(v["broj"] == v["uzoraka"] and bool(v["latex"]), k)
            elif korak.endswith("-skriven"):
                lista = [f"{a}-{m:02d}" for a, m, _ in podaci_iz_csv[korak.split("-")[0]]]
                ok = v["ista_formula"] and v["vidljiv"] and v["lista"] == lista
            elif korak == "stari":
                ok = v[0] == "2+3*4" and v[1] == 14 and v[2] and v[3] and v[4] is None and v[5] == "1+2"
            else:
                ident, mj = korak.split("-")
                (a, m, d), = [t for t in podaci_iz_csv[ident] if t[1] == int(mj)]
                dani = monthrange(a, m)[1]
                datum = f"{a}-{m:02d}"
                x = float(Fraction(10000*d, 86400*dani))
                y = v["rezultat"]
                unos = v["vrijednosti"]
                ok = (v["mjesec"] == datum and int(unos["d"]) == dani and float(unos["D"]) == d and
                      float(unos["Deficit"]) == d and float(unos["Year"]) == a and float(unos["Month"]) == m and
                      math.isfinite(y) and abs(x-y) <= 1e-11 + 1e-11*abs(x))
            treba(r["Status"] == ("PASS" if ok else "FAIL"), k)
            kontrola.append({"ID": k, "Jezik": lang, "Put": "Iz projekta" if gui else "Zasebno pozvana komponenta",
                             "Ulaz": z["podatak"], "Period": datum, "D u mm": d, "Broj dana": dani,
                             "q24 očekivano u L/s/ha": x, "Dobijeno": y, "Aps. odstupanje": abs(y-x) if x != "" else "",
                             "Rel. odstupanje": abs(y-x)/x if x else "", "atol": "1e-11" if x else "",
                             "rtol": "1e-11" if x else "", "Status": r["Status"], "Snimak": z["slika"]})
    treba(len(kontrola) == len(tab) and {r["ID"] for r in kontrola} == set(tab), "Popis ID")
    return [{k: str(v) for k, v in r.items()} for r in kontrola]


def provjeri(out, source):
    redovi = pregled(out, source)
    treba(redovi == csv_redovi(out / NAZIV), "Naknadni pregled tablice")
    return {"status_iz_projekta": dict(Counter(r["Status"] for r in redovi if r["Put"] == "Iz projekta")),
            "status_komponente": dict(Counter(r["Status"] for r in redovi if r["Put"] != "Iz projekta")),
            "provjereni_hidromoduli": sum(bool(r["Period"]) for r in redovi)}


def run(source, parent):
    from paket import tools
    source = source.resolve()
    dest = (parent or source / "qa").resolve()
    if not (source / "srclet.py").is_file() or (
        dest.is_relative_to(source) and not dest.is_relative_to((source / "qa").resolve())
    ):
        raise ValueError("Neodgovarajuća izvorna ili izlazna putanja")
    dest.mkdir(exist_ok=True, parents=True)
    out = dest / time.strftime("srclet_%Y%m%d_%H%M%S_uzorak")
    out.mkdir(mode=0o700)
    (out / "logovi").mkdir()
    print("IZLAZ", out, flush=True)
    with tempfile.TemporaryDirectory(prefix="srclet-paket-", dir=os.environ.get("QA_TMPDIR", "/var/tmp")) as d:
        with (out / "logovi/alati.log").open("w") as log:
            tools(Path(d), log)
        env = dict(os.environ, QA_OUT=str(out), QA_SOURCE=str(source), QA_TEMP=d,
                   OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        for var in ("QA_LOCK_FD", "PYTHONPATH", "PYTHONHOME", "QA_CASE", "QA_PRATI"):
            env.pop(var, None)
        env['QA_PRATI'] = '1'
        for jezik in JEZICI:
            ime = 'uzorak_' + jezik
            subprocess.run([sys.executable, "-B", str(BASE / "testovi/izvrsi.py"), ime,
                            "uzorak.py", "--size", "1920x1080", "--scale", "1", "--lang", jezik, "--offline", "--cold", "--timeout", "300"],
                           cwd=out, env=env, check=True)
    redovi = pregled(out, source)
    (out / NAZIV).parent.mkdir(exist_ok=True)
    with (out / NAZIV).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(redovi[0]))
        writer.writeheader()
        writer.writerows(redovi)
    print(json.dumps(provjeri(out, source), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--source", type=Path, default=BASE.parents[1])
    run(**vars(parser.parse_args()))
