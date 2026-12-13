"""Direktna mjerenja u privremenoj kopiji. Nema pristupa referentnim rezultatima."""
from okvir import *
import gzip,math,traceback
from copy import deepcopy
from scipy import optimize
from plambas.monthly_results import project_methods,calculate
from plambas.method_series import day_geometry
from plambas.hydrology import FAO,BALANCE,FREQUENCY
def measure():
    verify()
    methods={m["id"]:m for m in project_methods()}
    tests=read("podaci/slucajevi.json")
    inputs=read("podaci/serije.json")
    diags=[]
    ls=optimize.least_squares
    def observed(*args,**kwargs):
        fit=ls(*args,**kwargs)
        diags.append({"uspjeh":bool(fit.success),"status":int(fit.status),"razlog":fit.message,"pozivi":int(fit.nfev),
                      "oblik":math.exp(fit.x[0]),"skala":math.exp(fit.x[1]),"SSE":float(2*fit.cost),
                      "optimalnost":float(fit.optimality),"rub":fit.active_mask.tolist()})
        return fit
    optimize.least_squares=observed
    nerr=0
    with gzip.open(OUT/"logovi/dobijeno.jsonl.gz","wt",encoding="utf8") as f:
        for i,t in enumerate(tests):
            if i%250==0:print(i,len(tests),t["id"],flush=True)
            m=deepcopy(methods[t["method"]])
            m["parameters"].update(t["p"])
            if m.get("engine")=="frequency":
                m.update(series=t["field"],distribution=t["dist"])
            diags.clear()
            actual={"id":t["id"],"diag":diags,"unit":m["unit"]}
            try:
                record=calculate(m,deepcopy(inputs[t["data"]]),t["meta"])
                actual.update(rows=record["rows"],sha=record["formula_revision"])
            except Exception as e:
                nerr+=1
                actual.update(error=f"{type(e).__name__}: {e}")
                if not isinstance(e,ValueError):traceback.print_exc()
            print(json.dumps(actual,ensure_ascii=False,allow_nan=False),file=f)
    optimize.least_squares=ls
    print("Odbijanja ili greške",nerr,flush=True)
    other={}
    for m,tag in [(FAO,"BANGKOK"),(BALANCE,"WB-mccabe2007"),(FREQUENCY,"EX-weibull_normal")]:
        d=next(t["data"] for t in tests if t["id"]==tag)
        other[tag]=calculate(m,inputs[d])
    for case in ["BANGKOK","MEO-sunce","CL-fao56-planinska","CL-fao56-kontinentalna","CL-fao56-suha"]:
        data=inputs[next(t["data"] for t in tests if t["id"]==case)]
        other["sunce-"+case]=[day_geometry(r["Year"],r["Month"],r["Φ"]) for r in data]
    dump("logovi/dodatni_moduli.json",other)
    verify()
if __name__=="__main__":measure()
