"""Integracija stvarnih readera, diska, slojeva i proračuna. Odvojeno od testa kroz GUI."""
from okvir import *
from plambas.monthly_results import project_methods,calculate,store_result
from plambas.method_series import add_outputs
from plambas.monthly_data import mapped_rows,read_table,create_project,load_project,catalog
import gzip,zipfile,traceback

def run():
    verify()
    plan=read("podaci/lanci.json")
    projects={}
    names={}
    data={}
    previous={}
    catalog_data=catalog()
    methods={m["id"]:m for m in project_methods()}
    for key,src in plan["izvori"].items():
        path=(APP if src.startswith("examples/") else OUT)/src
        labels,raw=read_table(path)
        imported=mapped_rows(labels,raw)
        proj=create_project(APP/"projects",key,{"weather_station":"QA "+key},imported)
        info,heads,rows=load_project(proj)
        projects[key]=proj
        data[key]=rows
        names[key]=None
        previous[key]=None
    def reopen(proj,path):
        history=[]
        seen=set()
        while path:
            assert path.name not in seen and path.parent==proj/"results"
            seen.add(path.name)
            r=read(path)
            history.insert(0,r)
            ptr=r["input_result"]
            path=proj/"results"/ptr if ptr else None
        _,_,rows=load_project(proj)
        for layer in history:rows=add_outputs(rows,layer)
        return rows
    counts={}
    def perform(m,rows):
        try:return calculate(m,rows)
        except Exception as e:
            if not isinstance(e,ValueError):traceback.print_exc()
            return {"error":f"{type(e).__name__}: {e}"}
    reload_cache={}
    with gzip.open(OUT/"logovi/lanci.jsonl.gz","wt",encoding="utf8",compresslevel=4) as out:
        for i,t in enumerate(plan["koraci"]):
            tag,n,prev=t["id"],t["method"],t["prev"]
            if i%100==0:print(i,tag,flush=True)
            proj=projects[tag.split(".")[0]]
            field=t["field"]
            m=dict(methods[n])
            if m.get("engine")=="frequency":
                m.update(parameters=t["p"],series=field,distribution=t["dist"],unit=catalog_data.get(field,("",m["unit"]))[1])
            parent=names[prev]
            rec=perform(m,data[prev])
            serial={"id":tag,"ulaz":parent.name if parent else "izvorni podaci","jedinica":m["unit"]}
            if prev not in reload_cache:
                reload_cache[prev]=reopen(proj,parent)
            resumed=perform(m,reload_cache[prev])
            for k,v in {"ulaz_isti":data[prev]==reload_cache[prev],"izlaz_isti":rec.get("rows")==resumed.get("rows") and
                         rec.get("error")==resumed.get("error"),"revizija_ista":rec.get("formula_revision")==resumed.get("formula_revision")}.items():
                serial[k]=v
            if "error" in rec:
                serial.update(rec)
            else:
                rec.update(input_period=[f"{r['Year']:04}-{r['Month']:02}" for r in (data[prev][0],data[prev][-1])],
                   input_result=parent.name if parent else "",station="QA "+proj.name,station_metadata={"weather_station":"QA "+proj.name})
                path=store_result(proj,rec)
                saved=read(path)
                serial.update(rows=saved["rows"],putanja=str(path.relative_to(APP/"projects")),
                              disk_isti=saved==json.loads(json.dumps(rec)))
                if not m.get("engine"):
                    names[tag]=path
                    data[tag]=add_outputs(data[prev],rec)
                else:
                    serial["zbir_izuzet"]=data[prev]==add_outputs(data[prev],rec)
            counts[t["group"]]=counts.get(t["group"],0)+1
            print(json.dumps(serial,ensure_ascii=False,allow_nan=False,separators=(",",":")),file=out)
    with zipfile.ZipFile(OUT/"projekti/lanci.zip","w",zipfile.ZIP_DEFLATED,compresslevel=3) as archive:
        for path in (APP/"projects").rglob("*"):
            if path.is_file():archive.write(path,path.relative_to(APP/"projects"))
    print(counts)
    verify()
if __name__=="__main__":run()
