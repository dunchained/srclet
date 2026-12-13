"""Posebni procesi za brisanje bez prava pisanja. Dozvola se mijenja samo u potrošnoj kopiji."""
from okvir import *
import resource
def child(mode):
    import unos as u
    def drive(main):
        param=mode!="metoda"
        group="parameters" if param else "methods"
        c=u.catalog({"metoda":"Ctrl+T","osnovni":"Ctrl+B","koef":"Ctrl+R"}[mode],main)
        if param:
            u.parameter(c,"QASIG","QA Sigurnost","Samo ispitivanje brisanja",val="2" if mode=="koef" else None)
        else:
            u.begin(c,"others","QASIG","mm","QAizlaz","D+1")
        u.saved(c,"QASIG",group)
        u.search(c,"QASIG")
        path=u.files(group)["QASIG"][0]
        assert path.resolve().is_relative_to(APP/group) and path.is_file()
        dump("logovi/"+CASE+"_stanje.json",[str(path.relative_to(APP)),sha(path)])
        u.snap("odabir",c)
        path.parent.chmod(0o500)
        assert not os.access(path.parent,os.W_OK)
        sys.excepthook=sys.__excepthook__
        u.wipe(c,True,"potvrda")
        u.snap("poruka",c)
        dump("logovi/"+CASE+"_poruka.json",[c.status.text(),c.isVisible(),path.is_file()])
    u.start(drive)

def run(mode):
    verify()
    assert APP.is_relative_to(TEMP) and Path.home()==APP.parent/"profil"
    log="logovi/"+CASE+"_proces.log"
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    state=OUT/"logovi"/(CASE+"_stanje.json")
    proc=None
    try:
        with (OUT/log).open("w") as f:
            proc=sp.run([sys.executable,"-B",__file__,mode,"dijete"],timeout=55,stdout=f,stderr=sp.STDOUT)
    finally:
        if state.is_file():
            relative,expected=read(state)
            p=APP/relative
            assert p.resolve().is_relative_to(APP)
            p.parent.chmod(0o700)
    note=load(log)
    assert state.is_file() and (proc.returncode==0 or ("PermissionError" in note and "catalog.py" in note)),note[-1500:]
    same=p.exists() and sha(p)==expected
    dest=OUT/"projekti"/CASE
    dest.mkdir(exist_ok=True)
    if p.exists():shutil.copy2(p,dest/"QASIG.json")
    if proc.returncode==0:
        details=read("logovi/"+CASE+"_poruka.json")
    else:details=[note.splitlines()[-1],False,same]
    check("ZBR-"+LANG+"-"+mode,mode+" · zaštita brisanja","Nova oznaka QASIG, sačuvaj, chmod 500 na roditelju, potvrdi brisanje",
          "Prethodni fajl sačuvan, aplikacija ostaje otvorena s upozorenjem",
          [relative,proc.returncode,same,details],proc.returncode==0 and same and all(details),
          kind="GUI izolovani proces",data="projekti/"+CASE+"/QASIG.json",proof=log)
    progress(10,"Zaštita brisanja "+mode+" "+LANG)
if __name__=="__main__":
    (child if len(sys.argv)>2 else run)(sys.argv[1])
