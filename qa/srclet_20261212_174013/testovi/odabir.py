"""Odabir metoda, zavisne kolone, promjena radnog perioda i ponovna primjena postavki."""
import shutil
from gui import *
from okvir import progress
D=OUT/"podaci"

def test(code,action,want,actual,ok,shot=None,data="examples/methods/workflow.csv"):
    check("SEL-"+LANG+"-"+code,"Odabir metoda",action,want,actual,ok,proof=shot or ACTIONS,data=data)

def configure(page,updates=(),distribution=None,*,cancel=False,expect_error=False,shot=None):
    def options(d):
        spins=d.findChildren(QDoubleSpinBox)
        for idx,v in updates:
            if isinstance(v,float):
                v=str(v).replace(".",spins[idx].locale().decimalPoint())
            fill(spins[idx],v)
            key(spins[idx],K.Key_Tab)
        if distribution:select(d.findChild(QComboBox),distribution)
        result=[s.value() for s in spins]
        if shot:snap(shot,d)
        if cancel:
            key(d,K.Key_Escape)
        else:
            push(d,"Apply")
            if expect_error and d.isVisible():
                msg=[l.text() for l in d.findChildren(QLabel) if l.isVisible() and not source(l) and l.text()]
                if shot:snap(shot+"-greska",d)
                key(d,K.Key_Escape)
                return msg
        return result
    return modal(lambda:click(page.config),options)

