"""Provjeri objavljeni paket SRCLET-a iz bilo kojeg radnog direktorija. Samo čita datoteke."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path, PurePosixPath
from urllib.parse import unquote
from zipfile import ZipFile

from provjeri_snimke import provjeri as provjeri_snimak


BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
MANIFEST = "izdanje/manifest.csv"


def zahtijevaj(uvjet, razlog):
    if not uvjet:
        raise ValueError(razlog)


def tabela(ime):
    with (BASE / ime).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def putanja(ime):
    p = PurePosixPath(ime)
    zahtijevaj(ime and str(p) == ime and not p.is_absolute() and ".." not in p.parts
               and "\\" not in ime and ":" not in ime, f"Neočekivana putanja {ime!r}")
    return p


def otisak(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def jedinstveni(redovi, polje):
    podaci = {r[polje]: r for r in redovi}
    zahtijevaj(len(redovi) == len(podaci), f"Ponovljena vrijednost u koloni {polje}")
    return podaci


def provjeri_popis():
    popis = jedinstveni(tabela(MANIFEST), "Datoteka")
    zahtijevaj(MANIFEST not in popis, "Popis ne sadrži vlastiti sažetak")
    zahtijevaj(len({k.casefold() for k in popis}) == len(popis), "Sukob velikih i malih slova")
    for ime, r in popis.items():
        f = BASE / putanja(ime)
        zahtijevaj(f.is_file() and f.resolve() == f, f"Nedostaje ili je veza {ime}")
        zahtijevaj(f.stat().st_size == int(r["Bajtova"]) and otisak(f) == r["SHA256"],
                   f"Različit sadržaj {ime}")
        if ime.endswith((".png", ".jpg")):
            provjeri_snimak(ime, f.read_bytes())
    return {k: v["SHA256"] for k, v in popis.items()}


def provjeri_veze(popis):
    broj = 0
    putanje = {BASE / k for k in [*popis, MANIFEST]}
    mape = {m for p in putanje for m in p.parents if m.is_relative_to(BASE)}
    for dokument in putanje:
        if dokument.suffix != ".md":
            continue
        tekst = dokument.read_text(encoding="utf-8-sig")
        for cilj in re.findall(r"\]\(([^)\n]+)\)", tekst):
            if cilj.startswith(("http://", "https://", "mailto:")):
                continue
            ime, _, oznaka = cilj.partition("#")
            p = (dokument.parent / unquote(ime)).resolve() if ime else dokument
            if p.is_relative_to(BASE):
                ok = p in putanje or p in mape
            else:
                ok = (any(p.is_relative_to(ROOT / d) for d in ["docs", "methods", "examples"])
                      and p.is_file())
            zahtijevaj(ok, f"Prekinuta veza u {dokument.name} na {cilj}")
            if re.fullmatch(r"g\d+", oznaka):
                zahtijevaj(f'<a id="{oznaka}"></a>' in p.read_text(encoding="utf-8-sig"),
                           f"Nedostaje oznaka {cilj}")
            broj += 1
    return broj


def provjeri_arhive(popis):
    arhivirano = {}
    dodatni = sorted(Path(name).stem for name in popis if re.fullmatch(r"izdanje/padovi_[0-9]{2}\.zip", name))
    ocekivani = ["projekti", "izvozi", "dnevnici", "ponavljanja", "ekrani_ba", "ekrani_en", "ekrani_fr", "kriticni"]
    zahtijevaj(dodatni == [f"padovi_{i:02d}" for i in range(1, len(dodatni)+1)] and dodatni, dodatni)
    for vrsta in ocekivani + dodatni:
        naziv = f"izdanje/{vrsta}"
        put = naziv + ".zip"
        zahtijevaj(put in popis and naziv + ".csv" in popis, f"Nema popisa za {naziv}")
        indeks = jedinstveni(tabela(naziv + ".csv"), "Datoteka")
        with ZipFile(BASE / put) as z:
            kljucevi = z.namelist()
            zahtijevaj(len(kljucevi) == len(indeks) == len({k.casefold() for k in kljucevi})
                       and set(kljucevi) == set(indeks), f"Različit sadržaj arhive {put}")
            for ime, red in indeks.items():
                putanja(ime)
                zahtijevaj(ime not in arhivirano and red["Arhiva"] == put, ime)
                s = z.read(ime)
                if ime.endswith((".png", ".jpg")):
                    provjeri_snimak(ime, s)
                h = hashlib.sha256(s).hexdigest()
                zahtijevaj(len(s) == int(red["Bajtova"]) and h == red["Arhivirani SHA256"], ime)
                if h != red["Izvorni SHA256"]:
                    zahtijevaj(vrsta == "dnevnici" and red["Obrada"].startswith("Apsolutna putanja"), ime)
                if ime in popis:
                    zahtijevaj(h == popis[ime], f"Različita kopija u arhivi {ime}")
                arhivirano[ime] = h
    with ZipFile(BASE / "projekti/lanci.zip") as z:
        zahtijevaj(z.testzip() is None, "Oštećena arhiva dodatnih projekata")
        for p in z.namelist():
            putanja(p)
    return arhivirano


def provjeri():
    popis = provjeri_popis()
    veze = provjeri_veze(popis)
    arhivirano = provjeri_arhive(popis)
    dostupno = popis | arhivirano
    broj = {"datoteke": len(popis), "relativne_veze": veze, "članova_arhiva": len(arhivirano)}
    for tab, naziv, kljuc, digest, n in (
            ("podaci/manifest", "ulazi", "Datoteka", "SHA256", 108),
            ("inventar/svi_izvozi", "izvozi", "Izvoz", "SHA256", 941),
            ("inventar/svi_zapisi", "rezultati", "JSON", "SHA256 fajla", 1293)):
        redovi = jedinstveni(tabela(tab + ".csv"), kljuc)
        zahtijevaj(len(redovi) == n, tab)
        for f, r in redovi.items():
            zahtijevaj(dostupno.get(f) == r[digest], f"Drugi otisak za {f}")
        broj[naziv] = len(redovi)

    izvedbe = jedinstveni(tabela("inventar/izvedbe.csv"), "Dnevnik")
    with ZipFile(BASE / "izdanje/ponavljanja.zip") as pon:
        from io import TextIOWrapper
        for log, i in izvedbe.items():
            mat = i["Matrica"]
            zahtijevaj(arhivirano[log] == i["SHA256 dnevnika"] and
                       arhivirano[mat] == i["SHA256 matrice"], mat)
            pokretanje = json.loads(pon.read(log))
            with pon.open(mat) as raw, TextIOWrapper(raw, encoding="utf-8-sig", newline="") as f:
                testovi = jedinstveni(list(csv.DictReader(f)), "ID")
            ct = Counter(r["Status"] for r in testovi.values())
            zahtijevaj(len(testovi) == int(i["Provjera"]) and pokretanje["završen"] and
                       not pokretanje["preostalo"] and ct == pokretanje["ishodi"], log)
            zahtijevaj(all(int(i[k]) == ct[k] for k in ["PASS","FAIL","BLOCKED","NOT RUN","N/A"]), mat)
            zahtijevaj(len(pokretanje["obrađeno"]) == int(i["Grupa"]), log)
            if i["Izbor"] == "sve":
                kontrola = json.loads(pon.read(str(PurePosixPath(log).with_name("provjera.json"))))
                zahtijevaj(not kontrola["problemi"] and kontrola["zapisi_u_matrici"] == ct, mat)
    broj["izvedbe"] = len(izvedbe)
    from provjeri_usporedbe import provjeri as provjeri_usporedbe
    broj["usporedba_punih_krugova"] = provjeri_usporedbe()
    from kriticni import provjeri as provjeri_kriticne
    broj["pojedinačne_provjere_P0"] = provjeri_kriticne()
    from ponovljena_mjerenja import provjeri as provjeri_vremena
    broj["odziv_i_memorija"] = provjeri_vremena()
    from ponovi_aktivacije import provjeri as provjeri_signale
    broj["aktivacije"] = provjeri_signale(BASE / "aktivacije", BASE)
    from provjeri_obuhvat import provjeri as provjeri_obuhvat
    broj["inventar_i_nazivnici"] = provjeri_obuhvat()
    from ponovi_uzorak import provjeri as provjeri_uzorak
    broj["uzorak_mjeseca"] = provjeri_uzorak(BASE / "uzorak", ROOT)
    from ponovi_poruke import provjeri as provjeri_poruke
    broj["dopunske_poruke"] = provjeri_poruke(BASE / "poruke")
    from poruke_tekst import provjeri as provjeri_tekst
    broj["prikaz_poruka"] = provjeri_tekst()
    from provjeri_trag import provjeri as provjeri_trag
    broj["kontrola_traga"] = provjeri_trag()
    from ponovi_putanju import provjeri as provjeri_putanju
    broj["širina_putanje"] = provjeri_putanju(BASE / "putanje", ROOT)
    from provjeri_prilagodbe import kontrola as kontrola_prilagodbi
    broj["prilagodbe"] = kontrola_prilagodbi()
    from veze_knjiga import provjeri as provjeri_knjige
    broj["uređene_veze_radnih_knjiga"] = provjeri_knjige()
    snimci = jedinstveni(tabela("inventar/vizuelni_pregled.csv"), "PNG")
    for ime, r in snimci.items():
        if ime in popis:
            zahtijevaj(popis[ime] == r["SHA256"], ime)
    broj["slike_po_jeziku"] = {}
    for jezik in ("ba", "en", "fr"):
        slike = {r["Snimak"] for n in ("prozori", "komande", "meniji", "kartice")
                 for r in tabela(f"inventar/{n}.csv") if r["Jezik"] == jezik}
        slike.update(r[k] for k in ("Prikaz", "Uvećano")
                     for r in tabela("inventar/uputstvo.csv") if r["Jezik"] == jezik)
        with ZipFile(BASE / f"izdanje/ekrani_{jezik}.zip") as z:
            zahtijevaj(len(slike) == 58 and set(z.namelist()) == slike, "Popis slika za " + jezik)
        for ime in slike:
            zahtijevaj(snimci[ime]["SHA256"] == arhivirano[ime] and ime.endswith(".png"), ime)
        broj["slike_po_jeziku"][jezik] = len(slike)
    oznaceni = {r["Označena slika"] for r in tabela("inventar/oznake.csv")}
    zamjene = jedinstveni(tabela("izdanje/ponovljeni.csv"), "Izvorni snimak")
    izvorne_slike = {r["Izvorni SHA256"] for r in zamjene.values()}
    zahtijevaj(len(zamjene) == 32 and izvorne_slike.isdisjoint(dostupno.values()),
               "U objavljenim datotekama ili arhivama nalazi se izostavljeni izvorni snimak")
    for ime, r in zamjene.items():
        zahtijevaj(ime not in dostupno and r["Izvorni SHA256"] == snimci[ime]["SHA256"], ime)
        zahtijevaj(popis.get(r["Javni snimak"]) == r["Javni SHA256"], r["Javni snimak"])

    serija = jedinstveni(tabela("inventar/brza_serija.csv"), "Datoteka")
    zahtijevaj(len(serija) == 24, "Osam izvođenja QAET na svakom jeziku")
    for naziv, r in serija.items():
        zahtijevaj(popis.get(naziv) == r["SHA256"] and r["Snimak"] in popis, naziv)
    broj["dodatna_serija_QAET"] = len(serija)
    from trag_verzija import provjeri as provjeri_spajanje
    broj["praćenih_zapisa_bilansa"] = provjeri_spajanje()
    matrica = jedinstveni(tabela("MATRICA_TESTOVA.csv"), "ID")
    from nalaz import izvorni, grupa
    izvor = izvorni(BASE, matrica, popis=popis)
    broj["izvorni_redovi"] = len(izvor)
    broj["izvorne_datoteke"] = len({r["datoteka"] for r in izvor.values()})
    stanje = json.loads((BASE / "logovi/provjera.json").read_text(encoding="utf-8"))
    statusi = Counter(r["Status"] for r in matrica.values())
    zahtijevaj(not stanje["problemi"] and statusi == stanje["zapisi_u_matrici"], "Ocjene matrice")
    lokalni = set()
    for r in matrica.values():
        f = r["Dokaz"]
        if f not in dostupno:
            zahtijevaj(f in snimci and len(snimci[f]["SHA256"]) == 64, f"Nedostaje dokaz {f}")
            lokalni.add(f)
    zahtijevaj(all(r["Dokaz"] in dostupno or r["Dokaz"] in zamjene for r in matrica.values()
                   if r["Status"] in ("FAIL", "BLOCKED")), "Nepokrivena greška ili blokada")
    from dokazi_padova import kontrola as kontrola_padova
    broj["dokazi_padova"] = kontrola_padova()
    broj.update(matrica=len(matrica), lokalni_snimci_u_matrici=len(lokalni - set(zamjene)),
                zamjenski_snimci=len(zamjene))
    prevod = jedinstveni(tabela("PREVODI.csv"), "ID")
    for k, r in prevod.items():
        skrin = r["Snimak ili zapis"]
        javni = zamjene.get(skrin, {}).get("Javni snimak", skrin)
        zahtijevaj(matrica[k]["Status"] == "FAIL" and (skrin in snimci or skrin in oznaceni)
                   and javni == r["Snimak za javni pregled"] and javni in popis, k)
    broj["jezički_dokazi"] = len(prevod)
    zahtijevaj(len(prevod) == 153, "Broj jezičkih dokaza")

    primjeri = jedinstveni(tabela("PRORACUNI.csv"), "ID")
    detalji = {r["Detalji"] for r in primjeri.values()}
    zahtijevaj(len(primjeri) == 7059 and len(detalji) == 12, "Broj slučajeva ili priloga")
    for k, r in primjeri.items():
        zahtijevaj(matrica[k]["Status"] == r["Status"] and r["Zapis"] in dostupno
                   and r["Detalji"] in popis, k)
    broj.update(proračuni=len(primjeri), detaljne_tabele=len(detalji))
    grupe = jedinstveni(tabela("inventar/veze_gresaka.csv"), "ID")
    zahtijevaj(set(grupe) == {k for k, r in matrica.items()
               if r["Status"] in {"FAIL", "BLOCKED"} and k != "START-windows"}, "Veze problema")
    oznake = set(re.findall(r'<a id="(g\d+)"></a>', (BASE / "GRESKE.md").read_text(encoding="utf-8")))
    zahtijevaj(oznake == {r["Problem"].lower() for r in grupe.values()}, "Broj oznaka")
    pregled = [grupa(BASE, k.upper(), grupe) for k in sorted(oznake)]
    zahtijevaj(Counter(g["prioritet"] for g in pregled) == {"P0":22, "P1":19, "P2":33, "P3":11},
               "Neslaganje grupa nalaza")
    zahtijevaj(Counter(k for g in pregled for k in g["provjere"]) == Counter(grupe.keys()),
               "Svaki neuspjeh ili blokada osim Windowsa treba pripadati jednom nalazu")
    broj.update(problemi=len(oznake), povezani_testovi=len(grupe))
    return broj


if __name__ == "__main__":
    print(json.dumps(provjeri(), ensure_ascii=False, indent=2))
