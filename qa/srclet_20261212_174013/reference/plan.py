"""Plan numeričkih provjera. Koristi isključivo mjerenja, testne koeficijente i publikacije."""
import csv,json,os
from pathlib import Path
from priroda import ET,WB,STATS,SOURCES,STATIONS
from ucestalost import POZICIJE,RASPODJELE
from itertools import product

BASE=Path(__file__).resolve().parent
OUT=Path(os.getenv("QA_OUT",BASE.parent))
ROOT=Path(os.getenv("QA_SOURCE",BASE.parents[2]))
def val(k,x):
    if x in ("","-999",None):return None
    return int(float(x)) if k in ("Year","Month") else float(x.replace(",","."))
def readcsv(path):
    with path.open(encoding="utf-8-sig",newline="") as handle:
        separator=";" if ";" in handle.readline() else ","
        handle.seek(0)
        return [{k:val(k,v) for k,v in row.items()} for row in csv.DictReader(handle,delimiter=separator)]
samples={}
tasks=[]
def data(key,raw):
    samples[key]=raw if isinstance(raw,list) else readcsv(raw)
    return key
def qa(s):
    k="podaci/"+s+".csv"
    if k not in samples:data(k,OUT/k)
    return k
def case(tag,name,code,d,p=None,*,meta=None,field="Deficit",dist="normal",reject=False,variant="",comment=""):
    tasks.append(dict(id=name,group=tag,method=code,data=d,p=p or {},field=field,dist=dist,meta=meta or {},
                      reject=reject,variant=variant,comment=comment))

