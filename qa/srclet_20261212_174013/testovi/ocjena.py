"""Piše pregled i po jednu vrijednost po redu u pratećim CSV.GZ datotekama."""
from okvir import *
from collections import Counter
import math,gzip,calendar
sys.path.insert(0,str(SCRIPTS.parent/"reference"))
from priroda import ET,WB,STATS,SOURCES,POZICIJE,period,days
TOL=read("reference/tolerancije.json")
DETAIL=["ID","Period","Polje","Jedinica","Očekivano","Dobijeno","Aps. odstupanje","Rel. odstupanje","atol","rtol","Status"]
SUMMARY=["ID","Vrsta","Grupa","Metoda","Varijanta","Jezik","Izvor","Ulaz","Postavke","Period / niz","Redova",
         "Izlaz","Period primjera","Očekivano","Dobijeno","Jedinica","Aps. odstupanje","Rel. odstupanje","atol","rtol",
         "Provjera","Neuspjeha","Prvo odstupanje","Glavni izlaz","Status","Detalji","Zapis","Napomena"]
PLAIN={"ea_tmin":"kPa","rs_est":"MJ/m²/dan","q24":"L/s/ha","q_daily":"L/s/ha","r2":"1","sd2":"(mm/dan)²",
       "QAHYD":"L/s/ha","QAFREQ":"mm/mjesec","QACOMP":"mm/dan","QAFAO":"kPa"}
for key in STATS:PLAIN.setdefault(key,"mm/dan")
U={"N":"h","P":"kPa","slope":"kPa/°C","gamma":"kPa/°C","T":"°C","Tmean":"°C","Tmin":"°C","Tmax":"°C","u2":"m/s",
   "RHmean":"%","ea":"kPa","es":"kPa","d":"dan","heatIndex":"1","daylight":"h","kRs":"°C^-0,5","offset":"°C",
   "n":"1","period":"godina","udio_nula":"1","dailyDepth":"mm/dan","dnevno":"mm/dan","masa":"mm","početak":"mm","kraj":"mm",
   "parovi":"1","optimum":"1","stanica":"1","sd2_centrirano":"(mm/dan)²","domena":"—","pozicije":"1","godina":"godina",
   "energija":"mm/dan","aerodinamika":"mm/dan","mjesec":"mjesec","jedinica":"—","redovi":"1"}
for key in ["Rn","Rnl","Rns","Rs","Rso","Ra","G"]:U[key]="MJ/m²/dan"
def chunks(path):
    with gzip.open(OUT/path,"rt",encoding="utf-8") as f:
        for l in f:yield json.loads(l)
def precise(a,b,tolerance):
    at,rt=TOL[tolerance] if isinstance(tolerance,str) else tolerance
    if isinstance(a,(float,int)) and isinstance(b,(float,int)) and not isinstance(a,bool):
        diff=abs(a-b)
        return diff,(diff/abs(a) if a else ""),at,rt,math.isfinite(diff) and diff<=at+rt*abs(a)
    return "","","","",a==b
def brief(x):
    return json.dumps(x,ensure_ascii=False,separators=(",",":")) if isinstance(x,(dict,list)) else str(x)
def group_tol(m,dist):
    if m in ET or m in ("ea_tmin","rs_est"):return "eto"
    if m in WB:return "bilans"
    if m in POZICIJE or m=="QAFREQ":return "optimum" if dist in ("gamma","weibull") else "regresija"
    return "prosto"
def get_unit(m,field):
    if m in POZICIJE:return U.get(field,"mm/mjesec")
    return PLAIN.get(m,"mm/mjesec")
