"""Provjera veza, skupova testova, kontrolnih datoteka i sažetaka. Koristi samo putanje izlaznog paketa."""
import gzip,re,sys
from collections import Counter,defaultdict
from urllib.parse import unquote
from okvir import *

def validate():
    data=matrix()
    numeric=csvdata("PRORACUNI.csv")
    lang=csvdata("PREVODI.csv")
    state={"testovi":len(data),"brojevi":len(numeric),"nalazi_jezika":len(lang)}
    faults=[]
    def require(ok,s):
        if not ok:faults.append(str(s))
    ids=Counter(json.loads(row)[0] for name in (OUT/"provjere").glob("*.jsonl") for row in load(name).splitlines())
    require(all(cnt==1 for cnt in ids.values()),"Duplicirani ID "+str([k for k,v in ids.items() if v!=1][:10]))
    def evidence(path,tab):
        p=Path(path)
        if p.is_absolute() or not (OUT/p).resolve().is_relative_to(OUT) or not (OUT/p).is_file():
            faults.append(f"{tab} • {path}")
    for key,r in data.items():
        require(r[8] in ("PASS","FAIL","BLOCKED","NOT RUN","N/A"),"Status "+key)
        require(all(val not in (None,"") for val in r[:7]),"Nedostaje opis "+key)
        evidence(r[10],key)
    for entry in lang:
        evidence(entry["Snimak ili zapis"],entry["ID"])
        if "Snimak za javni pregled" in entry:evidence(entry["Snimak za javni pregled"],entry["ID"])
        require(entry["ID"] in data and data[entry["ID"]][8]=="FAIL","Nema nalaza "+entry["ID"])
    files=defaultdict(dict)
    for r in numeric:
        k=r["ID"]
        evidence(r["Detalji"],k)
        evidence(r["Zapis"],k)
        require(data.get(k,[None]*9)[8]==r["Status"],"Brojčani status "+k)
        files[r["Detalji"]][k]=(int(r["Provjera"]),int(r["Neuspjeha"]))
    failures=[]
    total=Counter()
    lookup={r["ID"]:r for r in numeric}
    for name,expected in files.items():
        ct=Counter()
        bad=Counter()
        with gzip.open(OUT/name,"rt",encoding="utf-8-sig",newline="") as f:
            parser=csv.reader(f)
            titles=next(parser)
            assert titles[0]=="ID"
            for row in parser:
                assert len(row)==11,row[:2]
                k=row[0]
                ct[k]+=1
                if row[-1] in ("FAIL","BLOCKED","NOT RUN"):
                    bad[k]+=1
                    meta=lookup[k]
                    failures.append([*row,meta["Status"],meta["Metoda"],meta["Varijanta"],meta["Jezik"],meta["Izvor"],meta["Ulaz"]])
                total[row[-1]]+=1
        require(set(ct)==set(expected),"Nedostaju brojčani detalji "+name)
        for k,pairs in expected.items():require((ct[k],bad[k])==pairs,"Broj detalja "+k)
    write_table("inventar/odstupanja.csv",[*titles,"Status slučaja","Metoda","Varijanta","Jezik","Izvor","Ulaz"],failures)
    state["vrijednosti"]=dict(total)
    state["odstupanja_pojedinacna"]=dict(Counter(r[len(titles)] for r in failures))
    for r in csvdata("podaci/manifest.csv"):
        file=r["Datoteka"]
        evidence(file,"Ulaz")
        require(sha(OUT/file)==r["SHA256"],"Otisak ulaza "+file)
    for r in csvdata("inventar/svi_izvozi.csv"):
        file=r["Izvoz"]
        evidence(file,"Izvoz")
        require(sha(OUT/file)==r["SHA256"],"Otisak izvoza "+file)
    if (OUT/"inventar/veze_gresaka.csv").is_file():
        links=csvdata("inventar/veze_gresaka.csv")
        selected={k for k,r in data.items() if r[8] in ("FAIL","BLOCKED") and k!="START-windows"}
        assigned=Counter(r["ID"] for r in links)
        require(set(assigned)==selected,"Nedostaju veze "+str(sorted(selected^set(assigned))[:24]))
        require(all(n==1 for n in assigned.values()),"Neki test pripada više od jednom problemu")
        require(set(r["Problem"].lower() for r in links)==set(re.findall(r'<a id="(g\d+)"></a>',load("GRESKE.md"))),"Nepovezana oznaka problema")
        for r in links:
            for key,filename in r.items():
                if key.lower().endswith("dokaz") and filename!="—":
                    evidence(filename,r["ID"]+" "+key)
            require(int(r["Uporedivih ponavljanja"])>0,"Bez ponavljanja "+r["ID"])
        state["povezani_padovi"]=len(links)
        for img in csvdata("inventar/vizuelni_pregled.csv"):
            require(sha(OUT/img["PNG"])==img["SHA256"],"Otisak PNG "+img["PNG"])

    state["zapisi_u_matrici"]=dict(Counter(row[8] for row in data.values()))
    state["numerički_statusi"]=dict(Counter(row["Status"] for row in numeric))
    state["po_vrsti"]={key:dict(Counter(row[8] for row in data.values() if row[9]==key)) for key in sorted({row[9] for row in data.values()})}
    coverage=read("inventar/pokrivenost.json")
    require(not coverage["nepovezano"],"Nepovezane kontrole "+str(coverage["nepovezano"]))
    for group,minimum in [("tok_",63),("metode_",84)]:
        require(len([r for r in data if r.startswith("TOK-" if group=="tok_" else "EX-")])>=minimum,"Nedostaje tok "+group)
    for name,n in [("metode",28),("parametri",46),("prozori",78),("komande",231),("kartice",30),("meniji",21),
                   ("uputstvo",27),("provjere_metoda",84),("provjere_ucestalosti",36),("provjere_parametara",138),("prikaz",783)]:
        require(len(csvdata("inventar/"+name+".csv"))==n,"Inventar "+name)
    for prefix,n in [("DIST-",111),("GEOM-ekran_",783),("GEOM-dodatni_",36),("DPI-",27),("GR-",45),("MJE-",9),
                     ("VIDEO-",3),("NAS-",84),("LOH-",84),("VID-",18),("DOC-",12),("TRAG-",15),("PAR-",120)]:
        found=sum(1 for k in data if k.startswith(prefix))
        require(found==n,f"{prefix} {found}/{n}")
    paths=Counter()
    for table in sorted((OUT/"inventar").glob("*.csv")):
        for r in csvdata(table):
            for k,v in r.items():
                if not v or not v.startswith(("snimci/","logovi/","projekti/","izvozi/","podaci/","reference/","ponavljanje/")):continue
                if len(v)>512 or not re.search(r"\.[a-zA-Z0-9]{1,6}$",v):continue
                evidence(v,table.name+" · "+str(k))
                paths[table.name]+=1
    state["veze_inventara"]=dict(paths)
    state["snimci"]=sum(1 for _ in (OUT/"snimci").rglob("*.png"))
    state["oznake"]=sum(1 for _ in (OUT/"snimci/oznake").glob("*.png"))
    state["projektni_rezultati"]=sum(1 for _ in (OUT/"projekti").rglob("results/*.json"))
    state["izlazi"]=dict(Counter(path.suffix for path in (OUT/"izvozi").rglob("*") if path.is_file()))
    for doc in [*OUT.glob("*.md"),*list((OUT/"reference").glob("*.md")),*list((OUT/"podaci").glob("*.md"))]:
        for target in re.findall(r"\]\(([^)\n]+)\)",load(doc)):
            if target.startswith(("http://","https://","mailto:")):continue
            if "#" in target:
                file,anchor=target.split("#",1)
                if re.fullmatch(r"g[0-9]+",anchor):
                    other=doc.parent/unquote(file) if file else doc
                    require(other.is_file() and ('<a id="'+anchor+'"></a>') in load(other),doc.name+" · oznaka "+anchor)
            path=unquote(target.split("#")[0])
            if not path:continue
            if doc.name=="IZVORI.md" and path.startswith("../../../docs/") and (OUT/"logovi/paket.json").is_file():
                # Neovisna radna kopija ne zahtijeva distribuciju disertacije.
                continue
            require((doc.parent/path).exists(),f"{doc.name} · {target}")
    state["problemi"]=faults
    dump("logovi/provjera.json",state)
    print("Sažeci",state["testovi"],state["brojevi"],state["vrijednosti"],"Otvoreno",len(faults))
    if faults:
        print(*faults[:30],sep="\n")
        raise RuntimeError("Vidjeti logovi/provjera.json")
    progress(10,"Veze i sažeci provjereni, "+str(len(numeric))+" numeričkih slučajeva.")
if __name__=="__main__":validate()
