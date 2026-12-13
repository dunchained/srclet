"""Dopunske grane pronađene poređenjem izvršenih naredbi i korisničkih poruka."""
from unos import *
from okvir import progress
import shutil
from odabir import configure

INPUT="podaci/ucestalost/pet.csv"
def record(tag,win,what,want,actual,ok,proof,**kw):
    check("DIJ-"+LANG+"-"+tag,win,what,want,actual,ok,kind="GUI dopuna poruka",proof=proof,**kw)

def scenario(main):
    menu("Ctrl+S")
    s=visible("SettingsWindow")
    c=catalog("Ctrl+B",main)
    search(c,"Tmax")
    origin=c.path
    old=read(origin)
    desc="Moja izmjena žđ · été"
    fill(c.fields["description"],desc,True)
    for n,code in enumerate(("ba","en","fr","ba",LANG)):
        bring(s)
        language(s,code)
        bring(c)
        fields=[c.fields[k].text() for k in ("name","description","symbol","unit")]
        goal=[tr(old["name"]),desc,"Tmax",old["unit"]]
        record("tmax-"+str(n),"Parametri","Nedovršena izmjena isporučenog parametra, živa promjena jezika",
               goal,fields,fields==goal,snap("tmax-"+str(n),c),lang=code)
    push(c,"Save changes")
    got=read(origin)
    record("tmax-disk","Parametri","Snimi nakon promjene jezika","Originalni ključ naziva uz novi opis",
           [got["name"],got["description"]],got["name"]==old["name"] and got["description"]==desc,
           dump("logovi/"+CASE+"_Tmax.json",got))
    push(c,"Close")
    c=catalog(w=main)
    begin(c,"others","QAARG","mm","QAQ","1")
    for tag,formula,key in (("malo","min(1)","Invalid arguments"),("puno","sqrt(1,2)","Invalid arguments"),
            ("beskonacno","1e309","Non-finite number."),("duboko","abs("*65+"1"+")"*65,"Formula is too deeply nested.")):
        fill(c.formula,formula,True)
        push(c,"Save changes")
        val=c.status.text()
        record(tag,"Katalog metoda","Pokušaj čuvanja · "+formula,"Bez upisa, poruka · "+tr(key),
            val, val.startswith(tr(key)) and "QAARG" not in files(),snap(tag,c))
    fill(c.formula,"1 + 2",True)
    a=saved(c,"QAARG")
    record("oporavak","Katalog metoda","Nakon greške snimi 1 + 2","Važeći izraz na disku",a["expression"],
           a["expression"]==["Add",1,2],snap("oporavak",c))
    controls={}
    for sym,text in (("QAOUT","r + 1"),("QAFLAT","0.4"),("QAREV","1 - r / (n + 1)"),("QAINC","r / (n + 1)")):
        begin(c,"frequency",sym,"mm","",text)
        select(c.dist,"normal")
        snap(sym,c)
        push(c,"Save changes")
        stored=files().get(sym)
        if stored:
            controls[sym]=stored[1]["id"]
            dump("projekti/"+CASE+"/_methods/"+sym+".json",stored[1])
    push(c,"Close")
    bring(main)
    p=project("QA pozicije",OUT/INPUT)
    page=p.central_widget
    if page.series.currentData()!="Deficit":select(page.series,"Deficit")
    ids=tree_items(page)
    shot=snap("izbor",p)
    for sym in ("QAOUT","QAFLAT","QAREV","QAINC"):
        available=controls.get(sym) in ids
        record("izbor-"+sym,"Odabir metoda","Normalna raspodjela · "+sym,
              "Rastuće i različite vjerovatnoće u [0,1]" if sym!="QAINC" else "Ponuđen pravilan izraz",
              ["upis "+str(sym in controls),"ponuđen "+str(available),page.message.text()],
              available==(sym=="QAINC"),shot,data=INPUT)
        if not available:continue
        tag=controls[sym]
        for period in (2,5):
            if page.sources.currentIndex()!=0:choose(page.sources,0)
            method(page,tag,add=False)
            configure(page,[(0,8),(1,period)],"normal")
            method(page,tag)
            panel=calculate(p)
            actual=panel.result["rows"][0]
            positions=actual["plotting_positions"]
            val=actual["value"]
            record("rezultat-"+sym+str(period),"Rezultati","Provjera smjera i različitosti rangova · "+sym+" T"+str(period),
                  "Za strogo silazne vrijednosti strogo rastuća vjerovatnoća prevazilaženja. Za T2 medijan, za T5 više.",
                  [positions,val,actual["outputs"]],
                  all(positions[j][1]<positions[j+1][1] for j in range(4)) and
                  (abs(val-30)<1e-10 if period==2 else val>30),snap("rezultat-"+sym+str(period),p),data=INPUT)
            tab(p.tabs,0)
    close_project(p)
    shutil.copytree(APP/"projects",OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(10,"Dodatne GUI poruke, parametar i prilagođeno rangiranje "+LANG)
if __name__=="__main__":start(scenario)
