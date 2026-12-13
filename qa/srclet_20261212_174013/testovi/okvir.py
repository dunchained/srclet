"""Zajednički dnevnik i izolacija za lokalnu provjeru SRCLET."""
import csv
import hashlib
import json
import os
import platform
import shutil
import signal
import subprocess as sp
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("QA_SOURCE", SCRIPTS.parents[2])).resolve()
OUT = Path(os.environ.get("QA_OUT", SCRIPTS.parent)).resolve()
TEMP = Path(os.environ["QA_TEMP"]).resolve() if "QA_TEMP" in os.environ else None
APP = Path.cwd()
CASE = os.getenv("QA_CASE", "priprema")
LANG = os.getenv("QA_LANG", "—")
COLUMNS = ["ID", "Prozor ili metoda", "Radnja", "Jezik", "Scenarij", "Podaci",
           "Očekivano", "Stvarno", "Status", "Vrsta provjere", "Dokaz"]
DIRS = ["logovi", "podaci", "testovi", "reference", "snimci", "izvozi",
        "projekti", "inventar", "provjere"]
COPY = ("srclet.py", "srclet", "methods", "parameters", "examples", "mortys",
        "plambas", "variables", "widgets", "windows", "tests", "requirements.txt",
        "run.sh", "run.bat", "video_url.txt", "README.md", "AGENTS.md", "tools")
def output_dirs():
    for folder in DIRS:
        (OUT / folder).mkdir(exist_ok=True, parents=True)

def dump(path, data):
    path = OUT / path
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_suffix(path.suffix + ".new")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf8")
    tmp.replace(path)
    return path

def load(path):
    return (OUT / path).read_text(encoding="utf-8-sig")

def read(path):
    return json.loads(load(path))

def write_table(path, headers, rows):
    path = OUT / path
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)

def csvdata(path):
    with (OUT / path).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def rel(path):
    return str(Path(path).relative_to(OUT)) if Path(path).is_absolute() else str(path)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def line(path, record):
    with (OUT / path).open("a", encoding="utf8") as f:
        f.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")

def check(ident, area, action, expect, actual, ok, *, lang=None, kind="GUI", data="—",
          scenario=None, proof=None, group=None):
    status = ok if isinstance(ok, str) else "PASS" if ok else "FAIL"
    assert status in ("PASS", "FAIL", "BLOCKED", "NOT RUN", "N/A")
    row = [ident, area, action, lang or LANG, scenario or CASE, data,
           expect, actual, status, kind, rel(proof or f"logovi/{CASE}.log")]
    line(f"provjere/{group or CASE}.jsonl", row)
    print(status, ident, str(actual)[:300], flush=True)
    return status == "PASS"

