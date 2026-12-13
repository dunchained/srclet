"""Poveži verziju padavine, izvor ET₀, sačuvani bilans i nezavisnu referencu za G01."""
import csv
import gzip
import json
import math
from pathlib import Path
from zipfile import ZipFile


BASE = Path(__file__).resolve().parent.parent
IMENA = ("stari", "miješani", "novi")
KOLONE = ["Jezik", "Put", "Mjesec", "Izvor ET₀", "Izvor padavine", "ET₀ [mm]",
          "Padavina [mm]", "Početna zaliha [mm]", "Stvarna ET [mm]", "Završna zaliha [mm]",
          "Oticanje [mm]", "Manjak [mm]", "Referenca za taj spoj [mm]", "ID proračuna",
          "ID izbora podataka", "Zapis bilansa", "Zapis ET₀"]


def zahtijevaj(uvjet, razlog):
    if not uvjet:
        raise ValueError(razlog)


def redovi():
    with (BASE / "PRORACUNI.csv").open(encoding="utf-8-sig", newline="") as f:
        slucajevi = {r["ID"]: r for r in csv.DictReader(f) if r["ID"].startswith("DN-")}
    with gzip.open(BASE / "reference/brojevi_oporavak.csv.gz", "rt", encoding="utf-8-sig", newline="") as f:
        elementi = {(r["ID"], r["Period"], r["Polje"]): r for r in csv.DictReader(f)
                    if r["ID"].startswith("DN-") and r["Period"].startswith("1995-")}
    with (BASE / "podaci/trajanje/m12.csv").open(encoding="utf-8-sig", newline="") as f:
        m12 = list(csv.DictReader(f))
    with ZipFile(BASE / "izdanje/projekti.zip") as z:
        for jezik in ["ba", "en", "fr"]:
            for put in IMENA:
                ident = f"DN-{jezik}-{put}"
                hs = "novi" if put == "novi" else "stari"
                kisa = "stari" if put == "stari" else "novi"
                bilans = slucajevi[ident]["Zapis"]
                roditelj = slucajevi[f"DN-{jezik}-{hs}-hs"]["Zapis"]
                izvjestaj = json.loads(z.read(bilans))
                prethodni = json.loads(z.read(roditelj))
                zahtijevaj((Path(bilans).parent / izvjestaj["input_result"]).as_posix() == roditelj, ident)
                zahtijevaj(len(izvjestaj["rows"]) == len(prethodni["rows"]) == len(m12) == 12, ident)
                stanje = 100
                for mj, (wb, et, izvor) in enumerate(zip(izvjestaj["rows"], prethodni["rows"], m12), 1):
                    kad = f"1995-{mj:02d}"
                    zahtijevaj((wb["year"], wb["month"]) == (et["year"], et["month"]) ==
                               (int(izvor["Year"]), int(izvor["Month"])) == (1995, mj), (ident, kad))
                    p = float(izvor["PRCP"]) if mj != 8 or kisa == "stari" else 0.0
                    t = float(izvor["Tmean"]) if mj != 8 or hs == "stari" else 25.0
                    zahtijevaj(wb["inputs"]["PRCP"] == p and wb["inputs"]["ET0"] == et["value"]
                               and et["inputs"]["Tmean"] == t, (ident, kad))
                    izlaz = wb["outputs"]
                    vrijednosti = {"ST0": stanje, "PRCP": p, "ET0": et["value"], "AET": izlaz["AET"],
                                   "ST": izlaz["ST"], "RO": izlaz["RO"], "value": wb["value"]}
                    for polje, x in vrijednosti.items():
                        e = elementi[ident, kad, polje]
                        zahtijevaj(e["Status"] == "PASS" and float(e["Dobijeno"]) == x, (ident, kad, polje))
                        zahtijevaj(abs(float(e["Očekivano"])-x) <=
                                   float(e["atol"])+float(e["rtol"])*abs(float(e["Očekivano"])), (ident, kad, polje))
                    manjak = max(0.0, et["value"] - (stanje + p))
                    zahtijevaj(math.isclose(manjak, wb["value"], rel_tol=1e-10, abs_tol=1e-8), (ident, kad))
                    yield [jezik, put, kad, hs, kisa, et["value"], p, stanje, izlaz["AET"], izlaz["ST"],
                           izlaz["RO"], wb["value"], elementi[ident, kad, "value"]["Očekivano"], ident,
                           f"NAST-{jezik}-mijesanje", bilans, roditelj]
                    stanje = izlaz["ST"]


def provjeri():
    novi = [[str(x) for x in red] for red in redovi()]
    with (BASE / "inventar/trag_verzija.csv").open(encoding="utf-8-sig", newline="") as f:
        spremljeni = list(csv.reader(f))
    zahtijevaj(spremljeni == [KOLONE, *novi] and len(novi) == 108, "Razlika u tabeli G01")
    for naziv in IMENA:
        red = [r for r in novi if r[1] == naziv and r[2] == "1995-08"]
        zahtijevaj(len(red) == 3 and len({tuple(r[3:13]) for r in red}) == 1, naziv)
    return len(novi)


if __name__ == "__main__":
    print("Usklađenih zapisa kroz tri puta i tri jezika", provjeri())
