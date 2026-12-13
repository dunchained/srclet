"""Pregled popunjenih oznaka bez mijenjanja veličine kolona, uključujući koeficijente iza trećeg reda."""
from unos import *
from okvir import progress,write_table
from PyQt6.QtCore import QEvent
def scenario(main):
    c=catalog("Ctrl+T",main)
    rows=[]
    for i,m in enumerate(c.items):
        if not m.get("parameters"):continue
        scroll_item(c.list,c.list.item(i))
        tab(c.tabs,1)
        t=c.params.table
        assert t.rowCount()==len(m["parameters"]) and c.fields["symbol"].text()==m["symbol"]
        for j in range(t.rowCount()):
            el=t.item(j,0)
            t.scrollToItem(el)
            QTest.qWait(65)
            item=el.text()
            assert item in m["parameters"]
            rect=t.visualItemRect(el)
            txt=t.fontMetrics()
            width=txt.horizontalAdvance(item)
            enough=width<=rect.width()-6
            clue=el.toolTip()
            cut=txt.elidedText(item,t.textElideMode(),max(0,rect.width()-6))
            if not enough:
                QTest.mouseMove(t.viewport(),rect.center())
                QTest.qWait(825)
            code=m["id"]+"-"+item
            position=t.viewport().mapToGlobal(rect.topLeft())
            path=snap(code,c,full=True)
            hint=QApplication.activePopupWidget()
            visible_tip=[v.text() for v in gui.app.topLevelWidgets() if isinstance(v,QLabel) and v.isVisible()]
            observed=[width,rect.width(),cut,clue,visible_tip]
            good=enough or clue==item or item in visible_tip
            check("STU-"+LANG+"-"+code,"Katalog metoda","Oznaka koeficijenta "+m["id"]+" · "+item,
               "Puna oznaka u ćeliji ili u savjetu pri prelasku mišem",observed,good,
               kind="GUI ćelija koeficijenta",proof=path,data=m["id"])
            rows.append([LANG,m["id"],item,width,rect.width(),cut,clue,good,position.x(),position.y(),rect.height(),path])
    push(c,"Close")
    write_table("inventar/stupci_"+LANG+".csv",["Jezik","Metoda","Oznaka","Tekst px","Ćelija px","Procjena","Savjet","Stane ili postoji savjet","x","y","Visina","Snimak"],rows)
    progress(10,"Širine ćelija s oznakama koeficijenata "+LANG)
if __name__=="__main__":start(scenario)
