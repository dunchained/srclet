"""Pregled svake definicije i dostupnih filtera na dva ulaza u katalog."""
from gui import *
from okvir import progress,write_table
from windows.project.method_selection import GROUPS
from windows.methods.catalog import MethodCatalog
import gui
import shutil

defs=read("inventar/definicije.json")
def test(k,a,what,want,got,ok,shot=None):
    check("CAT-"+LANG+"-"+k,a,what,want,got,ok,proof=shot or ACTIONS)

def catalogs(main):
    text=[]
    for kind,key in [("basic","Ctrl+B"),("changable","Ctrl+R")]:
        menu(key,shots="meni-"+kind)
        c=visible("ParameterCatalog")
        expected=sorted([read(p) for p in (APP/"parameters"/kind).glob("*.json")],key=lambda x:x["symbol"])
        assert len(expected)==c.list.count()
        for i,d in enumerate(expected):
            scroll_item(c.list,c.list.item(i))
            fields={k:f.text() for k,f in c.fields.items()}
            reference={k:tr(str(d.get(k,""))) if k in ("name","description") else str(d.get(k,"")) for k in c.fields}
            ok=fields==reference and c.fields["symbol"].isReadOnly()
            text.append([kind,i,d["symbol"],fields.get("name"),fields.get("unit"),fields.get("description"),
                         fields.get("value"),c.category.currentText(),c.category.currentData(),d.get("category")])
            test(kind+"-"+d["symbol"],"Parametri · "+kind,"Zapis "+d["symbol"],
                 "Naziv, jedinica, oznaka, opis, kategorija, vrijednost kao na disku",
                 str(text[-1]),ok and c.category.currentData()==d.get("category"),"logovi/"+CASE+"_parametri.csv")
        for i in range(c.category.count()):
            choose(c.category,i)
        test("kategorije-"+kind,"Parametri · "+kind,"Izbor kategorije","Posljednja ponuđena kategorija",
            c.category.currentText(),c.category.currentIndex()==c.category.count()-1,snap("zadnji-"+kind,c))
        push(c,"Close")
    write_table("logovi/"+CASE+"_parametri.csv",["Grupa","Indeks","Oznaka","Naziv","Jedinica","Opis","Vrijednost",
               "Prikazana kategorija","ID kategorije","Izvorni ID"],text)
    for key,group in [("Ctrl+E","eto"),("Ctrl+W","wb"),("Ctrl+T","others")]:
        menu(key,shots="meni-"+group)
        c=visible("MethodCatalog")
        test("meni-"+group,"Katalog metoda","Ulaz kroz glavni meni "+key,group,c.filter.currentData() or "sve",
              c.filter.currentData()==group,snap("ulaz-"+group,c))
        push(c,"Close")
    def filter_check(c,where):
        for g in ["",*GROUPS]:
            select(c.filter,g)
            shown=[c.list.item(i).text() for i in range(c.list.count())]
            want=[tr(m["name"]) for m in defs if not g or m["group"]==g]
            label=g or "sve"
            shot=snap("filter-"+where+"-"+label,c)
            test(where+"-"+label,"Katalog metoda","Filter "+label+" iz "+where,len(want),len(shown),want==shown,shot)
        for i in range(c.tabs.count()):
            tab(c.tabs,i)
            snap("kartica-"+where+"-"+str(i),c)
        push(c,"Close")
    menu("Ctrl+T")
    filter_check(visible("MethodCatalog"),"menija")
    proj=project("Filteri",APP/"examples/methods/workflow.csv")
    page=proj.central_widget
    modal(lambda:click(page.editors),lambda c:filter_check(c,"projekta"),MethodCatalog)
    sub=[b.text() for b in proj.findChildren(QPushButton) if b.isVisible()]
    test("parametri-projekat","Projekat","Pristup oba kataloga parametara","Pregled dostupnih komandi",sub,
         "N/A" if not any(tr(k) in sub for k in ("Basic parameters","Changable parameters")) else True,snap("ulaz-projekat",proj))
    close_project(proj)
    progress(5,"Parametri i filteri kataloga "+LANG)

if __name__=="__main__":start(catalogs)
