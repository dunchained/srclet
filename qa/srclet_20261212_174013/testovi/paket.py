"""Ulazni program. Svaki novi krug piše u novi direktorij. Vidi PONOVI.md."""
import argparse
import fcntl
import hashlib
import json
import os
import shutil
import subprocess as sp
import sys
import tempfile
import time
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from itertools import product
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]
PY=sys.executable
LANGS=("ba","en","fr")
def tasks():
    groups=[]
    def add(*items):
        groups.append(dict(items))
    def core(key,*args,seconds=650):
        return key,([PY,"-B","testovi/"+args[0]+".py",*args[1:]],seconds)
    def ref(key):
        script="import sys,runpy;sys.path.insert(0,'reference');runpy.run_path('reference/"+key+".py',run_name='__main__')"
        return "ref_"+key,([PY,"-I","-B","-c",script],1200)
    def gui(case,script="",lang="ba",params=(),cold=True,offline=True,size="1920x1080",timeout=480,scale="1",window=True,fixture=False):
        args=[case,"unittest" if script=="unittest" else (script or case)+".py","--lang",lang,
              "--timeout",str(timeout),"--size",size,"--scale",scale]
        if offline:args.append("--offline")
        if cold:args.append("--cold")
        if not window:args.append("--no-gui")
        if fixture:args.extend(["--fixture","podaci/projekt_legacy"])
        if params:args.extend(["--params",*params])
        return core(case,"izvrsi",*args,seconds=timeout+100)
    def tri(prefix,script="",*params,**kw):
        add(*(gui(prefix+"_"+l,script or prefix,l,params,**kw) for l in LANGS))
    def local(key):
        add(core(key,key,seconds=1800))
    def ut(name,fixture):
        add(gui(name,"unittest","en",cold=False,fixture=fixture))
    local("okvir")
    add(gui("inventar",lang="en",cold=False))
    ut("pocetak",False)
    add(gui("pokretac",lang="en",cold=False,offline=False,timeout=525))
    add(*(core("tok_"+l,"serija",l) for l in LANGS))
    local("generator")
    ut("sinteticni",True)
    add(gui("formati","uvoz",params=("valid",),cold=False))
    tri("lose","uvoz","invalid",cold=False)
    tri("komande","prozori")
    for k in ("wizard","delete","manual"):tri(k,"projekat",k)
    for k in ("odabir","katalog","primjeri","pomoc"):tri(k)
    for size,scale in product(("1920x1080","1366x768","1280x720"),("1","1.25","1.5")):
        tri("ekran_"+size.split("x")[0]+"_"+str(round(float(scale)*100)),"prikaz",size=size,scale=scale)
    tri("slojevi",size="1366x768")
    tri("brojevi","uzivo","numbers")
    tri("uzivo","uzivo","live")
    add(gui("jezik"))
    local("oznake")
    add(*(core("vlastite_"+l,"serija",l,"vlastite",seconds=1050) for l in LANGS))
    tri("editor")
    tri("math_lose","matematika","negativne")
    for k in ("param","method","step","dependency"):tri("neispravno_"+k,"odbijanja",k)
    tri("sudar")
    tri("raspodjele",timeout=780)
    for k in ("plan","racun"):add(ref(k))
    add(gui("racun","izmjeri",window=False,cold=False,timeout=1200))
    tri("repovi")
    local("ocjena")
    for k in ("lanci","izrazi"):
        add(ref(k))
        add(gui(k,window=False,cold=False,timeout=1200))
        if k=="lanci":local("provjeri_lance")
    add(ref("vlastite"))
    local("posebne")
    tri("jedinice")
    tri("parovi",timeout=3600)
    local("provjeri_parove")
    tri("dopune")
    local("historija")
    tri("nastavak")
    local("izvoz")
    add(gui("kalk",size="2160x1200",timeout=750,cold=False))
    local("trag")
    tri("odrediste")
    for s in ("ostecen","upis"):tri("kvar_"+s,"kvar",s)
    tri("prekid")
    for n in ("ciklusi","stoljece"):add(gui(n,"stres",params=(n,),timeout=800))
    add(ref("dodatak"))
    local("dodatak")
    tri("katalozi")
    if (BASE/"testovi/dodatne_grupe.py").is_file():
        from dodatne_grupe import dodatne
        dodatne(add,gui,tri,local,ref,core)
    local("prevodi")
    local("kontaktni_listovi")
    ut("kraj_sinteticni",True)
    ut("kraj",False)
    for module in ("pokrivenost","provjera"):
        if (BASE/"testovi"/(module+".py")).is_file():local(module)
    return groups

