"""Dodatne stvarne provjere dvije ET, uvezenih parova i kalibracije."""
from gui import *
from okvir import progress
import math,shutil,csv
def scenario(main):
    folder=OUT/"projekti"/CASE
    folder.mkdir(exist_ok=True)
    def keep(p):
        path=p.calculations.project
        close_project(p)
        if (folder/path.name).exists():shutil.rmtree(folder/path.name)
        shutil.copytree(path,folder/path.name)
    source="podaci/klima/kontinentalna.csv"
    p=project("QA Poređenje",OUT/source)
    page=p.central_widget
    ref={}
    stats=("mbe","mae","sd2","rmse","r2")
    for seq,tag in [(("fao56","hs"),"prvo-fao"),(("hs","fao56"),"prvo-hs"),((),"uvoz")]:
        if not seq:
            keep(p)
            p=project("QA Uvezeni parovi",OUT/"podaci/lanci/parovi-kontinentalna-hs.csv")
            page=p.central_widget
        tab(p.tabs,0)
        choose(page.sources,0)
        for m in (*seq,*stats):method(page,m)
        shot=snap("izbor-"+tag,p)
        panel=calculate(p)
        path=Path(panel.history.currentData())
        steps={}
        while True:
            r=read(path)
            m=r["method"]["id"]
            steps[m]=r
            if not r["input_result"]:break
            path=path.parent/r["input_result"]
        vals=[steps[m]["rows"][0]["value"] for m in stats]
        if not ref:ref.update(steps)
        ok=True
        for m in stats:
            old=ref[m]["rows"][0]
            new=steps[m]["rows"][0]
            ok &= (new["inputs"]=={"n":360} and math.isclose(old["value"],new["value"],abs_tol=1e-11,rel_tol=1e-11)
              and len(new["series"])==360 and all(math.isclose(x,y,abs_tol=1e-11,rel_tol=1e-11)
                        for v,w in zip(old["series"],new["series"]) for x,y in zip(v,w)))
        check("DV-"+LANG+"-"+tag,"Dvije ET","Dodaj redom "+" → ".join((*seq,*stats)),
              "Pet mjera, po 360 parova, ista vrijednost u oba redoslijeda i pri uvozu",vals,ok,
              proof=snap(tag,p),data=source if seq else "podaci/lanci/parovi-kontinentalna-hs.csv")
    keep(p)
    inputs=read("podaci/serije.json")
    for mode,station,coefs in [("tabela","Bihać",(.14,16.7)),("uvezeno","Bihać",(.23,10.7)),
                               ("tabela","QA nema",None),("uvezeno","QA nepoznata",(.23,10.7))]:
        file=APP/("stanica-"+mode+".csv")
        row=inputs["stanica-"+mode][0]
        with file.open("w",encoding="utf8",newline="") as fp:
            w=csv.DictWriter(fp,list(row))
            w.writeheader()
            w.writerow(row)
        tag=mode+"-"+station
        shutil.copy2(file,folder/file.name)
        p=project("QA "+tag,file,meta={"weather_station":station})
        page=p.central_widget
        items=tree_items(page)
        present=all(mid in items for mid in ("ahs","atraj"))
        actual={}
        if present:
            method(page,"ahs")
            method(page,"atraj")
            panel=calculate(p)
            for path in (panel.project/"results").glob("*.json"):
                r=read(path)
                iv=r["rows"][0]["inputs"]
                actual.update({k:iv[k] for k in ("kRs","offset") if k in iv})
        ok=(present and coefs==tuple(actual[k] for k in ("kRs","offset"))) if coefs else not {"ahs","atraj"}.intersection(items)
        check("STA-GUI-"+LANG+"-"+tag,"Stanica","AHS i ATRAJ · "+tag,coefs or "Nedostupne",
            actual if present else list(items),ok,proof=snap(tag,p),data=rel(folder/file.name))
        keep(p)
    progress(8,"Dvije ET i kalibracije u prozoru "+LANG)
if __name__=="__main__":start(scenario)
