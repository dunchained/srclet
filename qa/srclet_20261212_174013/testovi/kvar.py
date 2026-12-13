"""Kvarovi zapisa u sintetičkom projektu, odvojeno od pokretača i provjere numerike."""
from gui import *
from okvir import progress
from unittest.mock import patch
import shutil,hashlib

name="QA Kvar"
data="podaci/trajanje/m24.csv"
def evidence(key):
    location=OUT/"projekti"/CASE/key
    if location.exists():shutil.rmtree(location)
    shutil.copytree(APP/"projects"/name,location)
def perform(code,action,want,got,ok,proof,kind="GUI kvar"):
    check("KVAR-"+LANG+"-"+code,"Historija i čuvanje",action,want,got,ok,proof=proof,data=data,kind=kind)
def setup():
    p=project(name,OUT/data)
    page=p.central_widget
    for code in ("hs","thor_wb","q24"):method(page,code)
    return p

def write_problem(main):
    import windows.project.method_selection as selection
    p=setup()
    page=p.central_widget
    dest=p.calculations.project/"results"
    old=selection.store_result
    audit=[]
    def broken(folder,record):
        audit.append(record["method"]["id"])
        if len(audit)==2:raise OSError(5,"QA simulacija greške upisa")
        return old(folder,record)
    with patch.object(selection,"store_result",side_effect=broken):
        click(page.save)
    failed=list(dest.glob("*"))
    msg=page.message.text()
    proof=snap("neuspjeh",p)
    perform("simulacija","Izuzetak na drugom upisu u lancu","Poništen prvi, prikazana greška, ostao odabir",
         [audit,msg,len(failed),page.queue.count()],audit==["hs","thor_wb"] and "QA" in msg and not failed
         and page.queue.count()==3 and page.save.isEnabled(),proof,"Integracija greške")
    evidence("nakon-neuspjeha")
    panel=calculate(p)
    perform("ponovi","Ponovno računanje nakon uklanjanja uzroka","Sva tri rezultata sa ispravnim vezama",
        [panel.history.count(),len(list(dest.glob("*.json")))],panel.history.count()==3 and
        (dest/read(Path(panel.history.currentData()))["input_result"]).exists(),snap("oporavak",p),"Integracija greške")
    close_project(p)
    p=open_project(name)
    perform("ponovo-otvori","Otvori projekat nakon greške","Tačno tri zapisa",p.calculations.history.count(),
      p.calculations.history.count()==3,snap("ponovo-otvori",p),"Integracija greške")
    close_project(p)
    evidence("kraj")
    progress(9,"Greška drugog upisa i oporavak "+LANG)

def damaged(main):
    p=setup()
    panel=calculate(p)
    child=Path(panel.history.currentData())
    middle=child.parent/read(child)["input_result"]
    first=child.parent/read(middle)["input_result"]
    valid={f:f.read_bytes() for f in (child,middle,first)}
    close_project(p)
    evidence("prije")
    def history(p,path):
        tab(p.tabs,1)
        panel=p.calculations
        if panel.history.currentData()!=str(path):select(panel.history,str(path))
        return panel
    # Oštećeni roditelj između dva dobro formirana zapisa.
    middle.write_text('{"method":',encoding="utf8")
    p=open_project(name)
    panel=history(p,first)
    perform("preostali","Sačuvani rezultati uz jedan nečitljiv JSON","Dva dobra zapisa čitljiva, treći izuzet",
        [panel.history.count(),panel.table.rowCount(),panel.status.text()],
        panel.history.count()==2 and panel.table.rowCount()==24 and panel.result==read(first)
        and panel.history.findData(str(middle))<0,snap("ostatak",p))
    panel=history(p,child)
    perform("prosut","Izaberi rezultat s oštećenim roditeljem","Upozorenje da historija nije potpuna",
        [panel.history.count(),panel.status.text(),panel.result_details.text()],bool(panel.status.text()),snap("nema-upozorenja",p))
    tab(p.tabs,0)
    page=p.central_widget
    select(page.sources,str(child))
    msg=page.message.text()
    methods=list(tree_items(page))
    perform("roditelj","Izvor ima nečitljivog roditelja","Poruka na aktivnoj kartici ili blokiran izbor",
        [msg,panel.status.text(),methods],bool(msg) or not methods,snap("nema-roditelja",p))
    if "fao56" in methods:
        method(page,"fao56")
        panel=calculate(p)
        new=Path(panel.history.currentData())
        perform("lazni-izvor","Upis nakon neuspjelog čitanja izvora","Bez tvrdnje da je korišten nedostupan sloj",
            [read(new)["input_result"],child.name],read(new)["input_result"]!=child.name,snap("pogresna-veza",p))
    close_project(p)
    evidence("necitljiv")
    middle.write_bytes(valid[middle])
    bad=read(child)
    bad["rows"][0]["value"]=8877.123
    bad["method"]["latex"]="0"
    dump(child,bad)
    p=open_project(name)
    panel=history(p,child)
    text=panel.table.item(0,2).text() if panel.table.rowCount() else ""
    perform("revizija","Važeći JSON s promijenjenom formulom i vrijednošću, stari SHA256",
        "Odbijanje ili upozorenje na izmijenjenu definiciju",[text,panel.status.text(),panel.export.isEnabled()],
        bool(panel.status.text()) or not panel.export.isEnabled(),snap("neslaganje-sa-sha",p))
    close_project(p)
    evidence("izmijenjen")
    child.write_bytes(valid[child])
    cyclic=read(middle)
    cyclic["input_result"]=child.name
    dump(middle,cyclic)
    p=open_project(name)
    page=p.central_widget
    select(page.sources,str(child))
    perform("krug","Kružna veza između zapisa","Prekid bez beskonačne petlje",
        [p.calculations.status.text(),page.message.text()],bool(p.calculations.status.text() or page.message.text()),
        snap("krug",p))
    close_project(p)
    evidence("krug")
    middle.write_bytes(valid[middle])
    broken=read(child)
    del broken["rows"][0]["value"]
    dump(child,broken)
    p=open_project(name)
    panel=history(p,child)
    perform("polje","Nedostaje value u redu","Odbijen prikaz i izvoz s porukom",
        [panel.status.text(),panel.export.isEnabled()],bool(panel.status.text()) and not panel.export.isEnabled(),snap("bez-polja",p))
    history(p,first)
    perform("drugi","Odabir ispravnog nakon pogrešnog","Učitana tabela, dostupno dugme, uklonjena stara greška",
         [panel.status.text(),panel.table.rowCount(),panel.export.isEnabled()],panel.export.isEnabled()
         and panel.table.rowCount()==24 and not panel.status.text(),snap("nakon-greske",p))
    close_project(p)
    evidence("bez-polja")
    child.write_bytes(valid[child])
    p=open_project(name)
    panel=history(p,middle)
    perform("ispravljen","Oporavak sa vraćenim ispravnim roditeljem","Tri prvobitna zapisa očuvana",
        [panel.history.count(),panel.table.rowCount()],panel.table.rowCount()==24 and all(f.read_bytes()==v for f,v in valid.items()),snap("ispravljeno",p))
    close_project(p)
    evidence("vraceni")
    progress(9,"Provjere oštećenja i nastavka "+LANG)
if __name__=="__main__":start({"ostecen":damaged,"upis":write_problem}[sys.argv[1]])
