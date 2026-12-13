"""Samostalni čitač ZIP/OOXML i CSV/TSV/TXT. Ne koristi SRCLET ni openpyxl."""
from okvir import *
from historija import files,label,LANGS,digest
from collections import Counter
from zipfile import ZipFile
from xml.etree import ElementTree as XML
from itertools import zip_longest
import math,re
TOL=read("reference/tolerancije.json")
FORMATS=("xlsx","csv","tsv","txt")
OTHER=("Formula","Method SHA256","Source","Parameters","Station","Input result","Series","Distribution","Input period")
def listing():
    for lang in LANGS:
        for family in ("metode","tok","vlastite","sudar","math_lose","raspodjele","repovi","jedinice"):
            key=family+"_"+lang
            pairs={}
            base=OUT/"izvozi"/key
            if family=="vlastite":
                for step in ("","_nastavak"):
                    for log in load("logovi/"+key+step+"_lanac.jsonl").splitlines():
                        tag,sym,path,flow,shot,done=json.loads(log)
                        if done:pairs[tag+"-"+sym]=OUT/"projekti"/key/path
            else:
                for path in files(key):
                    rec=read(path)
                    m=rec["method"]
                    code=m["id"]
                    if family in ("tok","metode"):pairs[code]=path
                    if family=="sudar" and code=="mccabe2007":pairs["test"]=path
                    if family=="math_lose":pairs["QAEDGE"]=path
                    if family=="raspodjele" and code=="weibull_normal":pairs[code+"-"+m["distribution"]]=path
                    if family=="repovi":pairs[code+"-"+path.parent.parent.name[3:]]=path
                    if family=="jedinice" and code=="weibull_normal":pairs[m["series"]]=path
            expected={(n,ext) for n in pairs for ext in (
                ("xlsx",) if family in ("tok","raspodjele") else
                ("csv",) if family=="repovi" and not n.startswith("weibull_normal") else FORMATS)}
            for n,ext in sorted(expected):yield lang,family,n,base/(n+"."+ext),pairs[n]
            assert not [p.name for p in base.iterdir() if p.is_file() and (p.stem,p.suffix[1:]) not in expected],key

def source_rows(rec,lang):
    m=rec["method"]
    rr=rec["rows"]
    iv=sorted(set().union(*(r["inputs"] for r in rr)))
    ov=sorted(set().union(*(r.get("outputs",{}) for r in rr)))
    name=m["name"]+" ["+m["unit"]+"]"
    yield [label("Year",lang),label("Month",lang),*iv,name,label("Missing",lang),*ov,*(label(h,lang) for h in OTHER)]
    appendix=[m["latex"],digest(m),m["source"],json.dumps(m["parameters"]),rec["station"],
              rec.get("input_result"),m.get("series"),m.get("distribution")," / ".join(rec["input_period"])]
    for row in rr:
        yield [row["year"],row["month"],*(row["inputs"].get(k) for k in iv),row["value"],", ".join(row["missing"]),
              *(row.get("outputs",{}).get(k) for k in ov),*appendix]

def chart_layout(rec,lang):
    r=rec["rows"]
    m=rec["method"]
    unit=label(m["unit"],lang)
    name=label(m["name"],lang)
    if m.get("engine")=="frequency":
        p=label("Exceedance probability (%)",lang)
        pt=sorted(r[0]["plotting_positions"],key=lambda x:x[1])
        points=[[p,m["series"]+" ("+unit+")"]]+[[100*y,x] for x,y in pt]
        return "scatterChart",points,[name,p,unit]
    if m.get("engine")=="comparison":
        return "barChart",[[label("Method",lang),label("Result",lang)],[name,r[0]["value"]]],[name]
    x=label("Month",lang)
    extra=[k for k in ("AET","RO","ST","PACK") if any(k in a.get("outputs",{}) for a in r)]
    data=[[x,name,*extra]]
    for a in sorted(r,key=lambda q:(q["year"],q["month"])):
        data.append([f"{a['year']:04}-{a['month']:02}",a["value"],*(a["outputs"][k] for k in extra)])
    return "lineChart",data,[name,x,unit]

def col(n):
    s=""
    while n:
        n,k=divmod(n-1,26)
        s=chr(65+k)+s
    return s
def colnum(k):
    a=0
    for c in k:
        if not c.isalpha():break
        a=a*26+ord(c)-64
    return a

def links(kind,raw,tab):
    def interval(L):
        return "'"+tab+"'!$"+L+"$2"+(":$"+L+"$"+str(len(raw)) if len(raw)>2 else "")
    out=[]
    for k in range(2,len(raw[0])+1):
        if kind!="scatterChart":out.append(f"'{tab}'!{col(k)}1")
        out.extend([interval("A"),interval(col(k))])
    return out

