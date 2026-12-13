"""Rad prečica, menija i postavki na početku sesije i tokom unosa."""
from gui import *
from PyQt6.QtCore import QObject,QEvent
import gui
import shutil
from okvir import progress

settings_path=APP/"srclet/settings/settings.json"
def test(id,area,action,expect,actual,ok,shot=None,scenario="Komande i fokus"):
    check("UI-"+LANG+"-"+id,area,action,expect,actual,ok,proof=shot or ACTIONS,scenario=scenario)

commands={"Ctrl+S":"SettingsWindow","Ctrl+N":"ProjectImport","Ctrl+O":"OpenProjectWindow",
    "Ctrl+B":"ParameterCatalog","Ctrl+R":"ParameterCatalog","Ctrl+E":"MethodCatalog","Ctrl+W":"MethodCatalog",
    "Ctrl+T":"MethodCatalog","Ctrl+A":"AboutWindow","F1":"ManualWindow"}

def main_actions(main):
    original=read(settings_path)
    test("start","Glavni prozor","Prazno stanje","11 prečica, glavni prozor i prazan projects/",
         windows(), len([a for a in main.findChildren(gui.QWidget) if a.isWindow() and a.isVisible()])==0
         and not list((APP/"projects").iterdir()),snap("prazno",main,full=True))
    for i,(seq,expected) in enumerate(commands.items()):
        bring(main)
        shortcut(main,seq)
        w=findwin(expected)
        if not w:
            test("key-"+seq,"Glavni prozor",seq,expected,windows(),False,snap("greska-"+seq,main,full=True))
            continue
        if seq=="F1":wait(lambda:w.ready,"učitavanje uputstva",20)
        shot=snap("precica-"+seq,w)
        ok=True
        if seq in ("Ctrl+B","Ctrl+R"):
            ok=w.kind==("basic" if seq=="Ctrl+B" else "changable")
        if seq in ("Ctrl+E","Ctrl+W","Ctrl+T"):
            exp={"Ctrl+E":"eto","Ctrl+W":"wb","Ctrl+T":"others"}[seq]
            ok=w.filter.currentData()==exp
            if not ok:
                shot=snap("grupa-"+seq,w)
        actual=f"{type(w).__name__}, {w.windowTitle()}"
        if hasattr(w,"filter"):actual+=" · "+w.filter.currentText()
        test("key-"+seq,"Glavni prozor",seq,expected+(" · ostale metode" if seq=="Ctrl+T" else ""),actual,ok,shot)
        if seq=="Ctrl+O":
            test("open-empty","Otvori projekat","Otvaranje i brisanje bez odabira","Dugmad nedostupna kad je lista prazna",
                 f"Broj {w.project_list.count()}, otvori {w.buttonOpenProject.isEnabled()}, obriši {w.buttonDeleteProject.isEnabled()}",
                 w.project_list.count()==0 and not w.buttonOpenProject.isEnabled() and not w.buttonDeleteProject.isEnabled(),shot)
            click(w.buttonOpenProject,allow_disabled=True)
            click(w.buttonDeleteProject,allow_disabled=True)
            test("open-empty-safe","Otvori projekat","Klik bez projekta","Nema otvaranja ni brisanja",windows(),
                 w.isVisible() and not findwin("ProjectWindow") and not list((APP/"projects").iterdir()),shot)
        if seq=="Ctrl+A":
            for idx in range(4):
                tab(w.tabovi.tabs,idx)
                shot=snap("o-programu-"+str(idx),w)
                test("about-"+str(idx),"O programu","Prikaz kartice "+str(idx+1),"Naslov, vidljiv tekst i sadržaj",
                     w.tabovi.tabs.tabText(idx),bool(w.tabovi.tabs.tabText(idx)) and any(l.text() for l in w.tabovi.tabs.currentWidget().findChildren(QLabel)),shot)
        if isinstance(w,QDialog):
            key(w,K.Key_Escape)
            test("esc-"+seq,expected,"Esc","Prozor zatvoren",not w.isVisible(),not w.isVisible(),shot)
        else:
            closed=close_x(w)
            test("x-"+seq,expected,"Zatvaranje na X","Prozor zatvoren",closed,closed if closed else "BLOCKED",shot)
            if not closed:shortcut(w,"Alt+F4")
    bring(main)
    menu("Ctrl+N",shots="projekat")
    w=visible("ProjectImport")
    fill(w.name,"QA čćžšđ test")
    for seq in (*commands,"Ctrl+Q"):
        before=windows()
        pos=w.name.text()
        shortcut(w.name,seq)
        same=sorted(before)==sorted(windows()) and pos==w.name.text()
        if seq=="Ctrl+A":same= same and w.name.selectedText()==pos
        test("text-"+seq,"Naziv projekta",seq,"Zadržan tekst i kontekst, Ctrl+A označava tekst",
             f"Odabir {w.name.selectedText()!r}, prozori {windows()}",same)
    key(w.name,K.Key_Tab)
    forward=gui.app.focusWidget() is w.folder
    key(gui.app.focusWidget(),K.Key_Tab,M.ShiftModifier)
    test("tab","Novi projekat","Tab i Shift+Tab","Naziv → folder → naziv",
         str((forward,gui.app.focusWidget() is w.name)),forward and gui.app.focusWidget() is w.name)
    push(w,"Cancel")
    proj=project("QA Fokus",APP/"examples/mliniste.csv")
    page=proj.central_widget
    for seq in commands:
        bring(proj)
        before=windows()
        shortcut(page.tree,seq)
        test("project-"+seq,"Projekat",seq,"Aktivan projekat, vanjski prozori se ne otvaraju",
            windows(),sorted(before)==sorted(windows()) and proj.isVisible())
    shortcut(proj,"Ctrl+Q")
    test("project-Ctrl+Q","Projekat","Ctrl+Q","Zatvara se samo projekat",windows(),main.isVisible() and not proj.isVisible())
    bring(main)
    menu("Ctrl+S",shots="datoteka")
    s=visible("SettingsWindow")
    bring(main)
    menu("Ctrl+N")
    wizard=visible("ProjectImport")
    fill(wizard.name,"Čuvaj unos")
    for idx in (0,2,1):
        bring(s)
        for k,combo in s.boxes.items():
            choose(combo,idx)
        fill(s.icons,"96" if idx==2 else "12" if idx==0 else "40")
        key(s.icons,K.Key_Tab)
        shot=snap("velicina-"+str(idx),s)
        snap("obrazac-"+str(idx),wizard)
        wanted=[12,14,16][idx]
        data=read(settings_path)
        actual=[int(data[k]) for k in s.boxes]
        test("font-"+str(idx),"Postavke","Promjena sva tri fonta i veličine ikona",
             f"{wanted} pt i {[12,40,96][idx]} px, sačuvan unos",
             f"{actual}, {data['icon_size']} px, tekst {wizard.name.text()}, unos {wizard.name.font().pointSizeF()}, meni {main.menuBar().font().pointSizeF()}",
             actual==[wanted]*3 and int(data["icon_size"])==[12,40,96][idx] and wizard.name.text()=="Čuvaj unos"
             and str(wanted)+"pt" in gui.app.styleSheet(),shot)
        bring(main)
        menu("Ctrl+S",shots="ikone-"+str(idx))
        s=visible("SettingsWindow")
    for k,box in s.boxes.items():select(box,int(original[k]))
    fill(s.icons,str(original["icon_size"]))
    key(s.icons,K.Key_Tab)
    push(s,"Close")
    if wizard.isVisible():push(wizard,"Cancel")
    bring(main)
    menu("Ctrl+S")
    s=visible("SettingsWindow")
    config=read(settings_path)
    test("povratak","Postavke","Ručno vraćanje i ponovno otvaranje","Početne vrijednosti",
          str(config),all(int(config[k])==int(original[k]) for k in (*s.boxes,"icon_size")),snap("vraceno",s))
    push(s,"Close")
    bring(main)
    class QuitEvent(QObject):
        seen=False
        def eventFilter(self,o,e):
            if e.type()==QEvent.Type.Quit:self.seen=True
            return False
    watch=QuitEvent()
    gui.app.installEventFilter(watch)
    shortcut(main,"Ctrl+Q")
    test("key-Ctrl+Q","Glavni prozor","Ctrl+Q","Qt prima zahtjev za izlaz",watch.seen,watch.seen)
    gui.app.removeEventFilter(watch)
    progress(5,"Prečice, prazno stanje i postavke "+LANG)
if __name__=="__main__":start(main_actions)
