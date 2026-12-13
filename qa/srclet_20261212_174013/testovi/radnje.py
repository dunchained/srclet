"""Preostale pojedinačne radnje iz kontrole inventara. Svaka izmjena je na sintetičkoj kopiji."""
from unos import *
from okvir import progress
import shutil,math
def rec(ident,window,what,expected,actual,ok,proof):
    check("AKT-"+LANG+"-"+ident,window,what,expected,actual,ok,proof=proof,kind="GUI dopuna",
          data="podaci/kontrola/hidro.csv" if window.startswith("Podaci") else "Testni koeficijent QAukloni")
def scenario(main):
    c=catalog("Ctrl+R")
    parameter(c,"QAukloni","QA ukloni","Parametar samo za provjeru","1","1,25")
    empty=snap("novi",c)
    rem=button(c,"Delete selected parameter")
    rec("novo","Promjenjivi parametar","Brisanje prije čuvanja","Nedostupno dugme",rem.isEnabled(),not rem.isEnabled(),empty)
    saved(c,"QAukloni","parameters")
    search(c,"QAukloni")
    src=files("parameters","changable")["QAukloni"][0]
    previous=sha(src)
    wipe(c,False,"koef-ne")
    ok=src.exists() and sha(src)==previous
    wipe(c,True,"koef-da")
    live=[c.list.item(i).text() for i in range(c.list.count())]
    rec("obrisi-koef","Promjenjivi parametar","Odustani i potvrdi u dva koraka","Sačuvan poslije Ne, uklonjen iz liste i s diska poslije Da",
        [ok,src.exists(),"QA ukloni" in live],ok and not src.exists() and "QA ukloni" not in live,snap("izbrisan",c))
    push(c,"Close")
    c=catalog("Ctrl+R",main)
    live=[c.list.item(i).text() for i in range(c.list.count())]
    rec("ponovo-koef","Promjenjivi parametar","Ponovo otvori katalog","Ostaju samo početni zapisi",
       c.list.count(),"QA ukloni" not in live and not src.exists() and c.list.count()==18,snap("ponovo",c))
    push(c,"Close")
    c=catalog(w=main)
    push(c,"New method")
    tab(c.tabs,0)
    buttons={label:button(c,label).isEnabled() for label in ("Delete selected method","Export example data…","Edit step","Remove row")}
    rec("novo-metoda","Katalog metoda","Nesnimljena metoda bez koraka","Nema brisanja definicije ili izmišljene datoteke primjera",
        buttons,not buttons["Delete selected method"] and not buttons["Export example data…"],snap("nova-metoda",c))
    for label in ("Edit step","Remove row"):
        if button(c,label).isEnabled():push(c,label)
    rec("prazni-koraci","Katalog metoda","Uredi i ukloni bez odabranog koraka","Ugašena dugmad ili objašnjenje, bez izmjene",
       [buttons,c.status.text(),c.steps.count()],(not buttons["Edit step"] and not buttons["Remove row"] or bool(c.status.text())) and not c.steps.count(),snap("prazni-koraci",c))
    push(c,"Close")
    name="QA Red"
    p=project(name,OUT/"podaci/kontrola/hidro.csv")
    root=APP/"projects"/name
    initial=[sha(root/f) for f in ("data.xlsx","data.json")]
    def edit(d):
        t=d.table
        start=t.rowCount()
        push(d,"Add row")
        for j,v in enumerate(("2024","7","26,784")):cell(t,start,j,v)
        push(d,"Save data")
        msg=d.error.text()
        rec("dupli","Podaci","Dopuni postojeći ulaz duplim mjesecom","Bez upisa i sačuvan pokušaj uz poruku",msg,
           d.isVisible() and bool(msg) and not (root/"inputs.json").exists() and t.item(start,2).text()=="26,784",snap("dupli",d))
        cell(t,start,1,"8")
        snap("dodaj",d)
        push(d,"Save data")
    modal(lambda:click(p.central_widget.data_button),edit)
    more=read(root/"inputs.json")
    rec("dodaj","Podaci","Ispravi mjesec i sačuvaj kao novi red","Peti mjesec sačuvan, izvorni Excel neizmijenjen",
       more["rows"][-1],len(more["rows"])==5 and more["rows"][-1]==dict(Year=2024,Month=8,Deficit=26.784)
       and [sha(root/f) for f in ("data.xlsx","data.json")]==initial,snap("nakon",p))
    close_project(p)
    p=open_project(name)
    method(p.central_widget,"q24")
    panel=calculate(p)
    r=panel.result["rows"]
    rec("nakon","Podaci","Ponovo otvori i računaj q₂₄","Pet rezultata od 0,1 L/s/ha",
        [row["value"] for row in r],len(r)==5 and all(math.isclose(row["value"],.1,abs_tol=1e-12,rel_tol=1e-12) for row in r),
        snap("zadnji",p))
    close_project(p)
    shutil.copytree(root,OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(10,"Uklanjanje koeficijenta i dodatni red u otvorenom projektu "+LANG)
if __name__=="__main__":start(scenario)