def workbook(path):
    with ZipFile(path) as zipfile:
        assert zipfile.testzip() is None
        root=XML.fromstring(zipfile.read("xl/workbook.xml"))
        tabs=[node.get("name") for node in root.findall(".//{*}sheet")]
        ss=[]
        if "xl/sharedStrings.xml" in zipfile.namelist():
            ss=["".join(x.itertext()) for x in XML.fromstring(zipfile.read("xl/sharedStrings.xml"))]
        def parse(k):
            root=XML.fromstring(zipfile.read(f"xl/worksheets/sheet{k}.xml"))
            output=[]
            for row in root.findall(".//{*}sheetData/{*}row"):
                idx=int(row.attrib["r"])
                while len(output)<idx:output.append([])
                line=output[idx-1]
                for c in row.findall("{*}c"):
                    j=colnum(c.attrib["r"])
                    while len(line)<j:line.append(None)
                    typ=c.get("t","n")
                    value=c.findtext("{*}v")
                    assert c.find("{*}f") is None,"Formula u ćeliji "+c.attrib["r"]
                    if typ=="inlineStr":value="".join(a.text or "" for a in c.findall(".//{*}t"))
                    elif typ=="s":value=ss[int(value)]
                    elif typ=="n":value=float(value) if value is not None else None
                    elif typ!="str":raise ValueError("Nepoznata oznaka "+typ)
                    line[j-1]=value
            return output
        plots=[p for p in zipfile.namelist() if re.fullmatch(r"xl/charts/chart\d+.xml",p)]
        assert len(plots)==1
        fig=XML.fromstring(zipfile.read(plots[0]))
        types=[x.tag.split("}")[-1] for x in fig.find(".//{*}plotArea") if x.tag.endswith("Chart")]
        text=["".join(v.itertext()) for v in fig.findall(".//{*}title")]
        link=[n.text for n in fig.findall(".//{*}f")]
        series=[(n.findtext(".//{*}tx/{*}v"),[i.text for i in n.findall(".//{*}f")]) for n in fig.findall(".//{*}ser")]
        link_ok=(b"relationships/drawing" in zipfile.read("xl/worksheets/_rels/sheet2.xml.rels")
            and b"relationships/chart" in zipfile.read("xl/drawings/_rels/drawing1.xml.rels"))
        return parse(1),parse(2),{"listovi":tabs,"vrste":types,"naslovi":text,"veze":link,"serije":series,"povezan":link_ok}

class Match:
    def __init__(self,xlsx=False):
        self.xlsx=xlsx
        self.issues=[]
        self.cells=self.numeric=self.blanks=0
        self.diff=0.
        self.max_rel=0.
        self.loc="—"
    def test(self,yes,label):
        if not yes:self.issues.append(label)
    def rows(self,want,actual):
        self.test(len(want)==len(actual),f"Redovi {len(actual)}/{len(want)}")
        tol=TOL["xlsx" if self.xlsx else "csv"]
        for i,(r,c) in enumerate(zip(want,actual),1):
            self.test(len(c)==len(r) or (self.xlsx and len(c)<len(r) and all(u in ("",None) for u in r[len(c):])),
                      f"Dužina reda {i} · {len(c)}/{len(r)}")
            for j,(e,a) in enumerate(zip_longest(r,c),1):
                self.cells+=1
                ref=col(j)+str(i)
                if e in ("",None):
                    self.blanks+=1
                    if a not in ("",None):self.issues.append(f"{ref} · očekivano prazno · {a}")
                elif isinstance(e,(int,float)):
                    self.numeric+=1
                    try:
                        if self.xlsx and not isinstance(a,(int,float)):raise ValueError("tip")
                        x=float(a)
                        d=abs(e-x)
                        if d>self.diff:self.diff,self.loc=d,ref
                        if e:self.max_rel=max(self.max_rel,d/abs(e))
                        if not (math.isfinite(x) and d<=tol[0]+abs(e)*tol[1] and (e==0)==(x==0) and (e<0)==(x<0)):
                            raise ValueError("razlika")
                    except (ValueError,TypeError):
                        self.issues.append(f"{ref} · {a} umjesto broja {e}")
                elif a!=e:self.issues.append(f"{ref} · {str(a)[:120]} umjesto {str(e)[:120]}")
