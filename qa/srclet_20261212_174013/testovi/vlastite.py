"""Zadatak 7A–E. Novi projekti i metode nastaju isključivo interakcijom s Qt formama."""
from unos import *
from odabir import configure
from projekat import manual_fields
from okvir import progress,load
import math
import shutil

SPEC=[
 ("eto","QAET","mm","ET0","Kqa * Xqa",""),
 ("wb","QAWB","mm","Deficit","max(0, ET0 - PRCP)",""),
 ("hydro","QAHYD","L/s/ha","QAflux","10000 * D / (86400 * d)",""),
 ("wb","QASTATE","mm","Deficit","Bqa",""),
 ("others","QADOUBLE","mm","Dvos","2 * Sqa",""),
 ("frequency","QAFREQ","mm","","r / (n + 1)",""),
 ("others","QACOMP","mm/d","","sqrt(meanSquare)","comparison"),
 ("others","QAFAO","kPa","QAsat","es","fao"),
]
DATA=[[2023,12,20,35],[2024,1,40,30],[2024,2,30,90],[2024,3,10,0]]
R="QA Ručno"
I="QA Uvoz"
ROOTOUT=OUT/"projekti"/("vlastite_"+LANG)
EXP=OUT/"izvozi"/("vlastite_"+LANG)
EXP.mkdir(exist_ok=True,parents=True)
expected={"QAET":[40,80,60,20],"QAWB":[5,50,0,20],"QAHYD":[5/267.84,50/267.84,0,20/267.84],
    "q24":[5/267.84,50/267.84,0,20/267.84],"QASTATE":[0,45,0,0],"QADOUBLE":[10,0,60,20],"QACOPY":[30,60,45,15],
    "QAFREQ":[30],"QACOMP":[math.sqrt(2/3)]}
def ok(code,where,task,expect,actual,truth,shot=None,data="podaci/vlastite/unos.csv"):
    return check("OWN-"+LANG+"-"+code,where,task,expect,actual,truth,proof=shot or ACTIONS,data=data)

def equal(a,b):return len(a)==len(b) and all(x is not None and math.isclose(x,y,rel_tol=1e-11,abs_tol=1e-11) for x,y in zip(a,b))
def ident(sym):return files()[sym][1]["id"] if sym.startswith("QA") else sym

