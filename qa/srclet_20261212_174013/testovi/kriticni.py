"""Prati po jedan zasebno pokrenut GUI primjer za svaki nalaz P0 iz ovog pregleda."""
from collections import Counter, defaultdict
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path, PurePosixPath
import re
import sys
from zipfile import ZipFile

BASE = Path(__file__).resolve().parents[1]
PREGLED = BASE / "inventar/kriticni.csv"
PRIMJERI = {
    "G01": "NAST-ba-mijesanje",
    "G02": "SUK-ba-isti",
    "G03": "SUDAR-ba-kisa",
    "G04": "OWN-ba-sudar",
    "G05": "MATH-ba-obracun-eksponent",
    "G06": "KAT2-ba-sukob",
    "G07": "DST-ba-projekt-podaci",
    "G08": "KVAR-ba-lazni-izvor",
    "G09": "KVAR-ba-revizija",
    "G10": "REP-ba-weibull_normal-ekstrem",
    "G11": "REP-ba-weibull_normal-pola_nula",
    "G12": "DIM-ba-q24",
    "G13": "SEL-ba-opcija-izvor",
    "G14": "MJE-ba-obracun",
    "G15": "SUK-ba-rucno-povratak",
    "G16": "GR-ba-dnevni-q_daily",
    "G17": "GR-ba-para-fao56",
    "G22": "POT-ba-enter",
    "G70": "OBR-ba-primjer-data.xlsx",
    "G76": "PRN-ba-brojevi",
    "G80": "DIJ-ba-rezultat-QAREV5",
    "G83": "IME-ba-upis",
}


def zahtjev(ok, poruka):
    if not ok:
        raise ValueError(poruka)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def tabela(raw):
    return list(csv.DictReader(StringIO(raw.decode("utf-8-sig"), newline="")))


def indeks(raw):
    podaci = tabela(raw)
    redovi = {r["ID"]: r for r in podaci}
    zahtjev(len(redovi) == len(podaci), "Broj provjera u matrici")
    return redovi


def ulazi():
    greske = (BASE / "GRESKE.md").read_text(encoding="utf-8-sig")
    naslovi = dict(re.findall(r"^## (G\d+) · P0 · (.+)$", greske, flags=re.M))
    zahtjev(set(PRIMJERI) == set(naslovi), "Popis P0")
    veza = indeks((BASE / "inventar/veze_gresaka.csv").read_bytes())
    matrica = indeks((BASE / "MATRICA_TESTOVA.csv").read_bytes())
    popis = (BASE / "logovi/cli_popis.txt").read_text(encoding="utf8").splitlines()
    grupe = defaultdict(dict)
    for g, k in PRIMJERI.items():
        r = matrica[k]
        naziv = r["Scenarij"]
        zahtjev(naziv in popis and naziv.endswith("_ba") and r["Jezik"] == "ba" and
                r["Status"] == "FAIL" and r["Vrsta provjere"].startswith("GUI") and
                veza[k]["Problem"] == g, (g, k, naziv))
        grupe[naziv][k] = (g, r["Status"], naslovi[g])
    return grupe


