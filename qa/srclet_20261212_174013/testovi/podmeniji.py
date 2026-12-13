"""Natpisi u oba podmenija i prelazak iz projekta u glavni meni."""
from gui import *
import gui
from okvir import progress

def scenario(main):
    bar=main.menuBar()
    action=next(a for a in bar.actions() if a.menu() and any(sub.menu() for sub in a.menu().actions()))
    data={}
    for k,opened in enumerate(q for q in action.menu().actions() if q.menu()):
        top=action.menu()
        click(bar,bar.actionGeometry(action).center())
        wait(top.isVisible)
        key(top,K.Key_Home)
        for _ in range(len(top.actions())+1):
            if top.activeAction()==opened:break
            key(top,K.Key_Down)
        assert top.activeAction()==opened
        key(top,K.Key_Right)
        sub=opened.menu()
        wait(sub.isVisible)
        for act in sub.actions():
            pos=sub.mapToGlobal(sub.actionGeometry(act).center())
            subprocess.run(["xdotool","mousemove",str(pos.x()),str(pos.y())],timeout=4,check=True)
            QTest.qWait(835)
            covers=[w for w in gui.app.topLevelWidgets() if w.isVisible() and w.windowType()==Qt.WindowType.ToolTip]
            seq=act.shortcut().toString()
            shot=snap("opis-"+seq,covers[0] if covers else sub,full=True)
            shown=covers[0].text() if covers else ""
            data[seq]=[act.text(),act.toolTip(),shown,shot]
            event("opis mišem",seq,shown)
            check("TIP-"+LANG+"-"+seq,"Prilagodi","Opis mišem za "+seq,"Vidljiv odgovarajući opis bez tehničkog prefiksa",
                  data[seq],(shown==act.toolTip() and not shown.strip().startswith("Tooltip ")) if shown else "BLOCKED",
                  kind="GUI jezik",proof=shot)
        key(sub,K.Key_Escape)
        if top.isVisible():key(top,K.Key_Escape)
    dump("logovi/"+CASE+"_tekst.json",data)
    progress(10,"Opisi u podmenijima "+LANG)
if __name__=="__main__":start(scenario)
