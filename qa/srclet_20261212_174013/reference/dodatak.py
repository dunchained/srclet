"""Produženi niz, izmijenjena mjerenja i novi izbor izvora."""
from plan import OUT,ROOT,readcsv
from priroda import *
from lanci import save
import gzip,json
def run():
    with gzip.open(OUT/"reference/dodatak.jsonl.gz","wt",encoding="utf8",compresslevel=4) as f:
        def step(tag,code,field,raw,series="Deficit"):
            out=evaluate(code,raw,field=series)
            save(f,dict(id=tag,method=code,output=out,rows=raw,field=series))
            if field:return [{**r,field:out[period(r)]["value"]} for r in raw]
        raw=readcsv(OUT/"podaci/klima/stoljece.csv")
        et=step("stoljece-fao56","fao56","ET0",raw)
        deficit=step("stoljece-mccabe2007","mccabe2007","Deficit",et)
        step("stoljece-q24","q24","q24",deficit)
        raw=readcsv(OUT/"podaci/trajanje/m12.csv")
        et=step("izvorni-hs","hs","ET0",raw)
        step("izvorni","thor_wb","Deficit",et)
        changed=[{**r,"Tmax":37,"Tmean":25,"PRCP":0} if r["Month"]==8 else r for r in raw]
        blend=[{**r,"ET0":old["ET0"]} for r,old in zip(changed,et)]
        step("zajedno","thor_wb","Deficit",blend)
        fresh=step("novi-hs","hs","ET0",changed)
        step("novi","thor_wb","Deficit",fresh)
        p=readcsv(OUT/"podaci/ucestalost/pozitivan.csv")
        q=step("q24","q24","q24",p)
        step("niz-q24","weibull_normal",None,q,"q24")
        p=readcsv(OUT/"podaci/lanci/dnevni.csv")
        q=step("qDay","q_daily","qDay",p)
        step("niz-qDay","weibull_normal",None,q,"qDay")
        p=readcsv(ROOT/"examples/methods/workflow.csv")
        step("niz-Tmean","weibull_normal",None,p,"Tmean")
        pm=step("pet-fao56","fao56","ET0",p)
        st=evaluate("mccabe2007",pm)
        step("niz-ST","weibull_normal",None,[{**r,"ST":st[period(r)]["ST"]} for r in p],"ST")
if __name__=="__main__":run()
