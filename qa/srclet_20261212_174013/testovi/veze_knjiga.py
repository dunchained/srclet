"""Dodatna provjera svih knjižnih veza i izvora svake serije, iz javnih arhiva.

Ovo provjerava veze OOXML-a, bez tvrdnje o prikazu u Microsoft Excelu.
"""
from collections import Counter
import csv
import json
import math
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import posixpath
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile


BASE = Path(__file__).resolve().parents[1]
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
PREGLED = BASE / "inventar/knjige.csv"


def treba(uslov, razlog):
    if not uslov:
        raise ValueError(razlog)


def veza(z, original, objekat, vrsta):
    mapa, ime = posixpath.split(original)
    upit = posixpath.join(mapa, "_rels", ime + ".rels")
    veze = ET.fromstring(z.read(upit))
    stavke = [t for t in veze if t.get("Id") == objekat.get(RID)]
    treba(len(stavke) == 1 and stavke[0].get("Type").endswith("/" + vrsta)
          and stavke[0].get("TargetMode", "Internal") == "Internal", (original, vrsta))
    p = posixpath.normpath(posixpath.join(mapa, stavke[0].get("Target"))).lstrip("/")
    treba(p in z.namelist() and not p.startswith("../"), (original, p))
    return p, ET.fromstring(z.read(p))


def tekst(el):
    return "" if el is None else "".join(el.itertext())


def raspon(list_, kolona, kraj):
    start = "'" + list_ + "'!$" + kolona + "$2"
    return start if kraj == 2 else start + ":$" + kolona + "$" + str(kraj)


def pregled(z, meta, zapis):
    ime = meta["Izvoz"]
    treba(len(set(z.namelist())) == len(z.namelist()) and z.testzip() is None, ime)
    knjiga = "xl/workbook.xml"
    listovi = ET.fromstring(z.read(knjiga)).findall(".//{*}sheet")
    treba(len(listovi) == 2 and all(n.get("state") == "visible" for n in listovi), ime)
    a, prvi = veza(z, knjiga, listovi[0], "worksheet")
    b, drugi = veza(z, knjiga, listovi[1], "worksheet")
    treba(a != b and prvi.find("{*}sheetData") is not None, ime)
    prikaz = listovi[1].get("name")
    crtez, = drugi.findall("{*}drawing")
    d, cr = veza(z, b, crtez, "drawing")
    figura, = cr.findall(".//{*}chart")
    f, graf = veza(z, d, figura, "chart")
    tip, = [s for s in graf.find(".//{*}plotArea") if s.tag.endswith("Chart")]
    t = tip.tag.split("}")[-1]
    treba(t in {"lineChart", "barChart", "scatterChart"}, ime)
    ose = {k.get("val") for k in tip.findall("{*}axId")}
    uredjaji = [el for el in graf.find(".//{*}plotArea") if el.tag.endswith("Ax")]
    treba(len(ose) == len(uredjaji) == 2 and ose == {el.find("{*}axId").get("val") for el in uredjaji}, ime)
    for el in uredjaji:
        treba({el.find("{*}axId").get("val"), el.find("{*}crossAx").get("val")} == ose, ime)
    serije = tip.findall("{*}ser")
    celije = {c.get("r"): c for c in drugi.findall(".//{*}sheetData/{*}row/{*}c")}
    n = len(drugi.findall("{*}sheetData/{*}row"))
    treba(n >= 2 and int(meta["Ćelije grafikona"]) == n*(len(serije)+1), ime)
    naslovi = [tekst(a.find("{*}title")) for a in uredjaji]
    praznine = []
    prazno = graf.find(".//{*}dispBlanksAs").get("val")
    polja = []
    ulaz = zapis["rows"]
    if t == "lineChart":
        ulaz = sorted(ulaz, key=lambda r: (r["year"], r["month"]))
        polja = [k for k in ("AET","RO","ST","PACK") if any(k in r.get("outputs", {}) for r in ulaz)]
        treba(len(polja)+1 == len(serije), ime)
    if t == "scatterChart":
        ulaz = sorted(ulaz[0]["plotting_positions"], key=lambda r: r[1])
    treba(n-1 == len(ulaz), (ime, n, len(ulaz)))

    def isto(c, x):
        prihvaceno = float(c.findtext("{*}v"))
        return (c.get("t", "n") == "n" and math.isfinite(prihvaceno)
                and abs(prihvaceno-x) <= 1e-13 + 2e-14*abs(x)
                and (x == 0) == (prihvaceno == 0) and (x < 0) == (prihvaceno < 0))

    lokacije = []
    procenti = []
    tipovi = set()
    for j, serija in enumerate(serije, 1):
        slovo = chr(ord("A")+j)
        x, y = ("xVal", "yVal") if t == "scatterChart" else ("cat", "val")
        treba(serija.find("{*}order").get("val") == str(j-1), ime)
        for izvor, k in ((x, "A"), (y, slovo)):
            ref, = list(serija.find("{*}"+izvor))
            s = ref.findtext("{*}f")
            treba(s == raspon(prikaz, k, n), (ime, izvor, s))
            lokacije.append(s)
            for indeks in range(2, n+1):
                c = celije.get(k+str(indeks))
                izvorni = ulaz[indeks-2]
                if izvor == x:
                    treba(c is not None, (ime, "kategorija", indeks))
                    tipovi.add(ref.tag.split("}")[-1] + "/" + c.get("t", "n"))
                    if t == "scatterChart":
                        treba(isto(c, 100*izvorni[1]), (ime, "vjerovatnoća", indeks))
                        procenti.append(float(c.findtext("{*}v")))
                    if t == "lineChart":
                        treba(tekst(c) == f"{izvorni['year']:04}-{izvorni['month']:02}", (ime, tekst(c)))
                else:
                    x = (izvorni[0] if t == "scatterChart" else
                         izvorni["value"] if j == 1 else izvorni["outputs"][polja[j-2]])
                    if x is None:
                        treba(c is None and prazno == "gap" and bool(izvorni.get("missing")), (ime, k, indeks))
                        praznine.append(k+str(indeks))
                    else:
                        treba(c is not None and isto(c, x), (ime, k, indeks, x))
        if t != "scatterChart":
            treba(serija.findtext("{*}tx/{*}strRef/{*}f") == "'" + prikaz + "'!" + slovo + "1", ime)
        else:
            treba(len(serije) == 1 and procenti == sorted(procenti) and 0 <= min(procenti) <= max(procenti) <= 100, ime)
    return {"Izvoz": ime, "Jezik": meta["Jezik"], "List": prikaz, "XML lista": b, "Crtež": d, "Grafikon": f,
            "Vrsta": t, "Broj serija": len(serije), "Tačaka po seriji": n-1,
            "Rasponi": " | ".join(lokacije), "Naslov": tekst(graf.find("{*}chart/{*}title")),
            "Osa X": naslovi[0], "Osa Y": naslovi[1], "Izvor X i tip ćelije": ", ".join(sorted(tipovi)),
            "Najmanji %": min(procenti) if procenti else "", "Najveći %": max(procenti) if procenti else "",
            "Prazna polja": " ".join(praznine), "Prikaz praznine": prazno,
            "Struktura veza": "PASS", "SHA256 grafa": sha256(z.read(f)).hexdigest(),
            "SHA256 lista": sha256(z.read(b)).hexdigest()}


