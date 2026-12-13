"""Promjena jezika uz otvorena polja, katalog, formulu, odabrani rezultat i historiju."""
import gui
from gui import *
from okvir import progress
from widgets.formula_editor import FormulaEditor
from PyQt6.QtTest import QSignalSpy
from mortys.language_morty import events
import math
import shutil
from projekat import manual_fields

langs=("ba","en","fr","ba")
def test(key,win,task,expected,actual,ok,shot=None,lang=None):
    check("LIVE-"+LANG+"-"+key,win,task,expected,actual,ok,kind="GUI jezik",proof=shot or ACTIONS,lang=lang or read_language())

def live(main):
    menu("Ctrl+S")
    s=visible("SettingsWindow")
    bring(main)
    menu("Ctrl+N")
    w=visible("ProjectImport")
    fill(w.name,"Žetva été Č")
    fill(w.metadata["weather_station"],"Vrelo Île")
    click(w.next)
    preview(w,OUT/"podaci/greske/rucno.csv")
    for i,keyname in enumerate(("Year","Month","Deficit")):
        w.table.scrollTo(w.table.model().index(0,i))
        select(w.table.cellWidget(0,i),keyname)
    signals=QSignalSpy(events.changed)
    for n,lc in enumerate(langs):
        old=read_language()
        count=len(signals)
        language(w,lc)
        mapping=[w.table.cellWidget(0,i).currentData() for i in range(4)]
        shot=snap("uvoz-"+str(n),w)
        actual=(w.name.text(),w.metadata["weather_station"].text(),mapping,len(signals)-count)
        test("wizard-"+str(n),"Novi projekat","Promjena jezika tokom uvoza",
             "Jedan događaj po promjeni, naziv i mapiranje ostaju",actual,
             actual==("Žetva été Č","Vrelo Île",["Year","Month","Deficit",None],int(lc!=old)),shot)
    click(w.back)
    fill(w.name,"")
    click(w.next)
    first=w.error.text()
    language(w,"fr")
    test("zastala-poruka","Novi projekat","Promjena na FR uz poruku","Lokalizovana poruka o nazivu",
         w.error.text(),w.error.text()==tr("Invalid project name."),snap("poruka-fr",w))
    push(w,"Cancel")
    bring(main)
    menu("Ctrl+B")
    c=visible("ParameterCatalog")
    push(c,"New parameter")
    for k,v in (("name","Četiri étés"),("description","Débit · đak"),("symbol","QAproba"),("unit","m²")):fill(c.fields[k],v)
    for n,lang in enumerate(langs):
        bring(s)
        language(s,lang)
        bring(c)
        values=[c.fields[k].text() for k in ("name","description","symbol","unit")]
        test("param-"+str(n),"Parametri","Nesačuvan unos i jezik","Svi uneseni podaci sačuvani",values,
             values==["Četiri étés","Débit · đak","QAproba","m²"],snap("parametri-"+str(n),c))
    push(c,"Close")
    bring(main)
    menu("Ctrl+T")
    c=visible("MethodCatalog")
    for n,lang in enumerate(langs):
        bring(s)
        language(s,lang)
        bring(c)
        test("katalog-"+str(n),"Katalog metoda","Jezik i izabrana metoda","q24 odabran i preveden",
              c.fields["name"].text(),c.fields["name"].text()==tr("Irrigation hydromodule") and c.fields["symbol"].text()=="q24",
              snap("katalog-"+str(n),c))
    def formula(f):
        wait(lambda:f.ready and js(f.web,"field.value.length>0"),"editor",12)
        orig=js(f.web,"field.value")
        for sym,v in [("D",34),("d",31)]:
            i=next(i for i in range(f.values.rowCount()) if f.values.item(i,0).text()==sym)
            cell(f.values,i,1,v)
        push(f,"Test formula")
        wait(lambda:f.status.text(),"rezultat formule")
        for n,lang in enumerate(langs):
            language(f,lang)
            lat=js(f.web,"field.value")
            shot=snap("formula-"+str(n),f,settle=220)
            status=f.status.text()
            test("matematika-"+str(n),"Editor formule","Jezik s probnim rezultatom","Isti razlomak, rezultat i prijevod",
                 [lat,status],lat==orig and f.last_value is not None and abs(f.last_value-34*10000/(86400*31))<1e-12
                 and status.startswith(tr("Result")),shot)
            select(f.symbol,"Tmax")
            text=f.symbol.currentText()
            test("simbol-"+str(n),"Editor formule","Opis simbola Tmax uživo",tr("Maximum temperature"),text,
                 tr("Maximum temperature") in text,snap("simbol-"+str(n),f))
        push(f,"Cancel")
    modal(lambda:push(c,"Edit formula…"),formula,FormulaEditor)
    push(c,"Close")
    bring(main)
    menu("Ctrl+O")
    op=visible("OpenProjectWindow")
    for n,lang in enumerate(langs):
        bring(s)
        language(s,lang)
        bring(op)
        test("lista-"+str(n),"Postojeći projekat","Naslov otvorenog prozora","Jezik prati izbor",
             op.windowTitle(),op.windowTitle().rstrip(".")==tr("Open existing project").rstrip("."),snap("lista-"+str(n),op))
    click(op.buttonCancel)
    bring(main)
    menu("Ctrl+A")
    about=visible("AboutWindow")
    tab(about.tabovi.tabs,1)
    for n,lang in enumerate(langs):
        bring(s)
        language(s,lang)
        bring(about)
        test("about-"+str(n),"O programu","Promjena jezika sa odabranom karticom","Ista kartica i preveden naziv",
            about.tabovi.tabs.tabText(1),about.tabovi.tabs.currentIndex()==1 and about.tabovi.tabs.tabText(1)==tr("Development"),
            snap("about-"+str(n),about))
    if not close_x(about):shortcut(about,"Alt+F4")
    bring(main)
    proj=project("QA Rezultat",APP/"examples/methods/workflow.csv")
    page=proj.central_widget
    method(page,"fao56")
    method(page,"mccabe2007")
    panel=calculate(proj)
    method_id=panel.result["method"]["id"]
    idx=next(i for i in range(panel.history.count()) if read(Path(panel.history.itemData(i)))["method"]["id"]=="fao56")
    choose(panel.history,idx)
    previous=panel.history.currentData()
    before=sha(Path(previous))
    for n,lang in enumerate(langs):
        language(panel,lang)
        shot=snap("rezultati-"+str(n),proj)
        status=panel.history.currentText()
        test("rezultat-"+str(n),"Sačuvani rezultati","Živa promjena sa odabranim rezultatom",
             "Isti identifikator, vrijednost i datoteka",status,panel.history.currentData()==previous and
             sha(Path(previous))==before and panel.result["method"]["id"]=="fao56",shot)
    tab(proj.tabs,0)
    choose(page.sources,0)
    method(page,"thor_printed")
    method(page,"alley")
    method(page,"q24")
    panel=calculate(proj)
    for n,lang in enumerate(langs):
        language(panel,lang)
        nums=[panel.history.itemText(i) for i in range(panel.history.count())]
        stored=[read(Path(panel.history.itemData(i)))["method"]["name"] for i in range(panel.history.count())]
        test("history-"+str(n),"Historija","Svi nazivi ranijih izvršenja ažurirani","Prevedeni nazivi kada prijevod postoji",
             nums,all(tr(name) in displayed for name,displayed in zip(stored,nums)),snap("historija-"+str(n),proj))
    tab(proj.tabs,0)
    choose(page.sources,0)
    method(page,"fao56")
    before=page.queue.item(0).text()
    for n,lang in enumerate(langs):
        bring(s)
        language(s,lang)
        bring(proj)
        test("plan-"+str(n),"Odabir metoda","Jezik uz započeti lanac","Jedan korak i dostupni bilansi",
             page.queue.count(),page.queue.count()==1 and "mccabe2007" in tree_items(page),snap("plan-"+str(n),proj))
    close_project(proj)
    push(s,"Close")
    progress(6,"Promjene jezika na otvorenim prozorima")