def build(main):
    if read_language()!=LANG:set_language(main,LANG)
    assert not list((APP/"projects").iterdir())
    menu("Ctrl+N")
    wizard=visible("ProjectImport")
    fill(wizard.name,R)
    fill(wizard.metadata["weather_station"],"Čapljina · sintetika bez mjerenja")
    snap("prazan-projekt",wizard)
    for key,sym,title,desc,unit,val in [
            ("Ctrl+B","Xqa","Mjerna visina Ž · čćžšđ","Sintetički mjesečni ulaz · été","mm",None),
            ("Ctrl+R","Kqa","Koeficijent Č · šđ","Bezdimenzijski množitelj · été","1",2)]:
        c=catalog(key,main)
        parameter(c,sym,title,desc,unit,val)
        shot=snap("unos-"+sym,c)
        d=saved(c,sym,"parameters")
        ok("unesi-"+sym,"Parametri","Nova definicija i zapis",f"{sym}, {title}, {unit}, {desc}",d,
           all(d[k]==v for k,v in [("name",title),("symbol",sym),("unit",unit),("description",desc)]) and
           (val is None or float(d["value"])==val),shot)
        push(c,"Close")
    c=catalog(w=main)
    definitions={}
    for group,sym,unit,output,formula,prep in SPEC:
        begin(c,group,sym,unit,output,formula,prep)
        if sym=="QAET":
            coefficient(c,"Kqa")
            coefficient(c,"Kqa")
            ok("preuzmi","Katalog metoda","Dvostruki izbor Kqa","Jednom Kqa = 2",
               [c.params.table.rowCount(),c.params.table.item(0,1).text()],
               c.params.table.rowCount()==1 and float(c.params.table.item(0,1).text())==2,snap("ETKqa",c))
        if sym=="QASTATE":
            row(c,2,"Sqa",10)
            snap("Sqa10",c)
            step(c,"Aqa","Sqa + PRCP",True,shot="Aqa")
            step(c,"Bqa","max(0, ET0 - Aqa)",False,shot="Bqa")
            step(c,"Sqa","max(0, Aqa - ET0)",True,shot="Sqa")
        if sym=="QAFREQ":select(c.dist,"normal")
        if sym=="QAFAO":
            for name in ("wind_height","as","bs"):coefficient(c,name)
            snap("priprema-fao",c)
        tab(c.tabs,0)
        shot=snap("unos-"+sym,c)
        a=saved(c,sym)
        definitions[sym]=a
        ok("unesi-"+sym,"Katalog metoda","Sačuvana definicija "+sym,
            [sym,group,unit,formula,output,prep],[a["id"],a["group"],a["unit"],a["latex"],a["output"],a.get("engine",a.get("prepare"))],
            a["group"]==group and a["unit"]==unit and a["latex"]==formula and a["output"]==(output or None) and
            a["symbol"]==sym and a["source"].endswith("čćžšđ, été") and (not prep or prep in (a.get("prepare"),a.get("engine"))),shot)
        tab(c.tabs,3)
        snap("ulaz-"+sym,c)
        tab(c.tabs,0)
    select(c.filter,"eto")
    search(c,"QAET")
    orig=files()["QAET"][0]
    before=sha(orig)
    push(c,"Duplicate method")
    populate(c,{"symbol":"QACOPY","name":"QA kopija · 1,5"})
    tab(c.tabs,1)
    cell(c.params.table,0,1,"1,5")
    shot=snap("kopija",c)
    a=saved(c,"QACOPY")
    ok("kopija","Katalog metoda","Kopija sa lokalnim Kqa","1,5 u kopiji, 2 u originalu, novi ID",
        a["parameters"],a["parameters"]["Kqa"]==1.5 and a["id"]!=orig.stem and sha(orig)==before,shot)
    definitions["QACOPY"]=a
    dump("logovi/"+CASE+"_definicije.json",definitions)
    push(c,"Close")
    bring(wizard)
    click(wizard.next)
    def enter(d):
        manual_fields(d,["Xqa","PRCP"],DATA)
        snap("rucno",d)
        push(d,"Save data")
    modal(lambda:push(wizard,"Enter data manually"),enter)
    return visible("ProjectWindow",R)

def original(p):
    tab(p.tabs,0)
    page=p.central_widget
    choose(page.sources,0)
    assert page.queue.count()==0
    return page

def history(panel,selected):
    idx=panel.history.findData(str(selected))
    assert idx>=0,selected
    if idx!=panel.history.currentIndex():choose(panel.history,idx)

