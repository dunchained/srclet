"""Provjera testnog pokretača u zasebnoj kopiji. Signali se šalju isključivo procesu ove provjere."""
from okvir import *
import fcntl, argparse
def verify_resume(base):
    assert (base/"srclet.py").exists() and base.resolve()!=ROOT
    executable=[str(base/".venv/bin/python"),"-B","qa/"+OUT.name+"/testovi/paket.py"]
    dest=OUT/"ponavljanje"
    env={**os.environ,"QA_PRATI":"1","HOME":str(base.parent/"profil_cli")}
    details=OUT/"logovi/prekid_paketa.log"
    def announce(msg,*items):
        print(msg,*items,flush=True)
        line(details,[datetime.now().astimezone().isoformat(),msg,*items])
    p=sp.Popen(executable+["jedan","tok_ba","--parent",str(dest)],cwd=base,env=env,stdout=sp.PIPE,
                 stderr=sp.STDOUT,text=True)
    first=p.stdout.readline().strip()
    assert first.startswith("IZLAZ "),first
    out=Path(first[6:])
    assert out.is_relative_to(dest) and (out/"logovi").is_dir()
    announce("Izlaz",rel(out))
    t=time.monotonic()
    while p.poll() is None and not (out/"logovi/tok_ba_akcije.jsonl").exists():
        if time.monotonic()-t>90:raise TimeoutError("Nisu zabilježene akcije")
        time.sleep(.12)
    if p.poll() is not None:raise RuntimeError(p.stdout.read())
    p.terminate()
    code=p.wait(4)
    announce("Zaustavljen roditelj pokretača",code,p.stdout.read().splitlines())
    assert code==-signal.SIGTERM
    with (out/"logovi/paket/tok_ba.lock").open("a") as handle:
        try:
            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            announce("Aktivni potomak još drži zaključavanje",True)
        else:raise AssertionError("Nedostaje zaključavanje")
    r=sp.run(executable+["nastavi",str(out),"--paralelno","1"],cwd=base,env=env,text=True,
             stdout=sp.PIPE,stderr=sp.STDOUT,timeout=300)
    announce("Nastavak",r.returncode,r.stdout.splitlines())
    assert r.returncode==0
    from collections import Counter
    ids=Counter(json.loads(row)[0] for name in (out/"provjere").glob("*.jsonl") for row in load(name).splitlines())
    result=read(out/"logovi/paket.json")
    target=sorted(k for k in ids if k.startswith("TOK-"))
    assert all(v==1 for v in ids.values()) and len(target)==21 and result["završen"] and not result["preostalo"]
    assert len(list((out/"projekti/tok_ba").rglob("results/*.json")))==4
    assert all((out/r["Dokaz"]).is_file() for r in csvdata(out/"MATRICA_TESTOVA.csv"))
    announce("Ishod",result["ishodi"],"Jedinstvenih",len(ids),"Tok",len(target))
if __name__=="__main__":verify_resume(Path(sys.argv[1]))
