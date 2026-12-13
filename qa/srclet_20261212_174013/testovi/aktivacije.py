"""Dopunski prolaz. Posmatraj signale nakon dostavljenog korisničkog klika.

Ne uvozi SRCLET iz radnog stabla. Pokreće ga ponovi_aktivacije.py preko izvrsi.py.
"""
from PyQt6 import sip
import gui

# Promatrač se dodaje samo za vrijeme upravljanja vidljivom kontrolom.
izvorni_klik = gui.click
brojac = 0


def uloga(w):
    naziv = type(w).__name__
    if naziv == "ParameterCatalog":
        return {"basic": "osnovni", "changable": "promjenjivi"}[w.kind]
    if naziv == "DataEditor":
        return "uredi" if w.project else "rucni"
    if naziv == "QDialog":
        return "korak" if w.findChild(gui.QCheckBox) is not None else "opcije"
    return {"MainWindow": "glavni", "ProjectWindow": "projekat", "SettingsWindow": "postavke",
            "MethodCatalog": "katalog", "FormulaEditor": "formula", "ProjectImport": "novi",
            "OpenProjectWindow": "lista"}[naziv]


def posmatraj(w, pos=None, **kwargs):
    global brojac
    if isinstance(w, gui.QMenu):
        cilj = w.actionAt(pos)
        if not cilj or cilj.menu() or cilj.isSeparator():
            return izvorni_klik(w, pos, **kwargs)
        prozor, signal, naziv = cilj.parent(), cilj.triggered, "triggered"
        precica = cilj.shortcut().toString()
    elif isinstance(w, (gui.QPushButton, gui.QCheckBox)) and gui.source(w):
        prozor = gui.QWidget.window(w)
        if isinstance(prozor, (gui.QMessageBox, gui.QFileDialog)):
            return izvorni_klik(w, pos, **kwargs)
        cilj, signal, naziv, precica = w, w.clicked, "clicked", ""
    else:
        return izvorni_klik(w, pos, **kwargs)
    assert cilj.isVisible() and cilj.isEnabled() and w.isVisible() and w.isEnabled()
    kartice = getattr(prozor, "tabs", None)
    brojac += 1
    zapis = {"klik": brojac, "jezik": gui.read_language(), "prozor": type(prozor).__name__,
             "uloga": uloga(prozor), "tip": type(cilj).__name__, "signal": naziv,
             "izvornik": gui.source(cilj), "prikaz": cilj.text(), "prečica": precica,
             "kartica": kartice.currentIndex() if kartice else None,
             "naslov": kartice.tabText(kartice.currentIndex()) if kartice else "",
             "omogućen": cilj.isEnabled(), "vidljiv": cilj.isVisible() and w.isVisible()}
    dogadjaji = []

    def slusaj(oznaceno):
        dogadjaji.append(oznaceno)
        gui.line("logovi/" + gui.CASE + "_signali.jsonl", dict(zapis, označeno=oznaceno))

    signal.connect(slusaj)
    try:
        izvorni_klik(w, pos, **kwargs)
    finally:
        if not sip.isdeleted(cilj):
            signal.disconnect(slusaj)
    if len(dogadjaji) != 1:
        raise ValueError((zapis, dogadjaji))


# Uvoz zajedničkih QA pomoćnih funkcija tek nakon postavljanja posmatrača
# na funkciju gui.click. Nijedna klasa ili funkcija aplikacije se ne mijenja.
gui.click = posmatraj
from matematika import (APP, K, LANG, FormulaEditor, QCheckBox, QLineEdit, QMessageBox,
                        begin, bring, calculate, catalog, cell, clear, click, close_project,
                        coefficient, file_dialog, fill, files, key, menu, method, modal, new,
                        open_project, parameter, preview, push, ready, row, saved, scroll_item,
                        search, select, start, step, tab, trial, visible, webkeys, wipe, close_x)
from odabir import configure


def podaci(d):
    iz_projekta = bool(d.project)
    select(d.field, "Tmin" if iz_projekta else "Deficit")
    push(d, "Add column")
    if iz_projekta:
        cell(d.table, 0, 3, "-1")
    else:
        for j, broj in enumerate(("2024", "2", "25,056")):
            cell(d.table, 0, j, broj)
    push(d, "Add row")
    click(d.table.viewport(), d.table.visualRect(d.table.model().index(1, 0)).center())
    push(d, "Remove row")
    assert d.table.rowCount() == 1
    push(d, "Save data")


