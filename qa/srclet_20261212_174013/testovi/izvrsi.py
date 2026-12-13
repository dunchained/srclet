"""Izvrši zadati test u novoj potrošnoj kopiji radnog stanja."""
import argparse
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess as sp
import sys
import time
from contextlib import nullcontext

from okvir import (OUT, ROOT, SCRIPTS, TEMP, check, dump, isolated, make_copy,
                   matrix, output_dirs, progress, read, screen)

def execute(name, script, *, lang="ba", size="1920x1080", scale="1", timeout=300, gui=True,
            offline=False, app=None, keep=False, params=(), fixture=None, prepare=None,cold=False):
    assert re.fullmatch(r"[\w-]+",name)
    output_dirs()
    app = app or make_copy(name)
    assert (app / "projects").is_dir() and app.is_relative_to(TEMP) and not app.is_relative_to(ROOT)
    env = isolated(app)
    env.update(QA_CASE=name,QA_LANG=lang,QT_SCALE_FACTOR=str(scale),QA_SIZE=size,
               PATH=str(Path(sys.executable).parent)+":"+env["PATH"],VIRTUAL_ENV=sys.prefix)
    if fixture:
        shutil.copytree(OUT / fixture,app / "projects/project_test")
    if cold:
        settings=app/"srclet/settings/settings.json"
        dump(settings,{**read(settings),"language":lang})
    if prepare:
        prepare(app,env)
    file = OUT / f"logovi/{name}.log"
    for f in [file, OUT / f"provjere/{name}.jsonl",OUT / f"logovi/{name}_akcije.jsonl",
              OUT / f"logovi/{name}_prikaz.jsonl", OUT / f"logovi/{name}_lanac.jsonl",
              OUT / f"logovi/{name}_x11.jsonl", OUT / f"logovi/{name}_redovi.json"]:
        if f.is_file():
            history = OUT / "logovi/pokusaji"
            history.mkdir(exist_ok=True)
            f.rename(history / (str(time.time_ns())+"_"+f.name))
    with file.open("w",encoding="utf8") as log:
        with screen(env,size,log) if gui else nullcontext():
            if script=="unittest":
                command = ["python","-m","unittest","discover","-s","tests","-v"]
            else:
                command = [sys.executable, str(SCRIPTS / script), *params]
                if (os.getenv("QA_PRATI")=="1" and hasattr(sys,"monitoring") and
                    script not in {"kalk.py","naslovi.py","pokretac.py","video_lokalno.py","katalog_kvar.py","prekid.py"}):
                    command.insert(1,str(SCRIPTS/"prati.py"))
            if offline and script=="video_lokalno.py":
                command = ["unshare","--user","--map-current-user","--net","--keep-caps","sh","-c",
                           'ip link set lo up && exec "$@"',"video",*command]
            elif offline:
                command = ["unshare","--user","--map-current-user","--net",*command]
            print("Naredba",command,"Jezik",lang,"Mjerilo",scale,"Ekran",size,file=log,flush=True)
            t = time.monotonic()
            inherited=(int(os.environ["QA_LOCK_FD"]),) if "QA_LOCK_FD" in os.environ else ()
            process = sp.Popen(command, env=env, cwd=app, stdout=log, stderr=sp.STDOUT,
                               start_new_session=True,pass_fds=inherited)
            try:
                code = process.wait(timeout=timeout)
            except sp.TimeoutExpired:
                os.killpg(process.pid,signal.SIGKILL)
                process.wait()
                code = 124
            elapsed = round(time.monotonic()-t,3)
            print(f"\nIzlaz {code}, {elapsed} s",file=log,flush=True)
    body = file.read_text(encoding="utf8",errors="replace")
    report = dict(test=name, izlaz=code, sekunde=elapsed, neovisan_profil=True,
                  ekran=size if gui else None, skala=scale if gui else None, bez_mreze=offline)
    if script=="unittest":
        result = re.search(r"Ran (\d+) tests?",body)
        extra = {k: int((re.search(k+r"=(\d+)",body) or (None,0))[1]) for k in ("errors","failures","skipped")}
        report.update(broj=int(result[1]) if result else None, **extra)
        check("UT-"+name,"Postojeći testovi","python -m unittest discover -s tests -v",
              "Svi testovi uspješni",str(report),code==0 and bool(result),
              data=fixture or "Prazan projects/",kind="unittest",proof=file,scenario=name,group=name)
    elif code:
        check("PROC-"+name,"QA proces","Završetak scenarija","Izlazni kod 0",
              f"Prekid {code} poslije {elapsed} s, pogledati log","BLOCKED",kind="Proces",
              proof=file,scenario=name,group=name)
    dump(f"logovi/{name}_proces.json",report)
    matrix()
    print(name, "exit",code,"s",elapsed, flush=True)
    if code:
        print(body[-1750:])
    if not keep:
        shutil.rmtree(app.parent)
    return code

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("script")
    parser.add_argument("--lang",default="ba")
    parser.add_argument("--size",default="1920x1080")
    parser.add_argument("--scale",default="1")
    parser.add_argument("--timeout",type=int,default=300)
    parser.add_argument("--offline",action="store_true")
    parser.add_argument("--no-gui",action="store_false",dest="gui")
    parser.add_argument("--fixture")
    parser.add_argument("--cold",action="store_true")
    parser.add_argument("--params",nargs="*",default=[])
    sys.exit(execute(**vars(parser.parse_args())))
