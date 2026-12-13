"""Provjere ručnih primjera, rezultata kroz GUI i direktne evaluacije."""
from ocjena import *
def formulas():
    b=Book("brojevi_izrazi")
    outcomes=read("logovi/izrazi.json")
    for t in read("podaci/izrazi.json"):
        tag=t["id"]
        b.begin("IZ-"+tag,"evaluator","Operacije","podaci/izrazi.json",kind="Evaluator",source="Elementarna aritmetika i identiteti, uglovi u radijanima",
            variant=t["vrsta"],params={"izraz":t["izraz"],**t["kontekst"]},unit="1",record="logovi/izrazi.json")
        a=outcomes[tag]
        if t["odbij"]:
            ok=a.get("greška","").split(" · ")[0] in ("SyntaxError","ValueError")
            b.one("—","odbijanje","Odbiti",a.get("greška",a.get("rezultat")),"csv","—",force="PASS" if ok else "FAIL",main=True)
        else:
            b.one("—","value",t["ocekivano"],a.get("rezultat",a.get("greška")),"korijen",main=True)
        b.end("—",1)
    b.close()

def gui():
    b=Book("brojevi_vlastite")
    exp=read("reference/rucni_primjeri.json")
    for lang in ("ba","en","fr"):
        done=set()
        for stage in ("","_nastavak"):
            prefix=f"vlastite_{lang}"
            for l in load("logovi/"+prefix+stage+"_lanac.jsonl").splitlines():
                tag,sym,path,flow,image,output=json.loads(l)
                case=tag+"-"+sym
                t=exp[case]
                t.update(method=sym,group="Vlastite")
                assert case not in done
                done.add(case)
                file=f"projekti/{prefix}/{path}"
                rec=read(file)
                b.begin("NV-"+lang+"-"+case,sym,"Vlastite",t["ulaz"],kind="Numerika GUI",source="Zadatak §7 · reference/vlastite.py",
                     variant=tag,params=t["p"],record=file,lang=lang,comment=t["opis"])
                for k,v in t["p"].items():b.one("postavke",k,v,rec["method"]["parameters"].get(k),"koef","1")
                if sym=="QASTATE":
                    for r in rec["rows"]:b.one(norm_period(r),"objave",["Aqa","Sqa"],sorted(r["outputs"]),"csv","—")
                if tag=="rucno" and sym in ("q24","QAHYD"):
                    for r,y in zip(rec["rows"],(.01866786141,.18667861410,0,.07467144564),strict=True):
                        b.one(norm_period(r),"q24 (približno)",y,r["value"],"zadatak",main=True)
                compare_rows(b,t,t["rows"],t,rec)
        assert done==set(exp)
    b.close()
if __name__=="__main__":
    formulas()
    gui()
    join()
