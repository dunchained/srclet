"""Format, prepoznavanje kolona, stvarni dijalog i sadržaj sačuvane radne knjige."""
import csv
import math
import shutil
from openpyxl import load_workbook
from gui import *
from okvir import write_table,progress
D=OUT/"podaci"
evidence=OUT/"projekti"/CASE
evidence.mkdir(exist_ok=True)
def saved(path):
    book=load_workbook(path/"data.xlsx",read_only=True)
    data=list(book["data_input"].values)
    book.close()
    return [dict(zip(data[1],r)) for r in data[2:]]

def valid(main):
    records=[]
    expected=read(D/"formati/ocekivano.json")
    for i,p in enumerate(sorted((D/"formati").iterdir())):
        if p.suffix not in (".csv",".tsv",".txt",".xlsx"):continue
        sep={"isti.txt":"space","isti.tsv":"\t","isti.csv":",","tackazarez.csv":";"}.get(p.name)
        for mode in (["auto",sep] if sep else ["auto"]):
            code=f"FMT-{LANG}-{i:02}-"+("auto" if mode=="auto" else "rucno")
            w=new(code)
            language(w,LANG)
            if mode!="auto":select(w.delim,mode)
            if p.name in ("tackazarez.csv","navodnici.csv"):choose(w.decimal,1)
            mapping=preview(w,p)
            shot=snap(code,w)
            click(w.save_close)
            dest=APP/"projects"/code
            actual=saved(dest) if dest.exists() else []
            if not dest.exists():
                shot=snap(code+"-greska",w)
                push(w,"Cancel")
            else:
                shutil.copytree(dest,evidence/code,dirs_exist_ok=True)
            same=len(actual)==len(expected) and all(set(r)==set(s) and all(r[k]==s[k] for k in r) for r,s in zip(actual,expected))
            records.append([p.name,mode,mapping,len(actual),same,w.error.text(),shot])
            check(code,"Uvoz","Dijalog, razdjelnik i čuvanje","36 × 7 istih numeričkih vrijednosti",
                  f"{len(actual)} redova, slaganje {same} · "+w.error.text(),same,proof=shot,data=rel(p))
    write_table("logovi/"+CASE+"_normalizacija.csv",["Datoteka","Način","Mapiranje","Redovi","Jednako","Poruka","Snimak"],records)
    progress(4,"Normalizacija kroz stvarne Qt dijaloge "+LANG)

def invalid(main):
    rows=[]
    accepted={"nula":0,"prazno":None,"minus999":None,"mali":1.3e-8}
    physical={"min_max","vlaga100","vlaga0","neg_kisa","kriva_sirina","minus_deficit"}
    for p in sorted((D/"greske").glob("*")):
        name=p.stem
        if name in ("rucno","nepoklapanje"):continue
        code="BAD-"+LANG+"-"+name
        w=new(code)
        language(w,LANG)
        if name.endswith("_hiljade"):choose(w.decimal,1)
        preview(w,p)
        first=w.error.text()
        shot=snap(name+"-pregled",w)
        click(w.save_close)
        dest=APP/"projects"/code
        actual=saved(dest) if dest.exists() else []
        msg=first or w.error.text()
        if dest.exists():
            shutil.copytree(dest,evidence/code,dirs_exist_ok=True)
        else:
            if not first:shot=snap(name+"-poruka",w)
        if name in accepted:
            ref=read(D/"formati/ocekivano.json")
            ref[0]["Tmin"]=accepted[name]
            expected=f"Tmin = {accepted[name]}, ostale ćelije sačuvane"
            ok=actual==ref
        elif name.endswith("_hiljade"):
            expected="Nedvosmislen broj ili odbijanje grupisanja uz poruku"
            ok=bool(msg) if not actual else actual[0]["Tmin"]==1234.25
        else:
            expected="Upozorenje ili odbijanje uz poruku" if name in physical else "Odbijanje uz poruku"
            ok=bool(msg) and not actual
        result=("Sačuvano "+str(len(actual))+" redova, prvi "+str(actual[0]) if actual else msg)
        rows.append([code,rel(p),first,w.error.text(),len(actual),result,shot])
        check(code,"Uvoz","Validacija prije čuvanja",expected,result,ok,proof=shot,data=rel(p))
        if name in ("tekst","nan","inf","iza25","razlomak","nulti_mjesec","trinaest","bez_godine","kratak","dug","duple_kolone"):
            expected_num=30+1 if name=="iza25" else 37 if name in ("kratak","dug") else 2
            found=str(expected_num) in msg and ("Tmin" in msg or "Month" in msg or "Mjesec" in msg or "Mois" in msg)
            check(code+"-lokacija","Uvoz","Lociranje neispravne ćelije","Identifikacija reda i kolone",
                  msg,found,proof=shot,data=rel(p))
        if w.isVisible():
            if name in ("tekst","iza25","duple_kolone","neispravan"):
                current=w.name.text()
                preview(w,D/"formati/isti.csv")
                click(w.save_close)
                check(code+"-oporavak","Uvoz","Zamjena datoteke nakon greške","Ispravan projekat bez ponovnog unosa naziva",
                      f"{current}, {dest.is_dir()}",dest.is_dir() and saved(dest)==read(D/"formati/ocekivano.json"),proof=ACTIONS,data=rel(p))
            if w.isVisible():push(w,"Cancel")
    write_table("logovi/"+CASE+"_poruke.csv",["ID","Datoteka","Prva poruka","Nakon čuvanja","Redovi","Stvarno","Snimak"],rows)
    progress(4,"Neispravni ulazi i oporavak "+LANG)

if __name__=="__main__":
    start(valid if sys.argv[1]=="valid" else invalid)
