"""Dodatne, strogo odvojene probe poruka na oštećenoj kopiji i u ranijem panelu."""
import stat
from contextlib import contextmanager
from matematika import *
from windows.project.calculations import MonthlyCalculations


def upisi(tag, naziv, kriterij, vrijednosti, ok, w, vrsta, ulaz):
    ident = f"DP-{LANG}-{tag}"
    png = snap(tag, w)
    check(ident, "Poruke", naziv, kriterij, vrijednosti, ok, proof=png,
          kind=vrsta, data=ulaz)
    line("logovi/"+CASE+"_slucajevi.jsonl", {"ID": ident, "snimak": png, "sha256": sha(OUT / png),
                                           "vrsta": vrsta, "sadržaj": vrijednosti})


@contextmanager
def zabrani(p):
    if p.resolve() != p or not p.is_relative_to(APP / "projects") or p.name not in ("QA Poruke", "results"):
        raise ValueError(p)
    prava = stat.S_IMODE(p.stat().st_mode)
    try:
        p.chmod(0o555)
        if os.access(p, os.W_OK):
            raise RuntimeError("Za ovu provjeru treba obični korisnik")
        yield
    finally:
        p.chmod(prava)


def iz_menija(main, oznaka):
    c = catalog("Ctrl+T", main)
    search(c, "q24")
    detalj = "GUI nakon namjerno oštećene kopije" if oznaka != "oporavak" else "GUI nakon vraćanja resursa"

    def unos(f):
        ready(f)
        if oznaka == "parser":
            vrsta = js(f.web, "typeof LatexSyntax")
            clear(f)
            webkeys(f, "5+7")
            broj = trial(f)
            poruka = f.status.text()
            stanje = [vrsta, state(f)[0], poruka, broj, f.isVisible()]
            upisi(oznaka, "Bez biblioteke za prevođenje formule isprobati novi izraz",
                  "Izmijenjeni izraz ne daje rezultat, vidljiva poruka o grešci i moguć izlaz",
                  stanje, vrsta == "undefined" and broj is None and bool(poruka) and f.isVisible(),
                  f, detalj, "srclet/formula/vendor/latex-syntax.min.js")
            upisi("objasnjenje", "Tekst upozorenja u editoru s nepotpunom instalacijom",
                  "Razumljivo objašnjenje bez sirovog izuzetka JavaScripta", [poruka],
                  bool(poruka) and "ReferenceError" not in poruka and "LatexSyntax" not in poruka,
                  f, detalj, "srclet/formula/vendor/latex-syntax.min.js")
        elif oznaka == "prazno":
            prije = state(f)[0]
            broj = trial(f)
            poruka = f.status.text()
            stanje = [prije, f.definition.get("latex"), poruka, broj, f.isVisible(), tr("Missing")]
            upisi(oznaka, "Definicija ima računsku reprezentaciju i samo razmak na mjestu prikaza",
                  "Prazan prikaz se odbija prije računanja", stanje,
                  not prije.strip() and broj is None and poruka == tr("Missing") and f.isVisible(),
                  f, detalj, "q24.json, latex je razmak")
        else:
            clear(f)
            webkeys(f, "5+7")
            broj = trial(f)
            upisi(oznaka, "Poslije vraćanja resursa i definicije isprobati 5+7",
                  "Rezultat je 12", [state(f)[0], f.status.text(), broj], broj == 12,
                  f, detalj, "5+7")
        push(f, "Cancel")
    modal(lambda: push(c, "Edit formula…"), unos, FormulaEditor, timeout=45)
    push(c, "Close")


