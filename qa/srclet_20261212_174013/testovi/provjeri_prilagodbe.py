"""Poređenje već izračunatih nelinearnih prilagodbi, samo standardna biblioteka."""
from collections import Counter
from decimal import Decimal as D, localcontext
from pathlib import Path
import argparse
import csv
import gzip
import json


BASE = Path(__file__).resolve().parents[1]
ULAZ = BASE / "reference/prilagodbe.csv"
IZLAZ = BASE / "inventar/prilagodbe.csv"


def provjeri(uslov, opis):
    if not uslov:
        raise ValueError(opis)


def tabela(f):
    with f.open(encoding="utf-8-sig", newline="") as d:
        data = list(csv.DictReader(d))
    rezultat = {r["ID"]: r for r in data}
    provjeri(len(rezultat) == len(data), "Ponovljeni identifikator")
    return rezultat


def zapisi(f, odabir):
    rez = {}
    with gzip.open(BASE / f, "rt", encoding="utf-8-sig") as d:
        for red in d:
            r = json.loads(red, parse_float=D)
            ident = "NUM-"+r["id"]
            if ident in odabir:
                provjeri(ident not in rez, ident)
                rez[ident] = r
    provjeri(set(rez) == odabir, f)
    return rez


def izracunaj(ulaz):
    tab = tabela(ulaz)
    sazetak = tabela(BASE / "PRORACUNI.csv")
    plan = {"NUM-"+r["id"]: r for r in json.loads((BASE / "podaci/slucajevi.json").read_text(
            encoding="utf-8-sig")) if r["dist"] in {"gamma", "weibull"}}
    reference = zapisi("reference/ocekivano.jsonl.gz", set(plan))
    rezultati = zapisi("logovi/dobijeno.jsonl.gz", set(plan))
    opt = {k: v["output"]["zbir"] for k, v in reference.items() if v.get("output", {}).get("zbir", {}).get("opt")}
    provjeri(set(opt) == set(tab) and len(tab) == 848 and len(plan) == 960,
             ("Razlika popisa", len(tab), len(opt), sorted(set(opt) ^ set(tab))[:3]))
    kriterij = json.loads((BASE / "reference/tolerancije.json").read_text(encoding="utf8"), parse_float=D)
    atol, rtol = kriterij["optimum"]

    def prolaz(x, y):
        return abs(y-x) <= atol + rtol*abs(x)

    def razlike(x, y, oznaka):
        return {oznaka: y, "Aps. "+oznaka: abs(y-x),
                "Rel. "+oznaka: abs(y-x)/abs(x) if x else "", "Status "+oznaka: "PASS" if prolaz(x, y) else "FAIL"}

    for k, so in opt.items():
        c, p, a = tab[k], plan[k], rezultati[k]
        d = so["opt"]
        provjeri((c["Raspodjela"], c["Rangiranje"], int(c["Mjesec"]), int(c["T"]), int(c["N"])) ==
                 (p["dist"], p["method"], p["p"]["month"], p["p"]["years"], so["n"]), k)
        v, r, sse = D(c["Vrijednost"]), D(c["RMSE"]), D(c["SSE"])
        provjeri(D(c["donji_nagib"]) <= 0 <= D(c["gornji_nagib"])
                 and D(c["donji_oblik"]) < D(c["oblik"]) < D(c["gornji_oblik"])
                 and (D(c["gornji_oblik"])-D(c["donji_oblik"]))/D(c["oblik"]) < D("1e-14")
                 and D(c["bliži_SSE"]) > sse and d["konvergira"] and D(c["skala"]) > 0
                 and max(D(c["greška_inverzije"]), D(c["greška_kvantila"])) <= D("1e-29")
                 and abs(r*r*D(c["tačaka"])-sse) <= D("1e-34")*max(1, sse), ("Kontrola računanja", k))
        provjeri(all(prolaz(x, y) for x, y in [(v, so["value"]), (r, so["RMSE"]), (sse, d["SSE"])]),
                 ("Razlika referenci", k, v, so["value"], r, so["RMSE"]))
        red, = a["rows"]
        zapis = sazetak[k]
        konverzija = "Nema prilagodbe"
        if a["diag"]:
            dijagnostika, = a["diag"]
            konverzija = "PASS" if dijagnostika["uspjeh"] else "FAIL"
        uspjeh = (prolaz(v, red["value"]) and prolaz(r, red["outputs"]["RMSE"]) and konverzija != "FAIL")
        provjeri((zapis["Status"] == "PASS") == uspjeh, ("Razlika statusa", k))
        yield {"ID": k, "Rangiranje": p["method"], "Raspodjela": p["dist"], "Niz": p["field"],
               "Mjesec": c["Mjesec"], "T": c["T"], "Ulaz": p["data"],
               "Jedinica veličine": "mm" if p["field"] == "ST" else "mm/mjesec", "atol": atol, "rtol": rtol,
               "Drugi izračun": v, "Drugi RMSE": r, **razlike(v, so["value"], "prva referenca"),
               **razlike(r, so["RMSE"], "prvi RMSE"), **razlike(v, red["value"], "aplikacija"),
               **razlike(r, red["outputs"]["RMSE"], "aplikacija RMSE"),
               "Konvergencija aplikacije": konverzija, "Ponovljena ocjena": "PASS" if uspjeh else "FAIL",
               "Status u PRORACUNI": zapis["Status"]}


def kontrola(ulaz=ULAZ, izlaz=None):
    with localcontext() as ctx:
        ctx.prec = 42
        redovi = list(izracunaj(ulaz))
    if izlaz:
        with izlaz.open("x", encoding="utf-8-sig", newline="") as f:
            zapis = csv.DictWriter(f, fieldnames=list(redovi[0]))
            zapis.writeheader()
            zapis.writerows(redovi)
    gotova = tabela(izlaz or IZLAZ)
    provjeri({r["ID"]: {k: str(v) for k, v in r.items()} for r in redovi} == gotova, "Datoteka poređenja")
    brojevi = {"kontrole": len(redovi), "po_raspodjeli": dict(Counter(r["Raspodjela"] for r in redovi)),
               "nenulta_prilagodba": sum(r["Drugi izračun"] > 0 for r in redovi),
               "bez_pokušaja": sum(r["Konvergencija aplikacije"] == "Nema prilagodbe" for r in redovi),
               "bez_konvergencije": sum(r["Konvergencija aplikacije"] == "FAIL" for r in redovi)}
    for polje in ("Status prva referenca", "Status prvi RMSE", "Status aplikacija", "Status aplikacija RMSE",
                  "Ponovljena ocjena"):
        brojevi[polje] = dict(Counter(r[polje] for r in redovi))
    for polje in ("prva referenca", "prvi RMSE", "aplikacija"):
        brojevi["najveća razlika "+polje] = str(max(r["Aps. "+polje] for r in redovi))
    for dio in ("-mreza-", "-ekstrem-", "-pola_nula-", "-mnogo_nula-"):
        brojevi[dio] = dict(Counter(r["Ponovljena ocjena"] for r in redovi if dio in r["ID"]))
    return brojevi


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ulaz", type=Path, default=ULAZ)
    parser.add_argument("--izlaz", type=Path)
    print(json.dumps(kontrola(**vars(parser.parse_args())), indent=2, ensure_ascii=False))
