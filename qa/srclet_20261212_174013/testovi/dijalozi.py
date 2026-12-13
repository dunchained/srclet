"""Dodatni prolaz po inventaru. Izlaz kroz X, povratak, nepotpuni editori i statusi."""
from matematika import *
import gui
from PyQt6.QtWidgets import QDoubleSpinBox

def assess(tag,area,action,expected,actual,ok,proof):
    return check("DLG-"+LANG+"-"+tag,area,action,expected,actual,ok,kind="GUI dijalozi",proof=proof)
def cross(w,tag):
    bring(w)
    proof=snap("x-"+tag,w,full=True)
    ok=close_x(w)
    assess("x-"+tag,type(w).__name__,"Zatvaranje mišem na X · "+tag,"Prozor zatvoren",not w.isVisible(),ok,proof)
    if w.isVisible():key(w,K.Key_Escape)
    return proof

def scenario(main):
    c=catalog()
    search(c,"q24")
    original=sha(APP/"methods/others/q24.json")
    tab(c.tabs,0)
    first=c.formula.text()
    def edit(f):
        ready(f)
        select(f.symbol,"ET0")
        shot=snap("oznaka-ET0",f)
        assess("et0","Editor formule","Izbor simbola ET0","Opis referentne evapotranspiracije bez fiksne metode",
            f.symbol.currentText(),"turc" not in f.symbol.currentText().lower(),shot)
        webkeys(f,"@Ctrl+A","1+2")
        return cross(f,"formula")
    shot=modal(lambda:push(c,"Edit formula…"),edit,FormulaEditor)
    assess("stari-izraz","Katalog","Povratak iz editora","Stari izraz bez izmjene na disku",
          c.formula.text(),c.formula.text()==first and sha(APP/"methods/others/q24.json")==original,shot)
    count=c.steps.count()
    def onstep(d):
        a,b=d.findChildren(QLineEdit)
        fill(a,"QAclose")
        fill(b,"123")
        return cross(d,"korak")
    shot=modal(lambda:push(c,"Add formula step"),onstep)
    assess("korak","Katalog","Povratak bez dodavanja","Bez novog koraka",c.steps.count(),count==c.steps.count(),shot)
    for idx,pairs in [(1,c.params),(2,c.state)]:
        tab(c.tabs,idx)
        cnt=pairs.table.rowCount()
        label="koef" if idx==1 else "stanje"
        row(c,idx,"QAtest","1")
        tbl=pairs.table
        click(tbl.viewport(),tbl.visualItemRect(tbl.item(cnt,0)).center())
        shot=snap(label+"-dodan",c)
        got=tbl.rowCount()
        push(c,"Remove row")
        assess(label,"Katalog","Dodaj i ukloni red "+label,"+1 pa prvobitni broj",
                [cnt,got,tbl.rowCount()],cnt+1==got and cnt==tbl.rowCount(),shot)
        push(c,"Add row")
        push(c,"Save changes")
        shot=snap(label+"-prazno",c)
        assess(label+"-prazno","Katalog","Prazan red "+label,"Objašnjenje, bez promjene zapisa",
                c.status.text(),bool(c.status.text()) and original==sha(APP/"methods/others/q24.json"),shot)
        click(tbl.viewport(),tbl.visualItemRect(tbl.item(cnt,0)).center())
        push(c,"Remove row")
    tab(c.tabs,0)
    step(c,"QAkorak","D+2")
    scroll_item(c.steps,c.steps.item(c.steps.count()-1))
    push(c,"Remove row")
    shot=snap("uklonjen-korak",c)
    assess("ukloni-korak","Katalog","Dodaj pa ukloni korak","Broj kao prije",c.steps.count(),c.steps.count()==count,shot)
    tab(c.tabs,3)
    modal(lambda:click(c.example),lambda d:cross(d,"primjer"),QFileDialog)
    tab(c.tabs,0)
    fill(c.formula,"333")
    shot=cross(c,"katalog")
    c=catalog(w=main)
    search(c,"q24")
    assess("otkazi","Katalog","Zatvori X nakon promjene i ponovno otvori","Izraz na disku neizmijenjen",
           c.formula.text(),first==c.formula.text() and original==sha(APP/"methods/others/q24.json"),shot)
    push(c,"Close")
    menu("Ctrl+N")
    w=visible("ProjectImport")
    fill(w.name,"QA zatvaranje")
    folder=w.folder.text()
    shot=modal(lambda:push(w,"Browse…"),lambda d:cross(d,"folder"),QFileDialog)
    assess("folder","Novi projekat","Zatvori izbor foldera","Ista putanja",w.folder.text()==folder,w.folder.text()==folder,shot)
    push(w,"Next")
    click(w.save)
    assess("bez-ulaza","Novi projekat","Sačuvaj i otvori prije izbora","Poruka i obrazac ostaje otvoren",w.error.text(),
            bool(w.error.text()) and w.isVisible(),snap("bez-ulaza",w))
    def manual(d):
        cell(d.table,0,0,"2000")
        return cross(d,"rucni")
    shot=modal(lambda:push(w,"Enter data manually"),manual)
    assess("rucni","Ručni unos","Bez potvrde","Bez projekta",windows(),w.isVisible() and not list((APP/"projects").iterdir()),shot)
    preview(w,OUT/"podaci/trajanje/m12.csv")
    frozen=[w.filename.text(),w.table.rowCount()]
    shot=modal(lambda:push(w,"Choose data file…"),lambda d:cross(d,"izbor"),QFileDialog)
    assess("izbor","Uvoz","Zatvori izbor nakon pregleda","Odabir i broj redova ostaju isti",w.table.rowCount(),
          frozen==[w.filename.text(),w.table.rowCount()],shot)
    click(w.back)
    click(w.next)
    assess("nazad","Uvoz","Pregled → Nazad → Dalje","Ime i pregled sačuvani",[w.name.text(),w.table.rowCount()],
          w.name.text()=="QA zatvaranje" and frozen==[w.filename.text(),w.table.rowCount()],snap("nakon-nazad",w))
    click(w.save)
    p=visible("ProjectWindow","QA zatvaranje")
    page=p.central_widget
    project_root=APP/"projects/QA zatvaranje"
    fp=lambda:{f.name:sha(f) for f in project_root.glob("*") if f.is_file()}
    prev=fp()
    def modify(d):
        cell(d.table,0,d.headers.index("Tmax"),"876")
        return cross(d,"uredjivanje")
    shot=modal(lambda:click(page.data_button),modify)
    assess("input","Uređivanje podataka","Bez potvrde","Nema promjene podataka na disku",prev==fp(),prev==fp(),shot)
    method(page,"hs",add=False)
    def parameters(d):
        box=d.findChild(QDoubleSpinBox)
        click(box)
        shortcut(box,"Ctrl+A")
        QTest.keyClicks(box,"1")
        key(box,K.Key_Tab)
        return cross(d,"parametri")
    shot=modal(lambda:click(page.config),parameters)
    assess("parametri","Parametri metode","Povratak bez primjene","Nije zapamćena nova vrijednost",page.options,not page.options,shot)
    click(page.add)
    panel=calculate(p)
    shot=modal(lambda:click(panel.export),lambda d:cross(d,"izvoz"),QFileDialog)
    assess("izvoz","Izvoz","Otkazivanje prije upisa","Bez potvrde izvoza, rezultat ostaje aktivan",
           panel.status.text(),panel.export.isEnabled() and p.isVisible(),shot)
    shot=cross(p,"projekat")
    p=open_project("QA zatvaranje")
    tab(p.tabs,1)
    assess("ponovo","Sačuvani rezultati","Ponovno otvori poslije X","Očuvan rezultat i podaci",
           [prev==fp(),bool(p.calculations.result)],prev==fp() and bool(p.calculations.result),snap("ponovo",p))
    close_project(p)
    progress(10,"Dodatni dijalozi, X, zatvaranje, sačuvani izbor "+LANG)
if __name__=="__main__":start(scenario)
