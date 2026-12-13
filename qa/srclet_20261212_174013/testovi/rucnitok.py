"""Potpuni primjer iz uputstva unesen preko tastature, 144 × 13 ćelija. Dva procesa."""
from gui import *
import gui,shutil,csv,math
from openpyxl import load_workbook
from odabir import configure
from izvoz import parse
from okvir import progress
name="QA Ručni "+LANG
path=APP/"projects"/name
lab="rucnitok_"+LANG
target=OUT/"izvozi"/lab
target.mkdir(exist_ok=True)
file="examples/methods/workflow.csv"
with (APP/file).open(encoding="utf8") as f:data=list(csv.reader(f))
hdr,*rr=data
def report(tag,action,want,got,ok,shot=ACTIONS,kind="GUI ručni tok"):
    check("RUC-"+LANG+"-"+tag,"Ručni tok",action,want,got,ok,proof=shot,
          data=file,kind=kind)
def check_result(proj,label):
    panel=proj.calculations
    i=next(i for i in range(panel.history.count()) if read(Path(panel.history.itemData(i)))["method"]["id"]==label)
    choose(panel.history,i)
    rec=panel.result
    same=read(Path(panel.history.currentData()))==rec
    shot=snap("rezultat-"+label,proj)
    report(label+"-tabela","Rezultati · "+label,"Tabela i datoteka imaju sve redove",
           [panel.table.rowCount(),same],same and panel.table.rowCount()==len(rec["rows"])==(1 if label=="weibull_normal" else 144),shot)
    dest=APP/(label+".xlsx")
    export(panel,dest,fmt="xlsx")
    shutil.copy2(dest,target/dest.name)
    p,c,_=parse(dest,rec,LANG)
    report(label+"-xlsx","Izvoz · "+label,"Sva polja, oznake, serije i brojevi",f"{p.cells} + {c.cells} polja, {p.numeric} + {c.numeric} brojeva. {p.issues[:2]} {c.issues[:2]}",
           not p.issues and not c.issues,target/dest.name,kind="Dodatni izvoz")
    return rec

def type_all(d):
    t=d.table
    for col in hdr[2:]:
        select(d.field,col)
        push(d,"Add column",pause=5)
    assert [t.horizontalHeaderItem(i).text() for i in range(t.columnCount())]==hdr
    for i in range(len(rr)-1):push(d,"Add row",pause=2)
    assert t.rowCount()==len(rr)
    click(t.viewport(),t.visualItemRect(t.item(0,0)).center())
    key(t,K.Key_Home,CTRL,delay=8)
    key(t,K.Key_F2,delay=10)
    for i,row in enumerate(rr):
        for j,val in enumerate(row):
            assert t.currentRow()==i and t.currentColumn()==j,(i,j,t.currentRow(),t.currentColumn())
            widget=gui.app.focusWidget()
            if not isinstance(widget,QLineEdit):
                key(t,K.Key_F2,delay=10)
                widget=gui.app.focusWidget()
            assert isinstance(widget,QLineEdit),widget
            QTest.keyClicks(widget,val,delay=1)
            QTest.keyClick(widget,K.Key_Tab if (i,j)!=(len(rr)-1,len(row)-1) else K.Key_Return)
            QTest.qWait(3)
            assert t.item(i,j).text()==val,(i,j,val,t.item(i,j).text())
        event("unesen red tastaturom",i+1,*row)
        if i in (0,11,12,71,142,143):snap(f"unos-{i+1:03d}",d)
    shot=snap("sve",d)
    report("unos","Ćelije s potvrdom tabulatorom i Enter na kraju",
           "144 × 13 ćelija",sum(len(r) for r in rr),len(rr)==144 and len(hdr)==13 and all(
               t.item(i,j).text()==v for i,row in enumerate(rr) for j,v in enumerate(row)),shot)
    push(d,"Save data")

def begin(main):
    set_language(main,LANG)
    w=new(name,{"weather_station":"Sintetička stanica Čćžšđ","weather_station_country":"BiH",
                "weather_station_latitude":"43.85","weather_station_longitude":"18.3",
                "weather_station_elevation":"500","project_description":"Sintetički podaci za QA"})
    modal(lambda:push(w,"Enter data manually"),type_all)
    p=visible("ProjectWindow",name)
    book=load_workbook(path/"data.xlsx",read_only=True)
    contents=list(book["data_input"].values)
    book.close()
    shot=snap("izbor",p)
    report("knjiga","Izvorni list data_input","Svih 1.872 brojeva iz izvornog primjera",len(contents)-2,
        len(contents)==146 and list(contents[1])==hdr and all(
            list(map(float,line))==list(map(float,row)) for line,row in zip(contents[2:],rr)),shot)
    for mid in ("fao56","mccabe2007","q24"):method(p.central_widget,mid)
    panel=calculate(p)
    records=[check_result(p,mid) for mid in ("fao56","mccabe2007","q24")]
    links=[read(path/"results"/b["input_result"])==a for a,b in zip(records,records[1:])]
    report("veze","Zapis mjesečnog niza","Obje veze u sačuvanom lancu",links,all(links) and panel.history.count()==3)
    dump("logovi/"+lab+"_otisci.json",{p.name:sha(p) for p in (path/"results").glob("*.json")})
    close_project(p)
    menu("Ctrl+Q")
def resume(main):
    orig=read("logovi/"+lab+"_otisci.json")
    report("ponovo","Ponovno pokretanje","Isti jezik i zapisi",read_language(),
           read_language()==LANG and all(sha(path/"results"/f)==h for f,h in orig.items()),snap("ponovo",main))
    p=open_project(name)
    page=p.central_widget
    choose(page.sources,next(i for i in range(page.sources.count()) if page.sources.itemText(i).startswith("Deficit")))
    select(page.series,"Deficit")
    method(page,"weibull_normal",add=False)
    configure(page,[(0,8),(1,10)],"normal",shot="postavke")
    click(page.add)
    calculate(p)
    rec=check_result(p,"weibull_normal")
    r=rec["rows"][0]
    report("sažetak","Nastavak za avgust, 10 godina","12 mjeseci avgusta, 80,0741468878 mm/mjesec",
       [r["value"],r["inputs"],r["month"]],r["inputs"]=={"n":12,"period":10} and r["month"]==8 and
       math.isclose(r["value"],80.07414688778664,abs_tol=1e-9,rel_tol=1e-10) and
       read(path/"results"/rec["input_result"])["method"]["id"]=="mccabe2007",
       "snimci/"+CASE+"/rezultat-weibull_normal.png")
    close_project(p)
    menu("Ctrl+Q")
    progress(10,"Ručni unos svih 144 mjeseca, nastavak "+LANG)
if __name__=="__main__":start(begin if sys.argv[1]=="prvi" else resume)
