"""Vidljivost tvrdnji README naspram sačuvanog JSON-a. Samo očitanje već snimljenih Qt tabela."""
from okvir import *
from collections import Counter
def run():
    out=[]
    (OUT/"provjere/detalji.jsonl").unlink(missing_ok=True)
    for r in csvdata("inventar/tabele.csv"):
        l=r["Proba"].split("_")[-1]
        record=read(r["Disk"])
        qt=read(r["Qt tabela"])
        desc=qt.get("details",qt.get("detalji",""))
        m=record['method']
        as_text=json.dumps(qt,ensure_ascii=False)
        keys=qt.get("headers",qt.get("kolone"))
        formula=bool(m.get('latex')) and json.dumps(m['latex'],ensure_ascii=False)[1:-1] in as_text
        revision=record["formula_revision"] in as_text
        period=all(x in as_text for x in record["input_period"])
        parent=record.get("input_result","")
        refer=(parent in as_text) if parent else "N/A"
        positions=record["rows"][0].get("plotting_positions")
        ranks=("N/A" if not positions else len(qt.get("rows",qt.get("redovi")))>=len(positions))
        inputs=[k for k in record["rows"][0]["inputs"] if k in keys]
        out.append([r["Proba"],l,r["Metoda"],formula,revision,period,refer,len(inputs),len(record["rows"][0]["inputs"]),
                    ranks,len(positions or []),r["Qt tabela"],r["Disk"]])
    target="inventar/vidljivost.csv"
    write_table(target,["Proba","Jezik","Metoda","Cijela formula","Revizija","Oznake početka i kraja","Prethodni ID ili N/A",
                 "Ulazi kao vrijednosti u kolonama","Ulaznih ključeva u redu","Redovi rangova","Parova na disku","Qt","JSON"],out)
    for lang in ("ba","en","fr"):
        entries=[r for r in out if r[1]==lang]
        for idx,title,key in [(3,"Cijela zapisana formula","formula"),(4,"Revizija označena punim otiskom","revizija"),
                               (5,"Puna oznaka početka i kraja","period"),(6,"Identitet roditeljskog zapisa","veza"),
                               (9,"Rangovi su dostupni kao redovi","rangovi")]:
            part=[r[idx] for r in entries if r[idx]!="N/A"]
            check("VID-"+lang+"-"+key,"Sačuvani rezultati",title,
                  "Jasan trag odabranog zapisa"+(" prema README.md, red 17" if idx==3 else " · kriterij provjerljivosti"),
                  str(sum(part))+" od "+str(len(part))+" zapisa",bool(part) and all(part),
                  lang=lang,data="inventar/tabele.csv",proof=target,kind="Vidljivost",group="detalji")
        check("VID-"+lang+"-ulazi","Sačuvani rezultati","Prikaz svih ulaznih vrijednosti u odgovarajućim kolonama",
              "Ulazne vrijednosti korištene u računu dostupne uz vrijednosti rezultata",
              str(sum(r[7]==r[8] for r in entries))+" od "+str(len(entries))+" zapisa",
              all(r[7]==r[8] for r in entries),lang=lang,data="inventar/tabele.csv",proof=target,kind="Vidljivost",group="detalji")
    progress(10,"Poređenje obećanja README i dostupnih podataka iz historije")
if __name__=="__main__":run()
