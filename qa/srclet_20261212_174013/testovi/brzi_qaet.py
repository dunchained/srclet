"""Izdvojeno ponavljanje G28. GUI zapis istog imena i iste metode u različite datoteke."""
from collections import Counter
import shutil

from unos import *
from odabir import configure


def serija(main):
    assert not list((APP / "projects").iterdir())
    for tip, simbol, opis, jedinica, iznos in (
        ("Ctrl+B", "Xqa", "Mjerna visina Ž · čćžšđ", "mm", None),
        ("Ctrl+R", "Kqa", "Koeficijent Č · šđ", "1", 2),
    ):
        c = catalog(tip, main)
        parameter(c, simbol, opis, "Sintetički mjesečni ulaz · été", jedinica, iznos)
        saved(c, simbol, "parameters")
        push(c, "Close")
    c = catalog(w=main)
    begin(c, "eto", "QAET", "mm", "ET0", "Kqa * Xqa")
    coefficient(c, "Kqa")
    tab(c.tabs, 0)
    snap("definicija", c)
    met = saved(c, "QAET")
    assert met["parameters"]["Kqa"] == 2 and met["latex"] == "Kqa * Xqa"
    push(c, "Close")
    ulaz = "podaci/vlastite/unos.csv"
    p = project("QA Uvoz", OUT / ulaz, meta={"weather_station": "QA planina · čćžšđ"})
    page = p.central_widget
    evidencija = []
    for i in range(8):
        if i:
            tab(p.tabs, 0)
            if page.sources.currentIndex():
                choose(page.sources, 0)
        if i == 0:
            method(page, met["id"], add=False)
            configure(page, updates=[(0, 1.25)], shot="koeficijent")
            click(page.add)
        else:
            method(page, met["id"], double=True)
        panel = calculate(p)
        fajl = Path(panel.history.currentData())
        red = read(fajl)
        iznosi = [r["value"] for r in red["rows"]]
        assert red["method"]["symbol"] == "QAET" and red["method"]["name"] == met["name"]
        k = red["method"]["parameters"]["Kqa"]
        assert iznosi == [k*x for x in [20, 40, 30, 10]]
        evidencija.append(dict(natpis=panel.history.currentText(), datoteka=fajl.name, sha256=sha(fajl),
                               vrijeme=red["timestamp"], naziv=met["name"], Kqa=k, rezultati=iznosi))

    prikaz = {Path(panel.history.itemData(i)).name: panel.history.itemText(i)
              for i in range(panel.history.count())}
    assert len(prikaz) == len(evidencija)
    assert all(prikaz[r["datoteka"]] == r["natpis"] for r in evidencija)
    click(panel.history, QPoint(panel.history.width()-10, panel.history.height()//2))
    wait(panel.history.view().isVisible)
    snimak = snap("iste-oznake", p, full=True)
    key(panel.history.view(), K.Key_Escape)
    close_project(p)
    kopija = OUT / "projekti" / CASE
    shutil.copytree(APP / "projects", kopija)
    for r in evidencija:
        cilj = kopija / "QA Uvoz/results" / r["datoteka"]
        assert sha(cilj) == r["sha256"]
        r["datoteka"] = rel(cilj)
    oznake = Counter(r["natpis"] for r in evidencija)
    podaci = {"ime": met["name"], "izvršenja": len(evidencija), "različiti_natpisi": len(oznake),
              "različite_datoteke": len(prikaz), "snimak": rel(snimak), "rezultati": evidencija}
    dump("logovi/" + CASE + "_qaet.json", podaci)
    check("DUP-" + CASE, "Sačuvani rezultati", "Različiti natpisi za zapise istog projekta",
          "Svaki zapis ima različit natpis", {"natpisi": dict(oznake), "datoteke": len(prikaz)},
          len(oznake) == len(evidencija), data=ulaz, proof=snimak, kind="Identitet", scenario="Brza serija QAET")


if __name__ == "__main__":
    start(serija)
