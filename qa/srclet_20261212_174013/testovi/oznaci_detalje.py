"""Dopunski vizuelni dokazi. Koordinate su u fizičkim pikselima izvornog PNG-a."""
from okvir import *
from oznake import mark
from concurrent.futures import ThreadPoolExecutor
from PyQt6.QtGui import QImageReader
def prepare():
    jobs=[]
    data=matrix()
    def add(src,key,left,top,width,height,reason):
        size=QImageReader(str(OUT/src)).size()
        x=max(4,min(left,size.width()-10))
        y=max(4,min(top,size.height()-10))
        w=min(width,size.width()-5-x)
        h=min(height,size.height()-5-y)
        assert w>0 and h>0 and size.width()>0,(src,w,h)
        jobs.append([src,key,x,y,w,h,reason])
    for k,row in data.items():
        if row[8]!="FAIL" or not k.startswith(("VEL-","SAD-")):continue
        src=row[10]
        v=row[7]
        if k.startswith("SAD"):
            pos=v[-1][1]
            x,y,w,h=pos
            add(src,k,x-4,y-8,w+8,h+16,"Prostor za sadržaj "+str(h)+" px")
        else:
            size=QImageReader(str(OUT/src)).size()
            sw,sh=size.width(),size.height()
            scale=1.5 if sw==1280 else 1
            centers=v["izvan"] if type(v)==dict else v[3]
            side=any(j[1]*scale>=sw for j in centers)
            bottom=any(j[2]*scale>=sh for j in centers)
            if bottom:add(src,k,5,sh-54,sw-10,48,"Središta ispod fizičkog ruba · "+str(centers))
            if side:add(src,k+"-desno",sw-54,5,48,sh-10,"Središta desno od fizičkog ruba · "+str(centers))
            assert side or bottom,k
    for l in ("ba","en","fr"):
        for r in csvdata("inventar/stupci_"+l+".csv"):
            if r["Stane ili postoji savjet"]=="True":continue
            add(r["Snimak"],"STU-"+l+"-"+r["Metoda"]+"-"+r["Oznaka"],int(r["x"])-4,int(r["y"])-4,int(r["Ćelija px"])+8,int(r["Visina"])+8,"Skraćena oznaka "+r["Oznaka"])
        for c,keys in (("obrasci",("basic-sirina","changable-sirina","primjer-oporavak","changable-zastita")),("prenos",("opis","izbor1"))):
            for line0 in load("logovi/"+c+"_"+l+"_prikaz.jsonl").splitlines():
                j=json.loads(line0)
                tag=j["naziv"]
                if tag not in keys:continue
                if tag=="changable-sirina" and l=="en":continue
                if tag=="changable-zastita" and l!="en":continue
                controls=j["kontrole"]
                if tag.endswith("sirina"):
                    ctrl=[r for r in controls if r["tip"]=="QLineEdit"][3]
                    label="Bez klika se vidi samo dio opisa"
                elif tag=="opis":
                    ctrl=[r for r in controls if r["tip"]=="QLineEdit"][3 if l=="en" else 0]
                    label="Prevod teksta unesenog u korisničko polje"
                elif tag=="izbor1":
                    ctrl=next(r for r in controls if r["tip"]=="QListWidget")
                    label="QA2 u planu poslije klika na QA1"
                else:
                    ctrl=next(r for r in controls if "[Errno" in r.get("prikaz",""))
                    label="Stari status ili izmijenjena putanja"
                x,y,w,h=ctrl["pozicija"]
                if j["prozor"]!="ProjectWindow":
                    x-=j["okvir"][0]+1
                    y-=j["okvir"][1]+22
                add(j["slika"],c+"-"+l+"-"+tag,x-3,y-3,w+6,h+6,label)
        add("snimci/pomoc_"+l+"/formula-slika.png","uzorak-"+l,28,373,863,94,"Uputstvo prikazuje izbor uzorka koji nedostaje u aktivnom dijalogu")
    with ThreadPoolExecutor(3) as pool:marks=list(pool.map(mark,jobs))
    write_table("inventar/oznake_dodatne.csv",["Oznaka","Izvor","x","y","Širina","Visina","Razlog","Označena slika"],marks)
    print(len(marks))
if __name__=="__main__":prepare()
