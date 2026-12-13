"""Dodatna revizija cjelovitog stabla izvoza i svih očuvanih JSON datoteka.
Kontrola prenosa nikada ne dodjeljuje potvrdu fizičke valjanosti ili odredišta.
"""
from izvoz import parse,files
from historija import validate
from okvir import *
from collections import Counter,defaultdict
def run():
    label="pregled_svih"
    (OUT/"provjere"/(label+".jsonl")).unlink(missing_ok=True)
    info={}
    for filename in ("izvozi","dodatni_izvozi"):
        for row in csvdata("inventar/"+filename+".csv"):
            idx=row.get("Izvoz") or row["Fajl"]
            assert idx not in info
            info[idx]=(row["Jezik"],row["Zapis"])
    results=[]
    extras=[]
    for file in sorted((OUT/"izvozi").rglob("*.*")):
        dest=rel(file)
        family,_,lng=file.parent.name.rpartition("_")
        if dest in info:
            lang,source=info[dest]
        else:
            lang=lng
            if family in ("obrasci","primjeri"):
                path=ROOT/"examples/methods"/("q24.csv" if family=="obrasci" else file.name)
                same=path.read_bytes()==file.read_bytes()
                source=str(path.relative_to(ROOT))
                results.append(["Primjer","CSV",lang,source,dest,"PASS" if same else "FAIL",
                                0,0,0,0,0,0,"isto" if same else "različito",sha(file),file.suffix==".dokaz"])
                continue
            choices=files(file.parent.name)
            if family=="praznine":
                picks=[x for x in choices if x.parent.parent.name=="QA "+file.stem.split("-")[0]]
            elif family=="rucnitok":
                picks=[x for x in choices if read(x)["method"]["id"]==file.stem]
            elif family=="granice":
                tag,mid=file.stem.split("-",1)
                picks=[x for x in choices if x.parent.parent.name=="QA Domena "+tag and read(x)["method"]["id"]==mid]
            elif family=="odrediste":picks=choices
            else:raise RuntimeError(dest)
            assert len(picks)==1,(file,picks)
            source=rel(picks[0])
            extras.append(dest)
        main,graph,config=parse(file,read(source),lang)
        correct=not main.issues and not graph.issues
        fmt="TSV" if file.suffix==".dokaz" else file.suffix[1:].upper()
        results.append(["Rezultat",fmt,lang,source,dest,"PASS" if correct else "FAIL",main.cells,
                        main.numeric,graph.cells,graph.numeric,main.diff,graph.diff,
                        main.issues[:3]+graph.issues[:3],sha(file),file.suffix==".dokaz"])
    assert len(set(row[4] for row in results))==len(results)
    assert set(info)<=set(row[4] for row in results)
    write_table("inventar/svi_izvozi.csv",["Vrsta","Sadržaj","Jezik","Izvor","Izvoz","Prenos","Ćelije","Brojevi",
        "Ćelije grafikona","Brojevi grafikona","Maks. razlika","Maks. razlika grafikona","Opažanja","SHA256","Neispravna namjena"],results)
    for lang in ("ba","en","fr"):
        for tip in ("Primjer","Rezultat"):
            for ext in (("CSV",) if tip=="Primjer" else ("CSV","TSV","TXT","XLSX")):
                rows=[r for r in results if r[:3]==[tip,ext,lang]]
                bad=[r[4] for r in rows if r[5]!="PASS"]
                check("SVE-"+lang+"-"+tip+"-"+ext,"Čitanje svih dokaza","Ponovno očitati sadržaj "+tip+" "+ext,
                    "Isti sadržaj kao izvor, ocjena namjene i naučne valjanosti odvojeno",
                    f"Provjereno {len(rows)} datoteka, {len(bad)} razlika · {bad[:3]}",bool(rows) and not bad,
                    proof="inventar/svi_izvozi.csv",group=label,lang=lang,kind="Završna revizija izvoza",data="izvozi/")
    known={r["JSON"]for r in csvdata("inventar/rezultati.csv")}
    recordinfo=[]
    for path in sorted((OUT/"projekti").rglob("results/*.json")):
        source=rel(path)
        subgroup=source.split("/")[1]
        injected=subgroup.startswith("kvar_ostecen_") and source.split("/")[2] in {"necitljiv","izmijenjen","krug","bez-polja"}
        try:
            obj=read(path)
            errors=validate(obj,path)
            sym=obj["method"]["symbol"]
        except Exception as e:
            errors=[type(e).__name__]
            sym="—"
        status="kontrolisani kvar" if injected else ("FAIL" if errors else "PASS")
        recordinfo.append([source,subgroup,sym,sha(path),source in known,status,errors])
    write_table("inventar/svi_zapisi.csv",["JSON","Grupa","Simbol","SHA256 fajla","Prva provjera","Struktura","Opažanja"],recordinfo)
    for part,e in (("prvi",True),("dopuna",False)):
        scoped=[r for r in recordinfo if r[4]==e and r[5]!="kontrolisani kvar"]
        bad=[r for r in scoped if r[5]!="PASS"]
        check("SVE-JSON-"+part,"Kontrola svih zapisa","Validacija strukture i revizije očuvanih rezultata · "+part,
            "Usaglašeni periodi, očuvane veze i ponovljen sažetak metode. Namjerno oštećene cjeline označene posebno.",
            f"Provjereno {len(scoped)}, odstupanja {len(bad)} · {bad[:1]}",bool(scoped) and not bad,
            proof="inventar/svi_zapisi.csv",group=label,kind="Završna revizija JSON",data="projekti/")
    print("Izvozi",Counter((r[0],r[1],r[5])for r in results),"dodatni",len(extras),"JSON",Counter(r[5] for r in recordinfo))
    progress(10,"Završna provjera sadržaja svih sačuvanih izvoza i projektnih rezultata")
if __name__=="__main__":run()
