"""Katalog → stvarni Izvezi primjer → uvoz → obračun → četiri formata."""
import csv
import shutil
import sys
from pathlib import Path
from gui import *
from okvir import progress,write_table
from uvoz import saved

definitions=read("inventar/definicije.json")
byid={m["id"]:m for m in definitions}
examples=OUT/"izvozi"/("primjeri_"+LANG)
dest=OUT/"izvozi"/("metode_"+LANG)
projects=OUT/"projekti"/("metode_"+LANG)
for folder in (examples,dest,projects):folder.mkdir(exist_ok=True,parents=True)
run_only=set(sys.argv[1:])
def test(mid,code,what,want,got,ok,proof=None,kind="GUI"):
    check("EX-"+LANG+"-"+mid+"-"+code,mid,what,want,got,ok,
          proof=proof or ACTIONS,data="examples/methods/"+mid+".csv",kind=kind)
def select_method(c,mid):
    shown=tr(byid[mid]["name"])
    i=next(i for i in range(c.list.count()) if c.list.item(i).text()==shown)
    scroll_item(c.list,c.list.item(i))
    assert c.fields["symbol"].text()==byid[mid]["symbol"],(mid,c.fields["symbol"].text())
def ui_table(panel):
    t=panel.table
    return dict(headers=[t.horizontalHeaderItem(i).text() for i in range(t.columnCount())],
        rows=[[t.item(i,j).text() for j in range(t.columnCount())] for i in range(t.rowCount())],
        details=panel.result_details.text(),station=panel.station.text(),summary=panel.input_summary.text(),
        history=panel.history.currentText())
def scenario(main):
    menu("Ctrl+T")
    win=visible("MethodCatalog")
    select(win.filter,"")
    local=APP/"primjeri"
    local.mkdir()
    for mid,m in byid.items():
        if run_only and mid not in run_only:continue
        select_method(win,mid)
        original=APP/"examples/methods"/(mid+".csv")
        target=local/original.name
        tab(win.tabs,0)
        snapshot=snap("definicija-"+mid,win,settle=25)
        steps=[win.steps.item(i).text() for i in range(win.steps.count())]
        test(mid,"def","Zapis kataloga, grupa, jedinica, formula i koraci","Sadržaj kao u JSON",
            str([win.fields["symbol"].text(),win.group.currentData(),win.fields["unit"].text(),len(steps)]),
            all(win.fields[k].text()==str(m.get(k) or "") for k in ("unit","output","symbol"))
            and m["group"]==win.group.currentData() and win.formula.text()==m["latex"]
            and steps==[s["symbol"]+" = "+s["latex"] for s in m.get("steps",[])],snapshot)
        for i,attr in [(1,"parameters"),(2,"state")]:
            tab(win.tabs,i)
            table=win.params.table if i==1 else win.state.table
            values={table.item(j,0).text():table.item(j,1).text() for j in range(table.rowCount())}
            expected={k:str(v) for k,v in m.get(attr,{}).items()}
            test(mid,attr,"Kartica "+win.tabs.tabText(i),expected,values,values==expected,snap(attr+"-"+mid,win,settle=15))
        tab(win.tabs,3)
        shot=snap("podaci-"+mid,win,settle=15)
        with original.open(encoding="utf8") as f:raw=list(csv.reader(f))
        data=[[win.samples.item(i,j).text() for j in range(win.samples.columnCount())] for i in range(win.samples.rowCount())]
        test(mid,"uzorak","Kartica s ulazima i uzorkom","Sve ćelije i aktivno dugme",
             f"{win.required.text()} · {len(data)} redova · {win.example.isEnabled()}",
             win.example.isEnabled() and data==raw[1:],shot)
        if not win.example.isEnabled():continue
        if mid=="fao56":
            file_dialog(lambda:click(win.example),None)
            test(mid,"otkazi","Odustani od izvoza primjera","Bez nove datoteke",target.exists(),not target.exists())
        file_dialog(lambda:click(win.example),target,shot="dijalog-primjer" if mid=="fao56" else None)
        if target.is_file():shutil.copy2(target,examples/target.name)
        test(mid,"csv","Izvoz primjera iz kataloga","Identičan CSV",sha(target) if target.exists() else win.status.text(),
            target.exists() and sha(target)==sha(original),examples/target.name if target.exists() else shot)
    push(win,"Close")
    for mid,m in byid.items():
        if run_only and mid not in run_only:continue
        file=local/(mid+".csv")
        if not file.exists():
            test(mid,"run","Proračun","Ponovni uvoz primjera","Izvoz nije dostupan","BLOCKED")
            continue
        name="Primjer "+mid
        proj=project(name,file,shot="uvoz-"+mid)
        page=proj.central_widget
        shot=snap("dostupno-"+mid,proj,settle=25)
        if mid not in tree_items(page):
            test(mid,"run","Izračun iz primjera","Dostupna i izvršena metoda",list(tree_items(page)),False,shot)
            close_project(proj)
            continue
        method(page,mid)
        panel=calculate(proj)
        result=panel.result
        shot=snap("rezultat-"+mid,proj,settle=35)
        table=ui_table(panel)
        dump(f"logovi/{CASE}_{mid}_tabela.json",table)
        expected=1 if m.get("engine") else len(saved(APP/"projects"/name))
        test(mid,"run","Proračun i čuvanje kroz GUI",f"{mid}, {expected} zapisa",
             f"{result['method']['id']} · {len(result['rows'])} redova, prvi {result['rows'][0]['value']}",
             result["method"]["id"]==mid and len(result["rows"])==len(table["rows"])==expected
             and all(r["value"] is not None for r in result["rows"]) and read(Path(panel.history.currentData()))==result,shot)
        for ext in ("xlsx","csv","tsv","txt"):
            out=APP/(mid+"."+ext)
            status=export(panel,out,fmt=ext,shot="dijalog-"+ext if mid=="q24" else None)
            if out.exists():shutil.copy2(out,dest/out.name)
            test(mid,"izvoz-"+ext,"Izvoz "+ext.upper(),"Datoteka i potvrda odredišta",
                f"{out.stat().st_size if out.exists() else 0} B · {Path(status).name}",
                out.exists() and out.stat().st_size>0 and str(out)==status,
                dest/out.name if out.exists() else snap("greska-"+mid+"-"+ext,proj),kind="GUI izvoz")
        close_project(proj)
        dest_project=projects/name
        if dest_project.exists():shutil.rmtree(dest_project)
        shutil.copytree(APP/"projects"/name,dest_project)
    progress(5,"Primjeri, katalog, proračun i izvoz "+LANG)
if __name__=="__main__": start(scenario)
