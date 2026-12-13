"""Usporedi cjelovite numeričke zapise nezavisnih pokretanja SRCLET testa.

Redoslijed mjerenja unutar istog ID-ja mora biti identičan. Ne traži se isti redoslijed
izvršavanja različitih ID-jeva. Novu UUID oznaku priznaje samo na mjestu veze s provjerenom datotekom.
"""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

ID = re.compile(r"(?<=/)[0-9a-f]{32}(?=\.json$)")
FILE = re.compile(r"[0-9a-f]{32}\.json")


def provjeri(ok, razlog):
    if not ok:
        raise ValueError(razlog)


def potpis(red):
    s = "\x1f".join(red)
    provjeri(s.count("\x1f") == len(red)-1, "Razdjelnik je dio sadržaja")
    b = s.encode("utf-8")
    return len(b).to_bytes(4, "big") + b


def unutar(root, ime):
    p = (root / ime).resolve()
    provjeri(p.is_relative_to(root) and p.is_file(), ime)
    return p


def pregled(root, *, arhiva=False):
    root = root.resolve()
    if arhiva:
        with ZipFile(root / "izdanje/projekti.zip") as p, ZipFile(root / "izdanje/dnevnici.zip") as l:
            return pregledaj(root, {"projekti": p, "logovi": l})
    return pregledaj(root, {})


def pregledaj(root, arhive):
    dostupno = set(ime for arhiva in arhive.values() for ime in arhiva.namelist())

    def dokaz(ime, citaj=False):
        p = PurePosixPath(ime)
        provjeri(not p.is_absolute() and ".." not in p.parts and str(p) == ime, ime)
        izvor = arhive.get(p.parts[0])
        if izvor is not None and ime in dostupno:
            if citaj:
                return izvor.read(ime)
            provjeri(not izvor.getinfo(ime).is_dir(), ime)
        else:
            lokalna = unutar(root, ime)
            if citaj:
                return lokalna.read_bytes()
        return p

    prilozi = defaultdict(dict)
    sazetak = {}
    putanje = {}
    napomene = {}
    with ZipFile(root / "projekti/lanci.zip") as z:
        lanac = set(z.namelist())
    with (root / "PRORACUNI.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            k = r["ID"]
            provjeri(k not in sazetak, k)
            putanje[k] = r["Zapis"]
            napomene[k] = r["Napomena"]
            dokaz(r["Zapis"])
            if ID.search(r["Napomena"]):
                arhiva, oznaka, fajl = r["Napomena"].partition(" · ")
                provjeri(arhiva == "projekti/lanci.zip" and oznaka and fajl in lanac, (k, fajl))
            for col in ["Zapis", "Napomena"]:
                r[col] = ID.sub("UUID", r[col])
            sazetak[k] = sha256(potpis(r.values())).hexdigest()
            prilozi[r["Detalji"]][k] = int(r["Provjera"])
    dijelovi = {}
    id_redovi = {}
    header = ["ID","Period","Polje","Jedinica","Očekivano","Dobijeno","Aps. odstupanje",
              "Rel. odstupanje","atol","rtol","Status"]
    for naziv, ocekivano in sorted(prilozi.items()):
        h = {k: sha256() for k in ocekivano}
        broj = Counter()
        veze = 0
        brojevi = 0
        with gzip.open(unutar(root, naziv), "rt", encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            provjeri(next(reader) == header, naziv)
            for red in reader:
                k = red[0]
                provjeri(len(red) == 11 and k in h, (naziv, k))
                if red[1] == "veza" and red[2] == "prethodni" and FILE.fullmatch(red[4]):
                    provjeri(red[4] == red[5] and red[-1] == "PASS", (k, red))
                    zapis = dokaz(putanje[k])
                    r = json.loads(dokaz(putanje[k], citaj=True))
                    provjeri(r["input_result"] == red[4], (k, red[4]))
                    parent = dokaz(str(zapis.parent / red[4]))
                    provjeri(parent != zapis and parent.parent == zapis.parent, (k, parent.name))
                    red[4] = red[5] = "UUID.json"
                    veze += 1
                h[k].update(potpis(red))
                broj[k] += 1
                brojevi += bool(red[6])
        provjeri(broj == ocekivano, naziv)
        total = sha256()
        for k in sorted(h):
            id_redovi[k] = h[k].hexdigest()
            total.update(potpis([k, sazetak[k], id_redovi[k]]))
        dijelovi[naziv] = {"sažeci":len(h), "polja":sum(broj.values()), "brojevi":brojevi,
                             "provjerene_veze":veze, "sha256":total.hexdigest()}
    return sazetak, id_redovi, dijelovi, putanje, napomene


def poredi(osnova, drugi):
    a, b, blok, p, n = osnova
    ax, bx, blokx, px, nx = drugi
    kljucevi = set(a) & set(ax)
    razlike = {k for k in kljucevi if a[k] != ax[k] or b[k] != bx[k]}
    return {"sažeci":len(kljucevi) - sum(a[k] != ax[k] for k in kljucevi),
            "isti_detalji":sum(b[k] == bx[k] for k in kljucevi),
            "iste_tabele":sum(blok[k] == blokx.get(k) for k in blok),
            "polja_u_jednakim_tabelama":sum(t["polja"] for k, t in blok.items() if t == blokx.get(k)),
            "drugačija_imena_rezultata":sum(p[k] != px[k] for k in kljucevi),
            "drugačija_imena_u_napomeni":sum(n[k] != nx[k] for k in kljucevi),
            "različiti_ID":sorted(set(a)^set(ax)), "različit_sadržaj":sorted(razlike)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("krug", type=Path, nargs="*")
    cli.add_argument("--arhiva", action="store_true", help="Koristi arhive prvog kruga za provjeru veza.")
    cli.add_argument("--osnova", type=Path, default=Path(__file__).resolve().parents[1])
    params = cli.parse_args()
    uzorak = pregled(params.osnova, arhiva=params.arhiva)
    izvod = {"osnova":params.osnova.name, "po_datoteci":uzorak[2], "poređenja":{}}
    for krug in params.krug:
        provjeri(krug.name not in izvod["poređenja"], krug.name)
        izvod["poređenja"][krug.name] = poredi(uzorak, pregled(krug))
    print(json.dumps(izvod, ensure_ascii=False, indent=2))
    return int(any(bool(r["različiti_ID"] or r["različit_sadržaj"]) for r in izvod["poređenja"].values()))


if __name__ == "__main__":
    raise SystemExit(main())
