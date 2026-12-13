"""Ponovo izvedi sažetke iz sačuvanih Qt mjerenja glavnog i tri puna kruga."""
from collections import Counter, defaultdict
from decimal import Decimal as D
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from statistics import median
import sys
from zipfile import ZipFile


BAZA = Path(__file__).resolve().parents[1]
METRIKE = ("ciklusi_vrijeme.csv", "stoljece_vrijeme.csv",
           "katalozi_ba_instance.csv", "katalozi_en_instance.csv", "katalozi_fr_instance.csv")


def uslov(da, sta):
    if not da:
        raise ValueError(sta)


def ucitaj(p):
    with (BAZA / p).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def tabela(naziv, redovi, snimi):
    p = BAZA / "inventar" / naziv
    if snimi:
        with p.open("x", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(redovi[0]))
            w.writeheader()
            w.writerows(redovi)
    uslov([{k: str(v) for k, v in r.items()} for r in redovi] == ucitaj(p), naziv)


def po_radnji(oznaka, vrsta, raw, putanja):
    rr = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    izvor = {"Izvor": putanja, "SHA256": sha256(raw).hexdigest()}
    opis = {"Krug": oznaka, "Praćenje redova": "da" if oznaka in ("R2", "R5") else "ne"}
    if vrsta.startswith("katalozi_"):
        lang = vrsta.split("_")[1]
        n = 24 if lang == "ba" else 8
        uslov(len(rr) == n+1 and [int(r["Ciklus"]) for r in rr] == list(range(n+1)), vrsta)
        zivi = [int(r["Živi katalozi"]) for r in rr]
        vidljivi = [int(r["Vidljivi katalozi"]) for r in rr]
        rss = [D(r["RSS MiB"]) for r in rr]
        delta = rss[-1]-rss[0]
        yield {**opis, "Jezik": lang, "Otvaranja": n, "Početni broj": zivi[0],
               "Završni broj": zivi[-1], "Dodatnih instanci": zivi[-1]-zivi[0],
               "Povećanja za jedan": sum(a+1 == b for a,b in zip(zivi, zivi[1:])),
               "Najviše vidljivih nakon zatvaranja": max(vidljivi), "Početni RSS MiB": rss[0],
               "Završni RSS MiB": rss[-1], "Razlika RSS MiB": delta,
               "Prosječna razlika po otvaranju MiB": round(delta/n, 3), **izvor}
        return

    ciklusi = vrsta == "ciklusi_vrijeme.csv"
    uslov(len(rr) == (200 if ciklusi else 13), vrsta)
    if ciklusi:
        for i in range(24):
            grupa = rr[1+i*8:9+i*8]
            jezik = ("en", "fr", "ba")[i%3]
            projekat = ("QA A", "QA B")[i%2]
            fmt = ("xlsx", "csv", "tsv", "txt")[i%4]
            uslov(all((int(r["Ciklus"]), r["Jezik"], r["Projekat"]) == (i+1, jezik, projekat) for r in grupa)
                  and [r["Radnja"] for r in grupa] == ["jezik", "otvaranje", "sužavanje", "osvježavanje",
                       "izbor", "račun i snimanje", "izvoz "+fmt, "zatvaranje"], (putanja, i+1))
        uslov(rr[-7]["Radnja"] == "nakon ciklusa" and all(r["Radnja"] == "katalog" for r in rr[-6:]), putanja)
    else:
        uslov(all(r["Projekat"] == "QA Stoljeće" for r in rr[1:]), putanja)
    radnje = defaultdict(list)
    for r in rr:
        if r["Radnja"] != "nakon ciklusa":
            radnje[r["Radnja"]].append(r)
    for radnja, grupa in radnje.items():
        vremena = sorted(D(r["Sekunde"]) for r in grupa)
        br = len(vremena)
        pauze = [D(r["Najduži razmak Qt ms"]) for r in grupa if r["Najduži razmak Qt ms"]]
        uslov(vremena[0] > 0 and len(pauze) == (0 if radnja == "pokretanje GUI" else br), (vrsta, radnja))
        mem = [D(r["RSS MiB"]) for r in grupa]
        prozori = [int(r["Prozori"]) for r in grupa]
        yield {**opis, "Test": "24 ciklusa" if ciklusi else "100 godina", "Radnja": radnja,
               "Mjerenja": br, "Minimum s": vremena[0], "Medijan s": median(vremena),
               "P95 s": vremena[(95*br+99)//100-1] if br >= 20 else "", "Maksimum s": vremena[-1],
               "Najduži razmak Qt ms": max(pauze, default=""), "Prvi RSS MiB": mem[0],
               "Posljednji RSS MiB": mem[-1], "Najveći izmjereni RSS MiB": max(mem),
               "Najviše Qt prozora": max(prozori), "Najmanje Qt prozora": min(prozori),
               "Najviše vidljivih": max(int(r["Vidljivi"]) for r in grupa), **izvor}


def provjeri(snimi=False):
    izvedbe = {r["Krug"]: r for r in ucitaj("inventar/izvedbe.csv") if r["Izbor"] == "sve"}
    uslov(set(izvedbe) == {"R1", "R2", "R5"}, "Tri puna ponavljanja")
    odziv, instance = [], []
    with ZipFile(BAZA / "izdanje/ponavljanja.zip") as z:
        for krug in ("Glavni", "R1", "R2", "R5"):
            for ime in METRIKE:
                if krug == "Glavni":
                    path = Path("logovi") / ime
                    b = (BAZA / path).read_bytes()
                else:
                    path = Path(izvedbe[krug]["Dnevnik"]).with_name(ime)
                    b = z.read(path.as_posix())
                t = instance if ime.startswith("katalozi_") else odziv
                t.extend(po_radnji(krug, ime, b, path.as_posix()))
    tabela("odziv.csv", odziv, snimi)
    tabela("instance.csv", instance, snimi)
    br = Counter()
    for r in odziv:
        br[r["Test"]] += r["Mjerenja"]
    uslov(br == {"24 ciklusa": 4*199, "100 godina": 4*13}, "Broj mjerenja")
    return {"vremena": dict(br), "zatvaranja_kataloga": sum(r["Otvaranja"] for r in instance),
            "zadržano": sum(r["Dodatnih instanci"] for r in instance),
            "povećanja_za_jedan": sum(r["Povećanja za jedan"] for r in instance),
            "najviše_vidljivih_nakon_zatvaranja": max(r["Najviše vidljivih nakon zatvaranja"] for r in instance)}


if __name__ == "__main__":
    print(json.dumps(provjeri("--snimi" in sys.argv), ensure_ascii=False, indent=2))