def otvori():
    with (BASE / "inventar/svi_izvozi.csv").open(encoding="utf-8-sig", newline="") as f:
        popis = {r["Izvoz"]: r for r in csv.DictReader(f) if r["Sadržaj"] == "XLSX"}
    redovi = []
    with (ZipFile(BASE / "izdanje/izvozi.zip") as arhiva,
          ZipFile(BASE / "izdanje/projekti.zip") as projekti):
        treba(set(popis) == {k for k in arhiva.namelist() if k.endswith(".xlsx")}, "Popis XLSX")
        for k, r in sorted(popis.items()):
            b = arhiva.read(k)
            treba(sha256(b).hexdigest() == r["SHA256"], k)
            with ZipFile(BytesIO(b)) as z:
                redovi.append(pregled(z, r, json.loads(projekti.read(r["Izvor"]))))
    return redovi


def provjeri(snimi=False):
    redovi = otvori()
    if snimi:
        with PREGLED.open("x", encoding="utf-8-sig", newline="") as f:
            pisac = csv.DictWriter(f, fieldnames=list(redovi[0]))
            pisac.writeheader()
            pisac.writerows(redovi)
    with PREGLED.open(encoding="utf-8-sig", newline="") as f:
        treba(list(csv.DictReader(f)) == [{k: str(v) for k, v in r.items()} for r in redovi], "knjige.csv")
    treba(len(redovi) == 226, "broj radnih knjiga")
    return {"broj": len(redovi), "vrste": dict(Counter(r["Vrsta"] for r in redovi)),
            "praznine": sum(len(r["Prazna polja"].split()) for r in redovi),
            "serije": sum(r["Broj serija"] for r in redovi),
            "rasponi": sum(2*r["Broj serija"] for r in redovi),
            "tipovi": dict(Counter(r["Izvor X i tip ćelije"] for r in redovi))}


if __name__ == "__main__":
    print(provjeri(sys.argv[1:] == ["--snimi"]))
