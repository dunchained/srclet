"""Kontrola pojedinačnih pokretanja spremljenih uz glavni krug."""
from collections import Counter
import sys

from okvir import OUT, csvdata, load, read, rel, sha, write_table


def popisi(konacno):
    koraci = load("logovi/cli_popis.txt").splitlines()
    assert len(koraci) == len(set(koraci)) == 271
    assert "No broken requirements found." in load("logovi/cli_venv.log")
    assert "Kontrolna tačka pocetak" in load("logovi/cli_pet.log")
    grupe = read("logovi/usporedba.json")["obuhvat"] if konacno else {}
    aktivni = {v["putanja"]:k for k,v in grupe.items()}
    ispis = []
    citano = set()
    tab = []
    for p in sorted((OUT / "ponavljanje").glob("*/logovi/paket.json")):
        baza = p.parents[1]
        info = read(p)
        if not info["završen"]:
            assert not konacno, p
            continue
        assert not info["preostalo"] and all(v["gotov"] for v in info["obrađeno"].values())
        redovi = csvdata(baza / "MATRICA_TESTOVA.csv")
        assert len(redovi) == len({r["ID"] for r in redovi}), p
        statusi = Counter(r["Status"] for r in redovi)
        assert statusi == info["ishodi"], p
        for r in redovi:
            f = baza / r["Dokaz"]
            assert f.is_relative_to(baza) and f.is_file(), f
        oznaka = aktivni.get(rel(baza), "Pojedinačna kontrola")
        citano.add(rel(baza))
        izlaz = info["izbor"]
        if izlaz == "tok_ba":
            assert statusi == {"PASS": 24}
        if izlaz == "sve":
            provjera = read(baza / "logovi/provjera.json")
            assert not provjera["problemi"] and provjera["zapisi_u_matrici"] == statusi, p
            assert provjera["testovi"] == len(redovi)
        if oznaka in {"R2", "R5"}:
            assert set(info["obrađeno"]) == set(koraci)
        if izlaz != "brza serija QAET":
            assert read(baza / "logovi/prije.json") == read(baza / "logovi/poslije.json")
            assert any(r["ID"] == "ISO-04" and r["Status"] == "PASS" for r in redovi)
        broj = len(info["obrađeno"])
        ispis.append([oznaka, izlaz, info["početak"], info["kraj"], broj, len(redovi),
                      *[statusi[k] for k in ("PASS", "FAIL", "BLOCKED", "NOT RUN", "N/A")],
                      rel(p), sha(p), rel(baza / "MATRICA_TESTOVA.csv"), sha(baza / "MATRICA_TESTOVA.csv")])
        if izlaz in {"tok_ba", "prenos_ba", "zastita_brisanja_metoda_ba"}:
            tab.append((izlaz, rel(baza), dict(statusi)))
    if konacno:
        assert set(aktivni) <= citano and set(aktivni.values()) == {f"R{n}" for n in range(1, 11)}
        assert len(tab) == 6
    print("Broj provjerenih izvedbi", len(ispis), "pojedinačnih kontrola", len(tab))
    write_table("inventar/izvedbe.csv", ["Krug", "Izbor", "Početak", "Kraj", "Grupa", "Provjera",
                "PASS", "FAIL", "BLOCKED", "NOT RUN", "N/A", "Dnevnik", "SHA256 dnevnika", "Matrica",
                "SHA256 matrice"], ispis)


if __name__ == "__main__":
    popisi("--konacno" in sys.argv)
