"""Kvar kataloga. Pokreće neizmijenjeni srclet.py u vlastitom procesu na izolovanom X serveru."""
from okvir import *
import resource
def x(*args):
    return sp.run(["xdotool",*map(str,args)],text=True,timeout=3,stdout=sp.PIPE,stderr=sp.DEVNULL).stdout.strip()
def run(profile):
    verify()
    assert APP.is_relative_to(TEMP) and Path.home()==APP.parent/"profil" and os.environ["DISPLAY"]!=":0"
    item,command={"metoda":(Path("methods/others/q24.json"),"ctrl+t"),
        "osnovni":(Path("parameters/basic/Deficit.json"),"ctrl+n"),
        "koef":(sorted(Path("parameters/changable").glob("*.json"))[0],"ctrl+r")}[profile]
    assert item.resolve().is_relative_to(APP)
    original=item.read_bytes()
    item.write_bytes(b'{"name":')
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    for step in ("kvar","oporavak"):
        if step=="oporavak":item.write_bytes(original)
        log="logovi/"+CASE+"_"+step+".log"
        with (OUT/log).open("w") as stderr:
            p=sp.Popen([sys.executable,"-B","srclet.py"],stdout=stderr,stderr=stderr)
            wid=None
            try:
                for i in range(120):
                    if p.poll() is not None:break
                    windows=x("search","--onlyvisible","--pid",p.pid,"--name","^SRCLET$")
                    if windows:
                        wid=windows.splitlines()[-1]
                        break
                    time.sleep(.1)
                if wid:
                    x("windowactivate","--sync",wid)
                    time.sleep(.2)
                    x("key",command)
                shown=None
                for n in range(45):
                    if p.poll() is not None:break
                    front=x("getactivewindow")
                    if front and front!=wid:
                        shown=x("getwindowname",front)
                        if shown:break
                    time.sleep(.12)
                if shown:
                    time.sleep(.22)
                    shot=OUT/"snimci"/(CASE+"-"+step+".png")
                    sp.run(["magick","import","-window","root",shot],timeout=5,check=True)
                code=p.poll()
                if code is None and wid:
                    x("key","Escape")
                    time.sleep(.15)
                    x("windowactivate",wid)
                    x("key","ctrl+q")
                    try:p.wait(timeout=4)
                    except sp.TimeoutExpired:pass
                note={"fajl":str(item),"radnja":command,"glavni":bool(wid),"drugi":shown,
                      "izlaz_prije_zatvaranja":code,"izlaz":p.poll(),"trag":load(log)[-420:]}
                # Upozorenje ili preskok sa objašnjenjem traže poseban pregled ako proces preživi.
                success=(code is None and bool(shown) and p.poll()==0) if step=="oporavak" else (
                         False if code is not None else "NOT RUN" if shown else "BLOCKED")
                check("OST-"+LANG+"-"+profile+"-"+step,"Katalog pri čitanju","Otvori "+command+" · "+step,
                      "Dijalog i uredan izlaz" if step=="oporavak" else "Prijava oštećenog fajla bez pada",
                      note,success,data=str(item)+" → "+('{"name":' if step=="kvar" else "original u kopiji"),
                      proof=log if step=="kvar" or not shown else shot,kind="GUI proces")
            finally:stop(p)
    progress(10,"Otvaranje prije i poslije vraćanja kataloga "+profile+" "+LANG)
if __name__=="__main__":run(sys.argv[1])
