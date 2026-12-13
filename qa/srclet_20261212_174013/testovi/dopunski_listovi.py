"""Jedna kopija svake različite slike za dopunski pregled rasporeda u prvom krugu.
Polje SHA256 povezuje jednake snimke, ne dodjeljuje ocjenu."""
from okvir import *
import re
from collections import defaultdict
from PyQt6.QtGui import QImage,QPainter,QColor,QGuiApplication,QFont,QImageReader
from PyQt6.QtCore import Qt,QRect
def run():
    display=QGuiApplication(["QA", "-platform","offscreen"])
    t=OUT/"snimci/listovi"
    t.mkdir(exist_ok=True)
    current=csvdata("inventar/vizuelni_pregled.csv")
    labels=defaultdict(list)
    pages={}
    for r in current:
        if r["Način provjere"]=="Samo snimljeno" or "Dopunski pregled" in r["Način provjere"]:
            labels[r['SHA256']].append(r["PNG"])
    for name in sorted((OUT/"inventar").glob("oznake*.csv")):
        for x in csvdata(name):
            p=x['Označena slika']
            labels[sha(OUT/p)].append(p)
    def name(x):
        p=Path(x).stem
        label=Path(x).parent.name
        l=next((k for k in ("ba","en","fr") if "_"+k in label),"")
        return (re.sub(r"_(?:ba|en|fr)\b|_(?:ba|en|fr)_","",label),p,l)
    batch=30
    cols=5
    w,h=270,147
    for token in labels:
        p=labels[token][0]
        code="oz" if p.startswith("snimci/oznake/") else "do"
        pages.setdefault(code,[]).append((name(p),token,p))
    records=[]
    for code,files in sorted(pages.items(),reverse=True):
        files.sort()
        for offset in range(0,len(files),batch):
            chunk=files[offset:offset+batch]
            target=t/(code+f"{1+offset//batch:03d}.jpg")
            renew=not target.is_file() or any((OUT/p).stat().st_mtime>target.stat().st_mtime for k,token,p in chunk)
            if renew:
                final=QImage((w+6)*cols,(h+19)*((len(chunk)+cols-1)//cols),QImage.Format.Format_RGB32)
                final.fill(QColor("#d5dfed"))
                painter=QPainter(final)
                painter.setFont(QFont("DejaVu Sans",8))
            for idx,((folder,key,l),digest,p) in enumerate(chunk):
                for alias in labels[digest]:records.append([target.stem,rel(target),idx+1,alias,digest])
                if not renew:continue
                im=QImage(str(OUT/p))
                assert not im.isNull(),p
                thumb=im.scaled(w,h,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)
                x=idx%cols*(w+6)+2
                y=idx//cols*(h+19)
                painter.drawImage(x+(w-thumb.width())//2,y+(h-thumb.height())//2,thumb)
                title=" ".join((str(idx+1),l,folder if code=="do" else "",key)).replace("  "," ")
                painter.drawText(x,y+h+13,title[:40])
            if renew:
                painter.end()
                assert final.save(str(target),"JPEG",92)
            print(target.name,flush=True)
    write_table("inventar/listovi_dodatni.csv",["List","Datoteka","Polje","PNG","SHA256"],records)
    print("Ukupno",len(records))
if __name__=="__main__":run()
