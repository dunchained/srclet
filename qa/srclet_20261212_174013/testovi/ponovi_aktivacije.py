"""Provjeri stvarno emitovanje Qt signala za 77 korisničkih komandi na svakom jeziku."""
from collections import Counter, defaultdict
from pathlib import Path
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
NAZIV = "inventar/aktivacije.csv"


def procitaj(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def odgovara(k, e):
    if any(k[a] != e[b] for a, b in (("Jezik", "jezik"), ("Uloga", "uloga"), ("Vrsta", "tip"),
                                     ("Prečica", "prečica"), ("Izvornik", "izvornik"))):
        return False
    if k["Uloga"] == "katalog" and k["Izvornik"] in {"Add row", "Remove row"}:
        return k["Stanje"] == ("katalog-" + str(e["kartica"]) if e["kartica"] else "katalog")
    return True


def pregled(izlaz, inventar):
    komande = procitaj(inventar / "inventar/komande.csv")
    signali = defaultdict(list)
    for jezik in JEZICI:
        grupa = "signali_" + jezik
        log = f"logovi/{grupa}_signali.jsonl"
        proces = json.loads((izlaz / f"logovi/{grupa}_proces.json").read_text(encoding="utf8"))
        if proces["izlaz"] != 0 or not proces["bez_mreze"] or not proces["neovisan_profil"]:
            raise ValueError(proces)
        dogadjaji = list(map(json.loads, (izlaz / log).read_text(encoding="utf8").splitlines()))
        # Aktivacija vanjskog dugmeta može uslijediti nakon povratka iz pravog modalnog dijaloga.
        if sorted(e["klik"] for e in dogadjaji) != list(range(1, 1 + len(dogadjaji))):
            raise ValueError("Dvostruka ili propuštena aktivacija " + jezik)
        for n, e in enumerate(dogadjaji, 1):
            moguce = [k for k in komande if odgovara(k, e)]
            if e["jezik"] != jezik or len(moguce) != 1 or not e["vidljiv"] or not e["omogućen"]:
                raise ValueError((moguce, e))
            k = moguce[0]
            if e["prikaz"].replace("&", "") != k["Tekst"].replace("&", ""):
                raise ValueError((k["Tekst"], e["prikaz"]))
            if e["signal"] != ("triggered" if k["Vrsta"] == "QAction" else "clicked"):
                raise ValueError(e)
            signali[k["ID"], jezik].append((e, log, n))
    redovi = []
    for k in komande:
        d = signali[k["ID"], k["Jezik"]]
        if not d:
            raise ValueError(("Nema aktivacije", k))
        e, log, _ = d[0]
        redovi.append({"ID": k["ID"], "Jezik": k["Jezik"], "Prozor": e["prozor"], "Uloga": e["uloga"],
                       "Signal": e["signal"], "Tip": e["tip"], "Izvornik": e["izvornik"], "Prikaz": e["prikaz"],
                       "Prečica": e["prečica"], "Kartice pri aktivaciji": " | ".join(
                           sorted(set(s["naslov"] for s, _, _ in d if s["naslov"]))),
                       "Broj signala": str(len(d)), "Dnevnik": log,
                       "Redovi dnevnika": " ".join(str(n) for _, _, n in d),
                       "Ishod iz komande.csv": k["Status"], "Pridružene provjere": k["Testovi"]})
    if len(signali) != len(redovi) or Counter(x["Jezik"] for x in redovi) != {j: 77 for j in JEZICI}:
        raise ValueError("Popis i prikupljeni signali se razlikuju")
    return redovi


def provjeri(izlaz, inventar):
    redovi = pregled(izlaz, inventar)
    if redovi != procitaj(izlaz / NAZIV):
        raise ValueError("Sažetak se razlikuje od dnevnika i popisa komandi")
    return {"komandi_po_jeziku": len(redovi) // len(JEZICI), "varijanti": len(redovi),
            "signala": sum(int(k["Broj signala"]) for k in redovi),
            "ishodi_iz_popisa": dict(Counter(k["Ishod iz komande.csv"] for k in redovi))}


def run(source, parent):
    from paket import tools
    source = source.resolve()
    dest = (parent or source / "qa").resolve()
    if not (source / "srclet.py").is_file() or (
        dest.is_relative_to(source) and not dest.is_relative_to((source / "qa").resolve())
    ):
        raise ValueError("Neodgovarajuća izvorna ili izlazna putanja")
    dest.mkdir(exist_ok=True, parents=True)
    out = dest / time.strftime("srclet_%Y%m%d_%H%M%S_signali")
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
        for jezik in JEZICI:
            subprocess.run([sys.executable, "-B", str(BASE / "testovi/izvrsi.py"), "signali_" + jezik,
                            "aktivacije.py", "--lang", jezik, "--offline", "--cold", "--timeout", "300"],
                           cwd=out, env=env, check=True)
    redovi = pregled(out, BASE)
    with (out / NAZIV).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(redovi[0]))
        writer.writeheader()
        writer.writerows(redovi)
    print(json.dumps(provjeri(out, BASE), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--source", type=Path, default=BASE.parents[1])
    run(**vars(parser.parse_args()))