def tools(temp,log):
    if all(shutil.which(n) for n in ("Xvfb","openbox","xdotool")):return
    local=os.environ.get("QA_RPM")
    if local:
        for p in Path(local).glob("*.x86_64.rpm"):
            if p.name.startswith(("openbox-","libxdo-","xdotool-","xorg-x11-server-Xvfb-")):
                shutil.copy2(p,temp/p.name)
    else:
        sp.run(["dnf","--repo=fedora","--repo=updates","download","--arch=x86_64",
                "--destdir="+str(temp),"xorg-x11-server-Xvfb","openbox","openbox-libs","xdotool","libxdo"],
               cwd=temp,check=True,stdout=log,stderr=sp.STDOUT,timeout=240)
    for rpm in sorted(temp.glob("*.x86_64.rpm")):
        sp.run(["rpmkeys","--checksig",rpm],check=True,stdout=log,stderr=sp.STDOUT)
        with sp.Popen(["rpm2cpio",rpm],stdout=sp.PIPE) as s:
            sp.run(["cpio","-idm","--no-absolute-filenames","--quiet"],cwd=temp,
                   check=True,stdin=s.stdout,stderr=log)
            if s.wait():raise RuntimeError(rpm)
    assert all((temp/"usr/bin"/x).is_file() for x in ("Xvfb","openbox","xdotool"))

def copy_files(base,out):
    for folder,extensions in (("testovi",{".py",".mjs",".txt",".json"}),("reference",{".py",".md",".txt"})):
        d=out/folder
        d.mkdir(exist_ok=True)
        for p in (base/folder).iterdir():
            if p.suffix in extensions or p.name=="tolerancije.json":
                shutil.copy2(p,d/p.name)
    for p in (base/"podaci").rglob("*.xlsx"):
        dest=out/p.relative_to(base)
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():shutil.copy2(p,dest)
    from prenosivost import reference
    reference(base,out)
    if (base/"PONOVI.md").is_file():shutil.copy2(base/"PONOVI.md",out/"PONOVI.md")

def archive(out,key):
    """Privremeni pokušaj s istim imenom ne smije ostaviti stare identifikatore."""
    alternate=key.replace("primjeri_","metode_")
    if key.startswith("ekran_"):alternate=key
    extra=[key,alternate,key+"_nastavak"]
    for name in set(extra):
        for folder in ("projekti","izvozi","snimci"):
            path=out/folder/name
            if path.exists():
                dest=out/"logovi/pokusaji"/(str(time.time_ns())+"_"+folder+"_"+name)
                dest.parent.mkdir(exist_ok=True)
                path.rename(dest)
    if key=="generator":
        db=out/"provjere/priprema.jsonl"
        if db.exists():db.write_text("".join(r+"\n" for r in db.read_text().splitlines() if not json.loads(r)[0].startswith("GEN-")))
def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")
def encode(k):
    return hashlib.sha256(json.dumps(k,sort_keys=True).encode()).hexdigest()

