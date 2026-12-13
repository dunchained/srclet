"""Poveži završne usporedbe s objavljenim tabelama svakog kruga.

Ovdje se porede sažeci i inventari u paketu. Puni sadržaj novih pokretanja
može se dodatno provjeriti komandom uporedi_brojeve ili uporedi_izvoze.
"""
from collections import Counter
import csv
from io import TextIOWrapper
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile


BASE = Path(__file__).resolve().parents[1]
UUID = re.compile(r"(?<=/)[0-9a-f]{32}(?=\.json$)")


def mora(uslov, gdje):
    if not uslov:
        raise ValueError(gdje)


def tabela(p, arhiva=None):
    raw = (BASE / p).open("rb") if arhiva is None else arhiva.open(p)
    with raw, TextIOWrapper(raw, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sazetak(red, ignorisi=(), nazivi=()):
    return tuple((k, UUID.sub("UUID", v) if k in nazivi else v)
                 for k, v in red.items() if k not in ignorisi)


def pregled(dohvati):
    pozivi = dohvati("PRORACUNI.csv")
    izlazi = dohvati("inventar/svi_izvozi.csv")
    zapisi = dohvati("inventar/svi_zapisi.csv")
    imena = {r["JSON"] for r in zapisi}
    mora(len({r["ID"] for r in pozivi}) == len(pozivi), "ID proračuna")
    mora(len(imena) == len(zapisi), "Imena datoteka rezultata")
    mora(len({r["Izvoz"] for r in izlazi}) == len(izlazi), "Imena datoteka izvoza")
    mora(all(r["Izvor"] in imena for r in izlazi if r["Vrsta"] != "Primjer"), "Izvor izvoza")
    mora(all(r["Zapis"] in imena for r in pozivi if r["Zapis"].startswith("projekti/") and
             r["Zapis"].endswith(".json")), "Izvor integracijskog primjera")
    return (
        {r["ID"]: sazetak(r, nazivi=("Zapis", "Napomena")) for r in pozivi},
        {r["Izvoz"]: sazetak(r, ignorisi=("SHA256",), nazivi=("Izvor",)) for r in izlazi},
        Counter((str(PurePosixPath(r["JSON"]).parent), r["Grupa"], r["Simbol"], r["Struktura"])
                for r in zapisi),
    )


def provjeri():
    def ucitaj(ime):
        return json.loads((BASE / "logovi" / ime).read_text(encoding="utf-8"))
    brojevi = ucitaj("usporedba_brojeva.json")
    datoteke = ucitaj("usporedba_izvoza.json")
    ponovno = ucitaj("ponovna_odstupanja.json")
    krugovi = {r["Krug"]: PurePosixPath(r["Matrica"]).parent for r in tabela("inventar/izvedbe.csv")
               if r["Izbor"] == "sve"}
    imena = {f.name for f in krugovi.values()}
    mora(set(krugovi) == {"R1","R2","R5"} and set(brojevi["poređenja"]) == imena ==
         set(datoteke["ponavljanje"]), "Nazivi punih krugova")
    prva = datoteke["prvi"]
    p, i, z = pregled(tabela)
    dijelovi = brojevi["po_datoteci"]
    detalji = sum(v["polja"] for v in dijelovi.values())
    mora(len(p) == sum(v["sažeci"] for v in dijelovi.values()) == ponovno["slučajevi"] and
         detalji == ponovno["broj_poređenja"] and len(dijelovi) == ponovno["datoteke"] and
         sum(v["brojevi"] for v in dijelovi.values()) == ponovno["odstupanja_ponovo_izračunata"], "Polja")
    mora(len(i) == prva["brojevi"]["datoteke_izvoza"] == 941, "Izvozi")
    zbir = {}
    with ZipFile(BASE / "izdanje/ponavljanja.zip") as a:
        for krug, folder in krugovi.items():
            b = brojevi["poređenja"][folder.name]
            d = datoteke["ponavljanje"][folder.name]
            pp, ii, zz = pregled(lambda ime: tabela(str(folder / ime), a))
            mora(not b["različit_sadržaj"] and not b["različiti_ID"] and pp == p and
                 b["sažeci"] == b["isti_detalji"] == len(p) and b["iste_tabele"] == len(dijelovi)
                 and b["polja_u_jednakim_tabelama"] == detalji, ("Numerika", krug))
            mora(not d["promjene_izvoza"] and d["otisak_izvoza"] == prva["otisak_izvoza"]
                 and ii == i, ("Izvozi", krug))
            nema = Counter()
            for (grupa, _, _, _), broj in (z - zz).items():
                nema[grupa] += broj
            razlika = {f"projekti/ime_opet_{j}/B/results": 2 for j in ("ba","en","fr")} if krug == "R1" else {}
            uk = sum(n for (*_, stanje), n in zz.items() if stanje == "PASS")
            mora(dict(nema) == razlika == d["nedostaju_iz_prvog"] and not (zz - z) and not d["dodatni"]
                 and d["zajednički_zapisi"] == d["brojevi"]["zapisi"] == uk, ("Zapisi", krug))
            if krug != "R1":
                mora(d["otisak_zapisa"] == prva["otisak_zapisa"] and
                     d["brojevi"] == prva["brojevi"], ("Otisak zapisa", krug))
            zbir[krug] = {"sažeci": len(pp), "izvozi": len(ii), "zajednički_zapisi": uk,
                           "nedostaju_u_ranijoj_izvedbi": sum(nema.values())}
    return zbir


if __name__ == "__main__":
    print(json.dumps(provjeri(), ensure_ascii=False, indent=2))