class Book:
    def __init__(self,key):
        self.key=key
        self.path=f"reference/{key}.csv.gz"
        self.fp=gzip.open(OUT/self.path,"wt",encoding="utf-8-sig",newline="",compresslevel=4)
        self.out=csv.writer(self.fp)
        self.out.writerow(DETAIL)
        self.totals=Counter()
        self.summary=[]
        (OUT/f"provjere/{key}.jsonl").unlink(missing_ok=True)
    def begin(self,ident,m,group,data,*,kind="Numerika",lang="—",source=None,dist="",variant="",field="Deficit",
              params=None,record="logovi/dobijeno.jsonl.gz",comment="",unit=None):
        self.id,self.kind,self.lang,self.group,self.m,self.data,self.path_in=ident,kind,lang,group,m,data,record
        self.count=self.failure=0
        self.detail=self.failed=self.focus=self.bad_output=self.last=None
        self.primary=True
        self.unit=unit or get_unit(m,field)
        self.tol=group_tol(m,dist)
        self.source=source or SOURCES[m]
        self.feature=variant or dist
        self.config=brief(params or {})
        self.comment=comment
        self.note=None
    def one(self,p,k,e,a,t=None,u=None,*,main=False,force=None):
        self.count+=1
        if u is None:
            u=self.unit if k in ("value","RMSE") else "L/s/ha" if k.startswith("q24") else U.get(k,"mm")
        d,r,at,rt,ok=precise(e,a,t or self.tol)
        status=force or ("PASS" if ok else "FAIL")
        detail=[k,p,e,a,u,d,r,at,rt]
        self.out.writerow([self.id,p,k,u,e,a,d,r,at,rt,status])
        if self.detail is None:self.detail=detail
        if main and e is not None:self.focus=detail
        if status in ("FAIL","BLOCKED","NOT RUN"):
            if main:
                self.bad_output=self.bad_output or detail
                self.primary=False
            self.failed=self.failed or detail
            self.failure+=1
        return ok
    def end(self,span,length,*,status=None):
        f=self.failed
        sample=f or self.focus or self.detail
        assert sample is not None
        summary=" · ".join(map(str,f[:2])) if f else ""
        status=status or ("FAIL" if f else "PASS")
        if status=="PASS": assert not f
        head="PASS" if self.primary else "FAIL"
        self.totals[status]+=1
        self.summary.append([self.id,self.kind,self.group,self.m,self.feature,self.lang,self.source,self.data,self.config,
                             span,length,*sample,self.count,self.failure,summary,head,status,self.path,self.path_in,self.comment])
        key,when,exp,got,unit=sample[:5]
        desc=f"{when} · {key} · {got} {unit} | {self.failure}/{self.count} odstupanja"
        matrix_row=[self.id,self.m,self.group+" · "+self.feature,self.lang,self.group,self.data,
             f"{when} · {key} · {exp} {unit} · {self.source}",desc,status,self.kind,self.path]
        line("provjere/"+self.key+".jsonl",matrix_row)
    def close(self):
        self.fp.close()
        assert all(len(x)==len(SUMMARY) for x in self.summary)
        write_table("reference/"+self.key+".csv",SUMMARY,self.summary)
        print(self.key,self.totals)
def join():
    rows=[]
    for filename in sorted((OUT/"reference").glob("brojevi_*.csv")):
        rows.extend(csvdata(filename))
    assert len({r["ID"] for r in rows})==len(rows)
    write_table("PRORACUNI.csv",SUMMARY,([r[k] for k in SUMMARY] for r in rows))
    progress(8,f"Numeričke cjeline {len(rows)}, {sum(int(r['Provjera']) for r in rows)} pojedinačnih poređenja")
def dates(rows):
    stamps=[period(x) for x in rows]
    return " – ".join(dict.fromkeys((min(stamps),max(stamps)))) if stamps else "—"
def norm_period(r):
    return "zbir" if r["year"] is None else f'{r["year"]:04}-{r["month"]:02}'
def config(t):
    return {**t["p"],**t["meta"],**({"niz":t["field"]} if t["method"] in POZICIJE else {})}

