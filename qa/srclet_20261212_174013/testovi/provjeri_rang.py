"""Provjera ispravnog kontrolnog slučaja i odbijanja nevažećih vjerovatnoća."""
from ocjena import *
def run():
    expected=read("reference/pozicije.json")
    book=Book("brojevi_rang")
    for lang in ("ba","en","fr"):
        root=OUT/"projekti"/("dijagnostika_"+lang)/"QA pozicije"/"results"
        records=sorted(root.glob("*.json"))
        seen=set()
        for f in records:
            rec=read(f)
            m=rec["method"]["symbol"]
            row,=rec["rows"]
            years=int(row["inputs"]["period"])
            seen.add((m,years))
            date="avgust T"+str(years)
            key=f"RNG-{lang}-{m}-{years}"
            book.begin(key,m,"Smjer rangova","podaci/ucestalost/pet.csv",variant="normalna",params={"T":years,"mjesec":8},
                kind="Numerika GUI",lang=lang,record=rel(f),unit="mm/mjesec",
                source="reference/pozicije.py · pet različitih vrijednosti, simetrija normalne raspodjele, §8",
                comment=("Za nevažeće vjerovatnoće ocjenjuje se samo domen. Nema jednoznačnog kvantila."
                    if m!="QAINC" else "Pozitivna kontrola za strogo rastuće vjerovatnoće prevazilaženja."))
            valid=all(x>y and 0<=p<q<=1 for (x,p),(y,q) in zip(row["plotting_positions"],row["plotting_positions"][1:]))
            book.one(date,"domena","ispravna" if valid else "odbijanje","ispravna" if valid else "upisano "+str(row["value"]),
                     u="—",main=True)
            if m=="QAINC":
                ref=expected[str(years)]
                for i,((x,q),(v,p)) in enumerate(zip(ref["parovi"],row["plotting_positions"],strict=True),1):
                    book.one(date,"v"+str(i),x,v,"prosto","mm")
                    book.one(date,"p"+str(i),q,p,"rang","1")
                book.one(date,"RMSE",ref["RMSE"],row["outputs"]["RMSE"],"regresija")
                book.one(date,"q24",ref["q"],row["outputs"]["q24 (31 d, L/s/ha)"],"regresija","L/s/ha")
                book.one(date,"value",ref["vrijednost"],row["value"],"regresija",main=True)
            book.end("1995-08 – 1999-08",5)
        assert all(("QAINC",t) in seen for t in (2,5))
    book.close()
    join()
if __name__=="__main__":run()
