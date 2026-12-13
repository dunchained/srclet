"""Qt testovi korisničkih radnji. Komande idu kroz vidljive kontrole i Qt događaje."""
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path
from PyQt6.QtCore import Qt, QPoint, QTimer, QCoreApplication, QT_VERSION_STR, PYQT_VERSION_STR, qVersion
from PyQt6.QtGui import QKeySequence, QWheelEvent, QCursor
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import (QApplication, QWidget, QMenu, QComboBox, QDialog, QLineEdit, QAbstractButton,
    QLabel, QTabWidget, QTableWidget, QListWidget, QTreeWidget, QSpinBox, QDoubleSpinBox,
    QGroupBox, QCheckBox, QPushButton, QFileDialog, QMessageBox, QAbstractItemView, QHeaderView)
from PyQt6.QtWebEngineCore import qWebEngineVersion, qWebEngineChromiumVersion
from srclet import MainWindow, MyProxyStyle
from mortys.language_morty import tr, read_language
from widgets.formula_editor import LanguagePicker
from okvir import APP, CASE, LANG, OUT, TEMP, check, dump, line, read, rel, verify, sha

K = Qt.Key
M = Qt.KeyboardModifier
L = Qt.MouseButton.LeftButton
CTRL = M.ControlModifier
ROLE = Qt.ItemDataRole.UserRole
SHOTS = OUT / "snimci" / CASE
SHOTS.mkdir(parents=True,exist_ok=True)
ACTIONS = "logovi/"+CASE+"_akcije.jsonl"
VIEWS = "logovi/"+CASE+"_prikaz.jsonl"
nested = []
app = None
main = None

def event(what,*args):
    line(ACTIONS, [round(time.monotonic(),3),read_language(),what,*args])

def wait(condition, desc="stanje", timeout=7):
    end = time.monotonic()+timeout
    while time.monotonic()<end:
        value = condition()
        if value:
            return value
        QTest.qWait(20)
    raise TimeoutError(f"{desc} poslije {timeout} s; {windows()}")

def windows():
    return [(type(w).__name__,w.windowTitle()) for w in app.topLevelWidgets() if w.isVisible()]

def findwin(cls, title=None):
    for w in app.topLevelWidgets():
        if w.isVisible() and (isinstance(w,cls) if isinstance(cls,type) else type(w).__name__==cls):
            if title is None or title in w.windowTitle():
                return w

def visible(cls, title=None, timeout=8):
    w = wait(lambda:findwin(cls,title),f"vidljiv {cls} {title or ''}",timeout)
    QTest.qWait(40)
    return w

def source(widget, prop="text"):
    return (widget.property("srcletMessages") or {}).get(prop,"")

def coords(rect):
    return [rect.x(),rect.y(),rect.width(),rect.height()]

def geometry(w):
    p=w.mapToGlobal(QPoint(0,0))
    return [p.x(),p.y(),w.width(),w.height()]

def describe(w):
    info={"tip":type(w).__name__,"pozicija":geometry(w),"aktivan":w.isEnabled(),
          "tekst":source(w) or source(w,"title"),"ime":w.objectName()}
    if isinstance(w,(QLabel,QAbstractButton,QLineEdit)):
        info["prikaz"]=w.text()
    if isinstance(w,QComboBox):
        info["odabir"]=w.currentText()
        info["opcije"]=[w.itemText(i) for i in range(min(100,w.count()))]
    if isinstance(w,QGroupBox):
        info["prikaz"]=w.title()
    if isinstance(w,QTabWidget):
        info["kartice"]=[w.tabText(i) for i in range(w.count())]
    if isinstance(w,QTableWidget):
        info["zaglavlje"]=[w.horizontalHeaderItem(i).text() if w.horizontalHeaderItem(i) else "" for i in range(w.columnCount())]
        info["redovi"]=w.rowCount()
    if isinstance(w,QListWidget):
        info["lista"]=[w.item(i).text() for i in range(min(80,w.count()))]
    if isinstance(w,QTreeWidget):
        info["kolone"]=[w.headerItem().text(i) for i in range(w.columnCount())]
        info["stablo"]=[(top.text(0),[[c.text(i) for i in range(w.columnCount())] for c in
            (top.child(j) for j in range(top.childCount()))]) for top in (w.topLevelItem(k) for k in range(w.topLevelItemCount()))]
    if isinstance(w,QMenu):
        info["stavke"]=[(a.text(),a.toolTip(),a.shortcut().toString()) for a in w.actions() if not a.isSeparator()]
    if w.toolTip():
        info["savjet"]=w.toolTip()
    if isinstance(w,(QLabel,QAbstractButton,QComboBox,QGroupBox)):
        info["minimum"]= [w.minimumSizeHint().width(),w.minimumSizeHint().height()]
        info["font"]=round(w.font().pointSizeF(),1)
    return info

