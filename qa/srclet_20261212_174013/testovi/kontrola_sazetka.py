"""Regresija nastavka nakon neuspjele završne kontrole. Namjerni kvar postoji samo u kopiji QA rezultata."""
from collections import Counter
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys

from okvir import OUT, ROOT, dump, line, read, rel


def kontrola(source, krug, proba):
    source, krug, proba = (p.resolve() for p in (source, krug, proba))
    zapis = "logovi/kontrola_sazetka.jsonl"
    def biljezi(poruka, detalji):
        line(zapis, [poruka, detalji])
        print(poruka, detalji, flush=True)

    assert source != ROOT and (source/"srclet.py").is_file() and not (source/".git").exists()
    assert krug.is_relative_to(OUT/"ponavljanje") and not any(f.is_symlink() for f in krug.rglob("*"))
    assert not proba.is_relative_to(ROOT) and not proba.is_relative_to(source)
    kljuc = "logovi/paket.json"
    if not proba.exists():
        assert read(krug/kljuc)["završen"]
        shutil.copytree(krug, proba)
        podaci = read(proba/kljuc)
        podaci["završen"] = False
        podaci["preostalo"] = ["provjera"]
        podaci["obrađeno"]["provjera"]["gotov"] = False
        podaci["obrađeno"]["provjera"]["izlaz"] = 1
        dump(proba/kljuc, podaci)
        dump(proba/"logovi/proba_sazetka.json", {"uzorak": rel(krug)})
        line(proba/"provjere/blokada_provjera.jsonl", [
             "PAKET-provjera", "Kontrola", "Oporavak", "—", "Proba samo u kopiji", "—", "PASS",
             "Simulirana ranija blokada", "BLOCKED", "Proces", "logovi/paket/provjera.log"])
        biljezi("Uzorak sa simuliranom ranijom blokadom", rel(krug))
    assert read(proba/"logovi/proba_sazetka.json") == {"uzorak": rel(krug)}
    proc = sp.run([sys.executable, "-B", str(OUT/"testovi/paket.py"), "nastavi", str(proba),
                   "--source", str(source), "--paralelno", "1"], cwd=source)
    biljezi("Izlaz pokretača", proc.returncode)
    proc.check_returncode()
    podaci = read(proba/kljuc)
    kontrolni = read(proba/"logovi/provjera.json")
    with (proba/"MATRICA_TESTOVA.csv").open(encoding="utf-8-sig", newline="") as f:
        redovi = list(csv.DictReader(f))
    identifikatori = Counter(r["ID"] for r in redovi)
    statusi = Counter(r["Status"] for r in redovi)
    assert podaci["završen"] and not podaci["preostalo"]
    assert len(redovi) == len(identifikatori) == kontrolni["testovi"]
    assert identifikatori["ISO-04"] == 1 and not any(k.startswith("PAKET-") for k in identifikatori)
    assert not kontrolni["problemi"] and kontrolni["zapisi_u_matrici"] == podaci["ishodi"] == dict(statusi)
    assert all(len(json.loads(r)) == 11 for r in (proba/"provjere/integritet.jsonl").read_text().splitlines())
    biljezi("Isti ishodi matrice, pokretača i završne kontrole", dict(statusi))
    biljezi("Jedinstveni ID, ISO-04 i stara blokada", [len(redovi), identifikatori["ISO-04"], identifikatori["PAKET-provjera"]])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for param in ("source", "krug", "proba"):
        cli.add_argument(param, type=Path)
    kontrola(**vars(cli.parse_args()))
