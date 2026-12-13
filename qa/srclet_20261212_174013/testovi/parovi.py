"""Fizički odabir svih 8 × 5 lanaca za po jednu tridesetogodišnju klimu na jeziku."""
from gui import *
from okvir import progress
import shutil
ETS=("fao56","thor","thor_printed","turc","hs","traj","ahs","atraj")
WBS=("thor_wb","palmer","alley","dingman","mccabe2007")
def scenario(main):
    climate={"ba":"kontinentalna","en":"suha","fr":"planinska"}[LANG]
    data="podaci/klima/"+climate+".csv"
    dest=OUT/"projekti"/CASE
    if dest.exists():shutil.rmtree(dest)
    dest.mkdir()
    for et in ETS:
        name="QA 360 "+et
        p=project(name,OUT/data)
        page=p.central_widget
        proj=p.calculations.project
        for wb in WBS:
            tab(p.tabs,0)
            if page.sources.currentIndex():choose(page.sources,0)
            assert page.queue.count()==0
            tag=et+"-"+wb
            seq=[et,wb,"q24","weibull_normal"]
            action=" → ".join(seq)
            for mid in seq:
                if mid=="weibull_normal":select(page.series,"Deficit")
                if mid not in tree_items(page):
                    check("PAR-"+LANG+"-"+tag,"Odabir metoda",action,"Dostupno",list(tree_items(page)),False,
                        data=data,proof=snap("prekid-"+tag,p),kind="GUI parovi")
                    while page.undo.isEnabled():click(page.undo)
                    break
                method(page,mid)
            else:
                if wb=="mccabe2007":snap("izbor-"+et,p)
                folder=proj/"results"
                old=set(folder.glob("*.json"))
                panel=calculate(p)
                last=Path(panel.history.currentData())
                files=set(folder.glob("*.json"))-old
                current=last
                ordered=[]
                while current and current in files:
                    rec=read(current)
                    prev=rec["input_result"]
                    ordered.append((rec["method"]["id"],len(rec["rows"]),current.name))
                    files.remove(current)
                    current=folder/prev if prev else None
                ordered.reverse()
                img=snap("rezultat-"+tag,p)
                check("PAR-"+LANG+"-"+tag,"Odabir metoda",action,"360 + 360 + 360 mjesečnih, jedan zbir i veze",
                       [v[:2] for v in ordered],not files and not current and [v[0] for v in ordered]==seq and
                       [v[1] for v in ordered]==[360,360,360,1] and panel.result["rows"][0]["inputs"]=={"n":30,"period":10}
                       and panel.result["method"]["series"]=="Deficit",data=data,proof=img,kind="GUI parovi")
                line(f"logovi/{CASE}_lanac.jsonl",[climate,et,wb,name,ordered])
        close_project(p)
        shutil.copytree(proj,dest/name)
        progress(8,"Kombinacije GUI 360 mjeseci "+LANG+" "+et)
if __name__=="__main__":start(scenario)
