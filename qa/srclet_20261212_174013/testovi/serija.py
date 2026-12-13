"""Više procesa nad istom potrošnom kopijom. Zadržava se jedino sintetički projekt."""
import argparse
from pathlib import Path
import shutil
from okvir import OUT, TEMP, make_copy,progress
from izvrsi import execute

def cycle(name,lang,script,stages,offline=True,timeout=240):
    app=make_copy(name)
    code=0
    try:
        for i,stage in enumerate(stages):
            case=(name if i==0 else name+"_"+stage)
            code=execute(case,script,lang=lang,offline=offline,app=app,keep=True,params=[stage],timeout=timeout)
            if code:break
        if not code:
            dest=OUT/"projekti"/name
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(app/"projects",dest)
            if name.startswith("vlastite"):
                for folder in ("methods","parameters"):
                    shutil.copytree(app/folder,dest/("_"+folder))
    finally:
        shutil.rmtree(app.parent)
    return code

def tok(lang):
    code=cycle("tok_"+lang,lang,"tok.py",["prvi","nastavak"])
    if not code:progress(3,"Tok i ponovno pokretanje "+lang)
    return code

if __name__=="__main__":
    import sys
    lang=sys.argv[1]
    if len(sys.argv)>2:
        sys.exit(cycle(sys.argv[2]+"_"+lang,lang,sys.argv[2]+".py",sys.argv[3:] or ["prvi","nastavak"],timeout=480))
    sys.exit(tok(lang))