def parse(path,rec,lang):
    xlsx=path.suffix==".xlsx"
    p=Match(xlsx)
    c=Match(xlsx)
    graph={}
    try:
        if xlsx:
            data,sheet,graph=workbook(path)
            tab=label("Charts",lang)
            kind,raw,axis=chart_layout(rec,lang)
            c.rows(raw,sheet)
            c.test(graph["listovi"]==["results",tab],"Listovi")
            c.test(graph["povezan"],"Nije povezan")
            c.test(graph["vrste"]==[kind],"Vrsta")
            c.test(graph["naslovi"]==axis,"Ose "+str(graph["naslovi"])+" / "+str(axis))
            c.test(graph["veze"]==links(kind,raw,tab),"Rasponi")
            c.test(len(graph["serije"])==len(raw[0])-1,"Broj serija")
            if kind=="scatterChart":
                c.test(graph["serije"][0][0]==axis[0],"Oznaka serije")
                c.test(all(0<=v<=100 for v,w in sheet[1:]),"Procenti")
        else:
            with path.open("r",encoding="utf-8-sig",newline="") as f:
                data=list(csv.reader(f,delimiter="," if path.suffix==".csv" else "\t",strict=True))
        p.rows(list(source_rows(rec,lang)),data)
    except Exception as exc:
        p.issues.append(f"{type(exc).__name__} {exc}")
        if xlsx:c.issues.append(str(exc))
    return p,c,graph

def run():
    target="izvoz"
    (OUT/"provjere/izvoz.jsonl").unlink(missing_ok=True)
    output=[]
    graphs=[]
    cn=Counter()
    for lang,family,tag,file,record in listing():
        rec=read(record)
        m=rec["method"]
        code=m["id"]
        key=family+"-"+lang+"-"+tag
        ext=file.suffix[1:]
        p,c,graph=parse(file,rec,lang)
        proof=rel(file) if file.exists() else "inventar/izvozi.csv"
        freq=m.get("engine")=="frequency"
        chk="IZV-"+key+"-"+ext
        check(chk,code,"Ponovno čitanje "+ext.upper(),"Sve ćelije, redoslijed, revizija, metapodaci i brojevi",
              f"{p.cells} ćelija, {p.numeric} brojeva, {p.blanks} praznih, {len(p.issues)} razlika · {p.issues[:2]}",
              not p.issues,lang=lang,proof=proof,data=rel(record),scenario=family,group=target,kind="Čitanje izvoza")
        output.append([chk,lang,family,code,m.get("series"),m.get("distribution"),m["unit"],ext,len(rec["rows"]),p.cells,
           p.numeric,p.blanks,p.diff,p.max_rel,p.loc,len(p.issues),p.issues[:3],"FAIL" if p.issues else "PASS",rel(file),rel(record)])
        cn[ext]+=1
        if ext=="xlsx":
            ident="GRAF-"+key
            check(ident,code,"Grafikon, izvori i rasponi","Dvije kartice, serije, osi, sve tačke i numerički tipovi",
                 f'{graph.get("vrste")} · {c.cells} ćelija · {c.issues[:2]}',not c.issues,
                 lang=lang,scenario=family,proof=proof,data=rel(record),kind="OOXML graf",group=target)
            graphs.append([ident,lang,family,code,m.get("series"),m["unit"],graph.get("listovi"),graph.get("vrste"),
                graph.get("naslovi"),graph.get("serije"),graph.get("povezan"),c.cells,c.numeric,c.diff,c.max_rel,c.issues[:4],
                "FAIL" if c.issues else "PASS",rel(file)])
            if m.get("engine")=="comparison":
                check("OS-"+key,code,"Vertikalna osa i jedinica poređenja","Jedinica mjere ili jasna bezdimenzijska oznaka",
                     graph.get("naslovi","—"),len(graph.get("naslovi",[]))>1 or m["unit"]=="1",
                     lang=lang,scenario=family,proof=proof,data=rel(record),kind="Oznaka osi",group=target)
    write_table("inventar/izvozi.csv",["ID","Jezik","Proba","Metoda","Niz","Raspodjela","Jedinica zapisa","Format","Podatkovni redovi",
       "Ćelije","Brojevi","Prazno","Maks. aps.","Maks. rel.","Ćelija maks. aps.","Razlike","Prve tri","Status","Izvoz","Zapis"],output)
    write_table("inventar/grafikoni.csv",["ID","Jezik","Proba","Metoda","Niz","Jedinica zapisa","Listovi","Vrsta","Naslov i ose","Serije",
        "Povezan","Ćelije","Brojevi","Maks. aps.","Maks. rel.","Razlike","Status strukture","Izvoz"],graphs)
    print(cn)
    progress(9,f"Nezavisno čitanje {len(output)} fajlova i {len(graphs)} grafikona")
if __name__=="__main__":run()
