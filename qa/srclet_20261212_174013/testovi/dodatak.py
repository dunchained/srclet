"""Kontrole sačuvanih nizova i izvezenih datoteka iz testova oporavka i opterećenja."""
from ocjena import *
from izvoz import parse,files
def run():
    (OUT/"provjere/dodatak.jsonl").unlink(missing_ok=True)
    ref={r["id"]:r for r in chunks("reference/dodatak.jsonl.gz")}
    b=Book("brojevi_oporavak")
    def compare(tag,key,file,lang,src,unit=None,note=""):
        t=ref[key]
        method=t["method"]
        task=dict(method=method,group="Dodatak",p={"month":8,"years":10} if "niz-" in key else {},field=t["field"])
        b.begin("DN-"+lang+"-"+tag,method,"Dodatak",src,variant=key,field=t["field"],lang=lang,
                record=rel(file),kind="Numerika GUI",unit=unit,params=task["p"],comment=note)
        compare_rows(b,task,t["rows"],t,read(file))
    for lang in ("ba","en","fr"):
        key="nastavak_"+lang
        src="podaci/trajanje/m12.csv"
        versions=read("logovi/"+key+"_verzije.json")["zapisi"]
        for term,case in [("stari","izvorni"),("miješani","zajedno"),("novi","novi")]:
            r=versions[term]
            record=next(f for f in files(key) if read(f)==r)
            compare(term,case,record,lang,src,note="Brojčana provjera uslovno za korištene ulaze. Problem miješanja ocijenjen zasebno u NAST.")
            if term!="miješani":compare(term+"-hs",case+"-hs",record.parent/r["input_result"],lang,src)
        for path in files("jedinice_"+lang):
            m=read(path)["method"]
            if m.get("engine")!="frequency":continue
            series=m["series"]
            source={"q24":"podaci/ucestalost/pozitivan.csv","qDay":"podaci/lanci/dnevni.csv"}.get(series,"examples/methods/workflow.csv")
            unit={"q24":"L/s/ha","qDay":"L/s/ha","ST":"mm","Tmean":"°C"}[series]
            compare("niz-"+series,"niz-"+series,path,lang,source,unit,"Jedinica je očekivana. Ocjena označavanja je pod DIM.")
    for path in files("stoljece"):
        mid=read(path)["method"]["id"]
        compare("100-"+mid,"stoljece-"+mid,path,"ba","podaci/klima/stoljece.csv")
    b.close()
    join()
    report=[]
    def exportcheck(tag,lang,rec,path):
        p,c,g=parse(path,read(rec),lang)
        ok=not p.issues and not c.issues
        check("EXTRA-"+tag,"Izvoz pod opterećenjem","Ponovni uvoz i poređenje sa sačuvanim rezultatom",
              "Sve vrijednosti i raspoloživi grafikon",f"{p.cells} + {c.cells} ćelija · {p.issues[:2]+c.issues[:2]}",
              ok,lang=lang,kind="Dodatni izvoz",data=rel(rec),proof=rel(path),group="dodatak")
        report.append([tag,lang,p.cells,c.cells,p.numeric,c.numeric,p.diff,c.diff,ok,rel(rec),rel(path)])
    for l in load("logovi/ciklusi_lanac.jsonl").splitlines():
        i,lang,name,fmt,id=json.loads(l)
        exportcheck("ciklus-"+str(i),lang,OUT/"projekti/ciklusi"/name/"results"/id,OUT/"izvozi/ciklusi"/f"ciklus-{i:02}.{fmt}")
    rec=next(q for q in files("stoljece") if read(q)["method"]["id"]=="q24")
    for fmt in ("csv","xlsx"):exportcheck("stoljece-"+fmt,"ba",rec,OUT/"izvozi/stoljece"/("stoljece."+fmt))
    for lang in ("ba","en","fr"):
        key="odrediste_"+lang
        rec,=files(key)
        for f in sorted((OUT/"izvozi"/key).glob("*")):
            if f.suffix not in (".xlsx",".csv",".txt",".tsv"):continue
            exportcheck(lang+"-"+f.stem,lang,rec,f)
    write_table("inventar/dodatni_izvozi.csv",["ID","Jezik","Ćelije","Grafikon","Brojevi","Brojevi grafikona","Najveća razlika",
       "Najveća razlika grafikona","Uspjeh","Zapis","Fajl"],report)
    progress(9,"Poređenje dodatnih izvoza, 100 godina, oporavak i nastavak")
if __name__=="__main__":run()
