"""Poređenje istog čina brisanja na dva upravitelja prozora i dvije rezolucije."""
from okvir import *
from oznake import mark
from PyQt6.QtGui import QImageReader
def measure():
    table=[]
    jobs=[]
    for case,wm,width in (("potvrde","Openbox",1920),("potvrde_768","Openbox",1366),
                          ("i3_potvrde","i3",1366),("i3_potvrde_1080","i3",1920)):
        for lang in ("ba","en","fr"):
            code=case+"_"+lang
            if not (OUT/("provjere/"+code+".jsonl")).is_file():continue
            info={v[0].split("-")[-1]:v for v in map(json.loads,load("provjere/"+code+".jsonl").splitlines())}
            shots={v["naziv"]:v for v in map(json.loads,load("logovi/"+code+"_prikaz.jsonl").splitlines())}
            row=info["enter"]
            text,box,panel,active,default,covered,stack,msg,gone=row[7]
            table.append([wm,width,lang,row[0],active,default,covered,gone,text,
                    shots["stvarno"]["slika"],shots["sadrzaj"]["slika"],shots["poslije"]["slika"],"logovi/"+code+".log"])
            if covered:jobs.append([row[-1],row[0],*box,"Zaklonjen dijalog s fokusom za Enter"])
            if info["identitet"][8]=="FAIL":
                src=shots["sadrzaj"]["slika"]
                bounds=QImageReader(str(OUT/src)).size()
                jobs.append([src,info["identitet"][0],6,6,bounds.width()-12,bounds.height()//2-7,"Poruka ne navodi ime projekta"])
            if "opis" in info and info["opis"][8]=="FAIL":
                r=shots["poslije"]
                loc=next(w["pozicija"] for w in r["kontrole"] if w["tip"]=="QLabel" and w["prikaz"].startswith("Ovo je opis"))
                jobs.append([r["slika"],info["opis"][0],*loc,"Opis ostao nakon uklanjanja posljednjeg projekta"])
    write_table("inventar/potvrde.csv",["Upravitelj","Širina","Jezik","Test","Fokus","Zadano Da","Zaklonjen","Obrisan","Tekst",
              "Ekran","Dijalog","Nakon","Dnevnik"],table)
    report=[mark(task) for task in jobs]
    write_table("inventar/oznake_potvrde.csv",["Oznaka","Izvor","x","y","Širina","Visina","Razlog","Označena slika"],report)
    print("Pregled",len(table),len(report))
if __name__=="__main__":measure()
