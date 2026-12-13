"""Neprekinuti prolaz po uputstvu, dva potpuno zasebna procesa."""
import csv
import json
import shutil
import sys
from pathlib import Path
from openpyxl import load_workbook
from gui import *

name="QA Tok "+LANG
station="Sintetička stanica Čćžšđ"
path=APP/"projects"/name
target=OUT/"izvozi"/("tok_"+LANG)
target.mkdir(exist_ok=True)
workflow=APP/"examples/methods/workflow.csv"
with workflow.open(encoding="utf8") as stream:
    data=list(csv.DictReader(stream))

def test(code,area,action,want,got,ok,shot=None):
    check("TOK-"+LANG+"-"+code,area,action,want,got,ok,proof=shot or ACTIONS,
          data="examples/methods/workflow.csv",scenario="Prvi korisnik")

def inspect_table(panel,mid,number):
    idx=next(i for i in range(panel.history.count()) if read(Path(panel.history.itemData(i)))["method"]["id"]==mid)
    choose(panel.history,idx)
    row=panel.result
    photo=snap("rezultat-"+mid,panel.window())
    exact=read(Path(panel.history.currentData()))==row
    test("pregled-"+mid,mid,"Odabir u historiji",f"{number} redova na ekranu i na disku",
         f"{panel.table.rowCount()} u tabeli, {len(row['rows'])} u JSON, isti zapis {exact}",
         exact and panel.table.rowCount()==len(row["rows"])==number,photo)
    if number>1:
        key(panel.table,K.Key_End,CTRL)
        snap("kraj-"+mid,panel.window())
    dump("logovi/"+CASE+"_"+mid+"_tabela.json",{
        "stanica":panel.station.text(),"ulazi":panel.input_summary.text(),"detalji":panel.result_details.text(),
        "naziv":panel.history.currentText(),"kolone":[panel.table.horizontalHeaderItem(i).text() for i in range(panel.table.columnCount())],
        "redovi":[[panel.table.item(i,j).text() for j in range(panel.table.columnCount())] for i in range(panel.table.rowCount())]})
    dest=APP/(mid+".xlsx")
    status=export(panel,dest,fmt="xlsx",shot="izvoz-"+mid)
    if dest.exists():
        shutil.copy2(dest,target/dest.name)
        book=load_workbook(dest)
        sheet=book.active
        count=sheet.max_row-1
        charts=sum(len(s._charts) for s in book.worksheets)
        test("xlsx-"+mid,mid,"Izvoz u Excel",f"{number} zapisa i grafikon",
              f"{count} zapisa, {charts} grafikon",count==number and charts==1,target/dest.name)
        book.close()
    else:
        test("xlsx-"+mid,mid,"Izvoz u Excel","Sačuvana tabela",status,False)
    return row

