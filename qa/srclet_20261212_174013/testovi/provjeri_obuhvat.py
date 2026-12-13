"""Ponovna izgradnja nazivnika iz inventara, matrice i detalja proračuna. Samo čitanje."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import csv
import json

BASE = Path(__file__).resolve().parents[1]
JEZICI = ("ba", "en", "fr")
OCJENE = ["NOT RUN", "BLOCKED", "FAIL", "PASS", "N/A"]


def treba(uslov, predmet):
    if not uslov:
        raise ValueError(predmet)


def tabela(ime):
    with (BASE / (ime+".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def po_kljucu(ime, kolona):
    tab = tabela(ime)
    red = {r[kolona]: r for r in tab}
    treba(len(red) == len(tab), ime)
    return red


def trojke(redovi, broj, *polja):
    kljucevi = {tuple(r[k] for k in polja) for r in redovi}
    parovi = Counter((tuple(r[k] for k in polja), r["Jezik"]) for r in redovi)
    treba(len(kljucevi) == broj and parovi == Counter(product(kljucevi, JEZICI)), (broj, polja))


def ocjena(red):
    niz = set(red)
    treba(niz.issubset(OCJENE), niz)
    return next((k for k in OCJENE if k in niz), "N/A")


def provjeri():
    m, b = (po_kljucu(x, "ID") for x in ["MATRICA_TESTOVA", "PRORACUNI"])
    snimci = po_kljucu("inventar/vizuelni_pregled", "PNG")
    inventar = json.loads((BASE / "inventar/pokrivenost.json").read_text(encoding="utf-8-sig"))
    treba(not inventar["nepovezano"], inventar["nepovezano"])
    prikaz = {}
    nazivnici = {}
    for ime, broj, polja in [
        ("prozori", 26, ["Uloga"]), ("komande", 77, ["ID"]), ("meniji", 7, ["ID"]), ("kartice", 10, ["ID"]),
        ("uputstvo", 9, ["ID"]), ("provjere_parametara", 46, ["Katalog", "Oznaka"]),
        ("provjere_metoda", 28, ["ID"]), ("tekst_kontrola", 129, ["Lokacija", "Ključ"]),
        ("prikaz", 261, ["Pikseli", "Mjerilo", "Stanje"]), ("naslovi_izvoza", 28, ["Metoda"])]:
        tab = tabela("inventar/"+ime)
        trojke(tab, broj, *polja)
        for r in tab:
            for polje in (["Prikaz", "Uvećano"] if ime == "uputstvo" else ["Snimak", "Dokaz"]):
                if polje in r:
                    treba(r[polje] in snimci, (ime, polje, r[polje]))
        prikaz[ime] = tab
        nazivnici[ime] = len(tab)

    def izvor(r, polje, oznake):
        testovi = oznake.split()
        treba(testovi and all(k in m for k in testovi), (polje, oznake))
        treba(ocjena(m[k]["Status"] for k in testovi) == r[polje], (oznake, polje, r[polje]))

    def provjera(ime, polje, opis, uslov=lambda r: True):
        rezultat = Counter(r[polje] for r in prikaz[ime] if uslov(r))
        treba(rezultat == inventar[opis], (ime, opis, rezultat))

    for k, ime in (("svojstva", "kontrole_gui"), ("izbori", "opcije"), ("sistemska_dugmad", "sistemska_dugmad")):
        tab = tabela("inventar/"+ime)
        treba(all(r["Snimak"] in snimci and r["Jezik"] in JEZICI for r in tab) and len(tab) == inventar[k], ime)
    for r in prikaz["prozori"]:
        izvor(r, "Osnovno", r["ID osnovno"])
        izvor(r, "Sa dodatnim provjerama", r["ID osnovno"]+" "+r["ID dodatno"])
    for ime in ("komande", "kartice"):
        for r in prikaz[ime]:
            izvor(r, "Status", r["Testovi"])
    for r in prikaz["meniji"]:
        komande = [x["Status"] for x in prikaz["komande"] if x["Vrsta"] == "QAction" and
                   x["Jezik"] == r["Jezik"] and x["Stanje"] == r["Stanje"]]
        treba(r["Vidljive stavke"] and ocjena(komande) == r["Provjera komandi"], r)
    for r in prikaz["uputstvo"]:
        k = "HELP-"+r["Jezik"]+"-"+r["ID"]
        izvor(r, "Otvaranje", k)
        izvor(r, "Uvećanje i zatvaranje", k+"-zoom")
        izvor(r, "Opisani tok i nastavak", r["Testovi"])
        treba(m[k]["Stvarno"].startswith(r["Naslov"]), k)
    for r in prikaz["provjere_parametara"]:
        izvor(r, "Status", r["ID"])
    for r in prikaz["prikaz"]:
        izvor(r, "Geometrija", r["ID"])
    for r in tabela("inventar/ocjena_grafikona"):
        izvor(r, "Status", r["ID"])
    for opis, ime, polje in (
        ("prozori_osnovno", "prozori", "Osnovno"), ("prozori_dodatno", "prozori", "Sa dodatnim provjerama"),
        ("komande", "komande", "Status"), ("kartice", "kartice", "Status"), ("meniji", "meniji", "Prikaz"),
        ("poglavlja", "uputstvo", "Otvaranje"), ("slike", "uputstvo", "Uvećanje i zatvaranje"),
        ("uputstvo", "uputstvo", "Opisani tok i nastavak"), ("parametri", "provjere_parametara", "Status"),
        ("metode", "provjere_metoda", "GUI"), ("nezavisni_primjeri", "provjere_metoda", "Referenca primjera")):
        provjera(ime, polje, opis)
    provjera("komande", "Status", "dugmad", lambda r: r["Vrsta"] != "QAction")
    provjera("komande", "Status", "akcije", lambda r: r["Vrsta"] == "QAction")
    rijeci = po_kljucu("inventar/rjecnik", "Izvor")
    for r in rijeci.values():
        izvor(r, "Struktura", r["ID"])
    for r in prikaz["tekst_kontrola"]:
        treba(r["Rječnik"] == rijeci[r["Ključ"]][r["Jezik"].upper()] and
              (r["Rječnik"] == r["Prikaz"]) == (r["Slaže se"] == "PASS"), r)
    nazivnici["rječnik"] = len(rijeci)
    nazivnici["vidljivi_ključevi"] = len({r["Ključ"] for r in prikaz["tekst_kontrola"]})

    metode = po_kljucu("inventar/metode", "ID")
    ishodi = po_kljucu("inventar/ishodi_metoda", "ID")
    treba(set(metode) == set(ishodi) == {v["ID"] for v in prikaz["provjere_metoda"]}, "Katalog metoda")
    za_metodu, raspodjele = defaultdict(list), defaultdict(list)
    for k, red in b.items():
        treba(m[k]["Status"] == red["Status"], k)
        za_metodu[red["Metoda"]].append(red)
        if red["Vrsta"] == "Numerika" and red["Grupa"] in ("pozitivni", "raspodjele"):
            raspodjele[red["Metoda"], red["Varijanta"]].append(red)
    for ime, rezultat in ishodi.items():
        redovi = za_metodu[ime]
        c = Counter(r["Status"] for r in redovi)
        treba(all(int(rezultat[x]) == c[x] for x in ("PASS", "FAIL", "N/A")) and
              len(redovi) == int(rezultat["Svi slučajevi po ID metode"]) and
              [r["ID"] for r in redovi if r["Status"] == "FAIL"] ==
              rezultat["Izdvojiti u PRORACUNI po ID provjere"].split(), ime)
    for r in prikaz["provjere_metoda"]:
        ime, jezik = r["ID"], r["Jezik"]
        izvor(r, "GUI", r["GUI test"])
        izvor(r, "Referenca primjera", r["Numerički test"])
        izvor(r, "Minimalni", "NUM-MIN-"+ime)
        izvor(r, "Četiri izvoza", " ".join(f"IZV-metode-{jezik}-{ime}-{x}" for x in ("csv", "tsv", "txt", "xlsx")))
        granice = r["Granični i negativni ID"].split()
        treba(len(granice) == int(r["Granični"])+int(r["Neispravni"]) and
              min(int(r[x]) for x in ("Granični", "Neispravni")) > 0 and
              all(b[k]["Metoda"] == ime for k in granice), (ime, jezik))

    rang = [ime for ime, r in metode.items() if r["Grupa"] == "frequency"]
    shema = set(product(rang, ("normal", "lognormal", "weibull", "gamma", "gumbel", "exponential")))
    primjeri = tabela("inventar/provjere_ucestalosti")
    treba({(r["Rangiranje"], r["Raspodjela"]) for r in primjeri} == shema == set(raspodjele)
          and len(primjeri) == len(shema) == 36, "Izbori učestalosti")
    mreza = Counter(product(range(1, 13), (2, 5, 10, 20, 30)))
    ocjene = []
    za_grid, rubni = Counter(), Counter()
    for r in primjeri:
        metoda, dist = r["Rangiranje"], r["Raspodjela"]
        niz = raspodjele[metoda, dist]
        ima = [x for x in niz if x["Grupa"] == "pozitivni"]
        rub = [x for x in niz if x["Grupa"] == "raspodjele"]
        treba(Counter((p["month"], p["years"]) for p in (json.loads(x["Postavke"]) for x in ima)) == mreza,
              (metoda, dist, "Period"))
        treba(len(ima) == int(r["Mreža"]) and len(rub) == int(r["Dodatni"]) == 20 and
              sum(x["Status"] == "PASS" for x in ima) == int(r["Mreža PASS"]) and
              sum(x["Status"] == "PASS" for x in rub) == int(r["Dodatni PASS"]) and
              [x["ID"] for x in rub if x["Status"] != "PASS"] == r["Dodatni odstupanja"].split(), (metoda, dist))
        za_grid.update(x["Status"] for x in ima)
        rubni.update(x["Status"] for x in rub)
        birano = []
        for jezik in JEZICI:
            for oznaka, ident in (("GUI", f"DIST-{jezik}-{metoda}-{dist}"),
                                  ("Broj", f"NG-{jezik}-F-{metoda}-{dist}-mreza-02-10")):
                izvor(r, oznaka+" "+jezik.upper(), ident)
                birano.append(ident)
        treba(birano == r["Testovi GUI"].split(), (metoda, dist))
        ocjene.append(ocjena(m[k]["Status"] for k in birano))
    treba(inventar["varijante"] == Counter(ocjene), "Provjere varijanti")
    po_vrsti = defaultdict(Counter)
    for d in m.values():
        po_vrsti[d["Vrsta provjere"]][d["Status"]] += 1
    popis = po_kljucu("inventar/statusi", "Vrsta provjere")
    treba(set(popis) == set(po_vrsti), "Vrste provjera")
    for tip, r in popis.items():
        z = po_vrsti[tip]
        treba(sum(z.values()) == int(r["Ukupno"]) and all(z[s] == int(r[s]) for s in OCJENE), tip)
    nazivnici["mreža"] = dict(za_grid)
    nazivnici["rubni"] = dict(rubni)
    nazivnici["GUI"] = dict(Counter(r["Status"] for r in m.values() if r["Vrsta provjere"].startswith("GUI")))
    nazivnici["po_jeziku"] = {j: {ime: dict(Counter(r[stupac] for r in prikaz[ime] if r["Jezik"] == j))
                                  for ime, stupac in (("prozori", "Osnovno"), ("komande", "Status"),
                                   ("kartice", "Status"), ("meniji", "Prikaz"), ("naslovi_izvoza", "Status"))}
                              for j in JEZICI}
    return nazivnici


if __name__ == "__main__":
    print(json.dumps(provjeri(), ensure_ascii=False, indent=2))
