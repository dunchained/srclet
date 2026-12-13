"""Isključivo sintetički testovi. Svi periodi su kalendarski mjeseci, svi meteorološki podaci izmišljeni."""
import csv
import json
import math
import os
import random
import shutil
import subprocess as sp
import tempfile
from pathlib import Path
from openpyxl import load_workbook
from okvir import OUT,SCRIPTS,TEMP,dump,read,check,progress,write_table,sha,rel

SEED=20261212
rng=random.Random(SEED)
D=OUT/"podaci"
manifest=[]
def store(name,rows,purpose,*,sep=",",encoding="utf-8",comma=False,quotes=False,header=None):
    path=D/name
    path.parent.mkdir(parents=True,exist_ok=True)
    head=header or list(rows[0])
    with path.open("w",encoding=encoding,newline="") as f:
        w=csv.writer(f,delimiter=sep,quoting=csv.QUOTE_ALL if quotes else csv.QUOTE_MINIMAL)
        w.writerow(head)
        for row in rows:
            raw=list(row.values()) if isinstance(row,dict) else row
            if comma:
                raw=[str(x).replace(".",",") if isinstance(x,float) else x for x in raw]
            w.writerow(raw)
    manifest.append([rel(path),len(rows),purpose,repr(sep),encoding,"," if comma else ".",sha(path)])
    return path

def climate(label,first=1995,n=360):
    lat,z,avg,amp,drain,wet={"suha":(35.6,180,21.7,11.4,14,34),
         "kontinentalna":(44.3,440,11.3,12.5,11,76),"planinska":(46.4,1820,3.2,13.8,9,112)}[label]
    rows=[]
    for k in range(n):
        yr,m=first+k//12,k%12+1
        hot=-math.cos(math.pi*(m-1)/6)
        anomaly=(1.8 if yr%8==0 else -1 if yr%7==0 else 0)
        t=avg+amp*hot+anomaly+rng.uniform(-1.35,1.35)
        span=drain+hot*2+rng.uniform(-1.2,1.2)
        humidity=min(95,max(19,(48 if label=="suha" else 70)-hot*14-anomaly*4+rng.uniform(-6,6)))
        rain=wet*(1+(-.90 if label=="suha" else .15)*hot)*rng.uniform(.4,1.55)
        rain*=.23 if yr%8==0 else 1.65 if yr%7==0 else 1
        if m in (7,8) and yr%6==1:rain=0.
        # Ekstraterestričko zračenje iz aproksimacije godišnjeg ciklusa, samo za ulaz.
        light=-math.cos(2*math.pi*(m-.35)/12)
        rs=(16.8 if label=="suha" else 13.6)+9.4*light+rng.uniform(-1.1,1.1)
        rn=max(.2,.74*rs-(3.4 if label=="suha" else 2.1))
        row=dict(Year=yr,Month=m,Tmin=t-span/2,Tmax=t+span/2,Tmean=t,PRCP=rain,z=z,Φ=lat,
                 u2=(3.3 if label=="planinska" else 2)+rng.uniform(-.6,.9),
                 RHmean=humidity,Rs=rs,Rn=rn,G=.8*math.sin(math.pi*(m-1)/6),kRs=.14,offset=17.6)
        rows.append({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})
    return rows

def xlsx(raw):
    jobs=[]
    for filename,sheets in (
            ("formati/isti.xlsx",[("Mjerenja",raw)]),
            ("formati/vise.xlsx",[("Prvi",[["Year","Month","Deficit"],[2000,1,999]]),("data_input",raw)]),
            ("formati/stari.xlsx",[("data_input",[list(range(len(raw[0]))),*raw])]),
            ("formati/aktivan.xlsx",[("Aktivan",raw),("Drugi",[["Year","Month","Deficit"],[2024,1,222]])]),
            ("projekt_legacy/data.xlsx",[("data_input",[[0,1,2,3],["Year","Month","Tmax","Tmin"],[2024,1,3.2,-6.4],[2024,2,7,-2]])])):
        jobs.append({"file":"podaci/"+filename,"sheets":[dict(name=label,matrix=matrix) for label,matrix in sheets]})
    dump("podaci/plan_xlsx.json",jobs)
    (OUT/"snimci/ulazi").mkdir(exist_ok=True)
    runtime=Path(os.getenv("QA_NODE_RUNTIME",str(Path.home()/".cache/codex-runtimes/codex-primary-runtime/dependencies/node")))
    if (runtime/"node_modules/@oai/artifact-tool").is_dir():
        with tempfile.TemporaryDirectory(dir=TEMP) as tmp:
            p=Path(tmp)
            (p/"node_modules").symlink_to(runtime/"node_modules",target_is_directory=True)
            shutil.copy2(SCRIPTS/"ulazi.mjs",p/"ulazi.mjs")
            sp.run([runtime/"bin/node",p/"ulazi.mjs",OUT],cwd=p,check=True,timeout=90)
    else:
        for job in jobs:
            saved=SCRIPTS.parent/job["file"]
            dest=OUT/job["file"]
            dest.parent.mkdir(parents=True,exist_ok=True)
            if dest!=saved:
                shutil.copy2(saved,dest)
    for job in jobs:
        path=OUT/job["file"]
        book=load_workbook(path,read_only=True,data_only=True)
        for sh in job["sheets"]:
            assert list(book[sh["name"]].values)==list(map(tuple,sh["matrix"])),job["file"]
        book.close()
        manifest.append([job["file"],len(job["sheets"][-1]["matrix"])-1,"XLSX · provjerena matrica ćelija i listovi","—","OOXML","broj",sha(path)])
    dump("podaci/projekt_legacy/data.json",{"weather_station":"QA sintetička","project_description":"Nezavisan stari format, dva zaglavlja."})

