"""Ručni zaključci vrijede samo za vizuelno pregledane slike izvornog kruga."""
from concurrent.futures import ThreadPoolExecutor
from PyQt6.QtGui import QImage, QPainter, QColor, QGuiApplication, QFont
from okvir import OUT, csvdata, sha, write_table, dump, read, check, progress
from kolone_calc import column, signature
from oznake import mark

PREGLED = {
    "ba": "43b84f12f9d9bdf7afc95aa11852d9ac797097c6852ecf1702e54d93753e2051",
    "en": "b7132c07c2b7162b7ccc3a5aafcfbd05e48c8fca4a1eb6883410eca383405656",
    "fr": "e6b1593da54861545f7a4a59452b7ba058f1e55a8ef942adf4d6005542185341",
}

def opazanje(mid):
    if mid == "r2":
        return "R² [1] vidljivo u cijelosti."
    if mid == "sd2":
        return "Vidljivo do (mm/day). Eksponent jedinice i zatvorena uglasta zagrada nisu vidljivi."
    if mid in ("q24", "q_daily"):
        return "Završna zagrada jedinice L/s/ha zaklonjena je uz dugme filtera."
    if mid == "ea_tmin":
        return "Odsječen kraj naziva, jedinica kPa u potpunosti je izvan vidljivog dijela."
    if mid == "rs_est":
        return "Vidljiv je početak jedinice MJ, ostatak je odsječen uz filter."
    if mid in ("mae", "mbe", "rmse"):
        return "Dnevna jedinica mm/day je djelimično zaklonjena uz dugme filtera."
    return "Mjesečna jedinica mm/month je djelimično zaklonjena uz dugme filtera."

def pregled_oznaka(rows,lang):
    canvas = QImage(1560, 14*85, QImage.Format.Format_RGB32)
    canvas.fill(QColor("#edf2f4"))
    g = QPainter(canvas)
    g.setFont(QFont("DejaVu Sans", 11))
    try:
        for i, row in enumerate(rows):
            code, source, x, y, w, h, reason, p = row
            xx, yy = 780*(i//14)+8, 85*(i%14)
            g.drawText(xx, yy+15, code)
            im=QImage(str(OUT/p))
            assert not im.isNull()
            part=im.copy(x-6,y-6,w+12,h+12)
            g.drawImage(xx,yy+20,part.scaledToHeight(62))
    finally:
        g.end()
    assert canvas.save(str(OUT/("snimci/listovi/oznaceni_naslovi_"+lang+".jpg")), "JPEG",97)

def procitaj():
    assert OUT.name=="srclet_20261212_174013" and not (OUT/"logovi/paket.json").exists()
    for lang,digest in PREGLED.items():
        assert sha(OUT/("snimci/listovi/celije_"+lang+".jpg"))==digest
    observed=read("logovi/dodatno_procitano.json")
    jobs=[]
    statuses=[]
    for lang in PREGLED:
        rows=csvdata("inventar/celije_"+lang+".csv")
        assert len(rows)==28
        for row in rows:
            path=row["PNG"]
            assert sha(OUT/path)==row["SHA256 snimka"]
            im=QImage(str(OUT/path))
            rect=column(im)
            assert signature(im,rect)==row["SHA256 polja"]
            x,y,w,h=rect
            mid=row["Metoda"]
            ident="CIT-"+lang+"-"+mid
            reason=opazanje(mid)
            observed[path]="Pregled prvog reda i uvećanog zaglavlja u Calcu"
            statuses.append((lang,mid,path,ident,reason,row["Sadržaj"]))
            if mid!="r2":
                jobs.append([path,ident,x-5,y-6,w+10,h+12,reason])
    assert len(jobs)==81 and len(statuses)==84
    with ThreadPoolExecutor(2) as pool:
        marked=list(pool.map(mark,jobs))
    write_table("inventar/oznake_naslova.csv",
        ["Oznaka","Izvor","x","y","Širina","Visina","Razlog","Označena slika"],marked)
    for lang in PREGLED:
        pregled_oznaka([r for r in marked if r[0].startswith("CIT-"+lang+"-")],lang)
    (OUT/"provjere/vidljivi.jsonl").unlink(missing_ok=True)
    for lang,mid,path,ident,reason,title in statuses:
        check(ident, "Calc → "+mid, "Čitljivost naslova pri otvaranju, bez ručne izmjene širine",
          "Cijeli naslov s jedinicom i završnom zagradom. "+title, reason,mid=="r2",
          lang=lang,kind="Čitljivost zaglavlja Calc",scenario="naslovi_"+lang,proof=path,
          data="izvozi/metode_"+lang+"/"+mid+".xlsx",group="vidljivi")
    dump("logovi/dodatno_procitano.json",observed)
    progress(10,"Odvojeno pregledan prikaz 84 naslova uz stvarnu širinu kolone u Calcu.")

if __name__=="__main__":
    qt=QGuiApplication(["QA","-platform","offscreen"])
    procitaj()
