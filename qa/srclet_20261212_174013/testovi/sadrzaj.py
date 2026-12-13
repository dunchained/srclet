"""Mjeri prostor za stvarni sadržaj odvojeno od minimalne geometrije dugmadi."""
from velicina import *

def scenario(main):
    def view(w,alias,obj):
        bring(w)
        wait(lambda:w.windowHandle().isExposed(),"prikaz")
        full=w.isMaximized()
        if full:
            assert title(w)
            wait(lambda:not w.isMaximized(),"vraćen prozor")
        xid=int(w.winId())
        x("xdotool","windowmove",xid,2,24)
        x("xdotool","windowsize",xid,92,82)
        for mode in ("minimum","veliko"):
            if mode=="veliko":
                assert title(w)
                wait(w.isMaximized,"maksimizirano")
            QTest.qWait(500)
            potential=[]
            if alias=="izbor":
                row=obj.visualItemRect(obj.topLevelItem(0))
                height=obj.viewport().height()
                need=row.height()
                potential=[coords(row),geometry(obj.viewport()),obj.topLevelItemCount()]
                expect="Stane najmanje jedan cijeli red ponuđenih grupa ili metoda"
            else:
                height=obj.height()
                need=obj.fontMetrics().height()
                potential=[js(obj,"[document.readyState,window.innerHeight,document.documentElement.scrollHeight]"),geometry(obj)]
                expect="Prostor WebEnginea najmanje visine jedne linije teksta"
            result=[coords(xframe(w,alias+"-"+mode)),height,need,potential]
            shot=snap(alias+"-"+mode,w,full=True)
            check("SAD-"+LANG+"-"+alias+"-"+mode,type(w).__name__,"Sadržaj · "+mode,expect,result,
                height>=need>0,kind="X11 prostor za sadržaj",proof=shot,data="1366×768 · 100 %")
    menu("F1")
    w=visible("ManualWindow")
    wait(lambda:w.ready and js(w.page,"document.readyState==='complete'"),"učitano uputstvo",14)
    view(w,"uputstvo",w.page)
    bring(w)
    x("xdotool","key","alt+F4")
    wait(lambda:not w.isVisible(),"zatvaranje uputstva")
    bring(main)
    menu("Ctrl+T")
    c=visible("MethodCatalog")
    def formula(f):
        wait(lambda:f.ready and js(f.web,"field.value.length>0"),"formula",18)
        view(f,"formula",f.web)
        push(f,"Cancel")
    modal(lambda:push(c,"Edit formula…"),formula,FormulaEditor,timeout=40)
    push(c,"Close")
    p=project("QA Visina",APP/"examples/methods/workflow.csv")
    view(p,"izbor",p.central_widget.tree)
    close_project(p)
    progress(10,"Provjera visine stvarnog prikaza "+LANG)
if __name__=="__main__":start(scenario)