def snap(name, w=None, *, full=False, settle=65):
    QTest.qWait(settle)
    w=w or app.activeModalWidget() or app.activeWindow() or main
    path=SHOTS/(name+".png")
    path.parent.mkdir(exist_ok=True,parents=True)
    data={"naziv":name,"jezik":read_language(),"prozor":type(w).__name__,"naslov":w.windowTitle(),
          "okvir":coords(w.frameGeometry()),"ekran":coords(w.screen().availableGeometry()),
          "skala":w.devicePixelRatioF(),"slika":rel(path),"kontrole":[]}
    for obj in [w]+w.findChildren(QWidget):
        if obj.isVisible() and QWidget.window(obj)==w and isinstance(obj,(QLabel,QAbstractButton,QLineEdit,QComboBox,
                  QGroupBox,QTableWidget,QTreeWidget,QListWidget,QTabWidget,QMenu)):
            data["kontrole"].append(describe(obj))
    line(VIEWS,data)
    pix=w.screen().grabWindow(0) if full else w.grab()
    if pix.isNull() or not pix.save(str(path)):
        raise RuntimeError("Neuspješno snimanje "+str(path))
    return rel(path)

def js(web,script,timeout=8):
    got=[]
    web.page().runJavaScript(script,got.append)
    wait(lambda: bool(got),"WebEngine odgovor",timeout)
    return got[0]

def key(w,k,mod=M.NoModifier,delay=22):
    QTest.keyClick(w,k,mod)
    QTest.qWait(delay)

def shortcut(w,txt):
    seq=QKeySequence(txt)[0]
    event("prečica",type(w).__name__,txt)
    key(w,seq.key(),seq.keyboardModifiers(),55)

def wheel(w,steps):
    p=w.rect().center()
    event("skrolanje",type(w).__name__,steps)
    ev=QWheelEvent(p.toPointF(),w.mapToGlobal(p).toPointF(),QPoint(),QPoint(0,120*steps),
                    Qt.MouseButton.NoButton,M.NoModifier,Qt.ScrollPhase.ScrollUpdate,False)
    QCoreApplication.sendEvent(w,ev)
    QTest.qWait(55)

def close_x(w):
    assert os.environ["DISPLAY"]!=":0"
    frame=w.frameGeometry()
    scale=w.devicePixelRatioF()
    top=w.geometry().top()-frame.top()
    if top<3:
        event("nema dekoracije",type(w).__name__)
        return False
    x=round((frame.right()+1)*scale)-12
    y=round((frame.top()+top/2)*scale)
    event("X",type(w).__name__,x,y)
    subprocess.run(["xdotool","mousemove",str(x),str(y),"click","1"],check=True,timeout=4)
    QTest.qWait(150)
    return not w.isVisible()

def set_language(main,code):
    menu("Ctrl+S",root=main)
    w=visible("SettingsWindow")
    language(w,code)
    push(w,"Close")
    return w

def bring(w):
    """Aktiviraj postojeći prozor kroz upravitelj prozora na QA ekranu."""
    assert os.environ["DISPLAY"]!=":0"
    subprocess.run(["xdotool","windowactivate",str(int(w.winId()))],check=True,timeout=4)
    QTest.qWait(100)
    return w.isActiveWindow()

