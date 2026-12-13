"""Regressioni GUI primjeri ekstremne vrijednosti i mase vjerovatnoće u nuli."""
from gui import *
from okvir import progress
from odabir import configure
from raspodjele import RANKS
import shutil

def scenario(main):
    location=OUT/"izvozi"/CASE
    location.mkdir(exist_ok=True)
    for key,dist,period,ranks in [("ekstrem","weibull",20,RANKS),("pola_nula","normal",2,("weibull_normal",)),
                                  ("mnogo_nula","exponential",2,("hazen",))]:
        data=f"podaci/ucestalost/{key}.csv"
        p=project("QA "+key,OUT/data)
        page=p.central_widget
        for rank in ranks:
            tag=rank+"-"+key
            tab(p.tabs,0)
            choose(page.sources,0)
            select(page.series,"Deficit")
            method(page,rank,add=False)
            configure(page,[(0,8),(1,period)],dist,shot=tag+"-izbor")
            click(page.add)
            panel=calculate(p)
            current=Path(panel.history.currentData())
            obj=read(current)
            m=obj["method"]
            r=obj["rows"][0]
            shot=snap(tag+"-rezultat",p)
            details=[panel.status.text(),m["id"],m["distribution"],m["parameters"],r["value"],r["outputs"]]
            assert m["id"]==rank and m["distribution"]==dist and r["inputs"]["period"]==period
            for ext in ("xlsx","csv","tsv","txt") if rank=="weibull_normal" else ("csv",):
                path=APP/(tag+"."+ext)
                export(panel,path,fmt=ext)
                shutil.copyfile(path,location/path.name)
            check("REP-"+LANG+"-"+tag,"Učestalost","Ekstrem ili veliki udio nula, sačuvaj i izvezi",
                  "Upozorenje o izostanku konvergencije" if key=="ekstrem" else "RMSE prilagodbe ili oznaka da nije rađena",
                  details,bool(r.get("warning") or obj.get("warning")) if key=="ekstrem" else r["outputs"]["RMSE"]!=0,
                  proof=shot,data=data)
        close_project(p)
    shutil.copytree(APP/"projects",OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(8,"Ekstrem i udio nula, GUI "+LANG)
if __name__=="__main__":start(scenario)
