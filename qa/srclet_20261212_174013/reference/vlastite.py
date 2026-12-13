"""Analitička rješenja zadatka §7, bez čitanja korisničkih definicija."""
from plan import OUT,readcsv
from priroda import period,days,evaluate
from itertools import accumulate
import json
def run():
    out={}
    def store(tag,sym,path,raw,expect,p=None,desc=""):
        out[tag+"-"+sym]={"ulaz":path,"output":expect,"p":p or {},"opis":desc,"rows":raw}
    steps={"rucno":"QAET QAWB q24 QAHYD","stanje":"QAET QASTATE QADOUBLE","ponavljanje":"QAET QASTATE QADOUBLE",
        "kopija":"QACOPY","uvoz":"QAET QAWB q24 QAHYD","uvozstanje":"QAET QASTATE QADOUBLE","promjena":"QAET",
        "poslije-promjene":"QAET","drugi":"QAET","obrnuti":"QAET QASTATE QADOUBLE",
        "parametar-nezavisno":"QAET","metoda-nova-0":"QAET","metoda-nova-1":"QAET","stariET":"QAWB q24","stariWB":"QAHYD",
        "poslije-restarta":"QAET QAWB QAHYD","kopija-restart":"QACOPY","drugi-restart":"QAET"}
    for s in ("poznati","konflikt"):
        steps.update({s+"-direktno":"q24",s+"-ET":"QAWB q24",s+"-lanac":"QAET QAWB q24"})
    for tag,symbols in steps.items():
        name=tag.split("-")[0] if tag.startswith(("poznati-","konflikt-","obrnuti")) else "unos"
        path=f"podaci/vlastite/{name}.csv"
        raw=readcsv(OUT/path)
        sorted_rows=sorted(raw,key=period)
        # Izraz koji stvarno treba provjeriti za trajanje izmjene koeficijenta
        # odvojen je od odluke da li je aplikacija trebala zadržati taj odabir.
        after=tag in ("poslije-restarta","drugi-restart")
        k=1.5 if "kopija" in tag else 1.25 if tag in ("promjena","poslije-promjene") else 2.5 if after or tag.startswith("metoda-nova") else 2
        info="Kqa ostao 1,25 nakon jednokratne izmjene. Poseban funkcionalni FAIL." if tag=="poslije-promjene" else ""
        et=[r["Xqa"]*k+int(after) for r in sorted_rows]
        if tag.endswith("-ET"):et=[r["ET0"] for r in sorted_rows]
        flux=[r["PRCP"]-e for r,e in zip(sorted_rows,et)]
        potential=list(accumulate(flux,initial=10))
        stor=[x-min(0,*potential[:i+1]) for i,x in enumerate(potential)]
        avail=[r["PRCP"]+s for r,s in zip(sorted_rows,stor)]
        state_def=[new-old-flow for old,new,flow in zip(stor,stor[1:],flux)]
        simple=[r["Deficit"] for r in sorted_rows] if tag.endswith("-direktno") else [max(0,-v) for v in flux]
        for sym in symbols.split():
            expected={}
            for r in (sorted_rows if sym=="QASTATE" else raw):
                i=sorted_rows.index(r)
                if sym in ("QAET","QACOPY"):row={"value":et[i],"Xqa":r["Xqa"]}
                elif sym=="QAWB":row={"value":simple[i],"ET0":et[i],"PRCP":r["PRCP"]}
                elif sym in ("QAHYD","q24"):row={"value":simple[i]/(8.64*days(r)),"D":simple[i],"d":days(r)}
                elif sym=="QASTATE":row={"value":state_def[i],"Aqa":avail[i],"Sqa":stor[i+1],"ET0":et[i],"PRCP":r["PRCP"]}
                elif sym=="QADOUBLE":row={"value":2*stor[i+1],"Sqa":stor[i+1]}
                else:raise ValueError(sym)
                expected[period(r)]=row
            store(tag,sym,path,raw,expected,{"Kqa":k} if sym in ("QAET","QACOPY") else {},info)
    for sym,path,method in [("QAFREQ","ucestalost/pet","weibull_normal"),("QACOMP","kontrola/parovi","rmse"),("QAFAO","kontrola/bangkok","fao56")]:
        loc="podaci/"+path+".csv"
        raw=readcsv(OUT/loc)
        p={"month":8,"years":2} if sym=="QAFREQ" else {}
        e=evaluate(method,raw,p=p)
        if sym=="QAFAO":e={k:dict(es=r.get("es"),value=r.get("es")) for k,r in e.items()}
        store(sym,sym,loc,raw,e,p)
    (OUT/"reference/rucni_primjeri.json").write_text(json.dumps(out,indent=1,ensure_ascii=False),encoding="utf8")
    print(len(out),"očekivanih scenarija po jeziku")
if __name__=="__main__":run()