def provjera(put, citaj, grupe):
    f = PurePosixPath(put)
    zahtjev(f.parts[0] == "kriticni" and len(f.parts) == 4 and
            f.parts[-2:] == ("logovi", "paket.json"), put)
    folder = f.parents[1]
    dnevnik = citaj(put)
    d = json.loads(dnevnik)
    grupa = d["izbor"]
    zahtjev(grupa in grupe and d["završen"] and not d["preostalo"] and d["obrađeno"][grupa]["gotov"]
            and d["obrađeno"][grupa]["izlaz"] == 0 and all(t["gotov"] for t in d["obrađeno"].values()), grupa)
    mat = (folder / "MATRICA_TESTOVA.csv").as_posix()
    b = citaj(mat)
    redovi = indeks(b)
    zahtjev(redovi["ISO-04"]["Status"] == "PASS" and
            Counter(r["Status"] for r in redovi.values()) == d["ishodi"], mat)
    prije, poslije = (f.with_name(ime).as_posix() for ime in ("prije.json", "poslije.json"))
    zahtjev(json.loads(citaj(prije)) == json.loads(citaj(poslije)), "Promjena tokom " + grupa)
    dokazi = {put, mat, prije, poslije, f.with_name("izvrsenje.jsonl").as_posix()}
    izvrseno = [json.loads(r) for r in citaj(f.with_name("izvrsenje.jsonl").as_posix()).splitlines()]
    zahtjev(dict(izvrseno) == d["obrađeno"], "Završne vrijednosti dnevnika " + grupa)
    primjeri = []
    for k, (g, ishod, naslov) in grupe[grupa].items():
        r = redovi[k]
        zahtjev(r["Scenarij"] == grupa and r["Jezik"] == "ba" and r["Dokaz"].endswith(".png")
                and r["Dokaz"].startswith("snimci/") and ".." not in PurePosixPath(r["Dokaz"]).parts, k)
        png = (folder / r["Dokaz"]).as_posix()
        raw = citaj(png)
        zahtjev(raw.startswith(b"\x89PNG\r\n\x1a\n"), png)
        dokazi.add(png)
        komanda = f"QA_PRATI=1 .venv/bin/python -B qa/{BASE.name}/testovi/paket.py jedan {grupa} --parent qa/kriticni"
        primjeri.append({"Problem": g, "Naslov": naslov, "Grupa": grupa, "ID": k, "Komanda": komanda,
                         "Glavni": ishod, "Pojedinačni": r["Status"], "Radnja": r["Radnja"],
                         "Očekivano": r["Očekivano"], "Dobijeno": r["Stvarno"],
                         "Provjera u pozivu": len(redovi), "Izlaz grupe": d["obrađeno"][grupa]["izlaz"],
                         "Uslov očuvanja": redovi["ISO-04"]["Status"], "Početak": d["početak"],
                         "Kraj": d["kraj"], "Dnevnik": put, "SHA256 dnevnika": sha(dnevnik),
                         "Matrica": mat, "SHA256 matrice": sha(b), "Snimak": png, "SHA256 snimka": sha(raw)})
    return grupa, primjeri, dokazi


def saberi(putanje, citaj):
    grupe = ulazi()
    pokretanja = set()
    pregled = []
    spisak = set()
    for put in sorted(putanje):
        naziv, redovi, fajlovi = provjera(put, citaj, grupe)
        zahtjev(naziv not in pokretanja, naziv)
        pokretanja.add(naziv)
        pregled.extend(redovi)
        spisak.update(fajlovi)
    zahtjev(set(grupe) == pokretanja and len(pregled) == 22, ("Grupe", set(grupe) ^ pokretanja))
    return sorted(pregled, key=lambda r: r["Problem"]), spisak


def sacuvaj_paket():
    from arhive import sacuvaj
    putanje = [p.relative_to(BASE).as_posix() for p in (BASE / "kriticni").glob("*/logovi/paket.json")]
    redovi, spisak = saberi(putanje, lambda f: (BASE / f).read_bytes())
    sacuvaj("kriticni", spisak)
    with PREGLED.open("w", encoding="utf-8-sig", newline="") as f:
        pisac = csv.DictWriter(f, fieldnames=list(redovi[0]))
        pisac.writeheader()
        pisac.writerows(redovi)


def provjeri():
    with ZipFile(BASE / "izdanje/kriticni.zip") as z:
        putanje = [f for f in z.namelist() if f.endswith("/logovi/paket.json")]
        rr, spisak = saberi(putanje, z.read)
        zahtjev(set(z.namelist()) == spisak and len(z.namelist()) == len(spisak), "Kritični dokazi")
    zahtjev(tabela(PREGLED.read_bytes()) == [{k: str(v) for k, v in r.items()} for r in rr], PREGLED)
    return {"nalaza": len(rr), "zasebnih_poziva": len(putanje),
            "ishodi": dict(Counter(r["Pojedinačni"] for r in rr)),
            "potvrđeno": sum(r["Pojedinačni"] == r["Glavni"] for r in rr), "datoteka": len(spisak)}


if __name__ == "__main__":
    if sys.argv[1:] == ["--snimi"]:
        sacuvaj_paket()
    print(json.dumps(provjeri(), ensure_ascii=False))