def click(w,pos=None,*,double=False,pause=28,allow_disabled=False):
    assert w.isVisible(), (type(w).__name__,source(w),"skriveno")
    assert allow_disabled or w.isEnabled(), (source(w),"nedostupno")
    pos=pos or w.rect().center()
    if isinstance(w,QCheckBox):
        pos=QPoint(8,w.height()//2)
    assert w.rect().contains(pos),(type(w).__name__,str(pos),"van kontrole",w.size())
    event("dvoklik" if double else "klik",type(w).__name__,source(w) or w.objectName(),[pos.x(),pos.y()])
    if double:
        QTest.mouseClick(w,L,pos=pos)
        QTest.mouseDClick(w,L,pos=pos)
        QTest.mouseRelease(w,L,pos=pos)
    else:
        QTest.mouseClick(w,L,pos=pos)
    QTest.qWait(pause)

def fill(w,text,paste=False):
    text=str(text)
    click(w,pause=4)
    key(w,K.Key_A,CTRL,delay=2)
    if not text:
        key(w,K.Key_Backspace,delay=3)
    elif paste or not text.isascii() or len(text)>65:
        app.clipboard().setText(text)
        key(w,K.Key_V,CTRL,delay=10)
    else:
        QTest.keyClicks(w,text)
        QTest.qWait(5)
    event("unos",w.objectName(),text)
    if isinstance(w,QLineEdit):
        if w.text()!=text and w.objectName()=="fileNameEdit" and Path(text).is_absolute():
            # Kod Qt automatskog dovršavanja ostane samo ime nakon otvaranja foldera.
            # Prihvatiti isključivo potpuno isti stvarno selektovani fajl.
            dialog=QWidget.window(w)
            if isinstance(dialog,QFileDialog) and w.text()==Path(text).name and dialog.selectedFiles()==[text]:
                event("potvrđen puni put",text)
                return
        assert w.text()==text,(text,w.text())

def button(parent,label):
    choices=[b for b in parent.findChildren(QAbstractButton) if b.isVisible() and QWidget.window(b)==QWidget.window(parent)
             and (source(b)==label or b.text().replace("&","")==tr(label).replace("&",""))]
    assert len(choices)==1,(label,len(choices),[(source(b),b.text()) for b in parent.findChildren(QAbstractButton) if b.isVisible()])
    return choices[0]

def push(parent,label,**kwargs):
    click(button(parent,label),**kwargs)

def modal(trigger,handle,cls=QDialog,timeout=10):
    """Prava lokalna Qt dijaloška petlja. Bez zamjene dijaloga ili poziva slota."""
    start=time.monotonic()
    done=[]
    errors=[]
    old=app.activeModalWidget()
    def interact():
        w=app.activeModalWidget()
        if not w or w is old or not isinstance(w,cls) or not w.isVisible():
            if time.monotonic()-start < timeout:
                QTimer.singleShot(25,interact)
                return
            errors.append(TimeoutError(f"Nema dijaloga {cls}. {windows()}"))
            if w is not None and w is not old:
                key(w,K.Key_Escape)
            return
        try:
            QTest.qWait(80)
            event("dijalog",type(w).__name__,w.windowTitle())
            done.append(handle(w))
            if w.isVisible():
                wait(lambda:not w.isVisible(),"zatvaranje "+type(w).__name__,2)
        except BaseException as err:
            errors.append(err)
            traceback.print_exc()
            if w.isVisible():
                snap("greska-dijalog-"+str(time.time_ns()),w,full=True)
                key(w,K.Key_Escape)
    QTimer.singleShot(45,interact)
    trigger()
    if not done and not errors:
        wait(lambda:done or errors,"poziv dijaloga",timeout+1)
    if errors:
        raise errors[0]
    return done[0]

def choose(box,index):
    assert 0<=index<box.count(), (index,box.count())
    event("izbor",box.itemText(index))
    click(box,QPoint(box.width()-9,box.height()//2),pause=22)
    view=box.view()
    wait(view.isVisible,"padajuća lista",2)
    key(view,K.Key_Home,delay=1)
    if index==box.count()-1:
        key(view,K.Key_End,delay=1)
    else:
        for _ in range(index):
            QTest.keyClick(view,K.Key_Down)
    key(view,K.Key_Return,delay=32)
    assert box.currentIndex()==index,(box.currentIndex(),index,box.currentText(),box.itemText(index))

def select(box,data):
    choose(box,box.findData(data))

def language(w,code):
    picker=next(p for p in w.findChildren(LanguagePicker) if p.isVisible())
    select(picker,code)
    wait(lambda: read_language()==code,"promjena jezika")

def file_dialog(trigger,path=None,*,fmt=None,shot=None,overwrite=None):
    def handle(w):
        if fmt:
            combo=w.findChild(QComboBox,"fileTypeCombo")
            idx=next(i for i in range(combo.count()) if "*."+fmt in combo.itemText(i))
            choose(combo,idx)
        if path is None:
            if shot: snap(shot,w)
            key(w,K.Key_Escape)
            return
        line_edit=w.findChild(QLineEdit,"fileNameEdit")
        fill(line_edit,str(path),paste=True)
        QTest.qWait(70)
        if shot: snap(shot,w)
        def confirm():
            key(line_edit,K.Key_Return)
        if overwrite is not None:
            def answer(dlg):
                if shot: snap(shot+"-potvrda",dlg)
                click(dlg.button(QMessageBox.StandardButton.Yes if overwrite else QMessageBox.StandardButton.No))
            modal(confirm,answer,QMessageBox)
            if not overwrite and w.isVisible():
                key(w,K.Key_Escape)
        else:
            confirm()
    return modal(trigger,handle,QFileDialog)

def menu(action,*,root=None,shots=None):
    root=root or main
    bar=root.menuBar()
    def leaves(menu):
        for a in menu.actions():
            if a.menu():
                for sub in leaves(a.menu()):
                    yield [a]+sub
            elif not a.isSeparator():
                yield [a]
    path=next(p for p in leaves(bar) if p[-1].shortcut().toString()==action or source(p[-1])==action)
    event("meni",[a.text() for a in path])
    parent=bar
    for i,a in enumerate(path):
        pt=parent.actionGeometry(a).center()
        if i and a.menu():
            key(parent,K.Key_Home)
            for _ in range(len(parent.actions())+1):
                if parent.activeAction()==a:
                    break
                key(parent,K.Key_Down)
            assert parent.activeAction()==a
            key(parent,K.Key_Right)
        else:
            click(parent,pt)
        if a.menu():
            parent=a.menu()
            wait(parent.isVisible,"meni "+a.text(),2)
            if shots:
                snap(shots+"-"+str(i),parent,full=True)
    QTest.qWait(50)

def tab(tabs,idx):
    bar=tabs.tabBar()
    click(bar,bar.tabRect(idx).center())
    assert tabs.currentIndex()==idx

def scroll_item(view,item,*,double=False):
    rect=view.visualItemRect(item)
    if not view.viewport().rect().contains(rect.center()):
        key(view,K.Key_Home,delay=5)
        for _ in range(150):
            rect=view.visualItemRect(item)
            if view.viewport().rect().contains(rect.center()):
                break
            QTest.keyClick(view,K.Key_Down)
            QTest.qWait(2)
    area=view.visualItemRect(item).intersected(view.viewport().rect())
    assert area.isValid(),(str(view.visualItemRect(item)),str(view.viewport().rect()))
    click(view.viewport(),area.center(),double=double)

def cell(table,i,j,value,*,commit=K.Key_Return):
    table.scrollToItem(table.item(i,j)) if table.item(i,j) is not None else table.scrollTo(table.model().index(i,j))
    QTest.qWait(10)
    pt=table.visualRect(table.model().index(i,j)).intersected(table.viewport().rect()).center()
    click(table.viewport(),pt,double=True,pause=10)
    editor=wait(lambda:next((e for e in table.findChildren(QLineEdit) if e.isVisible()),None),"editor ćelije",2)
    fill(editor,value)
    key(editor,commit,delay=12)
    assert table.item(i,j) and table.item(i,j).text()==str(value),(i,j,value)

def tree_items(page):
    return {obj.data(0,ROLE):obj for top in (page.tree.topLevelItem(i) for i in range(page.tree.topLevelItemCount()))
            for obj in (top.child(j) for j in range(top.childCount()))}

def method(page,ident,*,add=True,double=False):
    items=tree_items(page)
    assert ident in items,(ident,tuple(items),page.message.text())
    item=items[ident]
    event("metoda",item.text(0),item.text(3))
    n=page.queue.count()
    scroll_item(page.tree,item,double=double)
    if not double:
        assert page.tree.currentItem()==item
        if add: click(page.add)
    if add: assert page.queue.count()==n+1,(ident,n,page.queue.count())

def new(name,meta=None,*,folder=None,shot=None):
    menu("Ctrl+N")
    w=visible("ProjectImport")
    fill(w.name,name)
    if folder:
        file_dialog(lambda:push(w,"Browse…"),folder)
        assert Path(w.folder.text())==Path(folder)
    if meta:
        for k,v in meta.items():
            fill(w.metadata[k],v)
    if shot:snap(shot,w)
    click(w.next)
    assert w.pages.currentIndex()==1,w.error.text()
    return w

def preview(w,path,*,shot=None):
    file_dialog(lambda:push(w,"Choose data file…"),path,shot=shot)
    return [w.table.cellWidget(0,i).currentData() for i in range(w.table.columnCount()) if w.table.cellWidget(0,i)]

def project(name,path,meta=None,*,shot=None):
    w=new(name,meta)
    preview(w,path)
    if shot:snap(shot,w)
    click(w.save)
    assert not w.isVisible(),w.error.text()
    return visible("ProjectWindow",name)

def open_project(name,shot=None):
    menu("Ctrl+O")
    w=visible("OpenProjectWindow")
    item=next(i for i in (w.project_list.item(j) for j in range(w.project_list.count())) if i.text()==name)
    scroll_item(w.project_list,item)
    if shot: snap(shot,w)
    click(w.buttonOpenProject)
    return visible("ProjectWindow",name)

def calculate(proj):
    page=proj.central_widget
    click(page.save)
    wait(lambda:proj.tabs.currentIndex()==1,"sačuvani rezultat",10)
    assert proj.calculations.result
    return proj.calculations

def export(panel,dest,*,fmt=None,shot=None,overwrite=None):
    file_dialog(lambda:click(panel.export),dest,fmt=fmt,shot=shot,overwrite=overwrite)
    return panel.status.text()

def close_project(proj):
    menu("Ctrl+Q",root=proj)
    wait(lambda:not proj.isVisible(),"zatvori projekat")

def start(scenario):
    global app,main
    files=verify()
    if os.getenv("DISPLAY")==":0":
        raise RuntimeError("Testovi se izvode na odvojenom X serveru")
    print("Moduli",len(files),"cwd",APP, "profil",Path.home())
    print("Mreža",Path("/proc/net/dev").read_text())
    app=QApplication(["SRCLET-QA"])
    app.setStyle(MyProxyStyle("Fusion"))
    failed=[]
    def error(t,v,tb):
        traceback.print_exception(t,v,tb)
        failed.append(str(v))
        try: snap("izuzetak-"+str(time.time_ns()),full=True)
        except Exception: pass
        QTimer.singleShot(1,app.quit)
    sys.excepthook=error
    main=MainWindow()
    s=main.screen()
    dump(f"logovi/{CASE}_qt.json",dict(qt=qVersion(),build=QT_VERSION_STR,pyqt=PYQT_VERSION_STR,
        webengine=qWebEngineVersion(),chromium=qWebEngineChromiumVersion(),screen=coords(s.geometry()),
        available=coords(s.availableGeometry()),scale=s.devicePixelRatio(),dpi=s.logicalDotsPerInch(),
        physical_dpi=s.physicalDotsPerInch(),platform=app.platformName(),lang=read_language()))
    def drive():
        try:
            wait(lambda:main.isVisible() and main.windowHandle().isExposed(),"glavni prozor")
            scenario(main)
            verify()
        except BaseException as e:
            error(type(e),e,e.__traceback__)
        finally:
            app.quit()
    QTimer.singleShot(180,drive)
    rc=app.exec()
    if rc or failed:
        sys.exit(rc or 2)
