"""Prati izvorni podatak, derivacije, ponovno otvaranje i XLSX do kraja."""
from okvir import *
from openpyxl import load_workbook
from izvoz import workbook
from historija import rounded,label,files
from ocjena import chunks,precise
def trace():
    (OUT/"provjere/trag.jsonl").unlink(missing_ok=True)
    dataset="examples/methods/workflow.csv"
    with (ROOT/dataset).open(encoding="utf8") as f:raw=list(csv.DictReader(f))[7]
    expected={d["id"].split(".")[-1]:d["output"] for d in chunks("reference/lanci.jsonl.gz") if d["id"].startswith("workflow.")}
    expected["weibull_normal"]=expected["Deficit"]
    log=[]
    for l in ("ba","en","fr"):
        name="tok_"+l
        root=OUT/"projekti"/name/("QA Tok "+l)
        result={read(p)["method"]["id"]:p for p in files(name)}
        book=load_workbook(root/"data.xlsx",read_only=True,data_only=True)
        data=list(book["data_input"].values)
        book.close()
        source=dict(zip(data[1],data[9]))
        passed=all(float(x)==float(source[k]) for k,x in raw.items())
        check("TRAG-"+l+"-ulaz","Ulaz","Red 9 workflow.csv → red 10 data_input","Svih 13 ulaza, PRCP 52,53 mm",
              source,passed,data=dataset,proof=rel(root/"data.xlsx"),lang=l,kind="Trag",group="trag")
        for mid in ("fao56","mccabe2007","q24","weibull_normal"):
            file=result[mid]
            rec=read(file)
            summary=mid=="weibull_normal"
            i=0 if summary else 7
            stamp="zbir" if summary else "2000-08"
            r=rec["rows"][i]
            key=name+("_nastavak" if summary else "")
            snap_path=f"logovi/{key}_{mid}_tabela.json"
            shown=read(snap_path)["redovi"][i]
            unit=label(rec["method"]["unit"],l)
            exp=expected[mid][stamp]
            export=OUT/"izvozi"/name/(mid+".xlsx")
            tab,chart,meta=workbook(export)
            main=next(j for j,k in enumerate(tab[0]) if "[" in k)
            got=tab[i+1][main]
            ok=precise(exp["value"],r["value"],"eto")[4] and rounded(shown[2],r["value"],l,unit)[0] and precise(r["value"],got,"xlsx")[4]
            if summary:
                ok &= r["series"][0]==[2000,read(result["mccabe2007"])["rows"][7]["value"]]
                ok &= rec["input_result"]==result["mccabe2007"].name
            log.append([l,mid,stamp,"glavni",unit,exp["value"],r["value"],shown[2],got,rec["formula_revision"],rec["input_result"],
                       rel(file),snap_path,rel(export),i+2,main+1,ok])
            for j,(k,x) in enumerate(r.get("outputs",{}).items(),4):
                v=tab[i+1][tab[0].index(k)]
                match=precise(exp[k],x,"bilans")[4] and rounded(shown[j],x,l,"")[0] and precise(x,v,"xlsx")[4]
                log.append([l,mid,stamp,k,"L/s/ha" if k.startswith("q24") else "mm",exp[k],x,shown[j],v,
                     rec["formula_revision"],rec["input_result"],rel(file),snap_path,rel(export),i+2,tab[0].index(k)+1,match])
                ok &= match
            check("TRAG-"+l+"-"+mid,mid,"Avgust 2000. ili učestalost poslije novog pokretanja",
                  exp["value"],[r["value"],shown[2],got],bool(ok),proof="inventar/trag.csv",data=dataset,lang=l,group="trag",kind="Trag")
    write_table("inventar/trag.csv",["Jezik","ID","Period","Izlaz","Jedinica","Referenca","Zapis","Ekran","XLSX",
      "SHA256","Roditelj","Datoteka","Prikaz","Radna knjiga","Red","Kolona","Provjereno"],log)
    progress(9,"Put jednog iznosa od ulaza kroz dva pokretanja i četiri zapisa")
if __name__=="__main__":trace()
