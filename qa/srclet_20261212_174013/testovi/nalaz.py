"""Nađi izvorni zapis QA provjere, odstupanja i dokaze bez otvaranja aplikacije."""
import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re


BASE = Path(__file__).resolve().parents[1]
KOLONE = ["ID", "Prozor ili metoda", "Radnja", "Jezik", "Scenarij", "Podaci", "Očekivano",
          "Stvarno", "Status", "Vrsta provjere", "Dokaz"]


def provjeri(uvjet, razlog):
    if not uvjet:
        raise ValueError(razlog)


def sigurno(base, p):
    rel = PurePosixPath(p)
    provjeri(not rel.is_absolute() and ".." not in rel.parts, p)
    fajl = (base / rel).resolve()
    provjeri(fajl.is_relative_to(base) and (base / rel) == fajl, p)
    return fajl


def tabela(base, p):
    with sigurno(base, p).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def indeks(base, naziv):
    d = {}
    for r in tabela(base, naziv):
        k = r["ID"]
        provjeri(k not in d, ("Dupli ID", naziv, k))
        d[k] = r
    return d


def izvorni(base, matrica, cilj=None, popis=None):
    """Cilj None provjerava svaku ćeliju i svaku vezu. Ostali pozivi samo traže zadani ID."""
    lokacije = {}
    for p in sorted((base / "provjere").glob("*.jsonl")):
        put = p.relative_to(base).as_posix()
        if popis is not None:
            provjeri(put in popis, put)
        with sigurno(base, put).open(encoding="utf-8-sig") as f:
            for i, line in enumerate(f, 1):
                if cilj is not None and cilj not in line:
                    continue
                r = json.loads(line)
                k = r[0]
                if cilj is not None and cilj != k:
                    continue
                provjeri(k in matrica and k not in lokacije and len(r) == len(KOLONE), (put, i, k))
                zapis = {x: "" if y is None else str(y) for x, y in zip(KOLONE, r)}
                provjeri(zapis == matrica[k], ("Sadržaj i matrica se razlikuju", put, i, k))
                lokacije[k] = {"datoteka": put, "red": i}
    provjeri(set(lokacije) == (set(matrica) if cilj is None else {cilj}), "Nedostaje izvorna provjera")
    return lokacije


def prikaz_dokaza(base, naziv):
    rezultat = {"putanja": naziv}
    lokalni = sigurno(base, naziv)
    if lokalni.is_file():
        rezultat["lokalni_SHA256"] = sha256(lokalni.read_bytes()).hexdigest()
    if not (base / "izdanje/manifest.csv").is_file():
        return rezultat
    for rec in tabela(base, "izdanje/manifest.csv"):
        if rec["Datoteka"] == naziv:
            rezultat["javni_paket"] = naziv
            rezultat["javni_SHA256"] = rec["SHA256"]
            return rezultat
    for csvput in sorted((base/"izdanje").glob("*.csv")):
        if not csvput.with_suffix(".zip").is_file():
            continue
        for rec in tabela(base, csvput.relative_to(base).as_posix()):
            if rec["Datoteka"] == naziv:
                rezultat["javni_paket"] = rec["Arhiva"]
                rezultat["javni_SHA256"] = rec["Arhivirani SHA256"]
                rezultat["obrada"] = rec["Obrada"]
                return rezultat
    if naziv.startswith("snimci/"):
        for rec in tabela(base, "inventar/vizuelni_pregled.csv"):
            if rec["PNG"] == naziv:
                rezultat["izvorni_SHA256"] = rec["SHA256"]
                break
        for rec in tabela(base, "izdanje/ponovljeni.csv"):
            if rec["Izvorni snimak"] == naziv:
                rezultat["javni_ponovljeni_snimak"] = rec["Javni snimak"]
                rezultat["javni_SHA256"] = rec["Javni SHA256"]
                return rezultat
        rezultat["napomena"] = "Izvorna slika je samo u lokalnom krugu. Objavljen je pisani dokaz i otisak."
    return rezultat


