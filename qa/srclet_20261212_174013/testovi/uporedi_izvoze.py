"""Provjeri ponovljivost JSON rezultata, veza, datoteka izvoza i grafikona.

Svaki roditelj i revizija se provjeravaju prije svođenja identiteta na sadržaj.
Ne čita niti izvršava kôd aplikacije.
"""
import argparse
from collections import Counter
from io import BytesIO
import csv
from datetime import datetime
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile


BASE = Path(__file__).resolve().parents[1]
UUID = re.compile("[0-9a-f]{32}")
VRIJEME = re.compile(rb"(?<=>)\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ(?=</dcterms:(?:created|modified)>)")


def zahtjev(uslov, sta):
    if not uslov:
        raise ValueError(sta)


def sazetak(data):
    return sha256(data).hexdigest()


def potpis(zapis):
    return sazetak(json.dumps(zapis, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                              allow_nan=False).encode("utf-8"))


def tabela(baza, ime, kljuc):
    with (baza / f"inventar/{ime}.csv").open(encoding="utf-8-sig", newline="") as f:
        redovi = list(csv.DictReader(f))
    podaci = {r[kljuc]: r for r in redovi}
    zahtjev(len(redovi) == len(podaci), (ime, "duplikat"))
    return podaci


def pregled(baza, *, arhiva=False):
    baza = baza.resolve()
    if arhiva:
        with ZipFile(baza / "izdanje/projekti.zip") as pr, ZipFile(baza / "izdanje/izvozi.zip") as izv:
            return pregledaj(baza, {"projekti": pr, "izvozi": izv})
    return pregledaj(baza, {})


def pregledaj(baza, arhive):
    projekti = tabela(baza, "svi_zapisi", "JSON")
    izvozi = tabela(baza, "svi_izvozi", "Izvoz")
    rezultati = {k: v for k, v in projekti.items() if v["Struktura"] == "PASS"}
    rez = Counter()
    if arhive:
        for ime, z in arhive.items():
            stavke = z.namelist()
            zahtjev(len(stavke) == len(set(stavke)) and all(s.startswith(ime + "/") for s in stavke), ime)
        svi_izvozi = set(arhive["izvozi"].namelist())
        svi_json = {s for s in arhive["projekti"].namelist() if Path(s).match("results/*.json")}
    else:
        svi_izvozi = {p.relative_to(baza).as_posix() for p in (baza / "izvozi").rglob("*") if p.is_file()}
        svi_json = {p.relative_to(baza).as_posix() for p in (baza / "projekti").rglob("results/*.json")}
    zahtjev(set(izvozi) == svi_izvozi and set(projekti) == svi_json, "Inventar diska ili arhive")

    def procitaj(ime):
        p = Path(ime)
        zahtjev(not p.is_absolute() and ".." not in p.parts and p.as_posix() == ime, ime)
        if arhive:
            return arhive[p.parts[0]].read(ime)
        puna = (baza / p).resolve()
        zahtjev(puna.is_relative_to(baza) and puna.is_file() and puna == baza / p, ime)
        return puna.read_bytes()

    posjeta = set()

    @lru_cache(maxsize=None)
    def obradi(ime):
        zahtjev(ime in rezultati and ime not in posjeta, ("ciklus ili nedostaje roditelj", ime))
        posjeta.add(ime)
        data = procitaj(ime)
        zahtjev(UUID.fullmatch(Path(ime).stem) and sazetak(data) == projekti[ime]["SHA256 fajla"], ime)
        d = json.loads(data)
        vrijeme = datetime.fromisoformat(d.pop("timestamp"))
        zahtjev(vrijeme.tzinfo is not None, ime)
        metoda = d["method"]
        rev = d["formula_revision"]
        zahtjev(potpis(metoda) == rev, ("revizija", ime))
        # Mijenja se samo nasumični ID. Naziv, formula, parametri, objave i izlazi ostaju.
        if UUID.fullmatch(metoda["id"]):
            metoda["id"] = "ID-iz-GUI"
            d["formula_revision"] = potpis(metoda)
            rez["prilagođeni_ID"] += 1
        prethodni = d["input_result"]
        if prethodni:
            zahtjev(re.fullmatch("[0-9a-f]{32}\\.json", prethodni), ime)
            roditelj = Path(ime).with_name(prethodni).as_posix()
            d["input_result"] = obradi(roditelj)[0]
            rez["potvrđeni_roditelji"] += 1
        posjeta.remove(ime)
        return potpis(d), rev, d["formula_revision"], prethodni, d["input_result"], len(d["rows"])

    zapisi = Counter()
    tabele = {}
    for ime, red in projekti.items():
        if red["Struktura"] == "kontrolisani kvar":
            zahtjev(sazetak(procitaj(ime)) == red["SHA256 fajla"], ime)
            rez["namjerni_kvarovi_izdvojeni"] += 1
            continue
        kod, _, _, _, _, n = obradi(ime)
        zapisi[Path(ime).parent.as_posix(), kod] += 1
        rez["zapisi"] += 1
        rez["redovi"] += n

    for ime, r in izvozi.items():
        sadrzaj = procitaj(ime)
        zahtjev(r["Prenos"] == "PASS" and sazetak(sadrzaj) == r["SHA256"], ("izvoz", ime))
        if r["Vrsta"] == "Primjer":
            tabele[ime] = (r["Izvor"], r["SHA256"], None)
            rez["primjeri"] += 1
            continue
        kod, rev, zamjena, prethodni, roditelj, n = obradi(r["Izvor"])

        def provjeri_veze(data):
            zahtjev(data.count(rev.encode()) == n, ("revizija u izvozu", ime, n))
            data = data.replace(rev.encode(), zamjena.encode())
            if prethodni:
                zahtjev(data.count(prethodni.encode()) == n, ("roditelj u izvozu", ime, n))
                data = data.replace(prethodni.encode(), roditelj.encode())
            return data

        grafikon = None
        if r["Sadržaj"] == "XLSX":
            xml = {}
            with ZipFile(BytesIO(sadrzaj)) as z:
                for dat in z.namelist():
                    zahtjev(dat not in xml, ("ponovljen član", ime, dat))
                    data = z.read(dat)
                    if dat == "docProps/core.xml":
                        data, count = VRIJEME.subn(b"VRIJEME", data)
                        zahtjev(count == 2, ("datumi knjige", ime))
                    if dat == "xl/worksheets/sheet1.xml":
                        data = provjeri_veze(data)
                    xml[dat] = sazetak(data)
            zahtjev("xl/worksheets/sheet1.xml" in xml and "docProps/core.xml" in xml, ime)
            charts = {k: h for k, h in xml.items() if k.startswith("xl/charts/")}
            if charts:
                grafikon = potpis([charts, xml["xl/worksheets/sheet2.xml"]])
                rez["grafikoni"] += 1
            kod_izvoza = potpis(xml)
        else:
            kod_izvoza = sazetak(provjeri_veze(sadrzaj))
        rez["izvozi_" + r["Sadržaj"]] += 1
        rez["upisi_revizije"] += n
        rez["upisi_roditelja"] += n if prethodni else 0
        tabele[ime] = (kod, kod_izvoza, grafikon)
    rez["datoteke_izvoza"] = len(tabele)
    return zapisi, tabele, dict(rez)


