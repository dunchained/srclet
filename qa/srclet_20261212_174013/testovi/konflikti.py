"""Neslaganje liste i diska, odbijanje upisa, više otvaranja istog projekta."""
from gui import *
import gui,shutil
from okvir import progress
def result(tag,area,action,expect,got,ok,proof):
    check("SUK-"+LANG+"-"+tag,area,action,expect,got,ok,kind="GUI stanje",
          proof=proof,data="podaci/kontrola/hidro.csv")
def same(main):
    base=APP/"projects/QA Dva"
    first=project(base.name,OUT/"podaci/kontrola/hidro.csv")
    p=first.central_widget
    method(p,"q24")
    bring(main)
    menu("Ctrl+O")
    op=visible("OpenProjectWindow")
    scroll_item(op.project_list,op.project_list.item(0))
    click(op.buttonOpenProject)
    second=next((w for w in gui.app.topLevelWidgets() if type(w).__name__=="ProjectWindow" and w!=first and w.isVisible()),None)
    if not second:
        result("isti","Dva prozora","Ponovno otvaranje istog projekta","Zaštita od neslaganja","Samo jedan prikaz",True,snap("jedan",first))
        return
    def change(d):
        cell(d.table,0,d.headers.index("Deficit"),"241.92")
        push(d,"Save data")
    modal(lambda:click(second.central_widget.data_button),change)
    before=read(base/"inputs.json")["rows"][0]["Deficit"]
    snap("drugi-izmjena",second)
    bring(first)
    available=p.save.isEnabled()
    record=None
    msg=p.message.text()
    shot=snap("prvi-plan",first)
    if available and not msg:
        panel=calculate(first)
        record=panel.result["rows"][0]
        shot=snap("prvi-rezultat",first)
    result("isti","Dva prozora","U drugom prozoru promijeni manjak 24,192 u 241,92 pa potvrdi prvi plan",
           "1 L/s/ha, poništen stari plan ili upozorenje",
           [before,available,msg,record],before==241.92 and (not available or bool(msg) or abs(record["value"]-1)<1e-10),shot)
    bring(second)
    method(second.central_widget,"q24")
    second_panel=calculate(second)
    r=second_panel.result["rows"][0]
    result("drugi","Dva prozora","Proračun u drugom prozoru","1 L/s/ha",r,
           abs(r["value"]-1)<1e-10,snap("drugi-rezultat",second))
    close_project(second)
    close_project(first)
    shutil.copytree(base,OUT/"projekti"/CASE,dirs_exist_ok=True)

def permission(main):
    forbidden=APP/"samo-citanje"
    forbidden.mkdir(mode=0o500)
    assert not os.access(forbidden,os.W_OK)
    try:
        for manual in (False,True):
            mode="rucno" if manual else "uvoz"
            w=new("QA zabrana "+mode,folder=forbidden)
            if manual:
                def data(d):
                    select(d.field,"Deficit")
                    push(d,"Add column")
                    for i,v in enumerate(("2025","1","34")):cell(d.table,0,i,v)
                    snap("unos-odbijen",d)
                    push(d,"Save data")
                modal(lambda:push(w,"Enter data manually"),data)
            else:
                preview(w,OUT/"podaci/kontrola/hidro.csv")
                click(w.save_close)
            text=w.error.text()
            shot=snap("zabrana-"+mode,w)
            result(mode+"-zabrana","Novi projekat","Upis u zabranjeni folder · "+mode,
                   "Greška, obrazac i prazan folder",[text,w.isVisible(),list(forbidden.iterdir())],
                   w.isVisible() and bool(text) and not list(forbidden.iterdir()),shot)
            click(w.back)
            fill(w.folder,str(APP/"projects"))
            click(w.next)
            if manual:
                def replay(d):
                    values=[d.table.item(0,j).text() if d.table.item(0,j) else "" for j in range(d.table.columnCount())]
                    proof=snap("oporavak-rucno",d)
                    key(d,K.Key_Escape)
                    return values,proof
                actual,proof=modal(lambda:push(w,"Enter data manually"),replay)
                result("rucno-povratak","Ručni unos","Ispravka foldera nakon neuspjelog upisa","Očuvan ručni unos",
                      actual,actual==["2025","1","34"],proof)
                push(w,"Cancel")
            else:
                proof=snap("oporavak-uvoz",w)
                click(w.save_close)
                result("uvoz-povratak","Uvoz","Ponovi upis nakon ispravke foldera","Sačuvan projekat s podacima",
                    w.error.text(),(APP/"projects/QA zabrana uvoz/data.xlsx").exists(),proof)
    finally:forbidden.chmod(0o700)
    x=APP/"projects/Samo test"
    p=project(x.name,OUT/"podaci/kontrola/hidro.csv")
    close_project(p)
    menu("Ctrl+O")
    op=visible("OpenProjectWindow")
    def chosen():
        return next((op.project_list.item(i) for i in range(op.project_list.count()) if op.project_list.item(i).text()==x.name),None)
    scroll_item(op.project_list,chosen())
    assert x.parent==APP/"projects"
    # Zabrani brisanje bez promjene vlasništva. Potvrda se klikne direktno kroz Qt zbog zaklonjenog prozora.
    x.chmod(0o500)
    try:
        assert not os.access(x,os.W_OK)
        def yes(d):
            snap("potvrda-brisanja",d)
            click(d.button(QMessageBox.StandardButton.Ok))
        modal(lambda:click(op.buttonDeleteProject),yes,QMessageBox)
        shot=snap("poslije-brisanja",op)
        a=[(x/"data.json").exists(),chosen() is not None,op.label_project_description.text()]
        result("brisanje","Brisanje","Potvrdi brisanje zaštićene kopije u QTest","Prikaz odgovara disku, postoji upozorenje",
               a,(not a[0] and not a[1]) or (a[0] and a[1] and bool(a[2])),shot)
    finally:
        if x.exists():x.chmod(0o700)
    click(op.buttonCancel)
    menu("Ctrl+O")
    op=visible("OpenProjectWindow")
    items=[op.project_list.item(i).text() for i in range(op.project_list.count())]
    result("lista","Postojeći projekat","Ponovo otvori listu poslije greške brisanja","Lista prema disku",items,
           (x.name in items)==(x/"data.json").exists(),snap("obnovljena-lista",op))
    click(op.buttonCancel)
def scenario(main):
    same(main)
    bring(main)
    permission(main)
    progress(10,"Konflikti istog projekta, ograničenja upisa "+LANG)
if __name__=="__main__":start(scenario)
