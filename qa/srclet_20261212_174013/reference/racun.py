"""Kontrola u posebnom tumaču. Nema pristupa rezultatima SRCLET."""
from plan import OUT
from priroda import evaluate
import sys,gzip,json,time
from collections import Counter
def independent(t,rows):
    if t["reject"]:return {"odbij":True}
    try:
        out=evaluate(t["method"],rows,t["meta"],t["p"],t["field"],t["dist"],t["variant"])
        return {"output":out} if any(x["value"] is not None for x in out.values()) else {"odbij":True,"razlog":"Nema potpunih redova"}
    except (ValueError,ArithmeticError) as e:
        return {"error":f"{type(e).__name__} {e}"}
def run():
    inputs=json.loads((OUT/"podaci/serije.json").read_text(encoding="utf8"))
    tasks=json.loads((OUT/"podaci/slucajevi.json").read_text(encoding="utf8"))
    cnt=Counter()
    with gzip.open(OUT/"reference/ocekivano.jsonl.gz","wt",encoding="utf8") as f:
        for t in tasks:
            result=independent(t,inputs[t["data"]])
            print(json.dumps({"id":t["id"],**result},ensure_ascii=False,allow_nan=False),file=f)
            cnt[next(iter(result))]+=1
            if "error" in result:print(t["id"],result)
    assert not any(k.split(".")[0] in {"srclet","plambas","mortys","windows","widgets"} for k in sys.modules)
    print(cnt)
if __name__=="__main__":run()
