"""Kontrolni direktni pozivi za poruke koje više ne dopiru do aktivnog sučelja."""
from okvir import *
from unittest.mock import patch
from plambas import monthly_data as files
from plambas.formulas import Q24
from plambas.hydrology import BALANCE, FREQUENCY
from plambas.monthly_results import calculate,project_methods
from plambas.frequency import frequency_result
def run():
    verify()
    catalog={m["id"]:m for m in project_methods()}
    where=APP/"projects"
    m=dict(Year=2024,Month=8,Tmean=20,Deficit=10,ET0=30,PRCP=15)
    report={}
    def reject(key,label,fn,want,kind="Direktna integracija",exc=ValueError):
        try:
            value=fn()
            text="Prihvaćeno · "+str(value)[:360]
            ok=False
        except Exception as e:
            text=type(e).__name__+" · "+str(e).replace(str(where),"<projects>")
            ok=isinstance(e,exc) and want in str(e)
        report[key]=text
        check("GRN-"+key,"Zaštita · "+label,"Namjerno pogrešan ulaz · "+key,"Odbijanje · "+want,
              text,ok,proof="logovi/grane.json",data="testovi/grane.py",kind=kind,lang="—")
    reject("ime","create_project",lambda:files.create_project(where,"..",{},[m]),"Invalid project name.")
    target=where/"QA postojao"
    target.mkdir()
    reject("postoji","create_project",lambda:files.create_project(where,target.name,{},[m]),target.name,exc=FileExistsError)
    other="QA drugi"
    save=files.save_json
    def concurrent(*args,**kwargs):
        save(*args,**kwargs)
        (where/other).mkdir()
        (where/other/"oznaka").write_text("OK",encoding="utf8")
    with patch.object(files,"save_json",side_effect=concurrent):
        reject("zauzet","create_project",lambda:files.create_project(where,other,{},[m]),other,"Integracija simulacija",FileExistsError)
    rest=sorted(str(p.relative_to(where)) for p in where.rglob("*"))
    check("GRN-skladiste","Zaštita · create_project","Nakon simulirane trke dvije instance",
          "Uklonjen radni direktorij, ostao tuđi fajl oznaka",rest,len(rest)==3 and (where/other/"oznaka").read_text()=="OK",
          proof="logovi/grane.log",lang="—",kind="Integracija simulacija")
    reject("dupli","mapped_rows",lambda:files.mapped_rows(list(m),[list(m.values())]*2),"3 · Duplicate month: 2024-08")
    reject("bez-datuma","period_values",lambda:files.period_values({"Year":2024}),"Invalid year or month.")
    def old(key,method,rows,issue,**kwargs):
        met={**method,"parameters":{**method.get("parameters",{}),**kwargs}}
        reject(key,"stariji "+method["id"],lambda:calculate(met,rows),issue,"Direktno stari kod")
    old("q-minus",Q24,[{**m,"Deficit":-1}],"Deficit must be non-negative.")
    old("q-prazno",Q24,[{**m,"Deficit":None}],"No calculable months.")
    old("bilans-kapacitet",BALANCE,[m],"Invalid soil",capacity=0)
    old("bilans-prekid",BALANCE,[m,{**m,"Month":10}],"consecutive months required")
    old("bilans-kisa",BALANCE,[{**m,"PRCP":-4}],"Tmean, PRCP, ET0")
    old("uc-mjesec",FREQUENCY,[m],"Invalid month",month=14)
    old("uc-dupli",FREQUENCY,[m,m],"duplicate or negative")
    old("uc-nedovoljno",FREQUENCY,[m],"1 / 10 years")
    reject("sirina","HS",lambda:calculate(catalog["hs"],[{**m,"Φ":104}]),"Invalid latitude.")
    reject("vlaga","Turc",lambda:calculate(catalog["turc"],[{**m,"RHmean":101,"Rs":16}]),"RH (0–100%)")
    opt=dict(parameters=dict(month=8,years=5),distribution="lognormal",series="Deficit",
             expression=["Divide","r",["Add","n",1]])
    data=[dict(Year=1995+i,Month=8,Deficit=v) for i,v in enumerate([1e-250,1e-235,1e270,1e295,1e305])]
    reject("uc-inf","Lognormalna, ekstrem izvan fizičke domene",lambda:frequency_result(opt,data),"Non-finite result.")
    reject("uc-prob","Rangiranje",lambda:frequency_result(dict(opt,expression=["Add","r",1]),data),"Invalid probability.")
    dump("logovi/grane.json",report)
    verify()
    progress(10,"Negativni direktni pozivi i simulacija zauzimanja direktorija")
if __name__=="__main__":run()
