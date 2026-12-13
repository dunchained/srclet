"""Svaki sačuvani korak u 120 tridesetogodišnjih GUI lanaca protiv odvojene reference."""
from ocjena import *
from plan import readcsv
def compare():
    plan=read("podaci/lanci.json")
    cases={t["id"]:t for t in plan["koraci"] if t["group"] in
      ("ET kao ulaz","samostalna ET","ET → bilans","bilans → q24","bilans → učestalost") and t["field"]=="Deficit"}
    expected={r["id"]:r for r in chunks("reference/lanci.jsonl.gz") if r["id"] in cases}
    b=Book("brojevi_parovi_gui")
    for lang in ("ba","en","fr"):
        directory=OUT/f"projekti/parovi_{lang}"
        tuples=set()
        for row in load("logovi/parovi_"+lang+"_lanac.jsonl").splitlines():
            climate,et,wb,folder,sequence=json.loads(row)
            tuples.add((et,wb))
            source=plan["izvori"][climate]
            inputs=readcsv(OUT/source)
            steps=[climate+"."+et,climate+"."+et+"."+wb]
            steps.extend([steps[1]+".q24",steps[1]+".weibull_normal.Deficit"])
            parent=""
            for idx,((code,count,base),key) in enumerate(zip(sequence,steps,strict=True)):
                path=directory/folder/"results"/base
                obj=read(path)
                exp=expected[key]
                task={**cases[key],"meta":{}}
                assert code==task["method"]==obj["method"]["id"]
                b.begin("GP-"+lang+"-"+et+"-"+wb+"-"+str(idx+1),code,task["group"],source,
                      kind="Numerika GUI parovi",lang=lang,params=config(task),record=rel(path),
                      dist=task["dist"] if idx==3 else "",comment=key)
                b.one("veza","prethodni",parent,obj["input_result"],"csv","—")
                parent=base
                compare_rows(b,task,inputs,exp,obj)
                if idx<3:
                    inputs=[{**r,("ET0","Deficit","q24")[idx]:exp["output"][period(r)]["value"]} for r in inputs]
        assert len(tuples)==40,tuples
    b.close()
    join()
if __name__=="__main__":compare()
