"""G53. Uporedi korisnički put s izolovanim testom starije komponente.

Direktno napravljeni panel nije put iz menija. Programsko pokretanje te komponente
nikada ne računati kao prolaz odabira uzorka iz projekta.
"""
import calendar
from matematika import *
from windows.project.calculations import MonthlyCalculations
from widgets.formula_editor import FormulaField
from windows.methods.catalog import MethodCatalog


def zapis(oznaka, korak, zahtjev, dobijeno, ok, slika, datoteka, gui=False):
    ident = f"UZ-{LANG}-{oznaka}"
    check(ident, "Uzorak mjeseca", korak, zahtjev, dobijeno, ok, proof=slika,
          data=datoteka, kind="GUI iz projekta" if gui else "Integracija skrivene komponente")
    line(f"logovi/{CASE}_kontrola.jsonl", {"ID": ident, "gui": gui, "podatak": datoteka,
           "vrijednost": dobijeno, "slika": slika, "sha256": sha(OUT / slika)})


def polja(f):
    return {f.values.item(i, 0).text(): f.values.item(i, 1).text() for i in range(f.values.rowCount())}


def aktivan(p, naziv, put):
    tab(p.tabs, 1)
    c = p.calculations
    gledaj = [c.edit.isVisible(), c.choices.isVisible(), c.run.isVisible()]
    zapis(naziv+"-prikaz", "Šta je dostupno na kartici Sačuvani rezultati",
          "Prikaz rezultata bez stare trake za uređivanje, biranje i računanje", gledaj,
          c.results_only and not any(gledaj), snap(naziv+"-aktivni-panel", p), put, True)
    tab(p.tabs, 0)

    def katalog(window):
        select(window.filter, "hydro")
        search(window, "q24")

        def formula(f):
            ready(f)
            stanje = {"broj": f.period.count(), "vidljiv": f.period.isVisible(),
                      "uzoraka": len(f.samples), "latex": state(f)[0]}
            zapis(naziv+"-aktivni", "Iz projekta odabrati q24 i probni mjesec u editoru",
                  "Vidljiv izbor probnog mjeseca s podacima projekta", stanje,
                  stanje["vidljiv"] and stanje["broj"] > 0, snap(naziv+"-aktivni-editor", f), put, True)
            push(f, "Cancel")
            return stanje["latex"]
        tex = modal(lambda:push(window, "Edit formula…"), formula, FormulaEditor, timeout=40)
        push(window, "Close")
        return tex
    return modal(lambda:click(p.central_widget.editors), katalog, MethodCatalog, timeout=60)


def skriven(lokacija, naziv, put, periodi, tekst):
    # Posebno konstruisana komponenta. Nema pozivanja izvornog slota ni promjene aplikacije.
    panel = MonthlyCalculations(lokacija, results_only=False)
    panel.resize(960, 690)
    panel.show()
    wait(lambda:panel.isVisible() and panel.windowHandle().isExposed(), "stari panel")
    indeks = next(i for i, m in enumerate(panel.methods) if m["id"] == "q24")
    choose(panel.choices, indeks)
    assert panel.edit.isVisible() and panel.choices.isVisible() and panel.run.isVisible()
    snap(naziv+"-integracija-panel", panel)

    def formula(f):
        ready(f)
        ocekivani = [f"2000-{m:02}" for m in periodi]
        dostupni = [f.period.itemText(i) for i in range(f.period.count())]
        isti = state(f)[0] == tekst
        zapis(naziv+"-skriven", "Zasebno konstruisani panel s aktivnom trakom", ocekivani,
              {"lista": dostupni, "ista_formula": isti, "vidljiv": f.period.isVisible()},
              f.period.isVisible() and dostupni == ocekivani and isti, snap(naziv+"-integracija-editor", f), put)
        for i, (mjesec, d) in enumerate(periodi.items()):
            if f.period.currentIndex() != i:
                choose(f.period, i)
            trajanje = calendar.monthrange(2000, mjesec)[1]
            v = polja(f)
            rezultat = trial(f)
            q = d/(8.64*trajanje)
            ident = naziv+f"-{mjesec:02}"
            detalj = {"mjesec": f.period.currentText(), "vrijednosti": v, "rezultat": rezultat,
                      "q": q, "dana": trajanje, "manjak": d}
            ok = (f.period.currentText() == ocekivani[i] and float(v["D"]) == d and
                  float(v["d"]) == trajanje and rezultat is not None and
                  math.isclose(rezultat, q, rel_tol=1e-11, abs_tol=1e-11))
            zapis(ident, "Odabir mjeseca i proba u starijoj komponenti", [ocekivani[i], d, trajanje, q],
                  detalj, ok, snap(ident, f), put)
        push(f, "Cancel")
    modal(lambda:click(panel.edit), formula, FormulaEditor, timeout=35)
    assert not (lokacija/"formulas.json").exists() and not list((lokacija/"results").glob("*.json"))
    panel.close()
    QTest.qWait(100)


def stari_unos():
    f = FormulaField("2+3*4")
    f.resize(570, 60)
    f.show()
    wait(lambda:f.isVisible() and f.windowHandle().isExposed(), "komponenta kratkog zapisa")
    prije = f.toPlainText()

    def formula(ed):
        ready(ed)
        vrijednost = trial(ed)
        snimak = snap("izraz", ed)
        if not apply(ed):
            push(ed, "Cancel")
        return vrijednost, snimak
    rezultat, slika = modal(lambda:push(f, "Edit formula…"), formula, FormulaEditor, timeout=40)
    stablo = f.tree
    unos = f.toPlainText()
    fill(f.text, "1+2", paste=True)
    ok = rezultat == 14 and bool(stablo) and bool(unos) and f.tree is None and f.toPlainText() == "1+2"
    zapis("stari", "Samostalno polje FormulaField, Primijeni i kasnija promjena teksta",
          "14 i poništeno staro stablo nakon promjene", [prije, rezultat, unos, stablo, f.tree, f.toPlainText()],
          ok, slika, "2+3*4")
    f.close()


def scenario(main):
    original = files()["q24"][0]
    zapis_izvora = sha(original)
    for naziv, datoteka, periodi in [("mliniste", "examples/mliniste.csv", {8: 34}),
                               ("godina", "examples/methods/q24.csv", dict.fromkeys(range(1,13), 3))]:
        ime = "QA "+naziv
        w = project(ime, APP/datoteka)
        tekst = aktivan(w, naziv, datoteka)
        close_project(w)
        skriven(APP/"projects"/ime, naziv, datoteka, periodi, tekst)
    stari_unos()
    assert sha(original) == zapis_izvora
    progress(10, "Poređenje korisničkog i skrivenog puta za uzorak "+LANG)


if __name__ == "__main__":
    start(scenario)
