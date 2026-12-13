"""Nezavisni čitač sačuvanih rezultata i stvarnih tekstova Qt tabela, bez SRCLET-a."""
from okvir import *
from collections import Counter,defaultdict
import re,math
from datetime import timezone
from functools import lru_cache
LANGS=("ba","en","fr")
MSG=read(ROOT/"srclet/languages/interface.json")
def label(key,lang):
    if lang=="en":return key
    return MSG.get(key,[key,key])[0 if lang=="ba" else 1]
def stamp(row):
    return f'{row["year"]:04}-{row["month"]:02}' if row["year"] else "zbir"
def digest(m):
    return hashlib.sha256(json.dumps(m,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode("utf8")).hexdigest()
def files(root):
    return sorted((OUT/"projekti"/root).rglob("results/*.json"))
def valid_number(v):
    return isinstance(v,(int,float)) and math.isfinite(v)
def validate(record,path):
    failures=[]
    def must(ok,what):
        if not ok:failures.append(what)
    try:
        rec=record
        m=rec["method"]
        rr=rec["rows"]
        start,end=rec["input_period"]
        dt=datetime.fromisoformat(record["timestamp"])
        must(dt.tzinfo is not None,"vrijeme")
        must(re.fullmatch(r"[a-f0-9]{32}",path.stem),"identitet fajla")
        must(digest(m)==rec["formula_revision"],"revizija metode")
        must(m["expression"] is not None and bool(m["latex"]) and isinstance(m["parameters"],dict),"formula i koeficijenti")
        must(bool(m["unit"]) and bool(m["symbol"]),"jedinica i oznaka")
        must(rec["station"]==rec["station_metadata"].get("weather_station",""),"stanica")
        must(len(rr)>0 and start<=end,"raspon")
        dates=[]
        for r in rr:
            s=stamp(r)
            y,mn=r["year"],r["month"]
            if s!="zbir":
                must(1<=mn<=12 and 1<=y<=9999 and start<=s<=end,"datum "+s)
                dates.append(s)
            else:
                must(len(rr)==1 and (mn is None or mn==m["parameters"].get("month")),"zbir")
                must(r["inputs"].get("n")==len(r["series"]),"parovi")
                if m.get("engine")=="frequency":
                    must(len(r["plotting_positions"])==len(r["series"]),"rangovi")
            missing=sorted(k for k,v in r["inputs"].items() if v is None)
            must(missing==sorted(r["missing"]) and ((r["value"] is None)==bool(missing)),"prazno "+s)
            must(r["value"] is None or valid_number(r["value"]),"izlaz "+s)
            must(all(v is None or valid_number(v) for v in r["inputs"].values()),"ulazi "+s)
            must(all(valid_number(v) for v in r.get("outputs",{}).values()),"međuizlazi "+s)
        if dates:
            must(len(set(dates))==len(dates) and [min(dates),max(dates)]==[start,end],"raspon datuma")
        prev=rec.get("input_result")
        visited={path.name}
        while prev:
            if Path(prev).name!=prev or prev in visited or not (path.parent/prev).is_file():
                failures.append("veza "+str(prev))
                break
            visited.add(prev)
            above=read(path.parent/prev)
            prev=above.get("input_result")
    except Exception as e:failures.append(f"{type(e).__name__} · {e}")
    return list(dict.fromkeys(failures))
def number(x,lang):
    x=x.strip().replace("\u202f","").replace("\u00a0","").replace("−","-")
    if lang=="ba":x=x.replace(".","")
    x=x.replace(",","") if lang=="en" else x.replace(",",".")
    return float(x)
def rounded(label_text,want,lang,unit):
    if want is None:return label_text=="—",None,None
    if unit:
        if not label_text.endswith(" "+unit):return False,None,None
        label_text=label_text[:-(len(unit)+1)]
    try:
        x=number(label_text,lang)
    except ValueError:return False,None,None
    tol=.5*10**(math.floor(math.log10(abs(want)))-5)+1e-14*abs(want) if want else 0.
    return abs(want-x)<=tol and (x==0)==(want==0),x,tol

def inspect_ui(rec,doc,lang):
    m=rec["method"]
    rr=rec["rows"]
    title=doc.get("history",doc.get("naziv"))
    station=doc.get("station",doc.get("stanica"))
    details=doc.get("details",doc.get("detalji"))
    headers=doc.get("headers",doc.get("kolone"))
    rows=doc.get("rows",doc.get("redovi"))
    unit=label(m["unit"],lang)
    failures=[]
    tested=0
    def assertion(yes,k):
        nonlocal tested
        tested+=1
        if not yes:failures.append(k)
    assertion(rec["timestamp"] in title and label(m["name"],lang) in title,"identitet")
    assertion(rec["station"] in station,"stanica")
    assertion(unit in details and all(str(k)+"=" in details for k in m["parameters"]),"jedinica ili koeficijenti")
    other=list(dict.fromkeys(k for row in rr for k in row.get("outputs",{})))
    assertion(headers==[label(k,lang) for k in ("Year","Month","Result","Missing")]+other,"zaglavlje")
    assertion(len(rows)==len(rr),"broj redova")
    for i,(shown,raw) in enumerate(zip(rows,rr),1):
        assertion(len(shown)==4+len(other),str(i)+" · kolone")
        for j,k in enumerate(("year","month")):
            assertion(shown[j]==str(raw[k] if raw[k] is not None else "—"),str(i)+" · "+k)
        assertion(shown[3]==", ".join(raw["missing"]),str(i)+" · prazno")
        ok,x,tol=rounded(shown[2],raw["value"],lang,unit)
        assertion(ok,f'{i} · {shown[2]} · {raw["value"]} ± {tol}')
        for j,k in enumerate(other,4):
            ok,x,tol=rounded(shown[j],raw["outputs"][k],lang,"")
            assertion(ok,f'{i} · {k} · {raw["outputs"][k]} ± {tol}')
    visible={key:bool(val and str(val) in details) for key,val in {
       "period":" / ".join(rec["input_period"]),"SHA":rec["formula_revision"],"formula":m["latex"],"prethodni":rec.get("input_result"),
       "niz":m.get("series"),"izvor":m.get("source"),"jedinica":unit}.items()}
    return tested,failures,visible

def run():
    archive=[]
    tables=[]
    target="historija"
    (OUT/"provjere/historija.jsonl").unlink(missing_ok=True)
    groups=["tok","metode","vlastite","raspodjele","parovi","dopune","repovi","jedinice","editor",
            "math_lose","sudar","odabir","manual","brojevi"]
    for lang in LANGS:
        for group in groups:
            key=group+"_"+lang
            labels=defaultdict(list)
            problems=[]
            recs=files(key)
            for path in recs:
                rec=read(path)
                method=rec["method"]
                code=method["id"]
                kind=method.get("engine") or method["group"]
                errors=validate(rec,path)
                if errors:problems.append((rel(path),errors))
                labels[path.parent,rec["timestamp"],method["name"]].append(path)
                archive.append([key,path.parent.parent.name,lang,method["symbol"],code,kind,rec["timestamp"],rec["station"],
                    rec["input_period"],len(rec["rows"]),sum(bool(r["missing"]) for r in rec["rows"]),method["unit"],
                    method["parameters"],method.get("series"),method.get("distribution"),rec["formula_revision"],
                    rec.get("input_result"),"FAIL" if errors else "PASS",errors,rel(path)])
                if group not in ("metode","tok"):continue
                prefix="primjeri_"+lang if group=="metode" else key+("_nastavak" if code=="weibull_normal" else "")
                file="logovi/"+prefix+"_"+code+"_tabela.json"
                doc=read(file)
                total,fails,view=inspect_ui(rec,doc,lang)
                check("TABL-"+key+"-"+code,"Sačuvani rezultati","Svaka ćelija GUI tabele prema zapisu, 6 značajnih cifara",
                       "Tačni datumi, izlazi, jedinica, status, naziv, parametri i broj redova",
                       f"{total} poređenja, {len(fails)} razlika · {fails[:2]}",not fails,lang=lang,data=rel(path),proof=file,
                       scenario=group,group=target,kind="GUI prema JSON")
                tables.append([key,code,total,len(fails),*view.values(),fails[:4],file,rel(path)])
            dup=[(k[1],k[2],len(v)) for k,v in labels.items() if len(v)>1]
            check("META-"+key,"Sačuvani rezultati","Struktura, datumi, korišteni ulazi, veze i ponovni SHA256 definicije",
                  "Potpuni podaci i tačne revizije",f"{len(recs)} rezultata, {len(problems)} s propustom · {problems[:1]}",
                  bool(recs) and not problems,proof="inventar/rezultati.csv",lang=lang,scenario=group,group=target,
                  data=f"projekti/{key}",kind="JSON")
            if dup:
                check("DUP-"+key,"Sačuvani rezultati","Različiti natpisi za zapise istog projekta",
                      "Svaki zapis ima različit natpis",f"{len(dup)} grupa istog vremena i imena · {dup[:3]}",False,
                      proof="inventar/rezultati.csv",lang=lang,scenario=group,group=target,data=f"projekti/{key}",kind="Identitet")
    write_table("inventar/rezultati.csv",["Proba","Projekat","Jezik","Simbol","Definicija","Vrsta","Vrijeme","Stanica",
       "Period","Zapisa","Nedostaje","Jedinica","Koeficijenti","Niz","Raspodjela","SHA256","Prethodni","Status","Greške","JSON"],archive)
    write_table("inventar/tabele.csv",["Proba","Metoda","Poređenja","Greške","Period u opisu","SHA u opisu","Formula u opisu",
       "Roditelj u opisu","Niz u opisu","Izvor u opisu","Jedinica u opisu","Odstupanje","Qt tabela","Disk"],tables)
    progress(9,f"Revizije {len(archive)} zapisa i {len(tables)} tabela iz interfejsa")
if __name__=="__main__":run()
