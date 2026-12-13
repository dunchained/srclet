"""Stari prozor nakon uklanjanja projekta i ponovne upotrebe putanje, isključivo na sintetičkim podacima."""
from okvir import *
import resource
NAME="QA Isti naziv"
FIRST="podaci/kontrola/hidro.csv"
SECOND="podaci/ucestalost/pet.csv"
OLD="QA stanica A"
NEW="QA stanica B"
def drive(main,mode):
    import gui as u
    from slojevi import x
    dest=OUT/"projekti"/CASE
    folder=APP/"projects"/NAME
    assert APP.is_relative_to(TEMP) and not folder.exists()
    def note(tag,label,want,actual,ok,shot):
        check("IME-"+LANG+"-"+tag,"Brisanje otvorenog projekta",label,want,actual,ok,proof=shot,kind="GUI stanje",
              data=FIRST+" → "+SECOND)
    p=u.project(NAME,OUT/FIRST,{"weather_station":OLD})
    page=p.central_widget
    u.method(page,"q24")
    shutil.copytree(folder,dest/"A",dirs_exist_ok=True)
    u.snap("plan",p)
    u.bring(main)
    u.menu("Ctrl+O")
    op=u.visible("OpenProjectWindow")
    assert op.project_list.count()==1 and op.project_list.item(0).text()==NAME
    u.scroll_item(op.project_list,op.project_list.item(0))
    def clear(box):
        u.wait(box.isActiveWindow,"potvrda")
        u.snap("potvrda",box,full=True)
        x("key","Return")
        u.wait(lambda:not box.isVisible(),"završeno brisanje")
    u.modal(lambda:u.click(op.buttonDeleteProject),clear,u.QMessageBox)
    u.click(op.buttonCancel)
    u.bring(p)
    shot=u.snap("otvoren",p,full=True)
    state=[folder.exists(),p.isVisible(),page.save.isEnabled(),page.data_button.isEnabled()]
    dump("logovi/"+CASE+"_stanje.json",state)
    if mode=="uredi":
        if not folder.exists() and p.isVisible() and page.data_button.isEnabled():
            sys.excepthook=sys.__excepthook__
            u.click(page.data_button)
        return
    note("aktivan","Obriši projekat dok je otvoren s planom","Spriječeno brisanje ili onemogućene radnje nad nepostojećim podacima",
         state,state[0] or not state[1] or not(state[2] or state[3]),shot)
    if folder.exists() or not p.isVisible():return
    if page.save.isEnabled():
        u.click(page.save)
        note("prije","Upis nakon brisanja, prije izrade drugog projekta","Prijavljena greška bez stvaranja novih podataka",
             [folder.exists(),page.message.text()],not folder.exists() and bool(page.message.text()),u.snap("bez-mape",p))
    u.bring(main)
    w=u.new(NAME,{"weather_station":NEW})
    u.preview(w,OUT/SECOND)
    u.click(w.save_close)
    assert not w.isVisible() and read(folder/"data.json")["weather_station"]==NEW
    original=sha(folder/"data.xlsx")
    assert not list(folder.glob("results/*.json"))
    u.bring(p)
    if page.save.isEnabled():u.click(page.save)
    postings=list(folder.glob("results/*.json"))
    info=[]
    for child in postings:
        rec=read(child)
        info.append([rec["station"],rec["input_period"],len(rec["rows"]),rec["rows"][0]["value"]])
    note("upis","Novi projekat B nazvan kao upravo obrisani A. Ponovo potvrdi stari plan",
        "Nema zapisa iz A u novom projektu B",info,not postings,u.snap("u-drugu-stanicu",p,full=True))
    u.close_project(p)
    u.bring(main)
    current=u.open_project(NAME)
    panel=current.calculations
    u.tab(current.tabs,1)
    name=panel.meta["weather_station"]
    status=[name,len(panel.base_rows),panel.history.count(),panel.table.rowCount(),panel.status.text()]
    note("ponovo","Ponovo otvori B i Sačuvane rezultate","QA stanica B, pet mjeseci, bez historije stanice A",
         status,name==NEW and len(panel.base_rows)==5 and panel.history.count()==0 and sha(folder/"data.xlsx")==original,
         u.snap("B",current))
    u.tab(current.tabs,0)
    page=current.central_widget
    u.method(page,"q24")
    now=u.calculate(current)
    got=[r["value"] for r in now.result["rows"]]
    note("novo","Proračun u novom prozoru B","Pet avgusta s D/267,84",got,
        len(got)==5 and all(abs(value-10*i/267.84)<1e-10 for i,value in enumerate(got,1)),u.snap("novi-plan",current))
    u.close_project(current)
    shutil.copytree(folder,dest/"B",dirs_exist_ok=True)

def run(mode):
    verify()
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    assert APP.is_relative_to(TEMP) and Path.home()==APP.parent/"profil"
    log="logovi/"+CASE+"_proces.log"
    with (OUT/log).open("w") as stream:
        proc=sp.run([sys.executable,"-B",__file__,mode,"unutra"],timeout=140,stdout=stream,stderr=sp.STDOUT)
    text=load(log)
    condition=read("logovi/"+CASE+"_stanje.json")
    if mode=="uredi":
        assert proc.returncode==0 or ("FileNotFoundError" in text and "data_editor.py" in text),text[-1500:]
        check("IME-"+LANG+"-uredi","Brisanje otvorenog projekta","Obriši iz Ctrl+O, zatim Uredi podatke projekta u prvom prozoru",
              "Odbijanje bez pada i povratak na glavni prozor",[condition,proc.returncode,text.splitlines()[-1:]],
              proc.returncode==0,proof=log,kind="GUI izolovani proces",data=FIRST)
    else:assert proc.returncode==0,text[-1350:]
    progress(10,"Brisanje otvorenog projekta "+mode+" "+LANG)
if __name__=="__main__":
    if len(sys.argv)>2:
        import gui
        gui.start(lambda main:drive(main,sys.argv[1]))
    else:run(sys.argv[1])
