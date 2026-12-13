"""Lokalna priprema prenosivih kopija sintetičkih primjera glavnog kruga."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
from hashlib import sha256
from okvir import OUT, ROOT, csvdata, read, rel, write_table
import sys


def sacuvaj(name, lista, javni_dnevnik=False):
    redovi = []
    odrediste = OUT/"izdanje"/(name+".zip")
    privremeni = odrediste.with_suffix(".new")
    with ZipFile(privremeni, "w") as pisac:
        for relativna in sorted(lista):
            putanja = OUT/relativna
            assert putanja.is_file() and putanja.resolve()==putanja and putanja.is_relative_to(OUT)
            assert not (".." in Path(relativna).parts or "\\" in relativna)
            sadrzaj = putanja.read_bytes()
            original = sha256(sadrzaj).hexdigest()
            if javni_dnevnik:
                sadrzaj = sadrzaj.replace(str(ROOT).encode()+b"/",b"./")
            info=ZipInfo(relativna, date_time=(2026,12,12,0,0,0))
            info.compress_type=ZIP_DEFLATED
            info.external_attr=0o100644 << 16
            pisac.writestr(info,sadrzaj,compresslevel=5)
            potpis=sha256(sadrzaj).hexdigest()
            redovi.append([rel(odrediste),relativna,len(sadrzaj),potpis,original,
                           "Izvorno" if original==potpis else "Apsolutna putanja repozitorija skraćena na ./"])
    with ZipFile(privremeni) as citac:
        assert sorted(citac.namelist())==sorted(lista)
        assert len(set(p.casefold() for p in lista))==len(lista)
        for _,naziv,n,digest,*_ in redovi:
            raw=citac.read(naziv)
            assert len(raw)==n and sha256(raw).hexdigest()==digest
    privremeni.replace(odrediste)
    write_table("izdanje/"+name+".csv",
                ["Arhiva","Datoteka","Bajtova","Arhivirani SHA256","Izvorni SHA256","Obrada"],redovi)
    print(name,len(redovi),odrediste.stat().st_size,flush=True)


def main():
    assert OUT.name=="srclet_20261212_174013" and not (OUT/"logovi/paket.json").exists()
    if "--ekrani" in sys.argv:
        pregled = {r["PNG"]: r["SHA256"] for r in csvdata("inventar/vizuelni_pregled.csv")}
        for jezik in ("ba", "en", "fr"):
            slike = {r["Snimak"] for n in ("prozori", "komande", "meniji", "kartice")
                     for r in csvdata(f"inventar/{n}.csv") if r["Jezik"] == jezik}
            slike.update(r[k] for k in ("Prikaz", "Uvećano")
                         for r in csvdata("inventar/uputstvo.csv") if r["Jezik"] == jezik)
            assert len(slike) == 58
            for slika in slike:
                assert slika.endswith(".png") and ("_"+jezik+"/") in slika
                assert sha256((OUT/slika).read_bytes()).hexdigest() == pregled[slika]
            sacuvaj("ekrani_"+jezik, slike)
    elif "--ponavljanja" in sys.argv:
        lista = set()
        for r in csvdata("inventar/izvedbe.csv"):
            folder = Path(r["Dnevnik"]).parent.parent
            assert folder.parent == Path("ponavljanje")
            if r["Krug"] in {"R1", "R2", "R5"}:
                from ponovljena_mjerenja import METRIKE
                lista.update(str(folder/"logovi"/naziv) for naziv in METRIKE)
                lista.update(str(folder/"inventar"/naziv) for naziv in ("svi_izvozi.csv", "svi_zapisi.csv"))
            for put in ("MATRICA_TESTOVA.csv", "PRORACUNI.csv", "PREVODI.csv", "inventar/odstupanja.csv",
                        "logovi/paket.json", "logovi/izvrsenje.jsonl", "logovi/provjera.json"):
                if (OUT/folder/put).is_file():
                    lista.add(str(folder/put))
        sacuvaj("ponavljanja",lista)
    elif "--dnevnici" in sys.argv:
        files={r["Dokaz"] for r in csvdata("MATRICA_TESTOVA.csv") if r["Dokaz"].startswith("logovi/")}
        files.update(r["Zapis"] for r in csvdata("PRORACUNI.csv") if r["Zapis"].startswith("logovi/"))
        tragovi = read("logovi/pracenje.json")["izvori"]
        assert all(p.endswith("_redovi.json") for p in tragovi)
        files.update(tragovi)
        files={p for p in files if not p.endswith(".gz")}
        sacuvaj("dnevnici",files,True)
    else:
        izvori={rel(p) for p in (OUT/"projekti").rglob("*") if p.is_file() and p.name!="lanci.zip"}
        assert {r["JSON"] for r in csvdata("inventar/svi_zapisi.csv")} <= izvori
        sacuvaj("projekti",izvori)
        izlazi={r["Izvoz"] for r in csvdata("inventar/svi_izvozi.csv")}
        assert len(izlazi)==941
        sacuvaj("izvozi",izlazi)

if __name__=="__main__":
    main()
