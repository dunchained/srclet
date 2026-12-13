"""Jedinica nizova izvedenih iz drugih rezultata i prihvatanje neprimjerenog koeficijenta."""
from gui import *
from okvir import progress
from odabir import configure
import shutil
def scenario(main):
    loc=OUT/"izvozi"/CASE
    loc.mkdir(exist_ok=True)
    for field,file,methods,expected in [
        ("q24","podaci/ucestalost/pozitivan.csv",["q24"],"L/s/ha"),
        ("qDay","podaci/lanci/dnevni.csv",["q_daily"],"L/s/ha"),
        ("ST","examples/methods/workflow.csv",["fao56","mccabe2007"],"mm"),
        ("Tmean","examples/methods/workflow.csv",[],"°C")]:
        f=(APP if file.startswith("examples/") else OUT)/file
        p=project("QA Jedinica "+field,f)
        page=p.central_widget
        for mid in methods:method(page,mid)
        select(page.series,field)
        method(page,"weibull_normal",add=False)
        treeunit=page.tree.currentItem().text(2)
        snap(field+"-izbor",p)
        click(page.add)
        panel=calculate(p)
        path=Path(panel.history.currentData())
        obj=read(path)
        m=obj["method"]
        value=panel.table.item(0,2).text()
        shot=snap(field+"-zapis",p)
        report=[m["series"],treeunit,value,panel.result_details.text()]
        for ext in ("csv","txt","tsv","xlsx"):
            temp=APP/(field+"."+ext)
            export(panel,temp,fmt=ext)
            shutil.copyfile(temp,loc/temp.name)
        check("DIM-"+LANG+"-"+field,"Učestalost","Izbor niza "+field+", prikaz i izvoz",
            expected,report,m["series"]==field and m["unit"]==expected and expected in value,
            proof=shot,data=file)
        close_project(p)
    for mid,key,new in [("hs","kRs",-.4),("rs_est","kRs",-.4),("q_daily","seconds",86401)]:
        file="podaci/minimalni/"+mid+".csv"
        p=project("QA Koef "+mid,OUT/file)
        page=p.central_widget
        method(page,mid,add=False)
        accepted=configure(page,[(0,new)],shot=mid+"-unos")
        click(page.add)
        panel=calculate(p)
        hit=snap(mid+"-rezultat",p)
        rec=read(Path(panel.history.currentData()))
        check("DOMGUI-"+LANG+"-"+mid,"Koeficijenti",key+"="+str(new),"Odbiti ili objasniti neprimjerenu vrijednost",
             [accepted,rec["method"]["parameters"],panel.table.item(0,2).text()],rec["method"]["parameters"][key]!=new,proof=hit,data=file)
        close_project(p)
    shutil.copytree(APP/"projects",OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(8,"Jedinice nizova i granice koeficijenata "+LANG)
if __name__=="__main__":start(scenario)
