"""Provjeri obuhvat evidentiranih redova u glavnom paketu i u dopunskim testovima."""
import argparse
from collections import defaultdict, Counter
import csv
import json
from pathlib import Path
from zipfile import ZipFile


BASE = Path(__file__).resolve().parents[1]


def uslov(ok, opis):
    if not ok:
        raise ValueError(opis)


def tabela(naziv):
    with (BASE / naziv).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def provjeri(snimi=False):
    def trag(tekst, ime, odakle):
        for modul, redovi in json.loads(tekst).items():
            for red in redovi:
                podaci[odakle][modul, red].add(ime)

    podaci = defaultdict(lambda: defaultdict(set))
    info = json.loads((BASE / "logovi/pracenje.json").read_text(encoding="utf-8"))
    izvori = info["izvori"]
    uslov(len(set(izvori)) == len(izvori), "Dvostruki trag")
    with ZipFile(BASE / "izdanje/dnevnici.zip") as arhiva:
        for p in izvori:
            uslov(p.endswith("_redovi.json"), p)
            trag(arhiva.read(p), Path(p).stem.removesuffix("_redovi"), "osnovni")
    for tip, put in (("uzorak", "uzorak"), ("prvi", "poruke/prvi"), ("ponovo", "poruke/ponovo")):
        imena = list((BASE / put / "logovi").glob("*_redovi.json"))
        uslov(len(imena) == 3, put)
        for ime in imena:
            trag(ime.read_bytes(), ime.relative_to(BASE).as_posix(), tip)

    popis = []
    sazetak = {}
    for vrsta, ukupno, evidentirano in info["obuhvat"]:
        tab = tabela("inventar/trag_" + vrsta + ".csv")
        uslov(len(tab) == ukupno, vrsta)
        proslo = dopuna = 0
        for r in tab:
            kljuc = r["Datoteka"], int(r["Red"])
            grupe = podaci["osnovni"][kljuc]
            uslov(len(grupe) == int(r["Broj grupa"]) and sorted(grupe) == r["Grupe"].split(), kljuc)
            if grupe:
                proslo += 1
                continue
            dodatno = {k: sorted(podaci[k][kljuc]) for k in ("uzorak", "prvi", "ponovo")}
            uslov(bool(dodatno["prvi"]) == bool(dodatno["ponovo"]), kljuc)
            svi = dodatno["uzorak"] + dodatno["prvi"]
            uslov(svi, ("Red nije zabilježen ni u dopuni", kljuc))
            uslov(all(len(v) in (0, 3) for v in dodatno.values()), kljuc)
            tip = "Editor iz menija, prethodno namjerno oštećenje" if (
                kljuc[0].endswith("widgets/formula_editor.py") and kljuc[1] in (152, 156)
            ) else "Integracija ranije komponente, nije dio aktivnog menija"
            popis.append({"Grupa": vrsta, "Putanja": kljuc[0], "Red": str(kljuc[1]), "Metoda": r["Metoda"],
                          "Poziv": r["Tekst poziva"], "Put provjere": tip,
                          "Uzorak": " | ".join(dodatno["uzorak"]),
                          "Poruke": " | ".join(dodatno["prvi"]), "Ponovljene poruke": " | ".join(dodatno["ponovo"])})
            dopuna += 1
        uslov(proslo == evidentirano and proslo + dopuna == ukupno, vrsta)
        sazetak[vrsta] = {"osnovni": proslo, "dodatno": dopuna, "ukupno": ukupno}

    def oznaka(r):
        return r["Grupa"], r["Putanja"], r["Red"], r["Metoda"], r["Poziv"]
    uslov(Counter(map(oznaka, popis)) == Counter(map(oznaka, tabela("inventar/izvan_traga.csv"))), "Razlika popisa")
    tablica = "inventar/trag_dodatni.csv"
    if snimi:
        with (BASE / tablica).open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(popis[0]))
            writer.writeheader()
            writer.writerows(popis)
    uslov(popis == tabela(tablica), "Razlika u tragu dopunskih provjera")
    return {"osnovni_tragovi": len(izvori), "dodatni_tragovi": 9, "brojevi": sazetak}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snimi", action="store_true")
    print(json.dumps(provjeri(p.parse_args().snimi), ensure_ascii=False, indent=2))