def frequencies(b,e,act,r,t,*,mode="standard"):
    freq=b.m in POZICIJE or b.m=="QAFREQ"
    label="zbir"
    main=r["inputs"]
    b.one(label,"n",e["n"],main.get("n"),"csv")
    pairs=r["series"]
    b.one(label,"parovi",len(e["parovi"]),len(pairs),"csv")
    for index,((v,w),(a,c)) in enumerate(zip(e["parovi"],pairs),1):
        if freq:
            b.one("par "+str(index),"godina",v,a,"csv")
            b.one("par "+str(index),"podatak",w,c,"prosto",b.unit)
        else:
            b.one("par "+str(index),"referenca",v,a,"prosto","mm/dan")
            b.one("par "+str(index),"procjena",w,c,"prosto","mm/dan")
    if freq:
        b.one(label,"mjesec",int(t["p"].get("month",8)),r["month"],"csv")
        b.one(label,"period",e["period"],main.get("period"),"csv")
        b.one(label,"udio_nula",e["udio_nula"],sum(x==0 for _,x in pairs)/len(pairs),"rang")
        if mode!="staro":
            ranks=r["plotting_positions"]
            b.one(label,"pozicije",len(e["pozicije"]),len(ranks),"csv")
            for i,((v,w),(a,c)) in enumerate(zip(e["pozicije"],ranks),1):
                b.one(f"rang {i}","vrijednost",v,a,"prosto",b.unit)
                b.one(f"rang {i}","P(≥x)",w,c,"rang","1")
            opt=e.get("opt",{})
            if opt:
                b.one(label,"konvergencija reference",True,opt["konvergira"],"csv","1")
                if "diag" in act and act["diag"]:
                    b.one(label,"konvergencija SRCLET",True,act["diag"][0]["uspjeh"],"csv","1",main=True)
            if e["RMSE"] is not None:
                b.one(label,"RMSE",e["RMSE"],r["outputs"].get("RMSE"))
            elif r["outputs"].get("RMSE")==0:
                b.one(label,"RMSE","nema dovoljno unutrašnjih pozicija",0)
        for k in e:
            if k.startswith("q24"):
                b.one(label,k,e[k],r["outputs"].get(k))
        if mode!="staro":
            b.one(label,"dodatni izlazi",sorted(["RMSE"]+[k for k in e if k.startswith("q24")]),sorted(r["outputs"]),"csv","—")
    b.one(label,"value",e["value"],r["value"],main=True)

def compare_rows(b,t,inputs,exp,actual,*,mode="standard"):
    m=b.m
    rows=actual.get("rows",[])
    span=dates(inputs)
    n=len(rows)
    freq=m in POZICIJE or m=="QAFREQ"
    if freq:span+=f' · M={t["p"].get("month",8)}, T={t["p"].get("years",10)}'
    if exp.get("odbij"):
        msg=actual.get("error","Prihvaćeno")
        detail=msg if not n else "Prihvaćeno · "+str(rows[0]["value"])
        b.one(span,"domena","Odbiti ulaz",detail,"csv","—",main=True,
              force="PASS" if not n and msg.startswith("ValueError:") else "FAIL")
        b.end(span,n)
        return
    if "error" in exp or "error" in actual:
        b.one(span,"domena",exp.get("error","Rezultat"),actual.get("error","Rezultat"),main=True)
        b.end(span,n,status="BLOCKED" if "error" in exp else "FAIL")
        return
    expected=exp["output"]
    b.one(span,"redovi",len(expected),n,"csv")
    if "zbir" in expected:
        if n:frequencies(b,expected["zbir"],actual,rows[0],t,mode=mode)
    else:
        before=None
        raw={period(r):r for r in inputs}
        for seq,((stamp,e),r) in enumerate(zip(expected.items(),rows),1):
            p=norm_period(r)
            b.one(stamp,"datum",stamp,p,"csv","—")
            dat=raw[stamp]
            iv=r["inputs"]
            extra=r.get("outputs",{})
            for k in sorted(iv):
                if k in e:ref=e[k]
                elif k in dat:ref=dat[k]
                elif k=="d":ref=days(dat)
                elif k=="D":ref=dat.get("Deficit")
                else:continue
                b.one(stamp,k,ref,iv[k])
            if e["value"] is None:
                b.one(stamp,"nedostaje",True,bool(r.get("missing")),"csv","—")
            if m in WB:
                if before is None:
                    # Prethodna stanja nisu uključena kao kolone u zapisu. Početni uslov je ugovor modela.
                    before=e["ST0"],e["PACK0"],e["CARRY0"]
                for k,x in zip(("ST0","PACK0","CARRY0"),before):
                    b.one(stamp,k,e[k],x)
                b.one(stamp,"početak",e["početak"],sum(before))
                required=set(e).intersection({"ST","AET","RO","CARRY","DRO","PACK","MELT","SNOW","W","SURPLUS","SS","SU"})
                if mode=="staro":required-= {"SNOW","W"}
                b.one(stamp,"izlazi",sorted(required),sorted(extra),"csv","—")
                for k in ("SNOW","MELT","PACK","DRO","W","SURPLUS","SS","SU","ST","AET","CARRY","RO"):
                    if k in required:b.one(stamp,k,e[k],extra.get(k))
                after=extra.get("ST",0),extra.get("PACK",0),extra.get("CARRY",0)
                b.one(stamp,"kraj",e["kraj"],sum(after))
                b.one(stamp,"masa",0,math.fsum([*before,iv["PRCP"],*(-z for z in after),-extra["AET"],-extra["RO"]]),"masa")
                b.one(stamp,"ET − AET − D",0,iv["ET0"]-extra["AET"]-r["value"],"masa")
                if "SNOW" in extra:b.one(stamp,"snijeg",0,before[1]+extra["SNOW"]-extra["MELT"]-after[1],"masa")
                if "SS" in extra:b.one(stamp,"dvije zalihe",extra["ST"],extra["SS"]+extra["SU"],"masa")
                before=after
            elif extra:
                for k,value in extra.items():
                    b.one(stamp,k,e.get(k,"nema u referenci"),value)
            b.one(stamp,"value",e["value"],r["value"],main=True)
            if m in ET and "dnevno" in e:
                b.one(stamp,"dnevno",e["dnevno"],r["value"]/days(dat) if r["value"] is not None else None)
        if m in WB and before is not None:
            b.one(span,"masa",0,math.fsum([next(iter(expected.values()))["početak"],-sum(before),
                *(r["inputs"]["PRCP"]-r["outputs"]["AET"]-r["outputs"]["RO"] for r in rows)]),"masa")
    b.end(span,n,status="N/A" if t["group"]=="konvencija" else None)

