"""Stvarni prozori, klikovi i tipke. Mjeri vrijeme radnje sa Qt obradom, bez snimanja slike u intervalu."""
import time
start_time=time.perf_counter()
from gui import *
import gui,shutil,zipfile,csv,math,os
from okvir import write_table,progress
from collections import Counter
from calendar import monthrange
LAT=OUT/"logovi"/(CASE+"_vrijeme.csv")
EXP=OUT/"izvozi"/CASE
EXP.mkdir(exist_ok=True)
metrics=[]
headers=["Ciklus","Jezik","Projekat","Radnja","Sekunde","Najduži razmak Qt ms","RSS MiB","Vršni RSS MiB","Prozori","Vidljivi"]
def memory():
    k={}
    for l in Path("/proc/self/status").read_text().splitlines():
        if l.startswith(("VmRSS:","VmHWM:")):k[l.split(":")[0]]=round(int(l.split()[1])/1024,2)
    return k.get("VmRSS"),k.get("VmHWM")
def tick():
    global peak,last
    n=time.perf_counter()
    peak=max(peak,n-last)
    last=n
def watch(fn,action="",i=0,name="—"):
    global last,peak
    peak=0.
    then=last=time.perf_counter()
    result=fn()
    gui.app.processEvents()
    tick()
    elapsed=last-then
    metric(i,name,action,elapsed,peak*1000)
    return result
def metric(i,name,what,span,gap):
    wins=gui.app.topLevelWidgets()
    metrics.append([i,read_language(),name,what,round(span,6),round(gap,3) if gap is not None else "",*memory(),
                    len(wins),sum(w.isVisible() for w in wins)])
    write_table(LAT,headers,metrics)
    print(metrics[-1],flush=True)
def expected(file):
    with (OUT/file).open(encoding="utf8") as fp:
        return [float(r["Deficit"])/(8.64*monthrange(int(r["Year"]),int(r["Month"]))[1]) for r in csv.DictReader(fp)]
def make(name,file):
    p=project(name,OUT/file,meta={"weather_station":name})
    close_project(p)
def loop(main):
    examples={"QA A":"podaci/kontrola/hidro.csv","QA B":"podaci/ucestalost/pet.csv"}
    for name,src in examples.items():make(name,src)
    counter=Counter()
    langs=("en","fr","ba")
    for i in range(1,25):
        name="QA A" if i%2 else "QA B"
        lang=langs[(i-1)%3]
        fmt=("xlsx","csv","tsv","txt")[(i-1)%4]
        path=APP/(f"ciklus-{i:02}."+fmt)
        want=expected(examples[name])
        counter[name]+=1
        watch(lambda:set_language(main,lang),"jezik",i,name)
        p=watch(lambda:open_project(name),"otvaranje",i,name)
        pg=p.central_widget
        panel=p.calculations
        watch(lambda:choose(pg.first,1),"sužavanje",i,name)
        watch(lambda:choose(pg.first,0),"osvježavanje",i,name)
        watch(lambda:method(pg,"q24",double=i%3==0),"izbor",i,name)
        watch(lambda:calculate(p),"račun i snimanje",i,name)
        rec=panel.result
        actual=[r["value"] for r in rec["rows"]]
        saved=Path(panel.history.currentData())
        status=watch(lambda:export(panel,path,fmt=fmt),"izvoz "+fmt,i,name)
        correct=(len(want)==len(actual) and all(math.isclose(x,y,abs_tol=1e-11,rel_tol=1e-11) for x,y in zip(want,actual))
                 and rec["station"]==name and read_language()==lang and rec==read(saved)
                 and panel.history.count()==counter[name] and str(path)==status and path.is_file()
                 and zipfile.is_zipfile(path)==(fmt=="xlsx"))
        if path.is_file():shutil.copyfile(path,EXP/path.name)
        line("logovi/"+CASE+"_lanac.jsonl",[i,lang,name,fmt,saved.name])
        if i%4==0 or not correct:snap("ciklus-"+str(i),p)
        watch(lambda:close_project(p),"zatvaranje",i,name)
        check("CIK-"+str(i).zfill(2),"Ciklus","Promijeni jezik, otvori "+name+", q24, izvezi i zatvori",
            [lang,want,fmt,counter[name]],[read_language(),actual,fmt,panel.history.count()],
            correct and not p.isVisible(),lang=lang,data=examples[name],proof=rel(EXP/path.name),kind="GUI stres")
    for name in examples:
        p=open_project(name)
        check("CIK-"+name[-1],"Ciklus","Posteriorni broj rezultata "+name,12,p.calculations.history.count(),
              p.calculations.history.count()==12,proof=snap("kraj-"+name[-1],p),kind="GUI stres",data=examples[name])
        close_project(p)
    metric(25,"—","nakon ciklusa",0,None)
    for i in range(6):
        def do():
            menu("Ctrl+T")
            c=visible("MethodCatalog")
            n=c.list.count()
            push(c,"Close")
            return n
        n=watch(do,"katalog",i+1)
        check("CIK-KAT-"+str(i+1),"Katalog metoda","Ponovno otvaranje i zatvaranje",28,n,n==28,
              proof=rel(LAT),kind="GUI stres")
    keep()