def defaults():
    for code in sorted(SOURCES):
        file="examples/methods/"+code+".csv"
        case("primjer","EX-"+code,code,data(file,ROOT/file))
        src=qa("minimalni/"+code)
        if code=="r2":
            case("uparivanje","MIN-r2-konstanta",code,src,reject=True)
            src=data("r2-dva-razlicita",[samples[src][0],dict(Year=2024,Month=2,FAOPM=58,EstimateET=87)])
        case("minimalni","MIN-"+code,code,src)
    for c in ("suha","kontinentalna","planinska"):
        d=qa("klima/"+c)
        for code in (*ET,"rs_est","ea_tmin"):case("klima","CL-"+code+"-"+c,code,d)
    for c in ("m1","m11","m12","m13","m24","izmijesani","obrnuti","rupa","druga_stanica"):
        d=qa("trajanje/"+c)
        for code in ("fao56","thor","thor_printed"):
            yr=any(sum(r["Year"]==y for r in samples[d])==12 for y in {r["Year"] for r in samples[d]})
            case("trajanje","DUR-"+code+"-"+c,code,d,reject=code!="fao56" and not yr)
    case("neispravno","BAD-fao-dupli","fao56",qa("trajanje/dupli"),reject=True)
    basic={"Year":2024,"Month":2,"Tmax":21,"Tmin":8,"Φ":44.25,"z":502,"u2":2,"RHmean":47,"G":0,"Rs":11.7}
    for j,(tmean,lo,hi,h) in enumerate([(-12,-15,-9,72),(0,-3,3,75),(12,12,12,50),(15,6,24,49.99),(24,15,33,100),(40,30,50,0)]):
        row={**basic,"Tmean":tmean,"Tmin":lo,"Tmax":hi,"RHmean":h,"kRs":.16,"offset":17.8,"heatIndex":60}
        key=data("granica-"+str(j),[row])
        for code in (*ET,"rs_est","ea_tmin"):case("granice",f"GR-{code}-{j}",code,key)
    for code in ("thor","thor_printed"):
        frozen=data("led",[{"Year":2024,"Month":m,"Tmean":-4,"Φ":48} for m in range(1,13)])
        case("granice","LED-"+code,code,frozen)
    for code in (*ET,"ea_tmin","rs_est","q24","q_daily"):
        wrong={"Year":2024,"Month":1}
        case("neispravno","MISS-"+code,code,data("samo-datum",[wrong]),reject=True)
    for tag,fields in [
        ("neg-hum",{"RHmean":-1}),("vlaga",{"RHmean":101}),("vjetar",{"u2":-1}),
        ("visina",{"z":9010}),("ispod",{"z":-600}),("sirina",{"Φ":94}),("neg-ea",{"ea":-.2}),
        ("vrijeme",{"Rs":None,"n":25}),("trajanje",{"Rs":None,"n":-1}),("zracenje",{"Rs":-5}),
        ("minmax",{"Tmax":3}),("negativna-visina",{"z":-3}),("bez-metapodataka",{"z":None,"Φ":None})]:
        d=data("fao-"+tag,[{**basic,**fields}])
        case("granice","FAO-"+tag,"fao56",d,reject=tag!="negativna-visina")
        if tag=="minmax":
            for code in ("hs","traj","ahs","atraj","rs_est"):
                case("neispravno","BAD-minmax-"+code,code,d,reject=True,meta={"weather_station":"Zenica"})
    case("kontrola","BANGKOK","fao56",qa("kontrola/bangkok"))
    for tag,fields in [("metapodaci",{"z":None,"Φ":None}),("iz-reda",{}),("pojedinacna",{"z":None}),
                      ("uz",{"u2":None,"uz":3.2}),("sunce",{"Rs":None,"n":7.8}),
                      ("rh-raspon",{"RHmax":90,"RHmin":25}),("tacka-rose",{"Tdew":7}),
                      ("direktno-ea",{"ea":1.2,"Tdew":-1}),("rn",{"Rn":13}),("bez-g",{"G":None})]:
        d=data("meteo-"+tag,[{**basic,**fields}])
        case("meteorologija","MEO-"+tag,"fao56",d,{"wind_height":10} if tag=="uz" else {},
             meta={"weather_station_latitude":41,"weather_station_elevation":220},reject=tag=="bez-g")
    case("meteorologija","MEO-navodna-G","fao56",data("toplota",[{**basic,"Month":i,"Tmean":v,"G":None}
          for i,v in enumerate([11,14,13],1)]))
    for tag,params in [("a",{"as":-.1}),("suma",{"as":.6,"bs":.5}),("b",{"bs":-1}),("h",{"wind_height":0})]:
        case("neispravno","FAOP-"+tag,"fao56",qa("kontrola/bangkok"),params,reject=True)
    for code,key in (("ahs","kRs"),("atraj","offset")):
        for pos,station in enumerate(STATIONS):
            for mode in ("tabela","uvezeno"):
                row={**basic}
                if mode=="uvezeno":row.update(kRs=.23,offset=10.7)
                case("stanice",f"STA-{code}-{pos:02}-{mode}",code,data("stanica-"+mode,[row]),
                    meta={"weather_station":station},comment=station)
        for i,st in enumerate(("  bIhAĆ ","QA nepoznata","")):
            case("stanice",f"STA-{code}-ime{i}",code,"stanica-tabela",meta={"weather_station":st},reject=i>0)
        case("stanice","STA-"+code+"-lok",code,"stanica-uvezeno",meta={"weather_station":"Nepoznata"})
    for code,key in (("turc","latent"),("hs","kRs"),("rs_est","kRs")):
        case("neispravno","BAD-param-"+code,code,qa("minimalni/"+code),{key:-.4},reject=True)

