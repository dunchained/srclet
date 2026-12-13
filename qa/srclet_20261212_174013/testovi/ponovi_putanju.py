"""Širina putanje pri uvozu, odvojeni radni profili i fizičke tipke X11."""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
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
NAZIV = "inventar/putanje.csv"


def grupe():
    for i in (1, 2):
        for jezik in JEZICI:
            yield f"putanja_{i}_{jezik}", jezik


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


def knjiga(folder, primjer):
    zaglavlje, *ulaz = primjer
    meta = podaci(folder / "data.json")
    treba(meta["source_file"] == "workflow.csv" and meta["columns"] == zaglavlje and
          meta["import_columns"] == [{"header": k, "id": k} for k in zaglavlje], folder)
    with ZipFile(folder / "data.xlsx") as z:
        listovi = ET.fromstring(z.read("xl/workbook.xml")).findall(".//{*}sheet")
        treba(listovi[0].get("name") == "data_input", folder)
        redovi = ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(".//{*}row")
    treba(len(redovi) == 146 and len(ulaz) == 144 and len(zaglavlje) == 13, folder)
    razlika = 0
    for i, r in enumerate(redovi):
        polja = r.findall("{*}c")
        treba(len(polja) == 13 and r.get("r") == str(i+1), (folder, i))
        for j, c in enumerate(polja):
            adresa = chr(65+j) + str(i+1)
            treba(c.get("r") == adresa and c.find("{*}f") is None, (folder, adresa))
            if i == 1:
                treba(c.get("t") == "inlineStr" and c.findtext(".//{*}t") == zaglavlje[j], (folder, adresa))
                continue
            treba(c.get("t") == "n", (folder, adresa, "tip"))
            x, y = (j if i == 0 else float(ulaz[i-2][j])), float(c.findtext("{*}v"))
            d = abs(x-y)
            granica = 0 if not x or j < 2 or i == 0 else 1e-13 + 2e-14*abs(x)
            treba(math.isfinite(y) and d <= granica, (folder, adresa, x, y))
            razlika = max(razlika, d)
    return 144*13, razlika


