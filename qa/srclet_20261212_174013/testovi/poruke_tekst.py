"""Provjeri stvarne tekstove u dodatku pregleda poruka i poveži ih s oba prolaza."""
import argparse
import csv
import json
from pathlib import Path
from hashlib import sha256


BAZA = Path(__file__).resolve().parents[1] / "poruke"
JEZICI = ("ba", "en", "fr")
PREGLED = [
    ("objasnjenje", 0, "G75 · Editor formule / Isprobaj formulu", "Izuzetak biblioteke LatexSyntax", "ba/en/fr",
     "Poruka programeru ne govori korisniku zašto ne može isprobati formulu ni šta da uradi.",
     "Nedostaje dio editora formule. Provjerite instalaciju.",
     "Part of the formula editor is missing. Check the installation.",
     "Un composant de l’éditeur de formules est manquant. Vérifiez l’installation."),
    ("prazno", 2, "Editor formule / Isprobaj formulu", "Missing", "ba/en/fr",
     "Odbijanje je ispravno i riječ je prevedena. Prijedlog pojašnjava šta nedostaje.",
     "Nema prikaza formule. Provjerite zapis u katalogu.",
     "The formula display is empty. Check the catalog entry.",
     "La formule ne s’affiche pas. Vérifiez la fiche du catalogue."),
    ("vjetar", 1, "Raniji panel / Uredi formulu / FAO-56", "Poruka modela", "ba/en/fr",
     "Engleski tekst bez oznake pogrešnog polja. U ovom slučaju mijenjana je samo visina.",
     "Visina mjerenja vjetra mora biti najmanje 0,1 m.",
     "The wind measurement height must be at least 0.1 m.",
     "La hauteur de mesure du vent doit être d’au moins 0,1 m."),
    ("formula", 0, "G61 · Raniji panel / Primijeni formulu", "OSError", "ba/en/fr",
     "Sirova poruka operativnog sistema prikazuje privremenu datoteku.",
     "Nemate pravo upisa u projekat. Formula nije sačuvana.",
     "You cannot write to the project. The formula was not saved.",
     "Vous n’avez pas le droit d’écrire dans le projet. La formule n’a pas été enregistrée."),
    ("rezultat", 0, "G61 · Raniji panel / Izračunaj i sačuvaj", "Data error i OSError", "ba/en/fr",
     "Dozvola pisanja je opisana kao greška u podacima.",
     "Rezultat nije sačuvan. Provjerite dozvole za folder rezultata.",
     "The result was not saved. Check permissions for the results folder.",
     "Le résultat n’a pas été enregistré. Vérifiez les droits d’accès au dossier des résultats."),
    ("status", 1, "Raniji panel / Ponovljen uspješan upis", "Zaostali status", "ba/en/fr",
     "Nakon urednog upisa ranija poruka o grešci ostaje iznad ispravnog rezultata.",
     "Rezultat je sačuvan.", "Result saved.", "Le résultat a été enregistré.")
]


def uslov(t, sta):
    if not t:
        raise ValueError(sta)


def provjeri(snimi=False):
    redovi = []
    svi = {}
    for krug in ("prvi", "ponovo"):
        for j in JEZICI:
            zapis = BAZA / krug / "logovi" / f"poruke_rub_{j}_slucajevi.jsonl"
            for l in zapis.read_text(encoding="utf-8").splitlines():
                pp = json.loads(l)
                svi[krug, pp["ID"]] = pp
    uslov(len(svi) == 60, "Broj zapisa")
    for oznaka, polje, lokacija, kljuc, jezici, razlog, ba, en, fr in PREGLED:
        r = {"ID": "DPT-"+oznaka, "Lokacija": lokacija, "Ključ": kljuc, "Jezici": jezici,
             "Vrsta": "Iz menija u oštećenoj kopiji" if oznaka in ("objasnjenje","prazno")
                      else "Stari panel izvan aktivnog toka"}
        for j in JEZICI:
            k = f"DP-{j}-{oznaka}"
            for krug in ("prvi", "ponovo"):
                poziv = svi[krug, k]
                tekst = poziv["sadržaj"][polje]
                put = krug + "/" + poziv["snimak"]
                uslov(sha256((BAZA / put).read_bytes()).hexdigest() == poziv["sha256"], k)
                r[j.upper() + (" ponovo" if krug == "ponovo" else "")] = tekst
                r["Dokaz " + j + " " + krug] = put
        r.update({"Razlog i tumačenje": razlog, "Prijedlog BA": ba, "Prijedlog EN": en, "Prijedlog FR": fr})
        redovi.append(r)
    tabela = BAZA / "PREVODI.csv"
    if snimi:
        with tabela.open("x", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(redovi[0]))
            w.writeheader()
            w.writerows(redovi)
    with tabela.open(encoding="utf-8-sig", newline="") as f:
        uslov(list(csv.DictReader(f)) == redovi, "Sadržaj jezičke dopune")
    return {"mjesta": len(redovi), "teksta_sa_slikom": len(redovi) * len(JEZICI) * 2}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snimi", action="store_true")
    print(json.dumps(provjeri(parser.parse_args().snimi), ensure_ascii=False, indent=2))