def groundwater():
    d=qa("kontrola/bilans")
    base=samples[d]
    for code in WB:
        case("bilans","WB-"+code,code,d)
        for tag,vals in [("nule",[(0,0)]),("poplava",[(400,10),(0,200),(450,0)]),("susa",[(0,30)]*26),
                          ("isprazni",[(0,250),(0,0),(100,0),(50,200)]),("snijeg",[(30,15),(70,2),(120,20),(0,100),(0,25),(0,10)])]:
            raw=[dict(Year=2020+i//12,Month=1+i%12,PRCP=rain,ET0=pet,Tmean=((-12,-1,0,3.1,6,9)[i] if tag=="snijeg" else 15)) for i,(rain,pet) in enumerate(vals)]
            case("bilans",f"WB-{code}-{tag}",code,data("voda-"+tag,raw))
        for key,bad in [("PRCP",-1),("ET0",-2),("ET0",None),("PRCP",None)]:
            tag=f"{key}-{bad}"
            case("neispravno",f"WB-{code}-{tag}",code,data("voda-"+tag,[{**base[1],key:bad}]),reject=True)
        case("neispravno","WB-"+code+"-rupa",code,data("voda-prekid",base[1:2]+base[3:]),reject=True)
        case("neispravno","WB-"+code+"-duplo",code,data("voda-dupli",[base[1],base[1]]),reject=True)
        params=[("surface",0),("lower",0)] if code=="palmer" else [("initial",-1),("capacity",0),("initial",120)]
        if code in ("alley","mccabe2007"):
            params+=[("runoff",-1),("direct",1.1)]
            for i,b in enumerate((0,1)):
                case("granice","WB-"+code+"-koef"+str(i),code,d,{"direct":b,"runoff":b})
        if code in ("dingman","mccabe2007"):params+=[("snow_temp",10),("rain_temp",-15)]
        if code=="mccabe2007":params.append(("melt",1.01))
        for idx,(k,v) in enumerate(params):
            case("neispravno","WBP-"+code+"-"+str(idx),code,d,{k:v},reject=True)
        if code!="palmer":
            for x in (0,50,100):
                case("granice","WBI-"+code+"-"+str(x),code,d,{"initial":x})
    case("konvencija","WB-dingman-otisak","dingman","voda-snijeg",variant="DG-otisak",comment="Doslovno 0,167 T prema 7B3-4")
    case("konvencija","WB-alley-linearna","alley",d,variant="linearno",comment="Osjetljivost na linearni oblik pražnjenja")

def plain():
    d=qa("kontrola/hidro")
    case("kontrola","Q-28-31","q24",d)
    case("kontrola","Q-ml","q24",data("examples/mliniste.csv",ROOT/"examples/mliniste.csv"))
    for constant in (0,34,-1):
        x=data("D"+str(constant),[{**r,"Deficit":constant,"dailyDepth":constant} for r in samples[d]])
        for code in ("q24","q_daily"):case("granice",f"Q-{code}-{constant}",code,x,reject=constant<0)
    for x in (0,-1,3600,43200,86400,86401):
        case("granice",f"Q-sec-{x}","q_daily",qa("minimalni/q_daily"),{"seconds":x},reject=x<=0 or x>86400)
    for code in STATS:
        for src in ("parovi","asimetrija"):
            case("kontrola","PAIR-"+code+"-"+src,code,qa("kontrola/"+src))
        raw=samples["podaci/kontrola/parovi.csv"]
        for name,rows in [("bezpara",raw[:1]+[{**raw[1],"FAOPM":None}]+raw[-1:]),("jedan",raw[:1]),
            ("razdvojeni",[{**raw[0],"FAOPM":None},{**raw[1],"EstimateET":None}]),
            ("konstanta",[{**r,"FAOPM":m} for r,m in zip(raw,[31,29,31])]),
            ("dupli",raw+[raw[1]]),("perm",[raw[1],raw[0],raw[2]])]:
            case("uparivanje",f"PAIR-{name}-{code}",code,data("parovi-"+name,rows),
                reject=name in ("jedan","razdvojeni","dupli") or (name=="konstanta" and code=="r2"))

def grid():
    d=qa("ucestalost/pozitivan")
    years31=samples[d]+[dict(Year=2025,Month=8,Deficit=65)]
    data("godina31",years31)
    for code,dist in product(POZICIJE,RASPODJELE):
        def item(tag,k,month,period,reject=False,field="Deficit"):
            case("pozitivni" if tag=="mreza" else "raspodjele",f"F-{code}-{dist}-{tag}-{month:02}-{period}",code,k,
                 {"month":month,"years":period},dist=dist,field=field,reject=reject)
        for month,period in product(range(1,13),(2,5,10,20,30)):item("mreza",d,month,period)
        for period in (1,31):item("trajanje",d,8,period,True)
        item("godina31","godina31",8,31)
        for name,yr in [("konstanta",10),("ekstrem",20),("nule",2),("veze",5),("mnogo_nula",2),("pola_nula",2),
              ("mnogo_nula",10),("pola_nula",10),("negativni",5),("jedan",2),("nedostaje",4),("nedostaje",5),("pet",5),("pet",6)]:
            k=qa("ucestalost/"+name)
            insufficient=sum(r.get("Deficit") is not None and r["Month"]==8 for r in samples[k])<yr
            unsupported=name=="negativni" and dist not in ("gumbel","normal")
            calc=not(name=="mnogo_nula" and yr==10 and code=="california")
            item(name,k,8,yr,insufficient or unsupported or not calc)
        for f in ("RO","ST"):
            key=data("var-"+f,[{"Year":r["Year"],"Month":r["Month"],f:100-r["Deficit"]} for r in samples[d] if r["Month"]==8])
            item(f,key,8,10,False,f)
        item("izostao",qa("ucestalost/pet"),2,2,True)
    for code in POZICIJE:
        for m in (0,13):
            case("neispravno",f"F-{code}-m{m}",code,d,{"month":m,"years":10},reject=True)
        case("neispravno","F-"+code+"-dupli",code,data("ponovo",samples[d]+[samples[d][7]]),reject=True)
        case("neispravno","F-"+code+"-dva",code,data("samo-dva",samples[qa("ucestalost/pet")][:2]),
               {"month":8,"years":2},reject=code=="california")
        case("granice","F-"+code+"-potpis",code,data("neg-temp",[dict(Year=1995+j,Month=8,Tmean=j-12)
             for j in range(10)]),{"month":8,"years":5},field="Tmean")
def create():
    defaults()
    groundwater()
    plain()
    grid()
    extension()
    assert len(set(t["id"] for t in tasks))==len(tasks)
    assert sum(t["group"]=="pozitivni" for t in tasks)==2160
    for k,o in [("serije",samples),("slucajevi",tasks)]:
        (OUT/"podaci"/(k+".json")).write_text(json.dumps(o,ensure_ascii=False,indent=1,allow_nan=False),encoding="utf8")
    print(len(tasks),"slučajeva",len(samples),"skupova ulaza")
def extension():
    for k,v in (("ea",-1),("Rn",-1),("Tmin",25),("u2",-1),("z",-501)):
        row=dict(Year=2024,Month=7,z=200,Rn=10,ea=1.2,u2=2,Tmax=20,Tmin=13,G=0)
        row[k]=v
        case("domena","NEG-fao-"+k,"fao56",data("fao-rn-"+k,[row]),reject=k!="Rn")
    for code in ("ahs","hs","atraj","traj","turc","rs_est","thor","thor_printed"):
        def source(**kw):
            return [{**dict(Year=2024,Month=7,Ra=28,Tmean=16,Tmin=10,Tmax=22,kRs=.17,offset=17.8,
                         daylight=14,heatIndex=65,Rs=18,RHmean=48),**kw}]
        invalid={"ahs":("kRs",-1),"hs":("Ra",-5),"atraj":("Ra",-5),"traj":("Ra",-5),
                 "turc":("Rs",-1),"rs_est":("Ra",-5),"thor":("daylight",-2),"thor_printed":("heatIndex",0)}
        k,v=invalid[code]
        case("domena","NEG-"+code,code,data("pogresno-"+code,source(**{k:v})),reject=True)
        if code in ("ahs","hs","atraj","traj"):
            case("hladno","HLAD-"+code,code,data("mraz-"+code,source(Tmean=-24,Tmin=-30,Tmax=-18)),
                 comment="Provjera samog izraza ispod praga, zasebno se provjerava fizički smisao")
    for code in POZICIJE:
        for field in ("Tmean","u2","ea"):
            d=data("jedinica-"+field,[dict(Year=2000+i,Month=8,**{field:i+1.25}) for i in range(12)])
            case("velicina","UNIT-"+field+"-"+code,code,d,field=field)
        for k,v in [("month",8.75),("years",2.3)]:
            case("domena","FRAC-"+k+"-"+code,code,qa("ucestalost/pozitivan"),{k:v},reject=k=="month")
    for code in ("thor","thor_printed","hs","q24","q_daily","ea_tmin"):
        row={**samples["podaci/klima/suha.csv"][0],"Deficit":1,"dailyDepth":1,"heatIndex":60}
        case("neispravno","DUP-"+code,code,data("isti-period",[row,{**row,"Tmin":0}]),reject=True)
if __name__=="__main__":create()