def keep():
    dest=OUT/"projekti"/CASE
    if dest.exists():shutil.rmtree(dest)
    shutil.copytree(APP/"projects",dest)
def long_series(main):
    name="QA Stoljeće"
    src="podaci/klima/stoljece.csv"
    w=new(name,{"weather_station":name})
    watch(lambda:preview(w,OUT/src),"uvoz pregleda",1,name)
    def go():
        click(w.save,pause=0)
        return visible("ProjectWindow",name,timeout=60)
    p=watch(go,"čuvanje i otvaranje",1,name)
    snap("pocetak",p)
    close_project(p)
    p=watch(lambda:open_project(name),"ponovno otvaranje",1,name)
    pg=p.central_widget
    panel=p.calculations
    # Svi naredni koraci ulaze u stvarne Qt petlje. Jezik i period se zaista mijenjaju.
    def partial():
        click(pg.first,QPoint(pg.first.width()-9,pg.first.height()//2))
        wait(pg.first.view().isVisible)
        key(pg.first.view(),K.Key_Home)
        key(pg.first.view(),K.Key_Down)
        key(pg.first.view(),K.Key_Return)
    watch(partial,"sužavanje",1,name)
    watch(lambda:choose(pg.first,0),"osvježavanje",1,name)
    for ident in ("fao56","mccabe2007","q24"):
        watch(lambda:method(pg,ident),"izbor "+ident,1,name)
    snap("izbor",p)
    watch(lambda:calculate(p),"račun i snimanje",1,name)
    count=panel.table.rowCount()
    key(panel.table,K.Key_End,CTRL)
    shot=snap("kraj",p)
    check("DUG-redovi","100 godina","FAO → McCabe → q24","3 × 1200 mjeseci od 1925-01 do 2024-12",
         [count,panel.result["input_period"],panel.history.count()],
         count==1200 and panel.result["input_period"]==["1925-01","2024-12"] and panel.history.count()==3 and
         all(len(read(f)["rows"])==1200 for f in (panel.project/"results").glob("*.json")),
         data=src,kind="GUI stres",proof=shot)
    for fmt in ("csv","xlsx"):
        dest=APP/("stoljece."+fmt)
        status=watch(lambda:export(panel,dest,fmt=fmt),"izvoz "+fmt,1,name)
        if dest.is_file():shutil.copyfile(dest,EXP/dest.name)
        check("DUG-"+fmt,"100 godina","Izvoz q24 "+fmt,"Čitljiv format i potvrđeno odredište",
            [dest.stat().st_size if dest.exists() else 0,status],dest.is_file() and str(dest)==status and
            zipfile.is_zipfile(dest)==(fmt=="xlsx"),proof=rel(EXP/dest.name),data=src,kind="GUI stres")
    watch(lambda:close_project(p),"zatvaranje",1,name)
    keep()
def scenario(main):
    global peak,last
    metric(0,"—","pokretanje GUI",time.perf_counter()-start_time,None)
    peak=0.
    last=time.perf_counter()
    timer=QTimer()
    timer.timeout.connect(tick)
    timer.start(20)
    if sys.argv[1]=="ciklusi":loop(main)
    else:long_series(main)
    timer.stop()
    progress(9,"Mjerenje u stvarnom interfejsu "+CASE)
if __name__=="__main__":start(scenario)
