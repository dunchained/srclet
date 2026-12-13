"""Fizički dvoklik na naslovnu traku i odvojen X11 zahtjev za najmanju dozvoljenu veličinu."""
from gui import *
import gui
from okvir import progress,write_table
from xokvir import xframe
from widgets.formula_editor import FormulaEditor
records=[]
def x(*args):
    assert os.environ["DISPLAY"]!=":0" and APP.is_relative_to(TEMP)
    return subprocess.check_output(list(map(str,args)),text=True,timeout=4).strip()

def dimensions(w,label,stage):
    QTest.qWait(145)
    loc=xframe(w,label+"-"+stage)
    bounds=w.screen().availableGeometry()
    bad=[]
    for b in w.findChildren(QPushButton)+w.findChildren(QCheckBox):
        if QWidget.window(b) is w and b.isVisible():
            pos=b.mapToGlobal(b.rect().center())
            if not bounds.contains(pos):bad.append([source(b) or b.text(),pos.x(),pos.y()])
    shot=snap(label+"-"+stage,w,full=True)
    row=[label,stage,w.isMaximized(),coords(loc),[w.minimumWidth(),w.minimumHeight()],coords(bounds),bad,shot]
    records.append(row)
    return row

def title(w):
    bring(w)
    frame=xframe(w,"naslov")
    origin=w.mapToGlobal(QPoint(0,0))
    s=w.devicePixelRatioF()
    tx=round((frame.x()+frame.width()/2)*s)
    ty=round((frame.y()+origin.y())/2*s)
    if (origin.y()-frame.y())*s<5 or min(tx,ty)<=1:return False
    event("X11 dvoklik na naslov",type(w).__name__,tx,ty)
    x("xdotool","mousemove",tx,ty,"click","--repeat",2,"--delay",110,1)
    QTest.qWait(310)
    return True

def sample(w,label):
    wait(lambda:w.windowHandle() and w.windowHandle().isExposed(),"izloženo "+label,8)
    bring(w)
    normal=dimensions(w,label,"ulaz")
    initial=w.isMaximized()
    wid=int(w.winId())
    flags=x("xprop","-id",wid,"_NET_WM_ALLOWED_ACTIONS","WM_NORMAL_HINTS")
    fixed=w.minimumSize()==w.maximumSize()
    max_allowed="_NET_WM_ACTION_MAXIMIZE_HORZ" in flags and "_NET_WM_ACTION_MAXIMIZE_VERT" in flags
    line("logovi/"+CASE+"_wm.jsonl",[label,fixed,max_allowed,flags])
    actual=None
    if not fixed:
        if initial:title(w)
        if not w.isMaximized():
            start=geometry(w)
            x("xdotool","windowsize",wid,92,82)
            QTest.qWait(155)
            # Openbox može vratiti stari prozor ispod ruba ili s naslovom na y=−22.
            # Fiksiramo ishodište za mjerenje minimalne veličine, zatečeno stanje je već snimljeno u ulaz.
            event("X11 poravnanje za mjerenje",label)
            x("xdotool","windowmove",wid,2,24)
            QTest.qWait(160)
            new=dimensions(w,label,"minimum")
            actual=geometry(w)[2:]
            logical_ok=all(g>=v-1 for g,v in zip(actual,new[4]))
            result=logical_ok and not new[6] and all(g>=40 for g in actual)
            check("VEL-"+CASE+"-"+label+"-min",type(w).__name__,"Minimalna veličina preko X11","Poštovan Qt minimum i dostupni centri dugmadi",
                  new[3:7]+[actual],result,proof=new[7],kind="X11 veličina",data=os.environ["QA_SIZE"])
            x("xdotool","windowsize",wid,*[round(g*w.devicePixelRatioF()) for g in start[2:]])
            QTest.qWait(225)
    clicked=False
    if not w.isMaximized() and not fixed:
        x("xdotool","windowmove",wid,2,24)
        QTest.qWait(150)
        clicked=title(w)
    final=dimensions(w,label,"dvoklik" if not fixed else "fiksno")
    ok="N/A" if fixed or not max_allowed and not w.isMaximized() else (w.isMaximized() and not final[6])
    if not fixed and not clicked and max_allowed and not w.isMaximized():ok="BLOCKED"
    check("VEL-"+CASE+"-"+label+"-max",type(w).__name__,"Dvoklik na naslov i maksimiziranje",
          "Na prozorima koji podržavaju komandu dostupna sva dugmad",
          {"fiksno":fixed,"dvoklik":clicked,"komanda":max_allowed,"maksimizirano":w.isMaximized(),"okvir":final[3],"izvan":final[6]},
          ok,proof=final[7],kind="X11 dvoklik",data=os.environ["QA_SIZE"])
    if not initial and w.isMaximized():title(w)
    if initial and not w.isMaximized():title(w)
    wait(w.isVisible,"Prozor još otvoren")
    return normal