def chain(p,tag,seq,*,answers=None,config=None,output=False,source=None):
    page=original(p)
    if source:
        choose(page.sources,page.sources.findData(str(source)))
    for sym in seq:
        code=ident(sym)
        if code not in tree_items(page):
            ok(tag+"-dostupna-"+sym,"Odabir metoda","Metoda "+sym+" ponuđena","Ponuđena",
               [list(tree_items(page)),page.message.text()],False,snap("nedostaje-"+tag,p))
            return {}
        if config and sym in config:
            method(page,code,add=False)
            configure(page,**config[sym],shot="param-"+tag)
            click(page.add)
        else:method(page,code)
    shot=snap("plan-"+tag,p)
    dest=p.calculations.project
    was=set((dest/"results").glob("*.json"))
    panel=calculate(p)
    savedrows={r["method"]["id"]:(i,r) for i in set((dest/"results").glob("*.json"))-was if (r:=read(i))}
    passed=len(savedrows)==len(seq)
    prev=source.name if source else ""
    results={}
    for sym in seq:
        s=ident(sym)
        file,record=savedrows[s]
        history(panel,file)
        passed=passed and record["input_result"]==prev and panel.result["formula_revision"]==record["formula_revision"]
        prev=file.name
        results[sym]=file
        actual=[r["value"] for r in record["rows"]]
        target=(answers or {}).get(sym,expected.get(sym))
        hit=snap("rezultat-"+tag+"-"+sym,p)
        if target is not None:
            ok(tag+"-"+sym,sym,"GUI i results/*.json · "+tag,target,actual,equal(actual,target),hit,tag)
        if sym=="QASTATE":
            a=[r["outputs"].get("Aqa") for r in record["rows"]]
            b=[r["outputs"].get("Sqa") for r in record["rows"]]
            ok(tag+"-stanje",sym,"Objavljivanje i prenos decembar–januar",
              "Aqa [45,35,90,30], Sqa [5,0,30,10], Bqa samo glavni rezultat",[a,b],
              a==[45,35,90,30] and b==[5,0,30,10] and all("Bqa" not in r["outputs"] for r in record["rows"]),hit,tag)
        if sym=="QAFREQ":
            pairs=record["rows"][0]["plotting_positions"]
            ok(tag+"-rang",sym,"Silazni rangovi za pet augusta","50 do 10 i 1/6 do 5/6",pairs,
               [a for a,b in pairs]==[50,40,30,20,10] and equal([b for a,b in pairs],[i/6 for i in range(1,6)]),hit,"podaci/ucestalost/pet.csv")
        if output:
            for fmt in ("xlsx","csv","tsv","txt"):
                path=EXP/(tag+"-"+sym+"."+fmt)
                export(panel,APP/path.name,fmt=fmt)
                shutil.copyfile(APP/path.name,path)
        line("logovi/"+CASE+"_lanac.jsonl",[tag,sym,str(file.relative_to(APP/"projects")),list(seq),hit,output])
    ok(tag+"-lanac","Sačuvani rezultati","Broj novih zapisa, revizije pri izboru i prethodne veze",
       list(seq),[r["method"]["symbol"] for _,r in savedrows.values()],passed,shot,tag)
    return results

def primary(main):
    p=build(main)
    chain(p,"rucno",["QAET","QAWB","q24","QAHYD"],output=True)
    chain(p,"stanje",["QAET","QASTATE","QADOUBLE"],output=True)
    chain(p,"ponavljanje",["QAET","QASTATE","QADOUBLE"])
    chain(p,"kopija",["QACOPY"])
    close_project(p)
    suite(main)
