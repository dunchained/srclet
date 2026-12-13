"""Ponovni obračun svih odstupanja iz CSV-a. Bez aplikacije, QA modula, mreže i vanjskih biblioteka."""
from collections import Counter, defaultdict
import argparse
import csv
import gzip
import json
import math
from pathlib import Path


def tabela(p):
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def potvrdi(vrijedi, opis):
    if not vrijedi:
        raise ValueError(str(opis))


def provjeri(base):
    rez = {}
    grupe = defaultdict(set)
    for r in tabela(base/"PRORACUNI.csv"):
        oznaka = r["ID"]
        potvrdi(oznaka not in rez, ("ID je ponovljen", oznaka))
        rez[oznaka] = r
        grupe[r["Detalji"]].add(oznaka)
    potvrdi(bool(grupe), "Nema numeričkih detalja")
    podudara = set()
    ishodi = Counter()
    jednostavno = Counter()
    elementi = Counter()
    greske = Counter()
    prva = {}
    vrste = Counter()
    ponovni = Counter()
    for naziv, popis in sorted(grupe.items()):
        putanja = (base/naziv).resolve()
        potvrdi(putanja.is_relative_to(base) and putanja.is_file(), naziv)
        with gzip.open(putanja, "rt", encoding="utf-8-sig", newline="") as f:
            tab = csv.reader(f)
            naslovi = next(tab)
            potvrdi(naslovi[:4]==["ID","Period","Polje","Jedinica"] and naslovi[-1]=="Status", naziv)
            for red in tab:
                key, kad, polje, jedinica, e, a, d, r, atol, rtol, status = red
                potvrdi(key in popis and status in ("PASS","FAIL","BLOCKED","N/A","NOT RUN"),red)
                elementi[key] += 1
                ishodi[status] += 1
                if status in ("FAIL","BLOCKED","NOT RUN"):
                    greske[key] += 1
                    prva.setdefault(key, polje+" · "+kad)
                    ponovni[tuple(red)] += 1
                if d:
                    ref, rezultat = float(e), float(a)
                    odmak = abs(rezultat-ref)
                    potvrdi(math.isfinite(odmak) and odmak==float(d), ("apsolutno", red))
                    potvrdi((r!="" and odmak/abs(ref)==float(r)) if ref else not r, ("relativno",red))
                    prag = float(atol)+float(rtol)*abs(ref)
                    potvrdi((odmak<=prag)==(status=="PASS"), ("kriterij", red))
                    jednostavno[status] += 1
                    vrste["relativno" if ref else "referenca_nula"] += 1
                else:
                    potvrdi(not any((r,atol,rtol)),("nepotpuno odstupanje",red))
                    vrste["tekst_ili_stanje"] += 1
                    if e!=a and status=="PASS":
                        vrste["pravilno_odbijeni_razliciti_tekstovi"] += 1
                        potvrdi((polje=="domena" and e=="Odbiti ulaz" and a.startswith("ValueError:")) or
                            (polje=="odbijanje" and e=="Odbiti" and a.startswith(("SyntaxError","ValueError"))),
                            ("različit sadržaj kod PASS",red))
                if key not in podudara:
                    t=rez[key]
                    if [polje,kad,e,a,jedinica,d,r,atol,rtol]==[t[k] for k in (
                        "Izlaz","Period primjera","Očekivano","Dobijeno","Jedinica","Aps. odstupanje","Rel. odstupanje","atol","rtol")]:
                        podudara.add(key)
    potvrdi(set(rez)==podudara, ("primjer sažetka ne postoji u detaljima",sorted(set(rez)-podudara)[:10]))
    for ident,r in rez.items():
        potvrdi(elementi[ident]==int(r["Provjera"]) and greske[ident]==int(r["Neuspjeha"]), ident)
        potvrdi(prva.get(ident,"")==r["Prvo odstupanje"], ("prva razlika",ident))
        if r["Status"] in ("FAIL","PASS"):
            potvrdi((r["Status"]=="PASS")== (greske[ident]==0),("status",ident))
    odvojeni=base/"inventar/odstupanja.csv"
    potvrdi(odvojeni.is_file(), str(odvojeni))
    prijavljeni=Counter(tuple(z[k] for k in naslovi) for z in tabela(odvojeni))
    potvrdi(prijavljeni==ponovni, "Ne slaže se popis pojedinačnih odstupanja")
    return {"datoteke":len(grupe),"slučajevi":len(rez),"sažeci_u_detaljima":len(podudara),
            "broj_poređenja":sum(ishodi.values()),"ishodi":dict(ishodi),
            "odstupanja_ponovo_izračunata":sum(jednostavno.values()),"ishodi_za_brojeve":dict(jednostavno),
            "vrste":dict(vrste),"odstupanja_u_inventaru":sum(prijavljeni.values())}


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("izlaz",type=Path,nargs="?",default=Path(__file__).resolve().parents[1])
    print(json.dumps(provjeri(cli.parse_args().izlaz.resolve()),ensure_ascii=False,indent=2))
