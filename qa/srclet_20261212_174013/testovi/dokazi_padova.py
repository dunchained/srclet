"""Popis javnih dokaza svih FAIL i BLOCKED, uz izbjegavanje duplih kopija i privatnih putanja."""
import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path
from zipfile import ZipFile

BASE = Path(__file__).resolve().parents[1]
IZDANJE = BASE / "izdanje"
SAZETAK = IZDANJE / "padovi.csv"
MAX_PAKET = 7*1024*1024


def provjeri(uslov, poruka):
    if not uslov:
        raise ValueError(poruka)


def citaj(put):
    with (BASE/put).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def tablica(put, kljuc, vrijednost):
    ulaz = citaj(put)
    d = {r[kljuc]: r[vrijednost] for r in ulaz}
    provjeri(len(d) == len(ulaz), put)
    return d


def mapa():
    return tablica("izdanje/ponovljeni.csv", "Izvorni snimak", "Javni snimak")


def matrica():
    return [r for r in citaj("MATRICA_TESTOVA.csv") if r["Status"] in ("FAIL", "BLOCKED")]


def arhive():
    return sorted(p for p in IZDANJE.glob("*.csv") if p.with_suffix(".zip").exists())


def raspored():
    z = {}
    for p in arhive():
        for r in citaj(p):
            f = r["Datoteka"]
            provjeri(f not in z and r["Arhiva"] == p.with_suffix(".zip").relative_to(BASE).as_posix(), f)
            z[f] = r
    return z


def snimi():
    """Za održavanje originalnog lokalnog pregleda. Prvo pripremiti javni manifest."""
    from arhive import sacuvaj
    from okvir import OUT
    provjeri(OUT == BASE and BASE.name == "srclet_20261212_174013", "Izvorni krug")
    slike = tablica("inventar/vizuelni_pregled.csv", "PNG", "SHA256")
    popis = tablica("izdanje/manifest.csv", "Datoteka", "SHA256")
    zamjene = mapa()
    odabrano = {r["Dokaz"] for r in matrica() if r["Dokaz"].startswith("snimci/")}
    druge = {r["Datoteka"] for p in arhive() if not p.stem.startswith("padovi_") for r in citaj(p)}
    nedostaje = odabrano - set(zamjene) - set(popis) - druge
    provjeri(not (set(zamjene) & (set(popis) | druge)), "Privatna putanja")
    provjeri(all(popis[r["Javni snimak"]] == r["Javni SHA256"] for r in citaj("izdanje/ponovljeni.csv")),
             "Nedostaje ponovljeni snimak")
    serije, iznos = [[]], 0
    for ime in sorted(nedostaje):
        f = BASE / ime
        provjeri(f.resolve() == f and f.is_relative_to(BASE/"snimci") and f.suffix == ".png" and
                 hashlib.sha256(f.read_bytes()).hexdigest() == slike[ime], ime)
        n = f.stat().st_size
        if iznos+n > MAX_PAKET:
            serije.append([])
            iznos = 0
        serije[-1].append(ime)
        iznos += n
    for i, niz in enumerate(serije, 1):
        sacuvaj(f"padovi_{i:02d}", niz)
    redovi = pregled()
    with SAZETAK.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(redovi[0]))
        w.writeheader()
        w.writerows(redovi)


def pregled():
    popis = tablica("izdanje/manifest.csv", "Datoteka", "SHA256")
    kontrola = tablica("inventar/veze_gresaka.csv", "ID", "Problem")
    slike = tablica("inventar/vizuelni_pregled.csv", "PNG", "SHA256")
    zamjene = mapa()
    drugi = raspored()
    provjeri(set(zamjene).isdisjoint(set(popis) | set(drugi)), "Slika s privatnom putanjom u javnom skupu")
    redovi = []
    for r in matrica():
        k, ime = r["ID"], r["Dokaz"]
        put = zamjene.get(ime, ime)
        if put in popis:
            otisak, arhiva = popis[put], ""
            vrsta = "Ponovljeni snimak" if put != ime else "Datoteka"
        else:
            z = drugi[put]
            otisak, arhiva = z["Arhivirani SHA256"], z["Arhiva"]
            vrsta = z["Obrada"]
        if ime in slike and put == ime:
            provjeri(slike[ime] == otisak, k)
        redovi.append({"Problem": "Windows" if k == "START-windows" else kontrola[k],
                       "ID": k, "Status": r["Status"], "Jezik": r["Jezik"], "Dokaz u matrici": ime,
                       "Arhiva": arhiva, "Javna datoteka": put, "Vrsta": vrsta, "Javni SHA256": otisak})
    return sorted(redovi, key=lambda r: (r["Problem"], r["ID"]))


def kontrola(citaj_arhive=False):
    zapisi = pregled()
    provjeri(citaj(SAZETAK) == zapisi, "Različit pregled javnih dokaza")
    paketi = {r["Arhiva"] for r in zapisi if r["Arhiva"]}
    if citaj_arhive:
        for clan in paketi | {""}:
            z = ZipFile(BASE/clan) if clan else None
            try:
                for ime, digest in {(r["Javna datoteka"], r["Javni SHA256"]) for r in zapisi if r["Arhiva"] == clan}:
                    raw = z.read(ime) if z else (BASE/ime).read_bytes()
                    provjeri(hashlib.sha256(raw).hexdigest() == digest, ime)
            finally:
                if z:
                    z.close()
    return {"provjera": len(zapisi), "statusi": dict(Counter(r["Status"] for r in zapisi)),
            "različiti_dokazi": len({r["Javna datoteka"] for r in zapisi}),
            "slike": len({r["Javna datoteka"] for r in zapisi if r["Javna datoteka"].endswith(".png")}),
            "arhive": len(paketi), "vrste": dict(Counter(r["Vrsta"] for r in zapisi))}


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--snimi", action="store_true")
    if args.parse_args().snimi:
        snimi()
    print(kontrola(citaj_arhive=True))
