"""Listovi za ručni pregled stvarnih snimaka. QImage ovdje samo priprema umanjene kopije već snimljenog X11 prikaza."""
from okvir import *
from PyQt6.QtGui import QImage,QPainter,QColor,QGuiApplication,QFont
from PyQt6.QtCore import Qt,QRect
def mini(t,imgs,cols,n,w,h,cut=None):
    if not imgs:return []
    results=[]
    for group in range(0,len(imgs),n):
        subset=imgs[group:group+n]
        target=OUT/"snimci/listovi"/f"{t}-{group//n+1:02d}.jpg"
        if not target.exists() or target.stat().st_mtime<max(p.stat().st_mtime for p in subset):
            final=QImage((w+5)*cols,(h+21)*((len(subset)+cols-1)//cols),QImage.Format.Format_RGB32)
            final.fill(QColor("#d4e0eb"))
            artist=QPainter(final)
            artist.setFont(QFont("DejaVu Sans",9))
            for i,path in enumerate(subset):
                orig=QImage(str(path))
                if cut:orig=orig.copy(*cut(orig))
                scaled=orig.scaled(w,h,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)
                x=i%cols*(w+5)+2
                y=i//cols*(h+21)
                artist.drawImage(x+(w-scaled.width())//2,y+(h-scaled.height())//2,scaled)
                artist.drawText(x,y+h+14,path.stem.replace("parametar-",""))
            artist.end()
            assert final.save(str(target),"JPEG",94)
        results.extend([[target.stem,rel(target),rel(path),sha(path)] for path in subset])
    return results
def run():
    app=QGuiApplication(["QA", "-platform","offscreen"])
    rows=[]
    s=OUT/"snimci"
    for lang in ("ba","en","fr"):
        def add(t,imgs,*args):
            if len(sys.argv)>1 and not any(t.startswith(x) for x in sys.argv[1:]):return
            rows.extend(mini(t+"_"+lang,sorted(imgs),*args))
        add("param",(s/("dodatni_1920_"+lang)).glob("parametar-*.png"),5,25,263,184,lambda o:(o.width()//2-40,0,o.width()//2+40,int(o.height()*.68)))
        for key in ("definicija","podaci","parameters","state","rezultat"):
            if key=="rezultat":
                add(key,(s/("primjeri_"+lang)).glob(key+"-*.png"),4,28,318,125,lambda o:(0,0,min(o.width(),1480),530))
            else:
                add(key,(s/("primjeri_"+lang)).glob(key+"-*.png"),4,28,304,140,lambda o:(int(o.width()*.28),int(o.height()*.43) if key!="definicija" else 0,int(o.width()*.72),int(o.height()*.42) if key!="definicija" else int(o.height()*.57)))
        add("uputa",(s/("pomoc_"+lang)).glob("*-slika.png"),3,9,425,297)
        add("poglavlja",[(s/("pomoc_"+lang))/(p.stem[:-6]+".png") for p in (s/("pomoc_"+lang)).glob("*-slika.png")],3,9,425,297)
        for width in (1280,1366,1920):
            add("vel"+str(width),[p for p in (s/f"velicina_{width}_{lang}").glob("*.png") if not p.stem.endswith("-ulaz")],5,33,230,128)
    if len(sys.argv)>1:
        old=OUT/"inventar/listovi.csv"
        if old.is_file():rows.extend([list(r.values()) for r in csvdata(old) if not any(r["Grupa"].startswith(x) for x in sys.argv[1:])])
    write_table("inventar/listovi.csv",["Grupa","List","PNG","SHA256"],rows)
    print(len(rows),len(set(r[0] for r in rows)))
if __name__=="__main__":run()
