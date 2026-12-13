"""Stvarni Xvfb ekran sa zadatom fizičkom rezolucijom i Qt skaliranjem od početka procesa."""
from gui import *
from okvir import progress,write_table
from widgets.formula_editor import FormulaEditor
import gui
import json
import shutil
from windows.methods.catalog import MethodCatalog

measurements=[]
def view(state,w,*,save=True):
    from xokvir import xframe
    wait(lambda:w.windowHandle() and w.windowHandle().isExposed() and w.width()>=80 and w.height()>=60,
         "izložen i raspoređen prozor "+state,12)
    def stable():
        pos=geometry(w)
        QTest.qWait(105)
        return geometry(w)==pos
    wait(stable,"stabilan položaj "+state,12)
    # Uvoz može promijeniti zahtjev za širinom usred prvog kruga obrade događaja.
    if state=="uvoz":
        for _ in range(24):
            if w.width()>=w.minimumWidth() and w.height()>=w.minimumHeight():break
            QTest.qWait(100)
        wait(stable,"pozicija nakon izbora datoteke",10)
    screen=w.screen().availableGeometry()
    frame=xframe(w,state)
    assert min(frame.height(),frame.width())>40,frame
    buttons=[]
    short=[]
    for b in w.findChildren(QWidget):
        if QWidget.window(b)!=w or not b.isVisible():continue
        if isinstance(b,(QPushButton,QCheckBox,QLineEdit,QComboBox,QLabel,QTabWidget)):
            x,y,bw,bh=geometry(b)
            src=source(b)
            label=src or b.objectName() or type(b).__name__
            if (isinstance(b,(QPushButton,QCheckBox)) and not screen.contains(QPoint(x+bw//2,y+bh//2))):
                buttons.append([label,[x,y,bw,bh]])
            if isinstance(b,(QPushButton,QLabel)) and b.text() and not (isinstance(b,QLabel) and b.wordWrap()):
                need=max((b.fontMetrics().horizontalAdvance(s) for s in b.text().replace("&","").splitlines()),default=0)
                if need>bw+1:short.append([label,b.text(),need,bw])
    frame_ok=screen.contains(frame)
    shot=snap(state,w,full=True,settle=55) if save else ACTIONS
    if not frame_ok or buttons or short:
        snap("cijeli-"+state,w,settle=25)
    findings={"prozor":coords(frame),"ekran":coords(screen),"izvan":buttons,"kratko":short,"stane":frame_ok}
    measurements.append([state,LANG,os.environ["QA_SIZE"],w.devicePixelRatioF(),coords(screen),coords(frame),
             [w.minimumSize().width(),w.minimumSize().height()],w.isMaximized(),buttons,short,shot])
    check("GEOM-"+CASE+"-"+state,type(w).__name__,"Prikaz · "+state,
          "Dugmad i tekst dostupni u radnoj površini",findings,
          not buttons and not short and (frame_ok or state=="glavni" and screen.width()>=w.width() and screen.height()>=w.height()),
          proof=shot,kind="Geometrija",data=os.environ["QA_SIZE"]+" × "+str(w.devicePixelRatioF()))
    return shot

def scenario(main):
    screen=main.screen()
    size=list(map(int,os.environ["QA_SIZE"].split("x")))
    actual=[round(x*screen.devicePixelRatio()) for x in [screen.size().width(),screen.size().height()]]
    check("DPI-"+CASE,"Ekran","Provjera fizičke rezolucije i skale",size,
         [actual,screen.devicePixelRatio(),screen.logicalDotsPerInch()],
         all(abs(a-b)<=1 for a,b in zip(size,actual)) and abs(screen.devicePixelRatio()-float(os.environ["QT_SCALE_FACTOR"]))<.001,
         proof=f"logovi/{CASE}_qt.json",kind="Geometrija")
    view("glavni",main)
    menu("Ctrl+S",shots="meni-datoteka")
    w=visible("SettingsWindow")
    view("postavke",w)
    push(w,"Close")
    menu("Ctrl+O",shots="meni-projekat")
    w=visible("OpenProjectWindow")
    view("otvori",w)
    click(w.buttonCancel)
    menu("Ctrl+A",shots="meni-pomoc")
    w=visible("AboutWindow")
    for idx in range(4):
        tab(w.tabovi.tabs,idx)
        view("o-programu-"+str(idx),w)
    if not close_x(w):shortcut(w,"Alt+F4")
    bring(main)
    menu("F1")
    w=visible("ManualWindow")
    wait(lambda:w.ready and js(w.page,"document.readyState==='complete' && document.querySelectorAll('details').length===9"),"priručnik",18)
    def painted():
        shot=w.screen().grabWindow(0).toImage()
        origin=w.page.mapToGlobal(QPoint(0,0))
        s=w.devicePixelRatioF()
        points=sum(shot.pixelColor(round((origin.x()+x)*s),round((origin.y()+y)*s)).green()<120
                   for x in range(20,610,3) for y in range(20,175,3))
        return points>180
    wait(painted,"Vidljiv tekst i naslov uputstva",15)
    view("uputstvo",w)
    if not close_x(w):shortcut(w,"Alt+F4")
    bring(main)
    for kind,seq in [("osnovni","Ctrl+B"),("promjenjivi","Ctrl+R")]:
        menu(seq,shots="meni-"+kind)
        w=visible("ParameterCatalog")
        view(kind,w)
        push(w,"Close")
    menu("Ctrl+T",shots="meni-metode")
    w=visible("MethodCatalog")
    view("katalog",w)
    for idx in (1,2,3,0):
        tab(w.tabs,idx)
        if idx:view("katalog-"+str(idx),w)
    def step(d):
        view("korak",d)
        key(d,K.Key_Escape)
    modal(lambda:push(w,"Add formula step"),step)
    def formula(f):
        wait(lambda:f.ready and js(f.web,"field.value.length > 0"),"MathLive formula",15)
        QTest.qWait(260)
        view("formula",f)
        push(f,"Cancel")
    modal(lambda:push(w,"Edit formula…"),formula,FormulaEditor)
    push(w,"Close")
    menu("Ctrl+N")
    w=visible("ProjectImport")
    fill(w.name,"Izgled "+LANG)
    fill(w.metadata["weather_station"],"Sintetički niz · Φ čćžšđ")
    view("novi",w)
    def folder(f):
        view("folder",f)
        key(f,K.Key_Escape)
    modal(lambda:push(w,"Browse…"),folder,QFileDialog)
    click(w.next)
    def data(d):
        view("rucni",d)
        key(d,K.Key_Escape)
    modal(lambda:push(w,"Enter data manually"),data)
    def file(f):
        view("fajl",f)
        key(f,K.Key_Escape)
    modal(lambda:push(w,"Choose data file…"),file,QFileDialog)
    preview(w,APP/"examples/methods/workflow.csv")
    view("uvoz",w)
    click(w.save)
    p=visible("ProjectWindow","Izgled")
    page=p.central_widget
    view("izbor",p)
    def data_edit(d):
        view("uredi",d)
        key(d,K.Key_Escape)
    modal(lambda:click(page.data_button),data_edit)
    def config(d):
        view("koeficijenti",d)
        key(d,K.Key_Escape)
    method(page,"mccabe2007" if "mccabe2007" in tree_items(page) else "fao56")
    method(page,"mccabe2007",add=False)
    modal(lambda:click(page.config),config)
    click(page.add)
    method(page,"weibull_normal",add=False)
    def dist(d):
        view("raspodjela",d)
        key(d,K.Key_Escape)
    modal(lambda:click(page.config),dist)
    view("lanac",p)
    panel=calculate(p)
    view("rezultati",p)
    def export_file(f):
        view("izvoz",f)
        key(f,K.Key_Escape)
    modal(lambda:click(panel.export),export_file,QFileDialog)
    close_project(p)
    menu("Ctrl+O")
    w=visible("OpenProjectWindow")
    scroll_item(w.project_list,w.project_list.item(0))
    def confirm(d):
        view("brisanje",d)
        click(d.button(QMessageBox.StandardButton.Cancel))
    modal(lambda:click(w.buttonDeleteProject),confirm,QMessageBox)
    click(w.buttonCancel)
    write_table("logovi/"+CASE+"_mjere.csv",["Stanje","Jezik","Pikseli","Mjerilo","Radna površina","Okvir",
        "Minimum","Maksimiziran","Nedostupna dugmad","Prekratki natpisi","Snimak"],measurements)
    progress(6,"Geometrija, prozori i snimci "+CASE)
if __name__=="__main__":start(scenario)
