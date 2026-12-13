"""Razlikovanje kolone mjerene padavine i rezultata sa istom oznakom."""
from unos import *
from okvir import progress
import shutil

def scenario(main):
    c=catalog()
    begin(c,"others","PRCP","mm","QAKisa","ET0 * 0",name="Sintetička nula",desc="Namjerno ime kolone PRCP")
    push(c,"Save changes")
    d=files().get("PRCP")
    check("SUDAR-"+LANG+"-unos","Katalog metoda","Simbol metode je oznaka unaprijed definisane ulazne kolone",
        "Odbijanje ili obavijest o posljedicama",c.status.text() or str(bool(d)),
        bool(c.status.text()) or not d,proof=snap("unos",c))
    push(c,"Close")
    p=project("QA Ista oznaka",OUT/"podaci/kontrola/bilans.csv")
    page=p.central_widget
    if d and d[1]["id"] in tree_items(page):
        dump("logovi/"+CASE+"_metoda.json",d[1])
        method(page,d[1]["id"])
        shot=snap("zamjena",p)
        alert=page.message.text()
        method(page,"mccabe2007")
        panel=calculate(p)
        values=[r["inputs"]["PRCP"] for r in panel.result["rows"]]
        check("SUDAR-"+LANG+"-kisa","Odabir metoda","ET0 × 0, izlaz QAKisa, simbol PRCP → McCabe",
          "Zadržano PRCP [60,80,200,0,0,350] ili korisnik obaviješten o zamjeni",
          [values,alert],values==[60,80,200,0,0,350] or "PRCP" in alert,
          proof=snap("rezultat",p),data="podaci/kontrola/bilans.csv")
        dest=OUT/"izvozi"/CASE
        dest.mkdir(exist_ok=True)
        for fmt in ("xlsx","csv","tsv","txt"):
            name="test."+fmt
            export(panel,APP/name,fmt=fmt)
            shutil.copyfile(APP/name,dest/name)
    close_project(p)
    shutil.copytree(APP/"projects",OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(7,"Provjera konflikta uvezene kiše i simbola metode "+LANG)
if __name__=="__main__":start(scenario)
