"""Poveži geometriju s označenim kopijama. Nema izmjena izvornih ekranskih slika."""
import ast
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from okvir import *
def mark(job):
    source,code,x,y,w,h,reason=job
    dest=OUT/"snimci/oznake"/(code+".png")
    dest.parent.mkdir(exist_ok=True)
    if not dest.exists() or (OUT/source).stat().st_mtime > dest.stat().st_mtime:
        subprocess.run(["magick",str(OUT/source),"-fill","none","-stroke","#fff5e4","-strokewidth","7","-draw",
            f"rectangle {x},{y} {x+w},{y+h}","-stroke","#e32529","-strokewidth","4","-draw",
            f"rectangle {x},{y} {x+w},{y+h}",str(dest)],check=True)
    return [code,source,x,y,w,h,reason,rel(dest)]

def run():
    accepted=set()
    for entry in (load(SCRIPTS/"pregled_izvornog_kruga.txt").splitlines() if not (OUT/"logovi/paket.json").exists() else []):
        group,states,*rest=entry.split()
        for state in states.split(","):
            accepted.add((group,state))
    jobs=[]
    rows=[]
    reasonHit=Counter()
    for p in sorted((OUT/"logovi").glob("ekran_*_mjere.csv")):
        case=p.stem[:-6]
        geom={json.loads(r)[0]:json.loads(r)[8] for r in load("provjere/"+case+".jsonl").splitlines()}
        for r in csvdata(p):
            code=case+"-"+r["Stanje"]
            rect=ast.literal_eval(r["Okvir"])
            screen=ast.literal_eval(r["Radna površina"])
            sw,sh=[int(v) for v in r["Pikseli"].split("x")]
            scale=float(r["Mjerilo"])
            x,y,w,h=rect
            controls=ast.literal_eval(r["Nedostupna dugmad"])
            reason=[]
            if geom["GEOM-"+code]=="FAIL":
                if controls:reason.append("Centar dugmeta izvan ekrana")
                if y+h>screen[3]:reason.append("Donji rub")
                if y<0:reason.append("Gornji rub")
                if x<0 or x+w>screen[2]:reason.append("Bočni rub")
                bottom=sh-52 if y+h>screen[3] else 5
                jobs.append([r["Snimak"],code,5,bottom,sw-10,45,", ".join(reason)])
                if "Bočni rub" in reason:jobs.append([r["Snimak"],code+"-desno",sw-44 if x+w>screen[2] else 4,5,39,sh-10,"Bočni rub"])
                if y<0 and bottom!=5:jobs.append([r["Snimak"],code+"-vrh",5,5,sw-10,33,"Gornji rub"])
            if r["Stanje"]=="brisanje":
                reason.append("Potvrda zaklonjena listom projekata u Openboxu" if accepted else "Provjeriti poziciju potvrde")
                jobs.append([r["Snimak"],code,*[round(v*scale) for v in rect],"Mjesto skrivene potvrde"])
            if r["Stanje"]=="katalog-2" and accepted:reason.append("Preuzak prvi naslov, označen na 1366 × 768")
            if reason:reasonHit.update(reason)
            level="Kontaktni pregled rasporeda iz prvog kruga" if (case,r["Stanje"]) in accepted else "Samo snimljeno"
            rows.append(["GEOM-"+code,level,geom["GEOM-"+code],", ".join(reason) or "Nema odstupanja mjerenog okvira",
                  *r.values()])
    for lang in ("ba","en","fr"):
        c="ekran_1366_100_"+lang
        views={row["naziv"]:row for s in load("logovi/"+c+"_prikaz.jsonl").splitlines() if (row:=json.loads(s))}
        for name,k,purpose in [("katalog-2","QTableWidget","Preuzak naslov stanja"),("formula","QComboBox","Oznaka Deficit nosi ime posljednje metode bilansa")]:
            f=views[name]
            x,y,w,h=next(b["pozicija"] for b in f["kontrole"] if b["tip"]==k)
            jobs.append([f["slika"],"detalj-"+name+"-"+lang,x-2,y-2,107 if k=="QTableWidget" else w+4,38,purpose])
        jobs.append(["snimci/wizard_"+lang+"/ime-izvan-ekrana.png","dugo-ime-"+lang,464,673,1450,87,"Dugačka poruka gura kontrole preko desnog ruba"])
        jobs.append(["snimci/komande_"+lang+"/obrazac-1.png","ikone-"+lang,10,840,866 if lang!="en" else 780,38,"Granica dostupnog prikaza na odmaknutom obrascu, 1080 minus y okvira"])
    with ThreadPoolExecutor(4) as pool:
        marks=list(pool.map(mark,jobs))
    write_table("inventar/oznake.csv",["Oznaka","Izvor","x","y","Širina","Visina","Razlog","Označena slika"],marks)
    write_table("inventar/prikaz.csv",["ID","Vizuelni pregled","Geometrija","Granica i opažanja",*r.keys()],rows)
    print(len(rows),len(accepted),len(marks),reasonHit)
    progress(6,"Pregled rasporeda 29 stanja na 27 ekrana. Crveni rubovi na odvojenim dokazima.")
if __name__=="__main__":run()