def skriveni():
    put = "examples/mliniste.csv"
    ime = "QA Poruke"
    w = project(ime, APP / put)
    close_project(w)
    lokacija = APP / "projects" / ime
    panel = MonthlyCalculations(lokacija, results_only=False)
    panel.resize(990, 740)
    panel.show()
    wait(lambda: panel.isVisible() and panel.windowHandle().isExposed(), "prijašnji panel")

    def zabiljezi(oznaka, radnja, kriterij, podaci, ok):
        upisi(oznaka, radnja, kriterij, podaci, ok, panel, "Integracija skrivene komponente", put)

    def bira(m):
        broj = next(i for i, met in enumerate(panel.methods) if met["id"] == m)
        if panel.choices.currentIndex() != broj:
            choose(panel.choices, broj)
        assert panel.method["id"] == m

    # Namjerni poziv neaktivne metode sklopa. Nema puta do ovog poziva iz aktivnog menija.
    panel.choose_symbol("QAodsutna")
    zabiljezi("simbol", "Direktno pozvati stari odabir nepoznate oznake", "Poruka s oznakom i proračun nedostupan",
              [panel.status.text(), panel.run.isEnabled()], "QAodsutna" in panel.status.text() and not panel.run.isEnabled())
    bira("fao56")
    box = panel.parameter_boxes["wind_height"]
    key(box, K.Key_Down)
    key(box, K.Key_Down)
    assert box.value() == 0 and panel.edit.isVisible()
    click(panel.edit)
    tekst = panel.status.text()
    zabiljezi("vjetar", "U starom panelu postaviti visinu mjerenja na nulu i otvoriti FAO-56",
              "Nevažeća visina odbijena i vidljivo upozorenje",
              [box.value(), tekst, panel.run.isEnabled()], bool(tekst) and not panel.run.isEnabled())
    bira("q24")
    assert panel.edit.isVisible() and panel.run.isEnabled()

    def promjena(f):
        ready(f)
        clear(f)
        webkeys(f, "5+7")
        assert trial(f) == 12 and apply(f)

    izvorno = panel.method["latex"]
    with zabrani(lokacija):
        modal(lambda: click(panel.edit), promjena, FormulaEditor, timeout=45)
    podaci = [panel.status.text(), panel.method["latex"] == izvorno, (lokacija / "formulas.json").exists()]
    zabiljezi("formula", "Sačuvati izmjenu formule u projektu bez prava upisa",
              "Poruka, sačuvana ranija formula i nema pogrešnog zapisa", podaci,
              bool(podaci[0]) and podaci[1:] == [True, False])

    rezultati = lokacija / "results"
    rezultati.mkdir(exist_ok=True)
    with zabrani(rezultati):
        click(panel.run)
    podaci = [panel.status.text(), len(list(rezultati.iterdir())), panel.result is None]
    zabiljezi("rezultat", "Izračunati q24 u direktoriju rezultata bez prava upisa",
              "Poruka, bez djelimičnog rezultata i prikaza uspjeha", podaci,
              podaci[0].startswith(tr("Data error")) and podaci[1:] == [0, True])
    stara_poruka = podaci[0]
    click(panel.run)
    zapisi = list(rezultati.glob("*.json"))
    q = read(zapisi[0])["rows"][0]["value"] if zapisi else None
    zabiljezi("racun", "Ponoviti u starom panelu nakon vraćanja prava",
              "Jedan rezultat q24 za avgust 2000. odgovara 34/(31 × 8,64)",
              [len(zapisi), q, panel.status.text()], len(zapisi) == 1 and abs(q - 34/(31*8.64)) < 1e-11)
    zabiljezi("status", "Tekst u prethodnom panelu poslije uspješnog ponovljenog snimanja",
              "Ranija greška se više ne prikazuje poslije uspjeha",
              [stara_poruka, panel.status.text(), bool(panel.result)],
              bool(panel.result) and panel.status.text() != stara_poruka)
    panel.close()


def scenario(main):
    resurs = APP / "srclet/formula/vendor/latex-syntax.min.js"
    metoda = files()["q24"][0]
    if any(not p.resolve().is_relative_to(APP) or p.is_symlink() or p.stat().st_nlink != 1 for p in (metoda, resurs)):
        raise ValueError("Nije nezavisna kopija")
    js_sadrzaj, oznaka_metode = resurs.read_bytes(), metoda.read_bytes()
    try:
        resurs.unlink()
        iz_menija(main, "parser")
    finally:
        resurs.write_bytes(js_sadrzaj)
    try:
        d = read(metoda)
        d["latex"] = " "
        metoda.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        iz_menija(main, "prazno")
    finally:
        metoda.write_bytes(oznaka_metode)
    iz_menija(main, "oporavak")
    skriveni()
    assert oznaka_metode == metoda.read_bytes() and resurs.read_bytes() == js_sadrzaj
    progress(10, "Izolovane poruke editora, zatim poziv neaktivnog panela " + LANG)


if __name__ == "__main__":
    start(scenario)
