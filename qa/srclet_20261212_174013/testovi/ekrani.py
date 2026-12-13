from concurrent.futures import ThreadPoolExecutor
from itertools import product
from okvir import OUT,read,progress
from izvrsi import execute
import sys

SCREENS=list(product(("1920x1080","1366x768","1280x720"),("1","1.25","1.5"),("ba","en","fr")))
def name(case):
    size,scale,lang=case
    return f"ekran_{size.split('x')[0]}_{int(100*float(scale))}_{lang}"
def run(case):
    size,scale,lang=case
    return execute(name(case),"prikaz.py",size=size,scale=scale,lang=lang,offline=True,cold=True,timeout=180)
def run_all(resume=True):
    jobs=[c for c in SCREENS if not resume or not (OUT/f"logovi/{name(c)}_mjere.csv").exists()]
    with ThreadPoolExecutor(max_workers=3) as pool:
        codes=list(pool.map(run,jobs))
    progress(6,"Provjera 27 kombinacija rezolucije, mjerila i jezika")
    return int(any(codes))
if __name__=="__main__":sys.exit(run_all())
