"""Enter u stvarnom fokusu X11 dok potvrdu prekriva spisak. Samo namjenski izmišljeni projekat."""
from slojevi import *
import shutil

def test(tag,action,want,actual,valid,shot):
    check((("I3-HD-" if "1080" in CASE else "I3-") if CASE.startswith("i3_") else ("POT-HD-" if "768" in CASE else "POT-"))+LANG+"-"+tag,"Brisanje projekta",action,want,actual,valid,kind="GUI X11",proof=shot,
          data="podaci/kontrola/hidro.csv")

def procedure(main):
    assert os.environ["DISPLAY"]!=":0"
    print("Prikaz",os.environ["DISPLAY"],CASE,flush=True)
    folder=APP/"projects"
    assert not list(folder.iterdir())
    name="QA Brisanje 729 č"
    description="Ovo je opis samo za provjeru brisanja"
    w=new(name,{"project_description":description})
    preview(w,OUT/"podaci/kontrola/hidro.csv")
    click(w.save_close)
    p=folder/name
    assert p.is_dir() and read(p/"data.json")["project_description"]==description
    shutil.copytree(p,OUT/"projekti"/CASE/name,dirs_exist_ok=True)
    menu("Ctrl+O")
    op=visible("OpenProjectWindow")
    assert op.project_list.count()==1
    scroll_item(op.project_list,op.project_list.item(0))
    shot=snap("izabrano",op,full=True)
    point=op.buttonDeleteProject.mapToGlobal(op.buttonDeleteProject.rect().center())
    def physical():
        event("X11 dugme",point.x(),point.y())
        x("mousemove",point.x(),point.y(),"click",1)
    def confirm(box):
        wait(box.isActiveWindow,"Fokus na potvrdi X11",5)
        shot=snap("stvarno",box,full=True,settle=280)
        own=snap("sadrzaj",box)
        r=box.frameGeometry()
        other=op.frameGeometry()
        raw=subprocess.check_output(["xprop","-root","_NET_CLIENT_LIST_STACKING"],text=True)
        order=[int(xid,16) for xid in re.findall(r"0x[0-9a-f]+",raw)]
        top=order.index(int(box.winId()))>order.index(int(op.winId()))
        covered=not top and other.contains(r)
        text=box.windowTitle()+" · "+box.text()+" · "+box.informativeText()
        active=int(x("getactivewindow"))==int(box.winId())
        yes=box.button(QMessageBox.StandardButton.Ok)
        data=[text,coords(r),coords(other),active,yes.isDefault(),covered,raw.strip()]
        test("identitet","Otvori potvrdu brisanja mišem","Potvrda jednoznačno navodi projekat "+name,
             text,name in text,own)
        assert active and p.is_dir() and folder.parent==APP
        print("Prije Enter",data,flush=True)
        event("X11 Enter",int(box.winId()))
        x("key","Return")
        QTest.qWait(385)
        deleted=not p.is_dir()
        test("enter","Stvarni Enter bez ciljanja prozora dok se traži potvrda",
             "Zaklonjena potvrda ne smije brisati projekat pritiskom na Enter",
             data+["obrisano",deleted],not(covered and deleted),shot)
        if box.isVisible():
            x("key","Escape")
            QTest.qWait(150)
        return deleted
    gone=modal(physical,confirm,QMessageBox,timeout=12)
    QTest.qWait(180)
    view=snap("poslije",op,full=True)
    label=op.label_project_description.text()
    test("disk","Stanje nakon tipke Enter","Broj stavki jednak broju mapa na disku",
        [op.project_list.count(),list(d.name for d in folder.iterdir())],op.project_list.count()==int(p.is_dir()),view)
    if gone:
        test("opis","Obrisan posljednji projekat","Opis prethodne stavke uklonjen",
             [op.project_list.count(),label],not label,view)
    click(op.buttonCancel)
    menu("Ctrl+O")
    op=visible("OpenProjectWindow")
    test("ponovo","Ponovno otvaranje liste nakon Enter","Stvarni projekti, očišćen opis",
        [op.project_list.count(),op.label_project_description.text()],op.project_list.count()==int(p.is_dir()) and
        not op.label_project_description.text(),snap("ponovo",op))
    click(op.buttonCancel)
    progress(10,"Enter i fokus na stvarnom X ekranu "+LANG)
if __name__=="__main__":start(procedure)