def selection(main):
    for name,path,excluded in [("Bez podudaranja","greske/nepoklapanje.csv",{"mccabe2007","palmer","thor_wb"}),
                ("Pauza","trajanje/rupa.csv",{"thor_wb","mccabe2007","palmer","alley","dingman"})]:
        proj=project(name,D/path)
        page=proj.central_widget
        if name=="Pauza":
            method(page,"fao56")
        items=tree_items(page)
        shot=snap("prekid-"+name,proj)
        test("skup-"+name,"Nepotpuni podaci","Bez dostupnog bilansa",f"{list(items)} · {page.message.text()}",
             not set(items).intersection(excluded),shot,"podaci/"+path)
        test("razlog-"+name,"Objašnjenje nedostupnosti","Objašnjenje uz period i podatak",
             page.message.text() or "Prazno",bool(page.message.text()) and any(k in page.message.text() for k in ("ET0","PRCP","1996")),shot,"podaci/"+path)
        close_project(proj)
    proj=project("Izbor "+LANG,APP/"examples/methods/workflow.csv")
    page=proj.central_widget
    items=tree_items(page)
    test("dugmad","Početne komande","Bez odabira onemogućeni Dodaj, Ukloni, Parametri i Sačuvaj",
         [b.isEnabled() for b in [page.add,page.config,page.undo,page.save]],
         not any(b.isEnabled() for b in [page.add,page.config,page.undo,page.save]),snap("pocetak",proj))
    tab(proj.tabs,1)
    test("izvoz-prazno","Prazna historija","Izvoz onemogućen",proj.calculations.export.isEnabled(),
        not proj.calculations.export.isEnabled(),snap("prazno",proj))
    tab(proj.tabs,0)
    choose(page.first,12)
    choose(page.last,4)
    shot=snap("obrnut",proj)
    test("obrnut","Od mjeseca iza kraja perioda","Nema proračuna",page.message.text(),
         not page.save.isEnabled() and not tree_items(page),shot)
    test("obrnut-poruka","Objašnjenje obrnutog raspona","Posebna poruka o datumu",page.message.text(),
         page.message.text()!=tr("No methods match these inputs."),shot)
    choose(page.last,23)
    vals=tree_items(page)
    test("trajanje","Izbor druge godine","FAO, Thornthwaite 12/12 i bez učestalosti",
          {k:t.text(3) for k,t in vals.items() if k in ("fao56","thor","weibull_normal")},
          vals["fao56"].text(3)=="12 / 12" and vals["thor"].text(3)=="12 / 12" and "weibull_normal" not in vals,
          snap("godina",proj))
    method(page,"fao56",double=True)
    test("dvoklik","Dvoklik na FAO-56","Jedan korak i sada dostupno pet bilansa",page.queue.count(),
         page.queue.count()==1 and {"mccabe2007","alley","dingman","palmer","thor_wb"}<=set(tree_items(page)),snap("dvoklik",proj))
    method(page,"mccabe2007")
    click(page.undo)
    test("ukloni","Ukloni zadnje","Jedan korak, q24 nestaje, bilansi ostaju",page.queue.item(0).text(),
         page.queue.count()==1 and "q24" not in tree_items(page) and "palmer" in tree_items(page),snap("ukloni",proj))
    tab(proj.tabs,1)
    tab(proj.tabs,0)
    test("kartice","Prelazak između kartica","Plan i odabrani period ostali",f"{page.queue.count()} · {page.first.currentText()}",
         page.queue.count()==1 and page.first.currentIndex()==12)
    choose(page.first,13)
    test("izmjena-perioda","Promijeni raspon","Stari plan obrisan, samo 11 mjeseci, nema godišnje ET",
         f"{page.queue.count()} · {tree_items(page)['fao56'].text(3)}",
         not page.queue.count() and "thor" not in tree_items(page) and tree_items(page)["fao56"].text(3)=="11 / 11",snap("11-mjeseci",proj))
    choose(page.first,0)
    choose(page.last,page.last.count()-1)
    method(page,"hs",add=False)
    initial=page.preview["hs"]["method"]["parameters"]["kRs"]
    configure(page,[(0,.12)],cancel=True,shot="otkazi-parametar")
    test("otkazi-opciju","Esc u koeficijentima","Ostaje 0,17",
         page.preview["hs"]["method"]["parameters"]["kRs"],page.preview["hs"]["method"]["parameters"]["kRs"]==initial)
    configure(page,[(0,.13)],shot="primijeni")
    method(page,"hs")
    panel=calculate(proj)
    test("jedan-koef","Izmijenjen koeficijent za HS","Sačuvano 0,13",panel.result["method"]["parameters"],
         panel.result["method"]["parameters"]["kRs"]==.13,snap("hs-013",proj))
    tab(proj.tabs,0)
    method(page,"palmer")
    choose(page.sources,0)
    current=page.preview["hs"]["method"]["parameters"]["kRs"]
    test("izvor","Promijeni radne podatke","Plan je prazan, uklonjen izračunati ET0",
         f"plan {page.queue.count()}, {page.inputs.text()}",not page.queue.count() and "palmer" not in tree_items(page),snap("izvor",proj))
    test("opcija-izvor","Promjena izvora nakon jednog obračuna","Vidljiva izmjena koeficijenta ili početnih 0,17",
         f"Nova pojava HS nosi kRs = {current}, opis {tree_items(page)['hs'].text(0)}",current==initial or "0.13" in tree_items(page)["hs"].text(0),snap("zadrzan-koef",proj))
    method(page,"fao56")
    method(page,"mccabe2007",add=False)
    err=configure(page,[(0,0)],expect_error=True,shot="kapacitet")
    test("los-parametar","Nulti kapacitet","Poruka bez dodavanja",err,
        bool(err) and isinstance(err[0],str) and page.queue.count()==1)
    method(page,"mccabe2007")
    for series in ("RO","ST","Deficit"):
        select(page.series,series)
        model=page.preview["weibull_normal"]["method"]
        test("serija-"+series,"Promjena niza za učestalost",series,model["series"],model["series"]==series,
             snap("niz-"+series,proj))
    method(page,"weibull_normal",add=False)
    err=configure(page,[(1,13)],expect_error=True,shot="predug-period")
    test("N1","13 godina umjesto 12","Odbijanje",err,bool(err) and isinstance(err[0],str))
    configure(page,[(0,8),(1,12)],"normal",shot="tacno-N")
    method(page,"weibull_normal")
    panel=calculate(proj)
    test("N","Tačno N godina","Rezultat za 12 godina",panel.result["rows"][0]["inputs"],
          panel.result["rows"][0]["inputs"]=={"n":12,"period":12},snap("N",proj))
    tab(proj.tabs,0)
    choose(page.sources,0)
    choose(page.last,59)
    test("kratko","Skraćivanje niza poslije podešavanja učestalosti","Metoda se može odabrati za novi period ≤ 5",
         f"Izostavljen Weibull {'weibull_normal' not in tree_items(page)}, Hazen {'hazen' in tree_items(page)}",
         "weibull_normal" in tree_items(page),snap("skrivena-metoda",proj))
    close_project(proj)
    p=open_project("Izbor "+LANG)
    page=p.central_widget
    choose(page.last,59)
    test("kratko-ponovo","Isti period nakon ponovnog otvaranja","Postavke se prilagođavaju broju godina",
        page.preview.get("weibull_normal",{}).get("method",{}).get("parameters"),
        "weibull_normal" in tree_items(page) and page.preview["weibull_normal"]["method"]["parameters"]["years"]==5,
        snap("ponovo-kratko",p))
    close_project(p)
    shutil.copytree(APP/"projects"/("Izbor "+LANG),OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(5,"Odabir, period, parametri i izvori "+LANG)
if __name__=="__main__": start(selection)