def suite(main):
    p=project(I,OUT/"podaci/vlastite/unos.csv",{"weather_station":"QA planina · čćžšđ"},shot="uvoz")
    from uvoz import saved as bookrows
    a,b=[bookrows(APP/"projects"/name) for name in (R,I)]
    ok("manual-uvoz","Novi projekat","Ručni unos i uvoz","Ista četiri reda i kolone",b,a==b and len(a)==4)
    chain(p,"uvoz",["QAET","QAWB","q24","QAHYD"],output=True)
    chain(p,"uvozstanje",["QAET","QASTATE","QADOUBLE"])
    chain(p,"promjena",["QAET"],config={"QAET":{"updates":[(0,1.25)]}},answers={"QAET":[25,50,37.5,12.5]})
    chain(p,"poslije-promjene",["QAET"])
    close_project(p)
    p=open_project(R)
    chain(p,"drugi",["QAET"])
    close_project(p)
    for name in ("obrnuti","bez_januara","poznati","konflikt"):
        p=project("QA "+name,OUT/f"podaci/vlastite/{name}.csv")
        if name=="obrnuti":
            xx=p.calculations.rows
            want=[2*r["Xqa"] for r in xx]
            run=chain(p,name,["QAET","QASTATE","QADOUBLE"],answers={"QAET":want,"QADOUBLE":[20,60,0,10]})
            dates=[(r["year"],r["month"],r["value"]) for r in read(run["QADOUBLE"])["rows"]]
            ok("obrnuti-datumi","Sačuvani rezultati","Ponovno uparivanje po godini i mjesecu",
               "10, 0, 60, 20 u hronološkom redoslijedu",dates,sorted(dates)==[(2023,12,10),(2024,1,0),(2024,2,60),(2024,3,20)],
               snap("obrnuti-po-datumu",p),"podaci/vlastite/obrnuti.csv")
        elif name=="bez_januara":
            pg=original(p)
            method(pg,ident("QAET"))
            items=tree_items(pg)
            shot=snap("praznina",p)
            ok("prekid","Odabir metoda","Nedostaje januar","Nema QASTATE",list(items),
                 ident("QASTATE") not in items and ident("QAWB") in items,shot,"podaci/vlastite/bez_januara.csv")
            ok("prekid-razlog","Odabir metoda","Objašnjenje prekida","Korisnik vidi uzrok za QASTATE",
               pg.message.text() or "Nema poruke",bool(pg.message.text()) and "2024" in pg.message.text(),shot,"podaci/vlastite/bez_januara.csv")
        else:
            chain(p,name+"-direktno",["q24"],answers={"q24":([111*10000/(86400*d) for d in (31,31,29,31)]
                    if name=="konflikt" else expected["q24"])})
            chain(p,name+"-ET",["QAWB","q24"],answers={"QAWB":[964,969,909,999],"q24":[v/8.64/d for v,d in
                zip([964,969,909,999],[31,31,29,31])]} if name=="konflikt" else None)
            chain(p,name+"-lanac",["QAET","QAWB","q24"])
            if name=="konflikt":
                pg=original(p)
                method(pg,ident("QAET"))
                method(pg,ident("QAWB"))
                ok("sudar","Odabir metoda","Različiti parovi za ET0 i Deficit","Jasna prednost izvedene kolone nad uvezenom",
                   [pg.inputs.text(),pg.message.text()],bool(pg.message.text()),snap("sudar",p),"podaci/vlastite/konflikt.csv")
        close_project(p)
    for name,path,args in [("QAFREQ","ucestalost/pet.csv",{"QAFREQ":{"updates":[(0,8),(1,2)],"distribution":"normal"}}),
                         ("QACOMP","kontrola/parovi.csv",None),("QAFAO","kontrola/bangkok.csv",None)]:
        p=project("QA "+name,OUT/"podaci"/path)
        files_run=chain(p,name,[name],config=args,output=True)
        if name=="QAFAO" and name in files_run:
            rec=read(files_run[name])
            a=[r["value"] for r in rec["rows"]]
            expect=sum(.6108*math.exp(17.27*t/(237.3+t)) for t in (34.8,25.6))/2
            ok("fao-es",name,"Priprema FAO-56, pritisak zasićenja u aprilu",[None,expect],a,a[0] is None and equal(a[1:],[expect]),
               snap("fao-es",p),"podaci/"+path)
        close_project(p)
    c=catalog("Ctrl+R",main)
    search(c,"Kqa")
    fill(c.fields["value"],"3")
    edited=saved(c,"Kqa","parameters")
    ok("parametar-promjena","Promjenjivi parametri","Promjena kataloga na 3","Postojeća metoda koristi preuzetu kopiju 2",
        [edited["value"],files()["QAET"][1]["parameters"]],float(edited["value"])==3 and files()["QAET"][1]["parameters"]["Kqa"]==2,
        snap("Kqa3",c))
    push(c,"Close")
    p=open_project(I)
    chain(p,"parametar-nezavisno",["QAET"])
    close_project(p)
    c=catalog(w=main)
    search(c,"QASTATE")
    step(c,index=2,publish=False,shot="bez-objave")
    saved(c,"QASTATE")
    push(c,"Close")
    p=open_project(I)
    pg=original(p)
    method(pg,ident("QAET"))
    method(pg,ident("QASTATE"))
    shot=snap("iskljuceno",p)
    panel=calculate(p)
    ok("iskljuci","Odabir metoda","Isključena objava Sqa","Sqa nije dostupna idućem izrazu ni u zapisima",
       [r.get("outputs") for r in panel.result["rows"]],all("Sqa" not in r.get("outputs",{}) for r in panel.result["rows"])
       and ident("QADOUBLE") not in tree_items(pg),shot)
    close_project(p)
    c=catalog(w=main)
    search(c,"QASTATE")
    step(c,index=2,publish=True)
    saved(c,"QASTATE")
    search(c,"QAET")
    tab(c.tabs,1)
    cell(c.params.table,0,1,"2,5")
    saved(c,"QAET")
    snap("novi-koeficijent",c)
    push(c,"Close")
    for i,name in enumerate((R,I)):
        p=open_project(name)
        chain(p,"metoda-nova-"+str(i),["QAET"],answers={"QAET":[50,100,75,25]})
        close_project(p)
    c=catalog(w=main)
    search(c,"QAET")
    fill(c.formula,"Kqa * Xqa + 1")
    saved(c,"QAET")
    snap("nova-formula",c)
    push(c,"Close")
    frozen={str(x.relative_to(APP/"projects")):sha(x) for x in (APP/"projects").glob("*/results/*.json")}
    dump("logovi/"+CASE+"_prije.json",{"stari":frozen,"metode":{s:d for s,(p,d) in files().items() if s.startswith("QA")}})
    progress(7,"Definicije i prvi proračuni "+LANG)

