"""Ista CSV datoteka, različita širina imena mape. Stvarni X11 prikaz i tastatura."""
import shutil
import gui
from gui import *
from okvir import progress
from xokvir import xframe
from PyQt6.QtCore import QRect
from PyQt6.QtGui import QPainter, QPen, QColor


def oznaka_granica(w, ekran, oznaka, dugmad):
    # Kopija cijelog Qt sadržaja obuhvata i dio IZVAN snimljenog ekrana.
    slika = w.grab().toImage()
    pocetak = w.mapToGlobal(QPoint(0, 0))
    crta = ekran.right()+1-pocetak.x()
    g = QPainter(slika)
    try:
        if 0 < crta < w.width():
            g.fillRect(crta, 0, w.width()-crta, w.height(), QColor(231, 50, 34, 24))
            g.setPen(QPen(QColor("#b51b10"), 3))
            g.drawLine(crta, 0, crta, w.height())
        for b in dugmad.values():
            rect = QRect(*b["granice"]).translated(-pocetak.x(), -pocetak.y())
            g.setPen(QPen(QColor("#097454" if b["centar"] else "#b51b10"), 2))
            g.drawRect(rect.adjusted(-1, -1, 1, 1))
    finally:
        g.end()
    path = SHOTS / (oznaka+"-raspored.png")
    if not slika.save(str(path)):
        raise RuntimeError(path)
    return rel(path)


def xkey(ime):
    assert os.environ["DISPLAY"] != ":0"
    event("X11 tipka", ime)
    subprocess.run(["xdotool", "key", "--clearmodifiers", ime], check=True, timeout=8)
    QTest.qWait(110)


def stanje(w, oznaka, ulaz):
    def mirno():
        a = geometry(w)
        QTest.qWait(180)
        return a == geometry(w) and w.width() >= w.minimumWidth()
    wait(mirno, "raspored", 12)
    if not w.isActiveWindow():
        bring(w)
    wait(w.isActiveWindow, "fokus čarobnjaka")
    okvir = xframe(w, oznaka)
    ekran = w.screen().availableGeometry()
    dugmad = {}
    for b in w.findChildren(QPushButton):
        if b.isVisible() and QWidget.window(b) == w:
            rect = QRect(*geometry(b))
            dugmad[source(b)] = {"prikaz": b.text(), "granice": coords(rect),
                                 "centar": ekran.contains(rect.center()), "vidljivo": ekran.intersects(rect)}
    assert "Save and open" in dugmad
    assert w.filename.text() == str(ulaz) and not w.error.text() and len(w.rows) == 144
    assert w.table.rowCount() == 26 and w.table.columnCount() == 13
    shot = snap(oznaka, w, full=True)
    oznaceno = oznaka_granica(w, ekran, oznaka, dugmad)
    vani = sorted(k for k, b in dugmad.items() if not b["centar"])
    sve = all(b["vidljivo"] for b in dugmad.values())
    d = {"stanje": oznaka, "putanja": str(ulaz), "sha256": sha(ulaz), "znakova": len(str(ulaz)),
         "tekst": w.filename.fontMetrics().horizontalAdvance(w.filename.text()),
         "oznaceno": oznaceno, "sha256_oznake": sha(OUT / oznaceno),
         "minimum": w.minimumWidth(), "minimum_oznake": w.filename.minimumSizeHint().width(),
         "okvir": coords(okvir), "ekran": coords(ekran), "dugmad": dugmad, "nevidljivi_centri": vani,
         "prozor_stane": ekran.contains(okvir), "sve_djelimicno": sve,
         "slika": shot, "sha256_slike": sha(OUT / shot), "redovi": len(w.rows)}
    line("logovi/"+CASE+"_mjere.jsonl", d)
    check("PUT-"+CASE+"-"+oznaka, "Novi projekat", "Odabir "+oznaka+" i prikaz putanje",
          "Centri svih dugmadi na ekranu pri istom sadržaju ulaza", vani, not vani,
          data="examples/methods/workflow.csv", proof=shot, kind="X11 vidljivost")
    return d


def scenario(main):
    assert main.screen().devicePixelRatio() == 1.25 and os.environ["QA_SIZE"] == "1366x768"
    uzorak = APP / "examples/methods/workflow.csv"
    for oznaka, dodatak in [("kratko","q"), ("usko","i"*90), ("siroko","W"*90),
                ("projekat","Ispitivanje raspolozive vode za navodnjavanje/Podaci o meteoroloskim stanicama/"
                            "Godisnje serije padavina i temperature/Odabrane stanice za provjeru/"
                            "Sinteticka stanica u planinskom podrucju/Mjesecni ulazi 2000-2011")]:
        folder = APP / dodatak
        folder.mkdir(parents=True)
        fajl = folder / "workflow.csv"
        shutil.copyfile(uzorak, fajl)
        assert not fajl.samefile(uzorak) and sha(fajl) == sha(uzorak)
        ime = "QA putanja " + oznaka
        w = new(ime)
        kolone = preview(w, fajl)
        assert len(kolone) == 13 and all(kolone)
        stanje(w, oznaka, fajl)
        if oznaka != "projekat":
            xkey("Escape")
            wait(lambda: not w.isVisible(), "odustajanje")
            assert not (APP / "projects" / ime).exists()
            continue
        # Direktan QTest klik na skriveno dugme nije dokaz njegove dostupnosti.
        fokus = []
        assert APP.is_relative_to(TEMP)
        # Pritisak i otpuštanje IZVAN dugmeta ostavlja fokus na donjoj traci.
        x, y = map(lambda a: round(a * w.devicePixelRatioF()), coords(QRect(*geometry(w.back)))[:2])
        assert 0 < x < 1250 and 180 < y < 730 and os.environ["DISPLAY"] != ":0"
        args = ["mousemove", str(x+40), str(y+20), "mousedown", "1", "sleep", "0.15", "mousemove",
                str(x+40), str(y-100), "sleep", "0.15", "mouseup", "1"]
        event("X11 povlačenje s Nazad", args)
        subprocess.run(["xdotool", *args], check=True, timeout=8)
        QTest.qWait(200)
        assert w.pages.currentIndex() == 1
        for _ in range(6):
            f = gui.app.focusWidget()
            fokus.append([type(f).__name__, source(f) if f else ""])
            if f == w.save:
                break
            xkey("Tab")
        if w.save.hasFocus():
            xkey("Return")
        spremljeno = (APP / "projects" / ime)
        if not w.isVisible():
            p = visible("ProjectWindow", ime)
            snimak = snap("otvoren", p, full=True)
            assert read(spremljeno/"data.json")["source_file"] == "workflow.csv"
            assert (spremljeno/"data.xlsx").is_file()
            shutil.copytree(spremljeno, OUT / "projekti" / CASE / ime)
            close_project(p)
        else:
            snimak = snap("bez-otvaranja", w, full=True)
            xkey("Escape")
        dobro = (spremljeno / "data.xlsx").is_file()
        check("PUT-"+CASE+"-tipke", "Novi projekat", "Mišem pritisnuti Nazad i otpustiti izvan dugmeta, Tab do Sačuvaj i otvori, Enter",
              "Otvoren ispravan projekat i snimljena radna knjiga",
              [dobro, fokus], dobro, proof=snimak, data="examples/methods/workflow.csv", kind="GUI X11")
        line("logovi/"+CASE+"_fokus.jsonl", {"red": fokus, "otvoren": dobro, "slika": snimak,
                                              "sha256_slike": sha(OUT / snimak)})
    progress(10,"Provjera širine putanje pri uvozu "+CASE)


if __name__ == "__main__":
    start(scenario)
