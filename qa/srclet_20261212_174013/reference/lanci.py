"""Očekivanja za sve ET × bilanse, nastavke, prenos objavljenih izlaza i zaseban uvoz."""
from plan import OUT,ROOT,readcsv
from priroda import *
import json,gzip,csv,math
def save(f,r):
    print(json.dumps(r,ensure_ascii=False,allow_nan=False,separators=(",",":")),file=f)
def work():
    folder=OUT/"podaci/lanci"
    folder.mkdir(exist_ok=True)
    register=[]
    batches={}
    def batch(key,src):
        if isinstance(src,list):
            path=folder/(key+".csv")
            with path.open("w",encoding="utf8",newline="") as file:
                w=csv.DictWriter(file,list(src[0]))
                w.writeheader()
                w.writerows(src)
            src=str(path.relative_to(OUT))
        batches[key]=src
        return key,readcsv((ROOT if src.startswith("examples/") else OUT)/src)
    def evaluate_step(parent,method,*,field=None,group="grana",months=8,years=10,labels=()):
        name,raw=parent
        ident=name+"."+method+("."+field if field else "")
        config={"month":months,"years":years} if field else {}
        entry={"id":ident,"prev":name,"method":method,"group":group,"p":config,"field":field or "Deficit","dist":"normal","labels":labels}
        register.append(entry)
        try:
            out=evaluate(method,raw,p=config,field=field or "Deficit")
        except ValueError as e:
            if method in POZICIJE and "pozicije" in str(e):
                save(f,dict(id=ident,odbij=True,razlog=str(e)))
                return
            raise
        save(f,dict(id=ident,output=out))
        if method in POZICIJE or method in STATS:return
        def append(r):
            y=out[period(r)]
            x=dict(r)
            for key in labels:x[key]=y["value"]
            if method in WB:
                for key in ("W","SS","SU","AET","RO","ST","SURPLUS","CARRY","DRO","MELT","SNOW","PACK"):
                    if key in y:x[key]=y[key]
            return x
        return ident,[append(r) for r in raw]

    def explore(node,fields):
        for field in fields:
            for rank in POZICIJE:
                evaluate_step(node,rank,field=field,group="dodatni izlaz → učestalost")
    with gzip.open(OUT/"reference/lanci.jsonl.gz","wt",encoding="utf8",compresslevel=4) as f:
        src=batch("workflow","examples/methods/workflow.csv")
        ref=evaluate_step(src,"fao56",labels=("FAOPM","ET0"),group="uputstvo")
        wb=evaluate_step(ref,"mccabe2007",labels=("Deficit",),group="uputstvo")
        evaluate_step(wb,"q24",labels=("q24",),group="uputstvo")
        evaluate_step(wb,"weibull_normal",field="Deficit",group="uputstvo")
        for climate in ("kontinentalna","suha","planinska"):
            src=batch(climate,"podaci/klima/"+climate+".csv")
            pm=evaluate_step(src,"fao56",labels=("ET0","FAOPM"),group="ET kao ulaz")
            for et in ET:
                a=pm if et=="fao56" else evaluate_step(pm,et,labels=("ET0","EstimateET"),group="ET kao ulaz")
                if climate=="kontinentalna":explore(a,("ET0",))
                if et!="fao56":
                    direct=batch("parovi-"+climate+"-"+et,[{k:r[k] for k in ("Year","Month","FAOPM","EstimateET")} for r in a[1]])
                    for stat in STATS:
                        evaluate_step(a,stat,group="dvije ET → poređenje")
                        evaluate_step(direct,stat,group="uvezeni parovi")
                # Za bilans drugi ET se računa i zasebno, bez prethodnog FAO.
                if et!="fao56":a=evaluate_step(src,et,labels=("ET0","EstimateET"),group="samostalna ET")
                for water in WB:
                    wb=evaluate_step(a,water,labels=("Deficit",),group="ET → bilans")
                    q=evaluate_step(wb,"q24",labels=("q24",),group="bilans → q24")
                    for field in ("Deficit","RO","ST"):
                        evaluate_step(wb,"weibull_normal",field=field,group="bilans → učestalost")
                    if climate=="kontinentalna" and et=="fao56":
                        for field in sorted(set(wb[1][0])-set(a[1][0])):
                            for rank in POZICIJE:
                                if (rank,field) in [("weibull_normal",k) for k in ("Deficit","RO","ST")]:continue
                                evaluate_step(wb,rank,field=field,group="dodatni izlaz → učestalost")
                        explore(q,("q24",))
            minimal=batch("rs-"+climate,[{k:v for k,v in r.items() if k not in ("Rn","Rs","RHmean")} for r in src[1]])
            ea=evaluate_step(minimal,"ea_tmin",labels=("ea",),group="procjena ea")
            solar=evaluate_step(ea,"rs_est",labels=("Rs",),group="procjena Rs")
            evaluate_step(solar,"fao56",labels=("ET0","FAOPM"),group="ea i Rs → FAO")
            solar2=batch("turc-"+climate,[{k:v for k,v in r.items() if k!="Rs"} for r in src[1]])
            rs=evaluate_step(solar2,"rs_est",labels=("Rs",),group="procjena Rs")
            evaluate_step(rs,"turc",labels=("ET0",),group="Rs → Turc")
            if climate=="kontinentalna":explore(solar,("ea","Rs"))
        direct=batch("dnevni",[{"Year":r["Year"],"Month":r["Month"],"dailyDepth":r["PRCP"]/days(r)} for r in src[1]])
        q=evaluate_step(direct,"q_daily",labels=("qDay",),group="q dnevni")
        explore(q,("qDay",))
    ids=[o["id"] for o in register]
    assert len(ids)==len(set(ids)),len(ids)-len(set(ids))
    (OUT/"podaci/lanci.json").write_text(json.dumps({"izvori":batches,"koraci":register},ensure_ascii=False,indent=1),encoding="utf8")
    print(len(ids),"numeričkih veza",len(batches),"početnih nizova")
if __name__=="__main__":work()