def generate():
    rng.seed(SEED)
    manifest.clear()
    for climate_name in ("suha","planinska","kontinentalna"):
        rows=climate(climate_name)
        store("klima/"+climate_name+".csv",rows,"1995–2024, sintetička "+climate_name+" stanica, bez unaprijed zadane ET i manjka")
        assert len({(r["Year"],r["Month"]) for r in rows})==360
        check("GEN-"+climate_name,"Generator","30 godina","360 raznih mjeseci, barem jedan bez padavina",
              f"Tmin {min(r['Tmin'] for r in rows)}, Tmax {max(r['Tmax'] for r in rows)}, nula padavina {sum(r['PRCP']==0 for r in rows)}",
              len(rows)==360 and min(r["PRCP"] for r in rows)==0,kind="Podaci",proof="podaci/klima/"+climate_name+".csv")
    store("klima/stoljece.csv",climate("kontinentalna",1925,1200),"100 godina, 1925–2024")
    positive=[dict(Year=y,Month=m,Deficit=round(9+.8*m+1.352*(y-1995)+rng.random()*.9,6))
              for y in range(1995,2025) for m in range(1,13)]
    store("ucestalost/pozitivan.csv",positive,"Strogo pozitivno, 30 različitih vrijednosti po mjesecu, 2160 kombinacija")
    for label,vals in {"nule":[0]*30, "konstanta":[34]*30, "veze":[0,3,3,9,9,9]*5,
            "jedan":[10],"pet":[10,20,30,40,50],"nedostaje":[10,20,"",40,50],
            "ekstrem":[1]*29+[1200],"negativni":[-5,-2,0,1,2,6,7,8,11,13],
            "mnogo_nula":[0]*8+[10,40],"pola_nula":[0]*5+[1,2,3,4,5]}.items():
        store("ucestalost/"+label+".csv",[dict(Year=1995+i,Month=8,Deficit=x) for i,x in enumerate(vals)],"Avgust · "+label)
    for n in (1,11,12,13,24):
        store("trajanje/m"+str(n)+".csv",rows[:n],f"{n} mjeseci, prijelaz godine i toplotni indeks")
    mixed=rows[:24]
    rng.shuffle(mixed)
    for label,seq in [("obrnuti",rows[:24][::-1]),("izmijesani",mixed),("rupa",rows[:12]+rows[13:24]),
                      ("dupli",rows[:24]+[rows[5]]),("druga_stanica",[{**r,"Tmean":r["Tmean"]+1,"PRCP":255} for r in rows[:24]])]:
        store("trajanje/"+label+".csv",seq,label)
    fieldlist=["Year","Month","Tmin","Tmax","PRCP","RHmean","Deficit"]
    fmt=[[r["Year"],r["Month"],r["Tmin"],r["Tmax"],r["PRCP"],r["RHmean"],float(i*1.25)] for i,r in enumerate(rows[:36])]
    for file,sep,enc,comma,quotes in [
            ("isti.csv",",","utf-8",False,False),("isti.tsv","\t","utf-8",False,False),("isti.txt"," ","utf-8",False,False),
            ("tackazarez.csv",";","utf-8",True,False),("navodnici.csv",",","utf-8",True,True),("bom.csv",",","utf-8-sig",False,False),
            ("cp1250.csv",";","cp1250",False,False),("utf8.csv",";","utf-8",False,False)]:
        head=fieldlist
        vals=fmt
        if file in ("cp1250.csv","utf8.csv"):
            head=fieldlist+["Napomena Čćžšđ"]
            vals=[r+["Mjerna tačka Đ"] for r in fmt]
        store("formati/"+file,vals,"Isti zapisi za normalizaciju",sep=sep,encoding=enc,comma=comma,quotes=quotes,header=head)
    dump("podaci/formati/ocekivano.json",[dict(zip(fieldlist,r)) for r in fmt])
    for key,col,value,idx in [("prazno",2,"",0),("minus999",2,-999,0),("nula",2,0,0),("nan",2,"NaN",0),
             ("inf",2,"inf",0),("tekst",2,"greška",0),("iza25",2,"greška",29),("bez_godine",0,"",0),
             ("nulti_mjesec",1,0,0),("trinaest",1,13,0),("razlomak",1,2.5,0),("min_max",2,66,0),
             ("vlaga100",5,101,0),("vlaga0",5,-3,0),("neg_kisa",4,-1,0),("razmak_hiljade",2,"1 234,25",0),
             ("tacka_hiljade",2,"1.234,25",0),("mali",2,"0.000000013",0),("godina0",0,0,0),("godina10000",0,10000,0),
             ("minus_deficit",6,-2,0)]:
        new=[r[:] for r in fmt]
        new[idx][col]=value
        store("greske/"+key+".csv",new,f"Red {idx+2}, {fieldlist[col]} = {value!r}",header=fieldlist)
    store("greske/duple_kolone.csv",fmt,"Dva mapiranja na Tmin",header=fieldlist[:3]+["Tmin"]+fieldlist[4:])
    store("greske/kratak.csv",fmt[:-1]+[fmt[-1][:-1]],"Prekratak posljednji red",header=fieldlist)
    store("greske/dug.csv",fmt[:-1]+[fmt[-1]+[123]],"Predug posljednji red",header=fieldlist)
    store("greske/kriva_sirina.csv",[dict(Year=2024,Month=1,Tmin=1,Tmax=9,Φ=100)],"Geografska širina van opsega")
    store("greske/rucno.csv",[[2024,2,34,"odbačeno"]],"Ručno mapiranje vremenskih oznaka i manjka, zadnju kolonu preskočiti",header=["YYY","MM","Dmm","junk"])
    store("greske/nepoklapanje.csv",[[2024,1,12,""],[2024,2,"",45]],"ET0 i PRCP u različitim mjesecima",header=["Year","Month","PRCP","ET0"])
    for fn,b in [("prazan.csv",b""),("neispravan.xlsx",b"not an OOXML workbook"),("bez_podataka.csv",b"Year,Month,Deficit\n"),
                 ("navodnik.csv",b'Year,Month,Deficit\n2024,5,"55\n'),("kodiranje.csv",b'Year,Month,Deficit\n2024,5,\x81\n')]:
        dest=D/"greske"/fn
        dest.write_bytes(b)
        manifest.append([rel(dest),0,"Neispravan format","—","oštećeno","—",sha(dest)])
    qa=[dict(Year=y,Month=m,Xqa=x,PRCP=p) for y,m,x,p in ((2023,12,20,35),(2024,1,40,30),(2024,2,30,90),(2024,3,10,0))]
    for label,vals in [("unos",qa),("obrnuti",qa[::-1]),("bez_januara",[qa[0],*qa[2:]]),
           ("konflikt",[{**r,"ET0":999,"Deficit":111} for r in qa]),
           ("poznati",[{**r,"ET0":2*r["Xqa"],"Deficit":max(0,2*r["Xqa"]-r["PRCP"])} for r in qa])]:
        store("vlastite/"+label+".csv",vals,"QAET, QAWB, QAHYD, QASTATE · "+label)
    known=[dict(Year=2024,Month=m,FAOPM=a,EstimateET=b) for m,a,b in [(1,31,31),(2,58,29),(3,93,124)]]
    store("kontrola/parovi.csv",known,"Dnevni parovi 1/1, 2/1, 3/4")
    store("kontrola/asimetrija.csv",[{**r,"EstimateET":x} for r,x in zip(known,(0,29,31))],"Dnevne razlike +1, +1, +2")
    store("kontrola/hidro.csv",[[2023,2,24.192],[2024,2,25.056],[2024,4,25.920],[2024,7,26.784]],"Za sva četiri mjeseca q24 = 0,1 L/s/ha",header=["Year","Month","Deficit"])
    store("kontrola/bangkok.csv",[[2001,3,"","",29.2,"","","",2,13+44/60],[2001,4,34.8,25.6,"",8.5,2.85,2,2,13+44/60]],
          "Rekonstrukcija primjera FAO-56, primjer 17. Mart samo za G.",header=["Year","Month","Tmax","Tmin","Tmean","n","ea","u2","z","Φ"])
    store("kontrola/bilans.csv",[[2023,12,-12,60,5],[2024,1,-1,80,10],[2024,2,8,200,25],[2024,3,12,0,80],[2024,4,17,0,300],[2024,5,16,350,10]],
          "Snijeg, topljenje, suša i preliv",header=["Year","Month","Tmean","PRCP","ET0"])
    row=dict(Year=2024,Month=2,Tmin=10,Tmax=22,Tmean=16,RHmean=45,Rs=17,z=300,u2=2,Rn=10,G=0,Ra=28,
             Φ=43.5,kRs=.16,offset=16.3,ET0=144,PRCP=20,Deficit=25.056,dailyDepth=2.5,heatIndex=72)
    minimal={"hs":"Tmin Tmax Ra","traj":"Tmin Tmax Ra","ahs":"Tmin Tmax Ra kRs","atraj":"Tmin Tmax Ra offset",
        "turc":"Tmean RHmean Rs","fao56":"Tmin Tmax RHmean z u2 Rn G","thor":"Tmean Φ heatIndex","thor_printed":"Tmean heatIndex",
        "ea_tmin":"Tmin","rs_est":"Tmin Tmax Ra","q24":"Deficit","q_daily":"dailyDepth"}
    for m in read("inventar/definicije.json"):
        mid=m["id"]
        if m.get("engine")=="comparison":
            vals=known[:2]
        elif m.get("engine")=="frequency":
            vals=[r for r in positive if r["Month"]==8][:10]
        else:
            keys=minimal.get(mid,"PRCP ET0"+(" Tmean" if mid in ("mccabe2007","dingman") else ""))
            vals=[{key:row[key] for key in ("Year Month "+keys).split()}]
        store("minimalni/"+mid+".csv",vals,"Samostalna metoda "+mid+" s osnovnim postavkama")
    xlsx([fieldlist,*fmt])
    write_table("podaci/manifest.csv",["Datoteka","Broj redova sa sadržajem","Svrha","Razdjelnik","Kodiranje","Decimalni znak","SHA256"],manifest)
    (D/"OPIS.md").write_text("""# Sintetički ulazi

Generator koristi sjeme 20261212. Nijedan niz nije evidencija stvarne stanice. Bangkok i Mlinište su kontrolni primjeri. Nazivi iz tabele 16 služe odabiru koeficijenata. Manifest opisuje namjenu i format svakog fajla. Plan za izradu XLSX sadrži izvorne matrice. U starom formatu prvi red s indeksima je zaglavlje.

Kolone Year i Month predstavljaju kalendarsku godinu i mjesec. Tmin, Tmax, Tmean i offset su u °C. Φ predstavlja sjevernu širinu u stepenima, z visinu u m, u2 brzinu u m/s, RHmean vlažnost u %, Rs, Ra, Rn i G energiju u MJ/m²/dan. PRCP, ET0, FAOPM, EstimateET, Xqa i Deficit su u mm mjesečno. dailyDepth je u mm/dan. kRs ima jedinicu °C⁻⁰·⁵. n označava sate sijanja sunca dnevno, ea je u kPa. heatIndex nema dimenziju.

Tridesetogodišnje klime imaju minimum temperature zimi, maksimum ljeti i planske sušne i vlažne godine. Topla klima ima sušno ljeto, planinska više snijega. G i Rn su zadani zasebno za cjelovit prvi mjesec. Podaci za povezivanje ne sadrže ET0 i Deficit. U folderu vlastite ulaz unos.csv ima očekivane ET0 40, 80, 60, 20 i manjak 5, 50, 0, 20. Datoteka poznati.csv već sadrži te vrijednosti. U konflikt.csv su umjesto njih 999 i 111. Vidi reference za kontrolne proračune.
""",encoding="utf8")
    check("GEN-popis","Generator","Obuhvat ulaza","Po jedan za svaku definiciju",
          len(list((D/"minimalni").glob("*.csv"))),len(list((D/"minimalni").glob("*.csv")))==28,kind="Podaci",proof="podaci/manifest.csv")
    progress(4,f"Generisano {len(manifest)} ulaza, sjeme {SEED}")
if __name__=="__main__":generate()