def start_case(b,t,*,stamp=None,kind="Numerika",lang="—",record=None,extra=""):
    is_freq=t["method"] in POZICIJE
    b.begin(stamp or ("NUM-"+t["id"]),t["method"],t["group"],t["data"],kind=kind,lang=lang,
       dist=t["dist"] if is_freq else "",field=t["field"],params=config(t),variant=t["variant"],
       comment=t["comment"]+extra,record=record or "logovi/dobijeno.jsonl.gz")

def calculations():
    refs={r["id"]:r for r in chunks("reference/ocekivano.jsonl.gz")}
    sources=read("podaci/serije.json")
    tasks={t["id"]:t for t in read("podaci/slucajevi.json")}
    b=Book("brojevi_osnovni")
    for a in chunks("logovi/dobijeno.jsonl.gz"):
        id=a["id"]
        t=tasks[id]
        start_case(b,t)
        compare_rows(b,t,sources[t["data"]],refs[id],a)
    assert len(b.summary)==len(tasks)==len(refs)
    b.close()
    b=Book("brojevi_gui")
    for lang in ("ba","en","fr"):
        for family,n in [("metode",28),("raspodjele",36),("repovi",8)]:
            files=sorted((OUT/"projekti"/(family+"_"+lang)).rglob("results/*.json"))
            assert len(files)==n,(family,lang,len(files))
            for path in files:
                rec=read(path)
                method=rec["method"]
                mid=method["id"]
                if family=="metode":id="EX-"+mid
                else:
                    source=path.parent.parent.name[3:] if family=="repovi" else "mreza"
                    id=f'F-{mid}-{method["distribution"]}-{source}-{int(method["parameters"]["month"]):02}-{int(method["parameters"]["years"])}'
                t=tasks[id]
                start_case(b,t,stamp="NG-"+lang+"-"+id,record=rel(path),kind="Numerika GUI",lang=lang)
                compare_rows(b,t,sources[t["data"]],refs[id],rec)
    b.close()
    controls(tasks,sources,refs)
    join()

