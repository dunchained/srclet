"""Promjena ulaznih mjerenja nakon završenog računa i kratki razmak između izvršavanja."""
from gui import *
from okvir import progress,load
from collections import Counter
from odabir import configure
import shutil
def scenario(main):
    file="podaci/trajanje/m12.csv"
    name="QA Verzije"
    p=project(name,OUT/file,meta={"weather_station":"QA Niz A","weather_station_latitude":"44.30"})
    pg=p.central_widget
    root=p.calculations.project
    path=root/"results"
    method(pg,"hs")
    method(pg,"thor_wb")
    panel=calculate(p)
    first=Path(panel.history.currentData())
    old=read(first)
    firstET=path/old["input_result"]
    original=read(firstET)
    frozen={r:sha(r) for r in [firstET,first,root/"data.xlsx",root/"data.json"]}
    dates=old["input_period"]
    snap("prije",p)
    tab(p.tabs,0)
    def edit(d):
        fill(d.metadata["weather_station_latitude"],"43.90")
        for k,v in (("PRCP","0"),("Tmax","37"),("Tmean","25")):
            cell(d.table,7,d.headers.index(k),v)
        snap("izmjena",d)
        push(d,"Save data")
    modal(lambda:click(pg.data_button),edit)
    updated=read(root/"inputs.json")
    close_project(p)
    p=open_project(name)
    pg=p.central_widget
    panel=p.calculations
    tab(p.tabs,1)
    select(panel.history,str(firstET))
    check("NAST-"+LANG+"-integritet","Historija","Stari zapis poslije izmjene izvora i ponovnog otvaranja",
          "Stari ulazi, revizije, izlazi i dva izvorna fajla neizmijenjeni",panel.table.item(7,2).text(),
          panel.result==original and all(sha(path)==h for path,h in frozen.items())
          and updated["rows"][7]["PRCP"]==0,proof=snap("stari-prikaz",p),data=file)
    tab(p.tabs,0)
    select(pg.sources,str(firstET))
    message=[pg.message.text(),panel.status.text(),pg.sources.currentText()]
    snap("stari-izvor",p)
    method(pg,"thor_wb")
    panel=calculate(p)
    second=Path(panel.history.currentData())
    mixed=read(second)
    images=snap("nastavak",p)
    tab(p.tabs,0)
    choose(pg.sources,0)
    method(pg,"hs")
    method(pg,"thor_wb")
    panel=calculate(p)
    latest=Path(panel.history.currentData())
    new=read(latest)
    inputs=[t["rows"][7]["inputs"] for t in (old,mixed,new)]
    differences=[t["rows"][7]["value"] for t in (old,mixed,new)]
    check("NAST-"+LANG+"-mijesanje","Odabir metoda","Nastavak sa sačuvanog HS poslije izmjene T i PRCP",
        "Isti ulazi ili jasno upozorenje i izbor prije miješanja", [message,inputs,differences,mixed["station_metadata"]["weather_station_latitude"]],
        inputs[1]==inputs[0] or inputs[1]==inputs[2] or bool(message[0] or message[1]),data=file,proof=images)
    check("NAST-"+LANG+"-ponovo","Historija","Rezultat s potpuno novim podacima",
        "Nova ET0 i P, veze s novim HS, stari fajlovi isti",[inputs[2],new["input_result"]],
        inputs[2]["PRCP"]==0 and inputs[2]["ET0"]!=inputs[0]["ET0"] and new["input_result"]!=firstET.name and
        all(sha(p)==h for p,h in frozen.items()) and mixed["input_result"]==firstET.name,proof=snap("novi",p),data=file)
    objs={"stari":old,"miješani":mixed,"novi":new}
    dump("logovi/"+CASE+"_verzije.json",{"zapisi":objs,"poruke":message,"ulazi":inputs,"vrijednosti":differences})
    tab(p.tabs,0)
    choose(pg.sources,0)
    choose(pg.first,3)
    choose(pg.last,7)
    method(pg,"hs")
    panel=calculate(p)
    saved=Path(panel.history.currentData())
    assert read(saved)["input_period"]==["1995-04","1995-08"]
    tab(p.tabs,0)
    select(pg.sources,str(saved))
    status=(pg.first.currentText(),pg.last.currentText(),"thor_wb" in tree_items(pg),pg.message.text())
    check("NAST-"+LANG+"-raspon","Odabir metoda","Sačuvan samo april–avgust, nastavi bilans odmah",
        "Ponudi snimljeni raspon ili objasni zašto bilansa nema",status,status[2] or bool(status[3]),proof=snap("period",p),data=file)
    choose(pg.first,3)
    choose(pg.last,7)
    if "thor_wb" in tree_items(pg):
        method(pg,"thor_wb")
        panel=calculate(p)
        result=panel.result
        ok=len(result["rows"])==5 and result["input_period"]==["1995-04","1995-08"] and result["input_result"]==saved.name
        check("NAST-"+LANG+"-suzi","Odabir metoda","Vrati ručno isti raspon","Pet mjeseci iz starog niza",result["input_period"],
              ok,proof=snap("isti-raspon",p),data=file)
    close_project(p)
    file="podaci/minimalni/q24.csv"
    p=project("QA Brzo",OUT/file)
    pg=p.central_widget
    panel=p.calculations
    times=[]
    for i in range(6):
        tab(p.tabs,0)
        if pg.sources.currentIndex():choose(pg.sources,0)
        method(pg,"q24",double=(i%2==0))
        panel=calculate(p)
        times.append((panel.history.currentText(),Path(panel.history.currentData()).name))
    labels=Counter(t for t,_ in times)
    click(panel.history,QPoint(panel.history.width()-10,panel.history.height()//2))
    wait(panel.history.view().isVisible)
    img=snap("ista-sekunda",p,full=True)
    key(panel.history.view(),K.Key_Escape)
    dump("logovi/"+CASE+"_sekunda.json",times)
    check("NAST-"+LANG+"-sekunda","Historija","Šest uzastopnih obračuna q24",
        "Šest različitih izbora i šest datoteka",[labels,len(set(f for k,f in times))],
        len(labels)==6 and len(set(f for k,f in times))==6,proof=img,data=file)
    check("NAST-"+LANG+"-broj","Historija","Obični klik i dvoklik na metodu",
          "Po jedno izvršavanje i novi fajl",panel.history.count(),
          panel.history.count()==6 and len(set(f for k,f in times))==6,proof=img,data=file)
    close_project(p)
    folder=OUT/"projekti"/CASE
    if folder.exists():shutil.rmtree(folder)
    shutil.copytree(APP/"projects",folder)
    progress(9,"Izmijenjen izvor i historija "+LANG)
if __name__=="__main__":start(scenario)