def begin(main):
    snap("01-glavni",main,full=True)
    menu("Ctrl+S",shots="02-postavke")
    settings=visible("SettingsWindow")
    language(settings,LANG)
    shot=snap("03-jezik",settings)
    test("01","Postavke","Odabir jezika",LANG,read_language(),read_language()==LANG,shot)
    push(settings,"Close")
    menu("Ctrl+N",shots="04-projekat")
    w=visible("ProjectImport")
    fill(w.name,name)
    file_dialog(lambda:push(w,"Browse…"),APP/"projects",shot="05-folder")
    for field,value in zip(w.metadata.values(),(station,"BiH","43.85","18.3","500","Sintetički podaci za QA")):
        fill(field,value)
    shot=snap("06-podaci",w)
    test("02","Novi projekat","Unos stanice i foldera",station,w.metadata["weather_station"].text(),
          w.metadata["weather_station"].text()==station and Path(w.folder.text())==APP/"projects",shot)
    click(w.next)
    mapping=preview(w,workflow,shot="07-fajl")
    shot=snap("08-pregled",w)
    test("03","Uvoz","Kolone, pregled i stvarni broj redova","13 kolona, 25 u pregledu, 144 učitana",
         f"{mapping}, pregled {w.table.rowCount()-1}, ukupno {len(w.rows)}",
         mapping==list(data[0]) and w.table.rowCount()==26 and len(w.rows)==len(data)==144,shot)
    click(w.save)
    proj=visible("ProjectWindow",name)
    page=proj.central_widget
    saved=load_workbook(path/"data.xlsx",read_only=True)
    raw=list(saved["data_input"].values)
    saved.close()
    test("04","Novi projekat","Sačuvaj i otvori","Sačuvano svih 144 redova s periodom i stanicom",
         f"{len(raw)-2} redova, prvi {raw[2][:2]}, zadnji {raw[-1][:2]}",
         len(raw)==146 and all(all(float(a)==float(b) for a,b in zip(r,d.values())) for r,d in zip(raw[2:],data))
         and read(path/"data.json")["weather_station"]==station,snap("09-odabir",proj))
    for i,mid in enumerate(("fao56","mccabe2007","q24")):
        before=tree_items(page)
        text=before[mid].text(3) if mid in before else page.message.text()
        method(page,mid)
        nxt=("mccabe2007","q24",None)[i]
        test("05-"+mid,mid,"Dodavanje koraka i dostupnost nastavka",
              "144 / 144 i "+(nxt or "omogućeno računanje"),
              text+" · "+page.queue.item(i).text(),text=="144 / 144" and page.save.isEnabled()
              and (not nxt or nxt not in before and nxt in tree_items(page)),snap("10-"+mid,proj))
    panel=calculate(proj)
    final=panel.result
    test("06","Proračun","Izračunaj i sačuvaj","3 izvršene metode, zadnja q24",panel.history.count(),
          panel.history.count()==3 and final["method"]["id"]=="q24",snap("11-sacuvano",proj))
    results=[inspect_table(panel,mid,144) for mid in ("fao56","mccabe2007","q24")]
    linked=all(read(path/"results"/rec["input_result"])==prev for prev,rec in zip(results,results[1:]))
    inputs=all(et["value"]==wb["inputs"]["ET0"] and wb["value"]==q["inputs"]["D"]
               for et,wb,q in zip(*(rec["rows"] for rec in results)))
    test("07","Lanac","Veze JSON i vrijednosti po datumima","Obje veze i 144 prenesena para",
          f"Veze {linked}, vrijednosti {inputs}",linked and inputs)
    dump("logovi/"+CASE+"_otisci.json",{p.name:sha(p) for p in (path/"results").glob("*.json")})
    close_project(proj)
    menu("Ctrl+Q")
    event("izlaz","Ctrl+Q iz menija")

def resume(main):
    prev=read("logovi/tok_"+LANG+"_otisci.json")
    test("08","Pokretanje","Jezik i zapisi poslije novog procesa","Postavke i prethodni rezultati sačuvani",
         read_language(),read_language()==LANG and all(sha(path/"results"/f)==v for f,v in prev.items()),snap("01-ponovo",main))
    proj=open_project(name,"02-lista")
    page=proj.central_widget
    sourcebox=page.sources
    idx=next(i for i in range(sourcebox.count()) if sourcebox.itemText(i).startswith("Deficit"))
    choose(sourcebox,idx)
    select(page.series,"Deficit")
    test("09","Odabir metoda","Nastavak iz sačuvanog bilansa","Mjesečni manjak",
         sourcebox.currentText(),page.series.currentData()=="Deficit" and "weibull_normal" in tree_items(page),snap("03-izvor",proj))
    method(page,"weibull_normal",add=False)
    def options(d):
        spins=d.findChildren(QDoubleSpinBox)
        assert len(spins)==2
        for spin,v in zip(spins,(8,10)):
            fill(spin,v)
            key(spin,K.Key_Tab)
        select(d.findChild(QComboBox),"normal")
        snap("04-parametri",d)
        push(d,"Apply")
    modal(lambda:click(page.config),options)
    click(page.add)
    snap("05-odabrano",proj)
    panel=calculate(proj)
    summary=inspect_table(panel,"weibull_normal",1)
    row=summary["rows"][0]
    record=read(path/"results"/summary["input_result"])
    values=[r["value"] for r in record["rows"] if r["month"]==8]
    test("10","Učestalost","Weibull i normalna raspodjela, avgust, 10 godina",
         "12 parova, prevazilaženje 1/13 do 12/13, izvor je McCabe",
         f"{row['inputs']}, rezultat {row['value']}, dodatni izlazi {row['outputs']}",
         [v for y,v in row["series"]]==values and row["inputs"]=={"n":12,"period":10}
         and row["month"]==8 and record["method"]["id"]=="mccabe2007"
         and summary["method"]["distribution"]=="normal"
         and all(abs(p-(i+1)/13)<1e-12 for i,(x,p) in enumerate(row["plotting_positions"])))
    test("11","Učestalost","Ponovna upotreba sažetka","Statistički sažetak izostavljen iz mjesečnih izvora",
         f"{panel.history.count()} rezultata, {page.sources.count()-1} mjesečna izvora",
         panel.history.count()==4 and page.sources.count()==4)
    close_project(proj)
    menu("Ctrl+Q")
    event("izlaz","završen drugi proces")

if __name__=="__main__":
    start(begin if sys.argv[1]=="prvi" else resume)
