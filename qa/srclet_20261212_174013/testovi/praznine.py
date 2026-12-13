"""Nedostajuća objavljena vrijednost na početku ili u sredini. Samo GUI unos metode."""
from unos import *
from okvir import progress
import shutil
from izvoz import parse
def scenario(main):
    w=new("QA Ponavljanje")
    preview(w,OUT/"podaci/trajanje/dupli.csv")
    click(w.save_close)
    shot=snap("dupli",w)
    check("RUP-"+LANG+"-dupli","Uvoz","Dupli mjesec u mjesečnom nizu",
          "Odbijen upis i red s problemom",w.error.text(),w.isVisible() and bool(w.error.text()) and
          not (APP/"projects/QA Ponavljanje").exists(),proof=shot,data="podaci/trajanje/dupli.csv")
    if w.isVisible():
        preview(w,OUT/"podaci/kontrola/hidro.csv")
        click(w.save_close)
        check("RUP-"+LANG+"-ispravka","Uvoz","Zamijeni ulaz u istom obrascu","Ispravan fajl se snima",
              not w.isVisible(),not w.isVisible() and (APP/"projects/QA Ponavljanje/data.xlsx").exists(),proof=ACTIONS)
    c=catalog(w=main)
    begin(c,"others","QAMISS","mm","QAizlaz","QAprvi + 1")
    step(c,"QAprvi","2 * D",True,shot="objavi")
    d=saved(c,"QAMISS")
    snap("unesena",c)
    push(c,"Close")
    (OUT/"projekti"/CASE).mkdir(exist_ok=True)
    (OUT/"izvozi"/CASE).mkdir(exist_ok=True)
    dump("projekti/"+CASE+"/metoda.json",d)
    for mode,seq in [("prvi",["",10,20,0]),("sredina",[10,-999,20,0]),("potpun",[10,30,20,0])]:
        name="QA "+mode
        direct="podaci/praznine/"+mode+".csv"
        path=APP/(mode+".csv")
        path.write_text("Year,Month,Deficit\n"+"".join(f"2024,{i+1},{v}\n" for i,v in enumerate(seq)))
        # Jedan pisac za sva tri identična sintetička izvora.
        if LANG=="ba":
            (OUT/direct).parent.mkdir(exist_ok=True)
            shutil.copy2(path,OUT/direct)
        shutil.copy2(path,OUT/"projekti"/CASE/path.name)
        p=project(name,path)
        pg=p.central_widget
        item=next(i for i,v in tree_items(pg).items() if i==d["id"])
        method(pg,item)
        click(pg.save)
        wait(lambda:p.tabs.currentIndex()==1,"prikaz rezultata")
        panel=p.calculations
        shot=snap(mode+"-rezultat",p)
        t=panel.table
        rows=[[t.item(i,j).text() if t.item(i,j) else None for j in range(t.columnCount())] for i in range(t.rowCount())]
        col=[t.horizontalHeaderItem(j).text() for j in range(t.columnCount())]
        record=read(Path(panel.history.currentData()))
        expected=[None if v in ("",-999) else v*2+1 for v in seq]
        extra=[None if v is None else v-1 for v in expected]
        def text(v):return "—" if v is None else str(v)
        check("RUP-"+LANG+"-"+mode+"-disk","QAMISS","Sačuvani redovi uz praznine",str([expected,extra]),
             record["rows"],[v["value"] for v in record["rows"]]==expected and
             [v.get("outputs",{}).get("QAprvi") for v in record["rows"]]==extra,
             data="projekti/"+CASE+"/"+path.name,proof=OUT/"projekti"/CASE/name/"results"/Path(panel.history.currentData()).name)
        check("RUP-"+LANG+"-"+mode+"-prikaz","QAMISS","Poređenje svih ćelija ekrana s ručnim primjerom",
              "Sve četiri vrijednosti i objavljeni međurezultat, nedostajuće označeno crticom",
              [panel.status.text(),col,rows],len(rows)==4 and "QAprvi" in col and all(
              rows[i][2]==("—" if v is None else str(v)+" mm") and rows[i][col.index("QAprvi")]==text(extra[i])
              for i,v in enumerate(expected)),data="projekti/"+CASE+"/"+path.name,proof=shot,kind="GUI prema JSON")
        dump("logovi/"+CASE+"_"+mode+"_tabela.json",dict(headers=col,rows=rows))
        for ext in ("xlsx","csv","txt","tsv"):
            target=APP/(mode+"-izvoz."+ext)
            dest=OUT/"izvozi"/CASE/target.name
            if panel.export.isEnabled():export(panel,target,fmt=ext)
            if target.exists():
                shutil.copy2(target,dest)
                test,graph,info=parse(dest,record,LANG)
                errors=test.issues+graph.issues
                status=not errors
                got=f"{test.cells} + {graph.cells}, {test.numeric} + {graph.numeric} brojeva, {errors[:3]}"
            else:status="BLOCKED";got=panel.status.text()
            check("RUP-"+LANG+"-"+mode+"-"+ext,"QAMISS","Izvoz vrijednosti i praznina "+ext,
                  "Očuvan red, vrijednost, međurezultat, prazno i status",got,status,kind="Dodatni izvoz",
                  proof=dest if dest.exists() else shot,data="projekti/"+CASE+"/"+path.name)
        close_project(p)
        shutil.copytree(APP/"projects"/name,OUT/"projekti"/CASE/name,dirs_exist_ok=True)
    progress(10,"Praznine, dupli mjesec, objavljeni korak "+LANG)
if __name__=="__main__":start(scenario)