def numbers(main):
    name="Decimale "+LANG
    w=new(name)
    def content(d):
        manual_fields(d,["Deficit"],[[2024,1,"1234.25"],[2024,3,"1234,25"],[2024,5,"0.000000013"],[2024,7,"0"]])
        snap("brojevi",d)
        push(d,"Save data")
    modal(lambda:push(w,"Enter data manually"),content)
    proj=visible("ProjectWindow",name)
    method(proj.central_widget,"q24")
    panel=calculate(proj)
    sequence=[r["value"] for r in panel.result["rows"]]
    displayed=[panel.table.item(i,2).text() for i in range(4)]
    test("brojevi","Ručni unos","Decimalna tačka, zarez, mala vrijednost i nula",
         "Isti prva dva broja, treći > 0, zadnji 0",str((displayed,sequence)),
         sequence[0]==sequence[1] and sequence[2]>0 and sequence[3]==0,snap("rezultat-decimale",proj))
    tab(proj.tabs,0)
    def input_again(d):
        for i,text in enumerate(("1 234,25","1.234,25","1,234.25","1\u202f234,25")):
            cell(d.table,0,2,text)
            push(d,"Save data")
            if not d.isVisible():
                test("grupisanje-"+str(i),"Uredi podatke","Ponovni unos "+text,"Ispravno protumačeno ili poruka",
                     "Prihvaćen, vrijednost se provjerava iz inputs.json",read(APP/"projects"/name/"inputs.json")["rows"][0]["Deficit"]==1234.25)
                return
            test("grupisanje-"+str(i),"Uredi podatke","Ponovni unos "+text,"Jasna poruka ili prihvaćen unos",
                 d.error.text(),bool(d.error.text()) and d.table.item(1,2).text()!="",snap("grupisanje-"+str(i),d))
        cell(d.table,0,2,"1234,25")
        push(d,"Save data")
    modal(lambda:click(proj.central_widget.data_button),input_again)
    test("brojevi-ponovo","Uredi podatke","Ponovni unos i čuvanje 1234,25","Isti broj",proj.calculations.rows[0],
         proj.calculations.rows[0]["Deficit"]==1234.25)
    close_project(proj)
    shutil.copytree(APP/"projects"/name,OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(6,"Decimalni unos "+LANG)
if __name__=="__main__":start(live if sys.argv[1]=="live" else numbers)
