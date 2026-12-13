"""Poredi brojčane izlaze i nastavak svakog integracijskog koraka."""
from ocjena import *
from plan import readcsv
from itertools import islice
def validate():
    register=read("podaci/lanci.json")
    basis={k:readcsv((ROOT if v.startswith("examples/") else OUT)/v) for k,v in register["izvori"].items()}
    b=Book("brojevi_lanci")
    other=Book("brojevi_nastavak")
    g=Book("brojevi_tok")
    pairs={}
    units={}
    for task,exp,got in zip(register["koraci"],chunks("reference/lanci.jsonl.gz"),chunks("logovi/lanci.jsonl.gz"),strict=True):
        name=task["id"]
        task["meta"]={}
        mid=task["method"]
        grp=task["group"]
        series=task["field"]
        assert exp["id"]==got["id"]==name
        src=register["izvori"][name.split(".")[0]]
        orig=basis[task["prev"]]
        pointer="projekti/lanci.zip"
        if "putanja" in got:pointer+=" · "+got["putanja"]
        def begin(book,ident,kind="Numerika lanac",lang="—",proof="logovi/lanci.jsonl.gz"):
            book.begin(ident,mid,grp,src,field=series,dist="normal" if mid in POZICIJE else "",lang=lang,kind=kind,
                       params=config(task),record=proof,comment=pointer)
            if series in ("q24","qDay"):book.unit="L/s/ha"
            if series in ("ST","SS","SU","CARRY","PACK"):book.unit="mm"
        begin(b,"LAN-"+name)
        compare_rows(b,task,orig,exp,got)
        if "output" in exp and mid not in (*POZICIJE,*STATS):
            def layer(r):
                u=exp["output"][period(r)]
                extra={key:value for key,value in u.items() if key in ("AET","RO","W","SS","SU","ST","SURPLUS","CARRY","PACK","MELT","SNOW","DRO")}
                return {**r,**{k:u["value"] for k in task["labels"]},**extra}
            basis[name]=[layer(r) for r in orig]
        if mid in POZICIJE:
            units.setdefault((mid,series),[]).append((name,got["jedinica"],b.unit))
        if "output" in exp:
            begin(other,"DISK-"+name,"Nastavak")
            for attr in ("ulaz_isti","izlaz_isti","revizija_ista","disk_isti","zbir_izuzet"):
                if attr=="zbir_izuzet" and mid not in (*POZICIJE,*STATS):continue
                other.one("svi redovi",attr,True,got.get(attr),"csv","1",main=True)
            other.end(dates(orig),len(got.get("rows",[])))
        if grp=="dvije ET → poređenje":pairs[name]=got["rows"][0]
        if grp=="uvezeni parovi":
            _,cl,et=name.split(".")[0].split("-")
            paired=pairs[f"{cl}.fao56.{et}.{mid}"]
            begin(other,"DIREKT-"+name,"Uvoz parova")
            for i,(x,y) in enumerate(zip(paired["series"],got["rows"][0]["series"],strict=True)):
                for k,tag in enumerate(("FAOPM","EstimateET")):
                    other.one(period(orig[i]),tag,x[k],y[k],"prosto","mm/dan")
            other.one("zbir","value",paired["value"],got["rows"][0]["value"],"prosto",main=True)
            other.end(dates(orig),len(orig))
        if grp=="uputstvo":
            for lang in ("ba","en","fr"):
                files=[p for p in (OUT/"projekti"/("tok_"+lang)).rglob("results/*.json") if read(p)["method"]["id"]==mid]
                assert len(files)==1
                begin(g,"NT-"+lang+"-"+mid,"Numerika GUI",lang,rel(files[0]))
                compare_rows(g,task,orig,exp,read(files[0]))
    for (mid,k),seq in units.items():
        other.begin("JED-"+mid+"-"+k,mid,"Jedinica niza","podaci/lanci.json",kind="Jedinice",field=k,record="logovi/lanci.jsonl.gz")
        for tag,a,e in seq:
            other.one(tag,"jedinica",e,a.replace("month","mjesec").replace("day","dan").replace("㎡","m²"),"csv","—",main=True)
        other.end("avgust",len(seq))
    b.close()
    other.close()
    g.close()
    join()
if __name__=="__main__":validate()
