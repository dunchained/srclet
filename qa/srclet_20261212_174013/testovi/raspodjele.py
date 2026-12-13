"""Stvarni odabir svih rangiranja i raspodjela u dijalogu. Brojevi se provjeravaju odvojeno."""
from gui import *
from okvir import progress
from odabir import configure
import shutil
from math import isfinite

RANKS=("california","hazen","weibull_normal","cunnane","sevruk","adamowski")
DISTS=("normal","lognormal","weibull","gamma","gumbel","exponential")
def scenario(main):
    data="podaci/ucestalost/pozitivan.csv"
    p=project("QA Vjerovatnoće",OUT/data)
    page=p.central_widget
    files=[]
    for dist in DISTS:
        for rank in RANKS:
            tag=rank+"-"+dist
            tab(p.tabs,0)
            choose(page.sources,0)
            select(page.series,"Deficit")
            method(page,rank,add=False)
            values=configure(page,[(0,2),(1,10)],dist,shot=tag+"-izbor")
            click(page.add)
            panel=calculate(p)
            current=Path(panel.history.currentData())
            obj=read(current)
            m=obj["method"]
            r=obj["rows"][0]
            shot=snap(tag+"-rezultat",p)
            details=[m["id"],m["distribution"],m["series"],m["parameters"],r["inputs"],r["value"],r["outputs"]]
            unique=current not in files
            files.append(current)
            check("DIST-"+LANG+"-"+tag,"Učestalost","Februar, izbor rangiranja i raspodjele",
                  [rank,dist,"Deficit",10,30,"28 i 29 dana"],details,unique and m["id"]==rank and
                  m["distribution"]==dist and m["series"]=="Deficit" and r["month"]==2 and r["inputs"]=={"period":10,"n":30}
                  and len(r["plotting_positions"])==30 and len(r["series"])==30 and isfinite(r["value"])
                  and len(r["outputs"])==3 and panel.table.rowCount()==1 and page.sources.count()==1,
                  proof=shot,data=data,kind="GUI 36")
            if rank=="weibull_normal":
                xlsx=APP/(tag+".xlsx")
                export(panel,xlsx,fmt="xlsx")
                loc=OUT/"izvozi"/CASE
                loc.mkdir(exist_ok=True)
                shutil.copyfile(xlsx,loc/xlsx.name)
    close_project(p)
    p=open_project("QA Vjerovatnoće")
    check("DIST-"+LANG+"-otvori","Učestalost","Ponovo otvori projekat sa 36 statističkih rezultata",
          "36 zapisa i samo izvorni mjesečni podaci",[p.calculations.history.count(),p.central_widget.sources.count()],
          p.calculations.history.count()==36 and p.central_widget.sources.count()==1,proof=snap("otvoren",p),data=data,kind="GUI")
    close_project(p)
    shutil.copytree(APP/"projects",OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(8,"GUI 36 kombinacija "+LANG)
if __name__=="__main__":start(scenario)