def matrix():
    import fcntl
    with (OUT / "logovi/matrica.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _matrix()

def _matrix():
    entries = {}
    for p in sorted((OUT / "provjere").glob("*.jsonl")):
        for record in p.read_text(encoding="utf8").splitlines():
            row = json.loads(record)
            if len(row) != len(COLUMNS):
                raise ValueError(p)
            entries[row[0]] = row
    tmp=OUT/"logovi/matrica.tmp"
    write_table(tmp, COLUMNS, sorted(entries.values()))
    tmp.replace(OUT/"MATRICA_TESTOVA.csv")
    return entries

def progress(phase, what):
    line("logovi/napredak.jsonl", [datetime.now().astimezone().isoformat(timespec="seconds"), phase, what])
    matrix()

def capture(*args):
    p = sp.run(args, cwd=ROOT, text=True, stdout=sp.PIPE, stderr=sp.STDOUT)
    return p.stdout.strip()

def fingerprint():
    """Ne objavljuje nazive niti sadržaj privatnih projekata."""
    result = {}
    for child in sorted(ROOT.iterdir()):
        if child.name in {".git", "qa", ".venv", ".venv-win", ".ruff_cache", "__pycache__"}:
            continue
        items = sorted(child.rglob("*")) if child.is_dir() else [child]
        records = []
        for p in items:
            if "__pycache__" in p.parts or not p.is_file():
                continue
            records.append((str(p.relative_to(ROOT)), sha(p), p.stat().st_mode, p.stat().st_mtime_ns))
        result[child.name] = {"count": len(records), "sha256": hashlib.sha256(
            json.dumps(records, ensure_ascii=False).encode()).hexdigest()}
    if not (ROOT / ".git").exists():
        return {"content":result,"head":"Nezavisna kopija bez .git","branch":"—","status_outside_qa":"—","diff":"—","staged":"—"}
    return {"content": result, "head": capture("git", "rev-parse", "HEAD"),
            "branch": capture("git", "branch", "--show-current"),
            "status_outside_qa": capture("git", "status", "--short", "--branch", "--", ".", ":(exclude)qa"),
            "diff": capture("git", "diff", "--stat"), "staged": capture("git", "diff", "--cached", "--stat")}

def make_copy(name):
    assert TEMP and TEMP.is_dir() and not TEMP.is_relative_to(ROOT)
    target = Path(tempfile.mkdtemp(prefix=name + "_", dir=TEMP))
    app = target / "srclet"
    app.mkdir()
    prof = target / "profil"
    prof.mkdir(mode=0o700)
    (app / "projects").mkdir()
    verified = 0
    for item in COPY:
        base = ROOT / item
        for src in sorted(base.rglob("*")) if base.is_dir() else [base]:
            if src.is_symlink():
                raise ValueError(f"Veza u izvoru {src}")
            if not src.is_file() or "__pycache__" in src.parts or src.suffix in (".pyc", ".pyo"):
                continue
            dest = app / src.relative_to(ROOT)
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(src, dest)
            assert not src.samefile(dest) and sha(src) == sha(dest) and dest.stat().st_nlink == 1
            verified += 1
    assert not list((app / "projects").iterdir())
    line("logovi/kopije.jsonl", {"grupa":name, "kopija":target.name, "fajlovi":verified,
                               "prazni_projekti": True, "odvojeni_inode": True, "profil":prof.name})
    return app

def isolated(app):
    profile = app.parent / "profil"
    env = {k:os.environ[k] for k in ("LANG","LC_ALL","TZ","USER","LOGNAME","PATH") if k in os.environ}
    for var, sub in [("HOME","."),("XDG_RUNTIME_DIR","runtime"),("XDG_CACHE_HOME","cache"),
                     ("XDG_CONFIG_HOME","config"),("XDG_DATA_HOME","data"),("TMPDIR","tmp")]:
        d = profile / sub
        d.mkdir(exist_ok=True,mode=0o700)
        env[var] = str(d)
    env.update(QA_TEMP=str(TEMP), QA_OUT=str(OUT), QA_SOURCE=str(ROOT), PYTHONNOUSERSITE="1",
               PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1", PYTHONPATH=str(app),
               QT_QPA_PLATFORM="xcb", QTWEBENGINE_CHROMIUM_FLAGS="--disable-gpu",
               QT_OPENGL="software", LIBGL_ALWAYS_SOFTWARE="1", OPENBLAS_NUM_THREADS="1",
               OMP_NUM_THREADS="1", PYTHONHASHSEED="0", PIP_DISABLE_PIP_VERSION_CHECK="1")
    prefix = TEMP / "usr"
    if (prefix / "bin").is_dir():
        env.update(PATH=f"{prefix}/bin:" + env["PATH"], LD_LIBRARY_PATH=str(prefix / "lib64"),
                   XDG_DATA_DIRS=f"{prefix}/share:/usr/local/share:/usr/share",
                   XDG_CONFIG_DIRS=f"{TEMP}/etc/xdg:/etc/xdg")
    return env

def stop(p):
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(3)
        except sp.TimeoutExpired:
            p.kill()
            p.wait()

@contextmanager
def screen(env, size, log):
    """Zaseban X server, bez LAN i bez pristupa radnoj površini korisnika."""
    rfd,wfd = os.pipe()
    x = wm = None
    try:
        x = sp.Popen(["Xvfb","-displayfd",str(wfd),"-screen","0",size+"x24",
                      "-nolisten","tcp","-dpi","96","-noreset"], env=env, pass_fds=(wfd,),
                     stdout=log,stderr=log)
        os.close(wfd)
        import select
        if not select.select([rfd],[],[],10)[0]:
            raise TimeoutError("Xvfb")
        number = os.read(rfd,32).strip().decode()
        if not number.isnumeric():
            raise RuntimeError("Xvfb nije pokrenut")
        env["DISPLAY"] = ":"+number
        if env.get("QA_CASE","").startswith("i3_"):
            assert env["DISPLAY"]!=":0"
            path=Path(env["HOME"])/"i3.qa.conf"
            path.write_text("# i3 config file (v4)\nfont pango:DejaVu Sans 10\nbindsym Mod1+Return nop\n",encoding="utf-8")
            wm=sp.Popen(["i3","-c",str(path)],env=env,stdout=log,stderr=log)
            for _ in range(200):
                if wm.poll() is not None:raise RuntimeError("i3")
                if b"window id" in sp.check_output(["xprop","-root","_NET_SUPPORTING_WM_CHECK"],env=env):break
                time.sleep(.025)
        elif shutil.which("openbox", path=env["PATH"]):
            wm = sp.Popen(["openbox","--sm-disable"],env=env,stdout=log,stderr=log)
            for _ in range(50):
                if b"window id" in sp.check_output(["xprop","-root","_NET_SUPPORTING_WM_CHECK"],env=env):
                    break
                time.sleep(.02)
        sp.run(["xrandr","--current"],env=env,stdout=log,stderr=log,check=True)
        yield
    finally:
        os.close(rfd)
        stop(wm)
        stop(x)

def verify():
    from plambas import monthly_data
    from mortys import language_morty
    assert APP != ROOT and APP.is_relative_to(TEMP)
    assert monthly_data.ROOT == APP and monthly_data.PROJECTS == APP / "projects"
    assert language_morty.SETTINGS == APP / "srclet/settings/settings.json"
    assert Path.home() == APP.parent / "profil"
    files = {}
    for name, mod in list(sys.modules.items()):
        if name.split(".")[0] in ("srclet","mortys","windows","plambas","widgets","variables"):
            if getattr(mod,"__file__",None):
                path = Path(mod.__file__).resolve()
                assert path.is_relative_to(APP), path
                files[name] = str(path.relative_to(APP))
    dump(f"logovi/{CASE}_moduli.json", {"cwd":APP.name, "profil":"../profil", "moduli":files,
         "katalozi":"./methods, ./parameters", "projekti":"./projects", "postavke":"./srclet/settings/settings.json"})
    return files

def baseline():
    output_dirs()
    if not (OUT / "logovi/prije.json").exists():
        dump("logovi/prije.json", fingerprint())
    env = {"sistem": platform.platform(), "python": sys.version,
           "os": Path("/etc/os-release").read_text(), "ekran":capture("xrandr", "--current"),
           "okolina": {k: os.environ.get(k) for k in ("LANG","LC_ALL","XDG_SESSION_TYPE","QT_SCALE_FACTOR","QT_AUTO_SCREEN_SCALE_FACTOR")},
           "libreoffice":capture("rpm","-q","libreoffice-core") if shutil.which("rpm") else None,
           "paketi":capture(sys.executable,"-B","-m","pip","freeze"),
           "git":capture("git","--version")}
    dump("logovi/okruzenje.json",env)
    check("ISO-01","Radno stablo","Snimljeno početno stanje","Stanje i sažeci prije pokretanja",
          read("logovi/prije.json")["head"],True,kind="Integritet",proof="logovi/prije.json")
    app = make_copy("isolation")
    check("ISO-02","Radna kopija","Provjera nevezanih datoteka","Isti sadržaj, drugi inode, prazni projekti",
          "Provjerena kopija i odvojen profil",True,kind="Integritet",proof="logovi/kopije.jsonl")
    progress(1, "Izolacija i početni sažeci spremni")
    print(app)

if __name__=="__main__":
    baseline()
