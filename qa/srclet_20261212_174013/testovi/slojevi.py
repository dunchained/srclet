"""Potvrda stvarnom X koordinatom, dijalog izvan roditelja i maksimiziranje."""
from gui import *
import re
from okvir import progress

def x(*args):
    return subprocess.check_output(["xdotool",*map(str,args)],text=True,timeout=5).strip()

def scenario(main):
    p=project("Samo QA",APP/"examples/methods/workflow.csv")
    close_project(p)
    menu("Ctrl+O")
    w=visible("OpenProjectWindow")
    scroll_item(w.project_list,w.project_list.item(0))
    def confirmation(box):
        QTest.qWait(300)
        shot=snap("ekran",box,full=True)
        snap("dijalog",box)
        point=box.button(QMessageBox.StandardButton.Cancel)
        pos=point.mapToGlobal(point.rect().center())
        stacking=subprocess.check_output(["xprop","-root","_NET_CLIENT_LIST_STACKING"],text=True)
        stacks=[int(v,16) for v in re.findall(r"0x[0-9a-f]+",stacking)]
        base=int(w.winId())
        prompt=int(box.winId())
        owner=QApplication.widgetAt(pos)
        data=[coords(box.frameGeometry()),coords(w.frameGeometry()),[pos.x(),pos.y()],stacking.strip(),base,prompt,
              type(QWidget.window(owner)).__name__ if owner else "",box.isActiveWindow()]
        print("X11",data)
        x("mousemove",pos.x(),pos.y(),"click",1)
        QTest.qWait(250)
        data.append(x("getmouselocation"))
        check("X11-"+LANG+"-potvrda","Potvrda brisanja","Fizički klik na centar odustajanja",
              "Prozor je vidljiv iznad liste, odustajanje mišem",data,
              not box.isVisible() and stacks.index(prompt)>stacks.index(base),proof=shot,kind="GUI X11")
        if box.isVisible():
            x("key","Escape")
            QTest.qWait(300)
            check("X11-"+LANG+"-esc","Potvrda brisanja","Odustani tipkom Escape","Vraćena lista, projekat sačuvan",
                  box.isVisible(),not box.isVisible() and (APP/"projects/Samo QA").is_dir(),kind="GUI X11")
            if box.isVisible():key(box,K.Key_Escape)
    modal(lambda:click(w.buttonDeleteProject),confirmation,QMessageBox)
    click(w.buttonCancel)
    menu("Ctrl+T")
    w=visible("MethodCatalog")
    tab(w.tabs,2)
    widths=[]
    t=w.state.table
    for i in range(t.columnCount()):
        h=t.horizontalHeaderItem(i).text()
        widths.append([h,t.horizontalHeader().fontMetrics().horizontalAdvance(h),t.columnWidth(i)])
    check("X11-"+LANG+"-naslovi","Prethodni mjesec","Širine naslova u tabeli","Tekst stane u zaglavlje",
         widths,all(v[2]>=v[1] for v in widths),proof=snap("tabela",w),kind="Geometrija")
    for win,name in [(w,"katalog"),(main,"glavni")]:
        bring(win)
        frame=win.frameGeometry()
        before=win.isMaximized()
        x("mousemove",frame.center().x(),frame.top()+10,"click","--repeat",2,"--delay",70,1)
        QTest.qWait(260)
        check("X11-"+LANG+"-"+name,type(win).__name__,"Dvoklik na naslovnu traku","Promijenjen način prikaza",
             [before,win.isMaximized(),coords(win.frameGeometry())],win.isMaximized()!=before,
             proof=snap("dvoklik-"+name,win,full=True),kind="GUI X11")
        if win!=main:push(w,"Close")
    progress(6,"X11 i preklapanje "+LANG)
if __name__=="__main__":start(scenario)
