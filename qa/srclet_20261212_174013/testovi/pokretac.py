"""Doslovni pokretač u novoj kopiji. Drugi prolaz u zasebnom mrežnom prostoru bez mreže."""
import os
import shutil
import signal
import subprocess as sp
import time
from pathlib import Path
from okvir import APP, CASE, OUT, check, dump, progress

assert (APP.parent/"profil").resolve()==Path.home() and not (APP/".git").exists()
assert os.environ["DISPLAY"]!=":0"
guard=Path.home()/"bin"
guard.mkdir()
block=guard/"sudo"
block.write_text('#!/bin/sh\necho "Sistemska instalacija blokirana u QA" >&2\nexit 126\n')
block.chmod(0o700)
os.environ["PATH"]=str(guard)+":/usr/bin:/bin:"+os.environ["PATH"]
os.environ.pop("VIRTUAL_ENV",None)
os.environ.pop("PYTHONPATH",None)
results={}
def launcher(name,offline):
    log=OUT/"logovi"/(name+".log")
    shot=OUT/"snimci"/(name+".png")
    prefix=["unshare","--user","--map-current-user","--net"] if offline else []
    with log.open("w") as f:
        if offline:
            sp.run(prefix+["cat","/proc/net/dev"],stdout=f,stderr=f,check=True)
        start=time.monotonic()
        p=sp.Popen(prefix+["./run.sh"],stdout=f,stderr=sp.STDOUT, start_new_session=True)
        wid=None
        try:
            while p.poll() is None and time.monotonic()-start < (50 if offline else 300):
                q=sp.run(["xdotool","search","--onlyvisible","--name","^SRCLET$"],capture_output=True,text=True)
                if q.returncode==0:
                    wid=q.stdout.splitlines()[-1]
                    break
                time.sleep(.12)
            elapsed=time.monotonic()-start
            if wid:
                time.sleep(.45)
                sp.run(["magick","import","-window","root",str(shot)],check=True)
                sp.run(["xdotool","windowactivate","--sync",wid,"key","ctrl+q"],timeout=5,check=True)
                p.wait(timeout=10)
        finally:
            if p.poll() is None:
                os.killpg(p.pid,signal.SIGTERM)
                p.wait(timeout=8)
        results[name]=dict(vidljiv=bool(wid),sekunde=elapsed,izlaz=p.returncode,
                           instalacija=not offline,bez_mreze=offline)
        check("START-"+name,"run.sh","Pokretanje, naslov prozora i Ctrl+Q","Vidljiv SRCLET i uredan izlaz",
              str(results[name]),bool(wid) and p.returncode==0,kind="Pokretač",proof=log)
    dump("logovi/trajanje_pokretaca.json",results)
    return bool(wid)
if launcher("prvo",False):
    launcher("ponovo",True)
else:
    check("START-ponovo","run.sh","Bez mreže","Pokretanje sa instaliranim paketima",
          "Zahtijeva uspješno prvo pokretanje","BLOCKED",kind="Pokretač")
check("START-windows","run.bat","Prvo i ponovno pokretanje","Windows 10/11",
      "Fedora 44, Windows nije dostupan. Pregledan run.bat.","BLOCKED",kind="Pokretač")
progress(2,"Provjeren pokretač")