def controls(tasks,sources,refs):
    b=Book("brojevi_kontrole")
    additional=read("logovi/dodatni_moduli.json")
    for id in ("WB-mccabe2007","EX-weibull_normal","BANGKOK"):
        t=tasks[id]
        start_case(b,t,stamp="ALT-"+id,kind="Stari modul",record="logovi/dodatni_moduli.json",extra="Starija direktna grana iz hydrology.py")
        compare_rows(b,t,sources[t["data"]],refs[id],additional[id],mode="staro")
    for id,items in additional.items():
        if not id.startswith("sunce-"):continue
        from priroda import sun
        t=tasks[id[6:]]
        start_case(b,t,stamp="GEO-"+id,kind="Pomoćni modul",record="logovi/dodatni_moduli.json")
        raw=sources[t["data"]]
        for row,(ra,h) in zip(raw,items,strict=True):
            solar,hours=sun(row["Year"],row["Month"],row["Φ"])
            b.one(period(row),"Ra",solar,ra,main=True)
            b.one(period(row),"N",hours,h,main=True)
        b.end(dates(raw),len(raw))
    all_a={x["id"]:x for x in chunks("logovi/dobijeno.jsonl.gz")}
    def table(tag,m,title,origin):
        b.begin("TAB-"+tag,m,"Objavljena vrijednost",origin,kind="Tablica",source=title)
    table("Mlinište","q24","D100, tabela 22 · D53 (37)","examples/mliniste.csv")
    value=all_a["Q-ml"]["rows"][0]["value"]
    b.one("2000-08","q24",.1269414575866,value,"zadatak",main=True)
    b.one("2000-08","q24 na tri decimale",.127,value,(.0005,0),main=True)
    b.end("2000-08",1)
    table("dani","q24","Naloga §8, D53 (37)","podaci/kontrola/hidro.csv")
    for r in all_a["Q-28-31"]["rows"]:b.one(norm_period(r),"q24",.1,r["value"],"prosto",main=True)
    b.end("2023-02 – 2024-07",4)
    z=all_a["BANGKOK"]["rows"][1]
    daily=z["value"]/30
    extra=refs["BANGKOK"]["output"]["2001-04"]
    for key,values in [("glavno",{"dnevno":(5.72,2),"dnevno okvirno":(5.7,1)}),
       ("ulazi",{"T":(30.2,1),"es":(4.42,2),"gamma":(.0674,4),"slope":(.246,3),"G":(.14,2),"Rn":(14.33,2)}),
       ("izvedeno",{"Ra":(38.06,2),"N":(12.31,2),"Rs":(22.65,2),"Rso":(28.54,2),"Rns":(17.44,2),"Rnl":(3.11,2)})]:
        table("Bangkok-"+key,"fao56","FAO 56, pogl. 4, primjer 17","podaci/kontrola/bangkok.csv")
        if key=="izvedeno":
            b.comment="Zračenje razloženo samo u nezavisnom modelu. Aplikacija izlaže Rn i zaseban modul Ra, N."
            b.path_in="reference/ocekivano.jsonl.gz"
        for k,(number,n) in values.items():
            actual=daily if key=="glavno" else (extra if key=="izvedeno" else z["inputs"])[k]
            b.one("2001-04",k,number,actual,(.5*10**(-n),0),U.get(k,"mm/dan"),main=True)
        b.end("2001-04",1)
    for marker in ("asimetrija","parovi"):
        expected={"mbe":4/3,"mae":4/3,"rmse":math.sqrt(2),"sd2":11} if marker=="asimetrija" else {
                        "mbe":0,"mae":2/3,"rmse":math.sqrt(2/3),"r2":.75,"sd2":1}
        for code,want in expected.items():
            table(marker+"-"+code,code,"Zadatak §8, D55 (38–42)","podaci/kontrola/"+marker+".csv")
            raw=all_a["PAIR-"+code+"-"+marker]
            b.one("zbir","value",want,raw["rows"][0]["value"],main=True)
            if code=="sd2":
                b.comment="Dnevna centrirana uzoračka varijansa iznosi "+str(1/3 if marker=="asimetrija" else 1)+". Primarni kriterij je doslovni tekst (38–39)."
            b.end("2024-01 – 2024-03",3)
    for i,t in tasks.items():
        if t["group"]=="hladno":
            b.begin("DOM-"+i,t["method"],"Fizička primjenjivost",t["data"],kind="Domena",comment="Izraz se odvojeno provjerava u NUM-"+i)
            b.one("2024-07","primjenjivost","ET0 ≥ 0 ili upozorenje",all_a[i]["rows"][0]["value"],u="mm/mjesec",main=True)
            b.end("2024-07",1)
    b.close()

if __name__=="__main__":calculations()