def scenario(main):
    sample(main,"glavni")
    for seq,alias,cls in [("Ctrl+O","otvori","OpenProjectWindow"),("Ctrl+A","o-programu","AboutWindow"),
                         ("F1","uputstvo","ManualWindow"),("Ctrl+B","osnovni","ParameterCatalog"),
                         ("Ctrl+R","promjenjivi","ParameterCatalog"),("Ctrl+S","postavke","SettingsWindow")]:
        bring(main)
        menu(seq)
        w=visible(cls)
        if seq=="F1":
            wait(lambda:w.ready and js(w.page,"document.readyState==='complete'"),"uputstvo",15)
            QTest.qWait(380)
        sample(w,alias)
        if seq=="Ctrl+O":click(w.buttonCancel)
        elif seq in ("Ctrl+A","F1"):
            if not close_x(w):
                bring(w)
                x("xdotool","key","alt+F4")
                wait(lambda:not w.isVisible(),"Zatvoren "+alias)
        else:push(w,"Close")
    bring(main)
    menu("Ctrl+T")
    w=visible("MethodCatalog")
    sample(w,"katalog")
    def testform(f):
        wait(lambda:f.ready and js(f.web,"field.value.length>0"),"math",20)
        sample(f,"formula")
        push(f,"Cancel")
    modal(lambda:push(w,"Edit formula…"),testform,FormulaEditor,timeout=35)
    push(w,"Close")
    bring(main)
    menu("Ctrl+N")
    w=visible("ProjectImport")
    fill(w.name,"Provjera okvira")
    sample(w,"novi")
    click(w.next)
    def manual(d):
        sample(d,"rucni")
        key(d,K.Key_Escape)
    modal(lambda:push(w,"Enter data manually"),manual,timeout=35)
    preview(w,APP/"examples/methods/workflow.csv")
    sample(w,"uvoz")
    click(w.save)
    p=visible("ProjectWindow","Provjera okvira")
    sample(p,"izbor")
    pg=p.central_widget
    method(pg,"fao56")
    panel=calculate(p)
    sample(p,"rezultati")
    check("VEL-"+CASE+"-vrijednosti","Projekat","Tok nakon promjene veličine","144 reda i izvoz",
          [panel.table.rowCount(),panel.export.isEnabled()],panel.table.rowCount()==144 and panel.export.isEnabled(),
          proof=snap("ostalo",p),kind="GUI nakon veličine")
    close_project(p)
    if os.environ["QA_SIZE"]=="1920x1080":
        bring(main)
        menu("Ctrl+S")
        s=visible("SettingsWindow")
        bring(main)
        menu("Ctrl+N")
        wizard=visible("ProjectImport")
        fill(wizard.name,"Provjera velikih ikona")
        for i in (0,2,1):
            bring(s)
            for combo in s.boxes.values():choose(combo,i)
            px=(12,40,96)[i]
            fill(s.icons,str(px))
            key(s.icons,K.Key_Tab)
            bring(wizard)
            data=dimensions(wizard,"ikone",str(px))
            check("VEL-"+CASE+"-ikone-"+str(px),"Postavke","Otvoren čarobnjak pri promjeni ikona i fonta",
                  "Sačuvan naziv i vidljiva dugmad",data[3:7],wizard.name.text()=="Provjera velikih ikona" and not data[6],
                  proof=data[-1],kind="X11 veličina")
        push(wizard,"Cancel")
        push(s,"Close")
    write_table("inventar/"+CASE+".csv",["Uloga","Stanje","Maksimiziran","Okvir","Minimum","Granice","Centri izvan","Snimak"],records)
    progress(10,"Minimalna veličina, dvoklik i sadržaj "+CASE)
if __name__=="__main__":start(scenario)
