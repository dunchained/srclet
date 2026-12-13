"""Očitavanje prvog reda u Calcu. Ocjena je ručna, uz kontrolni zbir baš pregledanog područja."""
import sys
import hashlib
from pathlib import Path
from PyQt6.QtGui import QImage, QPainter, QColor, QGuiApplication, QFont
from okvir import OUT, check, read, rel, sha, write_table, progress
from oznake import mark

def column(im):
    # Visina i širina vezane su uz ovu instancu Calca i font prvog kruga.
    if im.width() != 1920 or im.height() != 1080:
        return None
    band = im.copy(0, 145, 1920, 1).convertToFormat(QImage.Format.Format_RGB888)
    pixels = band.constBits().asstring(band.sizeInBytes())
    positions = [i for i in range(50, 1870)
                 if pixels[i*3] > 95 and pixels[i*3+1] < 45 and pixels[i*3+2] < 45]
    if not positions or len(positions)<55:
        return None
    return positions[0], 160, positions[-1] - positions[0] + 1, 20

def signature(im, rect):
    x, y, width, height = rect
    cell = im.copy(x+2, y+2, width-4, height-4).convertToFormat(QImage.Format.Format_RGBA8888)
    return hashlib.sha256(cell.constBits().asstring(cell.sizeInBytes())).hexdigest()

def proof_id(p):
    im = QImage(str(p))
    position = column(im)
    return signature(im, position) if position else None

def review(lang):
    group = read("logovi/naslovi_" + lang + "_zaglavlja.json")
    assert len(group) == 28
    canvas = QImage(1470, 14*108, QImage.Format.Format_RGB32)
    canvas.fill(QColor("#eef4f8"))
    g = QPainter(canvas)
    g.setFont(QFont("DejaVu Sans", 11))
    records = []
    try:
        for i,(mid, col, orig, title, expected, image, ok) in enumerate(sorted(group)):
            assert orig == title and ok
            x,y=735*(i//14)+12,108*(i%14)+22
            g.drawText(x,y,f"{lang}   {mid}    {title}")
            im=QImage(str(OUT/image))
            position=column(im)
            assert position, image
            sx,sy,sw,sh=position
            part=im.copy(sx-5,sy-5,sw+10,sh+10)
            g.drawImage(x,y+6,part.scaled(part.width()*2,part.height()*2))
            records.append([mid,lang,col+1,title,image,*position,signature(im,position),sha(OUT/image)])
    finally:
        g.end()
    path=OUT/("snimci/listovi/celije_"+lang+".jpg")
    assert canvas.save(str(path),"JPEG",98)
    print(rel(path),sha(path))
    write_table("inventar/celije_"+lang+".csv",
                ["Metoda","Jezik","Kolona","Sadržaj","PNG","x","y","Širina","Visina","SHA256 polja","SHA256 snimka"],records)

if __name__=="__main__":
    assert OUT.name=="srclet_20261212_174013" and not (OUT/"logovi/paket.json").exists()
    qt=QGuiApplication(["QA","-platform","offscreen"])
    for lang in (sys.argv[1:] or ("ba","en","fr")):
        review(lang)
