"""Priprema za odvojeni vizuelni pregled rasporeda. Sama izrada ne dokazuje da je slika pročitana."""
from kontakt import contact
from okvir import *
import os
def run():
    base=OUT/"snimci/listovi"
    base.mkdir(exist_ok=True)
    os.environ["MAGICK_THREAD_LIMIT"]="1"
    original=[]
    for path in sorted((OUT/"logovi").glob("ekran_*_mjere.csv")):
        k=path.stem[:-6]
        if sys.argv[1:] and not any(k.startswith(c) for c in sys.argv[1:]):continue
        rows=csvdata(path)
        if len(rows)!=29:continue
        states=[r["Stanje"] for r in rows]
        target=base/(k+".jpg")
        if not target.exists() or target.stat().st_mtime<path.stat().st_mtime:
            contact(k,",".join(states),5,240,136,whole=True,output=target)
        print(k,flush=True)
    for path in sorted((OUT/"logovi").glob("dodatni_*_dopunske.csv")):
        k=path.stem[:-9]
        if sys.argv[1:] and not any(k.startswith(c) for c in sys.argv[1:]):continue
        rows=csvdata(path)
        states=["detalj-"+r["Stanje"] for r in rows]+["meni-zatvori-0"]
        target=base/(k+".jpg")
        if not target.exists() or target.stat().st_mtime<path.stat().st_mtime:
            contact(k,",".join(states),2,535,274,whole=True,output=target)
        print(k)
if __name__=="__main__":run()