def unos_i_izbor(main):
    w = new("QA komande")
    file_dialog(lambda: push(w, "Choose data file…"))
    click(w.back)
    file_dialog(lambda: push(w, "Browse…"))
    click(w.next)
    push(w, "Cancel")
    w = new("QA komande")
    modal(lambda: push(w, "Enter data manually"), podaci)
    p = visible("ProjectWindow", "QA komande")
    modal(lambda: click(p.central_widget.data_button), podaci)
    close_project(p)
    w = new("QA izbor")
    preview(w, APP / "examples/methods/workflow.csv")
    click(w.save_close)
    menu("Ctrl+O")
    op = visible("OpenProjectWindow")
    file_dialog(lambda: push(op, "Open folder…"))
    scroll_item(op.project_list, op.project_list.item(0))
    modal(lambda: click(op.buttonDeleteProject), lambda d: click(d.button(QMessageBox.StandardButton.Cancel)),
          QMessageBox)
    click(op.buttonCancel)
    p = open_project("QA izbor")
    page = p.central_widget
    modal(lambda: click(page.editors), lambda w: push(w, "Close"))
    method(page, "hs", add=False)
    configure(page)
    method(page, "hs")
    click(page.undo)
    method(page, "hs")
    panel = calculate(p)
    file_dialog(lambda: click(panel.export))
    close_project(p)
    w = new("QA otvori")
    preview(w, APP / "examples/mliniste.csv")
    click(w.save)
    close_project(visible("ProjectWindow", "QA otvori"))
    bring(main)


def formule(f):
    ready(f)
    clear(f)
    webkeys(f, "$D", "@Ctrl+A", "!Fraction", "2", K.Key_Right, "+", "!Root", "9")
    for dugme in ("Power", "Subscript", "Braces", "Cases"):
        clear(f)
        webkeys(f, "2", "@Ctrl+A", "!" + dugme)
    clear(f)
    webkeys(f, "1+1")
    assert trial(f) == 2
    push(f, "Cancel")


def korak(d):
    ime, izraz = d.findChildren(QLineEdit)
    fill(ime, "QAprikaz")
    click(d.findChild(QCheckBox))

    def primijeni(f):
        ready(f)
        clear(f)
        webkeys(f, "2+3")
        assert trial(f) == 5
        push(f, "Apply")

    modal(lambda: push(d, "Edit formula…"), primijeni, FormulaEditor)
    assert izraz.text()
    push(d, "Apply")


def katalozi(main):
    for precica, simbol, val in (("Ctrl+B", "QAulaz", None), ("Ctrl+R", "QAkoef", "2")):
        c = catalog(precica, main)
        parameter(c, simbol, "QA signal " + simbol, "Potrošni primjer", "1" if val else "mm", val)
        saved(c, simbol, "parameters")
        search(c, simbol)
        wipe(c, False)
        push(c, "Close")
    for precica in ("Ctrl+W", "Ctrl+E"):
        push(catalog(precica, main), "Close")
    c = catalog(w=main)
    search(c, "q24")
    tab(c.tabs, 3)
    file_dialog(lambda: click(c.example))
    begin(c, "others", "QAsignal", "mm", "QAvoda", "QAkoef * QAulaz")
    modal(lambda: push(c, "Edit formula…"), formule, FormulaEditor)
    modal(lambda: push(c, "Add formula step"), korak)
    step(c, index=0, cancel=True)
    push(c, "Remove row")
    for i, parovi in ((1, c.params), (2, c.state)):
        red = parovi.table.rowCount()
        row(c, i, "QAbrisanje", "10")
        click(parovi.table.viewport(), parovi.table.visualItemRect(parovi.table.item(red, 0)).center())
        push(c, "Remove row")
        assert parovi.table.rowCount() == red
    coefficient(c, "QAkoef")
    saved(c, "QAsignal")
    search(c, "QAsignal")
    wipe(c, False)
    assert "QAsignal" in files()
    push(c, "Duplicate method")
    push(c, "Close")


def scenario(main):
    assert gui.read_language() == LANG
    menu("Ctrl+S")
    push(visible("SettingsWindow"), "Close")
    for precica, klasa in (("Ctrl+A", "AboutWindow"), ("F1", "ManualWindow")):
        bring(main)
        menu(precica)
        prozor = visible(klasa)
        bring(prozor)
        assert close_x(prozor)
    bring(main)
    unos_i_izbor(main)
    katalozi(main)
    bring(main)
    menu("Ctrl+Q")
    print("Dostavljeni klikovi", brojac)


if __name__ == "__main__":
    start(scenario)
