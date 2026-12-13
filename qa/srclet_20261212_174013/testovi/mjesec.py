"""GUI ulaz razlomljenog mjeseca kroz katalog. Kontrola ispravke i očuvanja rezultata."""
from unos import *
from okvir import progress
import shutil
def scenario(main):
    c=catalog()
    search(c,"weibull_normal")
    tab(c.tabs,1)
    t=c.params.table
    idx=next(i for i in range(t.rowCount()) if t.item(i,0).text()=="month")
    filename=files()["weibull_normal"][0]
    old=sha(filename)
    cell(t,idx,1,"8,75")
    snap("unos",c)
    push(c,"Save changes")
    current=read(filename)
    saved=old!=sha(filename)
    data="podaci/ucestalost/pozitivan.csv"
    check("MJE-"+LANG+"-unos","Katalog metoda → Weibull","Koeficijent month=8,75",
          "Odbiti mjesec koji nije cijeli broj uz poruku",[current["parameters"],c.status.text()],
          not saved and bool(c.status.text()),proof=snap("snimljeno",c),data=data,kind="GUI domena")
    dump("logovi/"+CASE+"_weibull.json",current)
    push(c,"Close")
    name="QA Mjesec"
    p=project(name,OUT/data)
    page=p.central_widget
    select(page.series,"Deficit")
    mid="weibull_normal"
    if mid in tree_items(page):
        method(page,mid)
        msg=page.message.text()
        z=calculate(p)
        r=z.result
        row=r["rows"][0]
        check("MJE-"+LANG+"-obracun","Učestalost → Weibull","Račun iz neispravnog kataloga",
            "Ne skraćivati neispravan mjesec bez upozorenja",[current["parameters"],msg,r["method"]["parameters"],row["month"],row["value"]],
            current["parameters"]["month"]%1==0 or bool(msg),data=data,proof=snap("rezultat",p),kind="GUI domena")
        h=Path(z.history.currentData())
        before=sha(h)
    else:
        check("MJE-"+LANG+"-obracun","Učestalost → Weibull","Račun iz neispravnog kataloga","Ne nuditi rezultat",
              page.message.text(),True,data=data,proof=snap("bez-rezultata",p),kind="GUI domena")
        h=None
    close_project(p)
    c=catalog(w=main)
    search(c,mid)
    tab(c.tabs,1)
    t=c.params.table
    idx=next(i for i in range(t.rowCount()) if t.item(i,0).text()=="month")
    cell(t,idx,1,"8")
    push(c,"Save changes")
    rec=read(filename)
    check("MJE-"+LANG+"-oporavak","Katalog metoda → Weibull","Vrati cijeli broj i sačuvaj",
           "Mjesec 8, historija nepromijenjena",rec["parameters"],
           rec["parameters"]["month"]==8 and (not h or sha(h)==before),data=data,proof=snap("ispravljeno",c),kind="GUI domena")
    push(c,"Close")
    shutil.copytree(APP/"projects",OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(10,"Mjesec u katalogu i u stvarnom obračunu "+LANG)
if __name__=="__main__":start(scenario)