def dovrsi_zapise(okvir,out,steps,configured,pending):
    """Postavi isti skup dokaza za kontrolni program i konačni popis."""
    after=okvir.fingerprint()
    okvir.dump("logovi/poslije.json",after)
    if (out/"logovi/prije.json").exists():
        ok=after==okvir.read("logovi/prije.json")
        (out/"provjere/integritet.jsonl").unlink(missing_ok=True)
        okvir.check("ISO-04","Radno stablo","Završno poređenje","Identično početnom stanju",ok,ok,kind="Integritet",proof="logovi/poslije.json",group="integritet")
    for key in pending:
        p=out/"provjere"/("blokada_"+key+".jsonl")
        p.unlink(missing_ok=True)
        okvir.check("PAKET-"+key,"Izvršenje","Dovršavanje","Izvršen test",steps[key],"BLOCKED",kind="Proces",
                   group="blokada_"+key,proof="logovi/paket/"+key+".log")
    for key in configured:
        if key not in pending:(out/"provjere"/("blokada_"+key+".jsonl")).unlink(missing_ok=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["sve","jedan","nastavi","popis"])
    parser.add_argument("name",nargs="?")
    parser.add_argument("--source",type=Path,default=BASE.parents[1])
    parser.add_argument("--parent",type=Path)
    parser.add_argument("--do",dest="until")
    parser.add_argument("--paralelno",type=int,choices=(1,2,3),default=3)
    a=parser.parse_args()
    plan=tasks()
    cases={n:cmd for stage in plan for n,cmd in stage.items()}
    if a.mode=="popis":
        print("\n".join(cases))
        return 0
    src=a.source.resolve()
    if not (src/"srclet.py").is_file():parser.error("Nije nađen srclet.py")
    if a.mode=="jedan" and a.name not in cases and a.name not in {"dopunske","sadrzaj","dopuna_poruka","potvrde","ime","poruke"}:parser.error("Naziv grupe mora postojati u popisu")
    if a.until and a.until not in cases:parser.error("Neispravna grupa za --do")
    if a.mode=="nastavi":
        if not a.name:parser.error("Potreban je put do novog direktorija")
        out=Path(a.name).resolve()
        if not (out/"logovi/paket.json").is_file() or out==BASE:parser.error("Nije direktorij za nastavak ovog programa")
    else:
        parent=(a.parent or src/"qa").resolve()
        if (parent.is_relative_to(src) and not parent.is_relative_to((src/"qa").resolve())):
            parser.error("Izlaz u projektu mora biti pod qa/")
        parent.mkdir(parents=True,exist_ok=True)
        suffix=datetime.now().strftime("srclet_%Y%m%d_%H%M%S")
        out=parent/suffix
        try:out.mkdir(mode=0o700)
        except FileExistsError:
            out=parent/(suffix+"_"+str(time.time_ns())[-6:])
            out.mkdir(mode=0o700)
        (out/"logovi").mkdir()
        copy_files(BASE,out)
    os.environ.update(QA_SOURCE=str(src),QA_OUT=str(out),PYTHONDONTWRITEBYTECODE="1")
    import okvir
    print("IZLAZ",out,flush=True)
    lock=(out/"logovi/paket.lock").open("a")
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if a.mode=="nastavi":
        config=okvir.read("logovi/paket.json")
        if config["izvor"]!=encode(okvir.fingerprint()["content"]):parser.error("Sadržaj izvora se promijenio. Pokreni novi krug.")
        if config["završen"]:
            print("Ovaj krug je završen. Za novi krug koristi sve.")
            return 0
        copy_files(BASE,out)
    else:
        config={"početak":now(),"izvor":encode(okvir.fingerprint()["content"]),"završen":False,
                "izbor":a.name if a.mode=="jedan" else "sve","obrađeno":{}}
        okvir.dump("logovi/paket.json",config)
    choice=config["izbor"]
    if choice!="sve":
        need={choice,"okvir"}
        if choice not in {"okvir","inventar","pokretac","pocetak","kraj"} and not choice.startswith(("tok_","komande_")):
            need.update(["inventar","generator"])
        if choice in {"dopuna_poruka","provjeri_rang"}:need.update({"grane","ref_pozicije","provjeri_rang",*("dijagnostika_"+l for l in LANGS)})
        if choice in {"potvrde","odluke"}:need.update(k for k in cases if k=="odluke" or k.startswith(("potvrde_","i3_potvrde_")))
        if choice=="poruke":need.update(k for k in cases if k.startswith("skrivene_poruke_"))
        if choice=="ime":need.update(k for k in cases if k.startswith("ime_"))
        if choice=="sadrzaj":need.update(k for k in cases if k.startswith(("sadrzaj_","stupci_")))
        if choice=="dopunske":
            need.update(k for k in cases if k.startswith(("velicina_","obrasci_","zastita_brisanja_","rubovi_","prenos_")))
        if choice in {"racun","lanci","izrazi"}:need.update(["ref_plan","ref_"+choice])
        if choice.startswith("ref_") and choice!="ref_plan":need.add("ref_plan")
        if choice=="domet" or choice.startswith("granice_"):need.update(["ref_plan","domet"])
        if choice.startswith("naslovi_"):need.add("primjeri_"+choice[-2:])
        if choice in {"dopune_ba","dopune_en","dopune_fr","jedinice_ba","jedinice_en","jedinice_fr"}:
            need.update(["ref_plan","ref_lanci"])
        if choice in {"oznake","kalk","ocjena","provjeri_lance","provjeri_parove","posebne","historija","izvoz","trag","dodatak","dodatni_lanci","detalji","pregled_svih","prevodi","kontaktni_listovi","pokrivenost","provjera"}:
            need=set(list(cases)[:list(cases).index(choice)+1])
        plan=[{k:v for k,v in stage.items() if k in need} for stage in plan]
    logdir=out/"logovi/paket"
    logdir.mkdir(exist_ok=True)
    steps=config["obrađeno"]
    # Prekinuti GUI proces može završiti posljednji korak nakon pada roditelja.
    # Sačuvaj oba pokušaja i ponovi cijelu grupu ako se ključevi preklapaju.
    for lang in LANGS:
        key="parovi_"+lang
        log=out/"logovi"/(key+"_lanac.jsonl")
        if not steps.get(key,{}).get("gotov"):continue
        try:
            pairs=[json.loads(r) for r in log.read_text(encoding="utf-8").splitlines()]
            damaged=len({tuple(row[1:3]) for row in pairs})!=len(pairs) or any(
               not (out/"projekti"/key/row[3]/"results"/part[2]).is_file() for row in pairs for part in row[4])
        except (ValueError,IndexError,OSError):damaged=True
        if damaged:
            print("Preklapanje ili izostanak dokaza. Ponavljam grupu",key,flush=True)
            for k in (key,"provjeri_parove","historija","pregled_svih","pokrivenost","provjera"):steps.pop(k,None)
    if choice=="sve" and "prevodi" in steps and any(key not in steps for stage in plan[:next(i for i,stage in enumerate(plan) if "prevodi" in stage)] for key in stage):
        for key in ("prevodi","kraj_sinteticni","kraj","pokrivenost","provjera"):steps.pop(key,None)
    with tempfile.TemporaryDirectory(prefix="srclet-paket-",dir=os.environ.get("QA_TMPDIR","/var/tmp")) as temp:
        env=os.environ.copy()
        env.update(QA_TEMP=temp,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
        for var in ("PYTHONPATH","PYTHONHOME","QA_CASE","QA_LANG","QA_TEMP_OLD"):env.pop(var,None)
        with (logdir/"alati.log").open("a") as log:
            tools(Path(temp),log)
        writing=threading.Lock()
        def run(item):
            key,(cmd,timeout)=item
            if key in steps and steps[key]["gotov"]:return
            for attempt in range(2):
                with (logdir/(key+".lock")).open("a") as handle:
                    # I potomak zadržava zaključavanje ako se prekine samo pokretač.
                    fcntl.flock(handle,fcntl.LOCK_EX)
                    if run_locked(key,cmd,timeout,handle.fileno()):break
        def run_locked(key,cmd,timeout,fd):
            start=time.monotonic()
            if key in steps or (logdir/(key+".log")).exists():archive(out,key)
            print(now(),key,flush=True)
            logpath=logdir/(key+".log")
            with logpath.open("a") as log:
                print(now()," ".join(cmd),file=log,flush=True)
                try:
                    result=sp.run(cmd,env={**env,"QA_LOCK_FD":str(fd)},pass_fds=(fd,),cwd=out,stdout=log,stderr=sp.STDOUT,timeout=timeout)
                    code=result.returncode
                except sp.TimeoutExpired:
                    code=124
                ready=(code==0)
                if key in {"pocetak","kraj","sinteticni","kraj_sinteticni"}:
                    p=out/"logovi"/(key+"_proces.json")
                    ready=p.is_file() and bool(okvir.read(p).get("broj")) and code in (0,1)
                record={"kraj":now(),"trajanje":round(time.monotonic()-start,3),"izlaz":code,"gotov":ready}
                with writing:
                    steps[key]=record
                    okvir.line("logovi/izvrsenje.jsonl",[key,record])
                    okvir.dump("logovi/paket.json",config)
                print(key,record,file=log)
            if not ready:print("Provjeriti proces",key,code,flush=True)
            return ready
        configured=[k for stage in plan for k in stage]
        with ThreadPoolExecutor(max_workers=a.paralelno) as pool:
            for stage in plan:
                if not stage:continue
                if "provjera" in stage:
                    # Zadnja grupa čita i ISO-04. Stari zapis o blokadi kontrolnog
                    # programa nije dokaz iz ponovljene, upravo započete provjere.
                    if stage is not plan[-1] or len(stage)!=1:
                        raise RuntimeError("Kontrola mora biti posljednja zasebna grupa")
                    pending=[k for k in configured if k!="provjera" and not steps.get(k,{}).get("gotov")]
                    dovrsi_zapise(okvir,out,steps,configured,pending)
                    steps.pop("provjera",None)
                list(pool.map(run,stage.items()))
                okvir.dump("logovi/paket.json",config)
                if a.until in stage:
                    print("Kontrolna tačka",a.until)
                    return 0
        from prenosivost import reference
        reference(BASE,out,choice!="sve")
        pending=[k for k in configured if not steps.get(k,{}).get("gotov")]
        config["završen"]=not pending
        config["kraj"]=now()
        config["preostalo"]=pending
        # Uključi i grešku same provjere ako je ostala nedovršena.
        dovrsi_zapise(okvir,out,steps,configured,pending)
        stats=Counter(row[8] for row in okvir.matrix().values())
        if not pending and "provjera" in configured:
            kontrola=okvir.read("logovi/provjera.json")
            if kontrola["zapisi_u_matrici"]!=dict(stats) or kontrola["testovi"]!=sum(stats.values()):
                raise RuntimeError("Sažetak i matrica se razlikuju. Ponoviti završnu provjeru.")
        config["ishodi"]=dict(stats)
        okvir.dump("logovi/paket.json",config)
        okvir.progress(10,f"Izvršeno {len(configured)-len(pending)}/{len(configured)} grupa. {stats}. Pregled slika i stručna ocjena su zasebni.")
        print("Grupe",len(configured),"Nedovršeno",pending,"Statusi",stats,flush=True)
        return int(bool(pending))

if __name__=="__main__":sys.exit(main())
