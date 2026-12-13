"""Potpuni ručni tok, praznine i količine iz dva aktivna prozora uspoređene sa referencom."""
from ocjena import *
from plan import readcsv
def run():
    langset=("ba","en","fr")
    book=Book("brojevi_dodaci")
    reg=read("podaci/lanci.json")
    src="examples/methods/workflow.csv"
    work=readcsv(ROOT/src)
    for task,e in zip(reg["koraci"],chunks("reference/lanci.jsonl.gz"),strict=True):
        if task["group"]!="uputstvo":continue
        mid=task["method"]
        task["meta"]={}
        for lang in langset:
            folder=OUT/"projekti"/("rucnitok_"+lang)
            log,=[p for p in folder.rglob("results/*.json") if read(p)["method"]["id"]==mid]
            book.begin("NR-"+lang+"-"+mid,mid,"Ručni tok",src,field=task["field"],params=config(task),
                       dist="normal" if mid=="weibull_normal" else "",lang=lang,kind="Numerika GUI",record=rel(log))
            compare_rows(book,task,work,e,read(log))
        if mid in ("fao56","mccabe2007"):
            for w in work:
                value=e["output"][period(w)]["value"]
                w["ET0" if mid=="fao56" else "Deficit"]=value
    for lang in langset:
        for mode,seq in [("prvi",[None,10,20,0]),("sredina",[10,None,20,0]),("potpun",[10,30,20,0])]:
            folder=OUT/"projekti"/("praznine_"+lang)
            p,=(folder/("QA "+mode)/"results").glob("*.json")
            rec=read(p)
            book.begin("NR-"+lang+"-objava-"+mode,"QAMISS","Praznine",rel(folder/(mode+".csv")),
                       source="QA · ručno 2D i 2D + 1 za redove s mjerenjem, testovi/praznine.py",unit="mm",
                       variant=mode,record=rel(p),lang=lang,kind="Numerika GUI")
            for j,(v,r) in enumerate(zip(seq,rec["rows"],strict=True)):
                date=f"2024-0{j+1}"
                book.one(date,"datum",date,norm_period(r),"csv","—")
                book.one(date,"D",v,r["inputs"]["D"],"prosto","mm")
                book.one(date,"QAprvi",None if v is None else 2*v,r.get("outputs",{}).get("QAprvi"),"prosto","mm")
                book.one(date,"value",None if v is None else 2*v+1,r["value"],"prosto","mm",main=True)
            book.end("2024-01 – 2024-04",4)
        folder=OUT/"projekti"/("konflikti_"+lang)
        for p in sorted((folder/"results").glob("*.json")):
            rec=read(p)
            digit="raniji" if rec["rows"][0]["inputs"]["D"]==24.192 else "noviji"
            book.begin("NR-"+lang+"-isti-"+digit,"q24","Istovremeno",rel(folder/"inputs.json"),
                       variant=digit,record=rel(p),lang=lang,kind="Numerika GUI",
                       comment="Na disku je u trenutku potvrde prvom mjesecu upisano 241,92 mm. Račun se ovdje ocjenjuje prema važećim podacima. Za 24,192 stari račun je aritmetički ispravan.")
            for expected,r in zip([1,.1,.1,.1],rec["rows"],strict=True):
                book.one(norm_period(r),"value",expected,r["value"],"prosto",main=True)
            book.end("2023-02 – 2024-07",4)
    book.close()
    join()
if __name__=="__main__":run()
