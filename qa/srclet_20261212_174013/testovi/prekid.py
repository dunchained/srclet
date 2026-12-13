"""Stvaran prekid izdvojenog procesa nakon prvog atomskog preimenovanja u direktoriju rezultata."""
from okvir import *
NAME="QA Prekid"
DATA="podaci/trajanje/m24.csv"
DEST=APP/"projects"/NAME
STORE=DEST/"results"
def child(mode):
    import gui as g
    def scenario(main):
        if mode=="opravak":
            p=g.open_project(NAME)
            panel=p.calculations
            page=p.central_widget
            existing=list(STORE.glob("*.json"))
            names=[read(f)["method"]["id"] for f in existing]
            visible=[panel.history.count(),panel.status.text(),page.message.text()]
            g.tab(p.tabs,1)
            shot=g.snap("stanje-nakon-prekida",p)
            valid=all("rows" in read(f) and len(read(f)["rows"])==24 for f in existing)
            info={"sačuvani":names,"privremene":[f.name for f in STORE.glob("*") if f.suffix!=".json"],
                  "poruke":visible,"čitljivi":valid}
            dump(f"logovi/{CASE}_stanje.json",info)
            check("KILL-"+LANG+"-lanac","Prekid procesa","Pokreni ponovo nakon prekida usred četiri upisa",
                  "Bez djelimičnog lanca ili eksplicitna oznaka nepotpunog računa",info,
                  len(names) in (0,4) or bool(visible[1] or visible[2]),proof=shot,data=DATA,kind="Proces i GUI")
            g.tab(p.tabs,0)
        else:
            p=g.project(NAME,OUT/DATA)
            page=p.central_widget
        for mid in ("hs","thor_wb","q24","weibull_normal"):g.method(page,mid)
        if mode=="prekini":
            g.snap("prije-prekida",p)
            STORE.mkdir(exist_ok=True)
            (APP/"spreman").touch()
            g.wait(lambda:(APP/"prati").is_file(),"nadzor preimenovanja")
            g.click(page.save)
            raise RuntimeError("Nije zaustavljen na vrijeme")
        panel=g.calculate(p)
        count=panel.history.count()
        check("KILL-"+LANG+"-oporavak","Prekid procesa","Ponovno računanje od početka",
              "Četiri nova rezultata, postojeći čitljivi",[count,panel.result["method"]["id"],names],
              count==4+len(names) and valid and panel.result["method"]["id"]=="weibull_normal",
              proof=g.snap("oporavak",p),data=DATA,kind="Proces i GUI")
        g.close_project(p)
    g.start(scenario)
def parent():
    import ctypes,select,struct
    verify()
    libc=ctypes.CDLL(None,use_errno=True)
    proc=sp.Popen([sys.executable,__file__,"prekini"])
    fd=libc.inotify_init1(os.O_CLOEXEC)
    assert fd>=0
    try:
        deadline=time.monotonic()+60
        while not (APP/"spreman").is_file():
            if proc.poll() is not None or time.monotonic()>deadline:raise TimeoutError("Nije formiran lanac")
            time.sleep(.02)
        wd=libc.inotify_add_watch(fd,os.fsencode(STORE),0x80)
        assert wd>=0
        (APP/"prati").touch()
        assert select.select([fd],[],[],12)[0],"Nije zabilježen prvi upis"
        raw=os.read(fd,4096)
        proc.kill()
        exitcode=proc.wait(timeout=9)
        watch,mask,cookie,n=struct.unpack("iIII",raw[:16])
        filename=raw[16:16+n].split(b"\0")[0].decode()
        listed=[p.name for p in STORE.iterdir()]
        check("KILL-"+LANG+"-signal","Prekid procesa","Spoljni SIGKILL nakon IN_MOVED_TO u results",
           "Prvi rezultat je dobio ime, ugašen samo potrošni proces",[filename,exitcode,listed],
           filename.endswith(".json") and exitcode==-signal.SIGKILL and 1<=len(list(STORE.glob("*.json")))<4,
           data=DATA,kind="Proces")
    finally:
        os.close(fd)
        stop(proc)
    # Čuvamo neposredno zatečeno stanje prije novog pokretanja.
    target=OUT/"projekti"/CASE
    if target.exists():shutil.rmtree(target)
    shutil.copytree(DEST,target/"poslije-prekida")
    sp.run([sys.executable,__file__,"opravak"],check=True,timeout=90)
    shutil.copytree(DEST,target/"ponovljeno")
    progress(9,"Spoljni SIGKILL i novo pokretanje "+LANG)
if __name__=="__main__":
    child(sys.argv[1]) if sys.argv[1:] else parent()