def usporedi(izvori, *, arhiva=False):
    prvi, originali, info = pregled(BASE, arhiva=arhiva)
    sazetak_prvog = {"brojevi": info,
                     "otisak_izvoza": potpis(originali),
                     "otisak_zapisa": potpis(sorted(prvi.items()))}
    rezultati = {}
    for root in izvori:
        zahtjev(root.name not in rezultati, ("Ponovljeno ime direktorija", root.name))
        zapisi, tabele, broj = pregled(root)
        izostavljeno = Counter()
        for (folder, _), n in (prvi - zapisi).items():
            izostavljeno[folder] += n
        dodatno = Counter()
        for (folder, _), n in (zapisi - prvi).items():
            dodatno[folder] += n
        promjene = {}
        for ime in sorted(set(originali) | set(tabele)):
            if ime not in originali or ime not in tabele:
                promjene[ime] = ["nedostaje"]
            elif tabele[ime] != originali[ime]:
                promjene[ime] = [key for key, x, y in zip(("zapis", "sadržaj", "grafikon"),
                                originali[ime], tabele[ime]) if x != y]
        rezultati[root.name] = {"brojevi": broj, "otisak_izvoza": potpis(tabele),
                                "otisak_zapisa": potpis(sorted(zapisi.items())),
                                "zajednički_zapisi": sum((prvi & zapisi).values()),
                                "nedostaju_iz_prvog": dict(izostavljeno), "dodatni": dict(dodatno),
                                "promjene_izvoza": promjene}
    return {"prvi": sazetak_prvog, "ponavljanje": rezultati}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--arhiva", action="store_true", help="Prvi krug čitaj iz objavljenih arhiva.")
    cli.add_argument("krug", nargs="*", type=Path, help="Puni izlazni direktorij za poređenje.")
    cli.add_argument("--strogo", action="store_true", help="Vrati 1 ako se bilo koji zapis ili izvoz razlikuje.")
    args = cli.parse_args()
    nalaz = usporedi(args.krug, arhiva=args.arhiva)
    print(json.dumps(nalaz, indent=2, ensure_ascii=False))
    if args.strogo and any(r["nedostaju_iz_prvog"] or r["dodatni"] or r["promjene_izvoza"]
                           for r in nalaz["ponavljanje"].values()):
        raise SystemExit(1)