def again(main):
    old=read("logovi/vlastite_"+LANG+"_prije.json")
    assert read_language()==LANG
    for key,sym in (("Ctrl+B","Xqa"),("Ctrl+R","Kqa")):
        c=catalog(key,main)
        search(c,sym)
        observed={k:v.text() for k,v in c.fields.items()}
        ok("restart-"+sym,"Parametri","Ponovno otvaranje "+sym,"Dijakritika i vrijednost",observed,
           "·" in observed["name"] and "été" in observed["description"] and (sym!="Kqa" or observed["value"]=="3"),snap("ponovo-"+sym,c))
        push(c,"Close")
    c=catalog(w=main)
    for sym,a in old["metode"].items():
        search(c,sym)
        tab(c.tabs,0)
        stored=files()[sym][1]
        ok("restart-"+sym,"Katalog metoda","Disk, formula i opis nakon restarta "+sym,"Isti ID i sačuvana verzija",
           [stored["id"],c.formula.text(),c.fields["source"].text(),stored["parameters"]],
           a==stored and c.formula.text()==a["latex"] and c.fields["source"].text()==a["source"] and
           c.fields["name"].text()==a["name"],snap("ponovo-"+sym,c))
    push(c,"Close")
    p=open_project(R)
    prev={s:APP/"projects"/n for line_ in load("logovi/vlastite_"+LANG+"_lanac.jsonl").splitlines()
          for tag,s,n,*rest in [json.loads(line_)] if tag=="rucno"}
    tab(p.tabs,1)
    history(p.calculations,prev["QAET"])
    r=p.calculations.result
    ok("restart-stari","Sačuvani rezultati","Stara verzija QAET poslije ponovnog pokretanja",
       "Kqa 2, izvorna formula i četiri izvorne vrijednosti",[r["method"]["latex"],[i["value"] for i in r["rows"]]],
       r["method"]["parameters"]["Kqa"]==2 and r["method"]["latex"]=="Kqa * Xqa" and
       [i["value"] for i in r["rows"]]==expected["QAET"],snap("stara-verzija",p))
    chain(p,"stariET",["QAWB","q24"],source=prev["QAET"],output=True)
    chain(p,"stariWB",["QAHYD"],source=prev["QAWB"])
    files_new=chain(p,"poslije-restarta",["QAET","QAWB","QAHYD"],answers={"QAET":[51,101,76,26],"QAWB":[16,71,0,26],
           "QAHYD":[16/267.84,71/267.84,0,26/267.84]},output=True)
    recent=read(files_new["QAET"])
    ok("revizija","Sačuvani rezultati","Nova formula i sačuvana stara revizija",
        "Isti ID, nova revizija, bez izmjena nijednog starog zapisa",len(old["stari"]),
        recent["formula_revision"]!=r["formula_revision"] and recent["method"]["id"]==r["method"]["id"] and
        all(sha(APP/"projects"/p)==h for p,h in old["stari"].items()))
    chain(p,"kopija-restart",["QACOPY"])
    close_project(p)
    p=open_project(I)
    chain(p,"drugi-restart",["QAET"],answers={"QAET":[51,101,76,26]})
    close_project(p)
    progress(7,"Ponovno pokretanje, nastavak, čuvanje starih revizija "+LANG)
if __name__=="__main__":start(primary if sys.argv[1]=="prvi" else again)