def pregled(out, source):
    ulaz = source / "examples/methods/workflow.csv"
    with ulaz.open(encoding="utf-8-sig", newline="") as f:
        primjer = list(csv.reader(f))
    sha = suma(ulaz)
    matrica = csv_redovi(out / "MATRICA_TESTOVA.csv")
    status = {r["ID"]: r for r in matrica}
    treba(len(status) == len(matrica) == 30, "Očekivano po 5 proba u 6 procesa")
    sve = []
    for ime, jezik in grupe():
        def linije(oznaka):
            p = out / "logovi" / (ime + "_" + oznaka + ".jsonl")
            return [json.loads(s) for s in p.read_text(encoding="utf-8-sig").splitlines()]

        def snimak(red, slika, otisak):
            treba(suma(out / red[slika]) == red[otisak], red[slika])

        def kontrola(v, da):
            kod = "PUT-"+ime+"-"+v["stanje"]
            r = status[kod]
            treba(r["Status"] == ("PASS" if da else "FAIL") and r["Jezik"] == jezik and
                  r["Dokaz"] == v["slika"] and r["Scenarij"] == ime, kod)
            return kod

        qt = podaci(out / "logovi" / (ime + "_qt.json"))
        proces = podaci(out / "logovi" / (ime + "_proces.json"))
        treba(proces["izlaz"] == 0 and proces["neovisan_profil"] and proces["bez_mreze"] and
              proces["ekran"] == "1366x768" and qt["scale"] == 1.25 and qt["lang"] == jezik, ime)
        mjere = {r["stanje"]: r for r in linije("mjere")}
        prozor = {r["stanje"]: r for r in linije("x11")}
        treba(set(mjere) == set(prozor) == {"kratko", "usko", "siroko", "projekat"}, ime)
        treba(mjere["usko"]["znakova"] == mjere["siroko"]["znakova"] and
              mjere["usko"]["tekst"] < mjere["siroko"]["tekst"], ime)
        for stanje, r in mjere.items():
            snimak(r, "slika", "sha256_slike")
            snimak(r, "oznaceno", "sha256_oznake")
            duljina = len(r["putanja"])
            treba(r["sha256"] == sha and r["znakova"] == duljina and r["redovi"] == 144, ime)
            ekran = qt["available"]
            p = prozor[stanje]
            treba(ekran == r["ekran"] and p["skala"] == qt["scale"] and
                  r["okvir"] == (p["logicki"] if p["izvor"] == "X11" else p["Qt"]), ime)
            vani, izvan = [], []
            for naziv, b in r["dugmad"].items():
                x, y, w, h = b["granice"]
                centar = 0 <= x+(w-1)//2 < ekran[2] and 0 <= y+(h-1)//2 < ekran[3]
                vidljiv = x < ekran[2] and x+w > 0 and y < ekran[3] and y+h > 0
                treba(centar == b["centar"] and vidljiv == b["vidljivo"], (ime, naziv))
                if not centar:
                    vani.append(naziv)
                if not vidljiv:
                    izvan.append(naziv)
            treba(len(r["dugmad"]) == 6 and sorted(vani) == r["nevidljivi_centri"], ime)
            k = kontrola(r, not vani)
            sve.append({"ID": k, "Jezik": jezik, "Putanja": stanje, "Znakova": duljina, "Širina teksta": r["tekst"],
                        "Min. oznaka": r["minimum_oznake"], "Min. dijalog": r["minimum"], "Širina X11 px": p["X11"][2],
                        "Centri vani": ", ".join(vani), "Sasvim izvan": ", ".join(izvan), "Status": status[k]["Status"],
                        "Ekran": r["slika"], "Označen sadržaj Qt": r["oznaceno"], "Čelije": "", "Maks. razlika": ""})
        fokus, = linije("fokus")
        snimak(fokus, "slika", "sha256_slike")
        otvoren = fokus["otvoren"]
        lokacija = out / "projekti" / ime / "QA putanja projekat"
        if otvoren:
            treba(fokus["red"][-1] == ["QPushButton", "Save and open"], ime)
            polja, greska = knjiga(lokacija, primjer)
        else:
            polja, greska = 0, ""
        k = kontrola(dict(stanje="tipke", slika=fokus["slika"]), otvoren)
        sve.append({**dict.fromkeys(sve[-1], ""), "ID": k, "Jezik": jezik, "Putanja": "tipke",
                    "Status": status[k]["Status"], "Ekran": fokus["slika"],
                    "Čelije": polja, "Maks. razlika": greska})
    return [{k: str(v) for k, v in r.items()} for r in sve]


def provjeri(out, source):
    redovi = pregled(out, source)
    treba(redovi == csv_redovi(out / NAZIV), "Naknadna provjera sažetka")
    return {"status": dict(Counter(r["Status"] for r in redovi)), "polja": sum(int(r["Čelije"] or 0) for r in redovi),
            "sasvim_izvan": dict(Counter(r["Sasvim izvan"] for r in redovi if r["Putanja"] != "tipke"))}


def run(source, parent):
    from paket import tools
    source = source.resolve()
    dest = (parent or source / "qa").resolve()
    if not (source / "srclet.py").is_file() or (
        dest.is_relative_to(source) and not dest.is_relative_to((source / "qa").resolve())
    ):
        raise ValueError("Neodgovarajuća izvorna ili izlazna putanja")
    dest.mkdir(exist_ok=True, parents=True)
    out = dest / time.strftime("srclet_%Y%m%d_%H%M%S_putanje")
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
        for ime, jezik in grupe():
            subprocess.run([sys.executable, "-B", str(BASE / "testovi/izvrsi.py"), ime,
                            "putanja_uvoza.py", "--size", "1366x768", "--scale", "1.25", "--lang", jezik, "--offline", "--cold", "--timeout", "300"],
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
