"""Dijagnostičko ponavljanje nakon ispravke čekanja upravitelja prozora. Inače koristiti paket.py."""
from okvir import *
from ekrani import SCREENS,name
from izvrsi import execute
import ast
def work():
    records=OUT/"logovi/pokusaji"/("stabilnost_"+str(time.time_ns()))
    records.mkdir(parents=True)
    for f in ("inventar/prikaz.csv","inventar/oznake.csv","testovi/pregled_izvornog_kruga.txt"):
        if (OUT/f).is_file():shutil.copy2(OUT/f,records/Path(f).name)
    rows=[(name(v),"prikaz.py",*v) for v in SCREENS]
    rows.extend((f"dodatni_{size.split('x')[0]}_{l}","dodatni_prikaz.py",size,"1",l)
          for size in ("1366x768","1920x1080") for l in ("ba","en","fr"))
    for group,script,size,scale,lang in rows:
        if sys.argv[1:] and group not in sys.argv[1:]:continue
        prev=OUT/"snimci"/group
        if prev.exists():prev.rename(records/group)
        measurements=OUT/"logovi"/(group+("_mjere.csv" if script=="prikaz.py" else "_dopunske.csv"))
        if measurements.exists():measurements.rename(records/measurements.name)
        code=1
        for _ in range(2):
            code=execute(group,script,lang=lang,size=size,scale=scale,offline=True,cold=True,timeout=420)
            if code==0:
                assert all(min(ast.literal_eval(r["Okvir"])[2:])>40 for r in csvdata(measurements))
                break
        line("logovi/ponovljeni_prikaz.jsonl",[group,code,rel(records/group)])
    progress(10,"Ponovljena mjerenja s potvrdom izloženosti, stabilnim okvirom i zasebnim redovima teksta.")
if __name__=="__main__":work()