def grupa(base, kljuc, veze):
    naslov = (base / "GRESKE.md").read_text(encoding="utf-8-sig")
    naslovi = re.findall(r"^## (G\d+) · (P\d) · (.+)$", naslov, flags=re.M)
    if not any(kljuc == k for k, _, _ in naslovi):
        raise ValueError("Nepoznata oznaka nalaza " + kljuc)
    _, prioritet, opis = next(a for a in naslovi if a[0] == kljuc)
    stavke = [r for r in veze.values() if r["Problem"] == kljuc]
    return {"problem": kljuc, "prioritet": prioritet, "naziv": opis, "upute": "GRESKE.md#"+kljuc.lower(),
            "statusi": dict(Counter(v["Status"] for v in stavke)), "provjere": [r["ID"] for r in stavke]}


def detalji(base, opis, period, polje, sve):
    ukupno, greske, rez = 0, 0, []
    with gzip.open(sigurno(base, opis["Detalji"]), "rt", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["ID"] != opis["ID"]:
                continue
            ukupno += 1
            greske += r["Status"] != "PASS"
            if (period and r["Period"] != period) or (polje and r["Polje"] != polje):
                continue
            if sve or period or polje or r["Status"] != "PASS":
                rez.append(r)
    provjeri(ukupno == int(opis["Provjera"]) and greske == int(opis["Neuspjeha"]), "Brojevi i sažetak")
    provjeri(rez or not (period or polje), "Traženi period ili polje nije nađeno u ovom izračunu")
    return rez


def nadji(base, oznaka, period=None, polje=None, sve=False):
    base = base.resolve()
    veze = indeks(base, "inventar/veze_gresaka.csv") if (base/"inventar/veze_gresaka.csv").is_file() else {}
    if re.fullmatch(r"G\d+", oznaka):
        provjeri(veze and not (period or polje or sve), "Za brojčani upit izaberi ID provjere iz popisa nalaza")
        return grupa(base, oznaka, veze)
    matrica = indeks(base, "MATRICA_TESTOVA.csv")
    provjeri(oznaka in matrica, "Nema provjere sa ID " + oznaka)
    provjera = matrica[oznaka]
    ispis = {"provjera": provjera, "izvorni_zapis": izvorni(base, matrica, cilj=oznaka)[oznaka],
             "dokaz": prikaz_dokaza(base, provjera["Dokaz"])}
    if oznaka in veze:
        v = veze[oznaka]
        ispis["nalaz"] = {"veza": "GRESKE.md#" + v["Problem"].lower(),
                          "ponavljanja": {k.split()[0]: x for k,x in v.items() if k.endswith(" ishod")
                                            and k.startswith("R") and x != "—"}}
    if oznaka.startswith("PRE-") and (base / "PREVODI.csv").is_file():
        ispis["prevod"] = indeks(base, "PREVODI.csv")[oznaka]
    if (base / "PRORACUNI.csv").is_file():
        meta = indeks(base, "PRORACUNI.csv").get(oznaka)
        if meta:
            ispis["proračun"] = meta
            ispis["zapis"] = prikaz_dokaza(base, meta["Zapis"])
            ispis["izbor" if (period or polje or sve) else "odstupanja"] = detalji(
                base, meta, period, polje, sve)
            return ispis
    provjeri(not (period or polje or sve), "Za detalje izaberi ID iz PRORACUNI.csv")
    return ispis


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("oznaka", help="Oznaka nalaza iz GRESKE.md ili ID iz MATRICA_TESTOVA.csv")
    cli.add_argument("--period", help="Tačna vrijednost kolone Period, na primjer 2000-08")
    cli.add_argument("--polje", help="Tačan naziv polja, na primjer value ili RMSE")
    cli.add_argument("--sve", action="store_true", help="Sva brojčana polja izabranog slučaja, uključujući PASS")
    cli.add_argument("--krug", type=Path, default=BASE, help="Direktorij s provjerama")
    args = cli.parse_args()
    try:
        d = nadji(args.krug, args.oznaka, args.period, args.polje, args.sve)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    print(json.dumps(d, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
