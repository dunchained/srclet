"""Dodatna kontrola vremena upisa vlastite metode. Ne mijenja stanje osnovnog kruga."""
from collections import Counter
from pathlib import Path
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

from paket import BASE, LANGS, now, tools


def run(source, parent):
    source = source.resolve()
    dest = (parent or source / "qa").resolve()
    if not (source / "srclet.py").is_file() or (
        dest.is_relative_to(source) and not dest.is_relative_to((source / "qa").resolve())
    ):
        raise ValueError("Neodgovarajuća izvorna ili izlazna putanja")
    dest.mkdir(exist_ok=True, parents=True)
    out = dest / time.strftime("srclet_%Y%m%d_%H%M%S_qaet")
    out.mkdir(mode=0o700)
    (out / "logovi").mkdir()
    (out / "podaci/vlastite").mkdir(parents=True)
    ulaz = Path("podaci/vlastite/unos.csv")
    shutil.copyfile(BASE / ulaz, out / ulaz)
    print("IZLAZ", out, flush=True)
    status = {"izbor": "brza serija QAET", "početak": now(), "obrađeno": {}, "završen": False}

    def upisi():
        (out / "logovi/paket.json").write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf8")

    upisi()
    with tempfile.TemporaryDirectory(prefix="srclet-paket-", dir=os.environ.get("QA_TMPDIR", "/var/tmp")) as d:
        with (out / "logovi/alati.log").open("w") as log:
            tools(Path(d), log)
        env = dict(os.environ, QA_OUT=str(out), QA_SOURCE=str(source), QA_TEMP=d,
                   OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        for var in ("QA_LOCK_FD", "PYTHONPATH", "PYTHONHOME", "QA_CASE", "QA_PRATI"):
            env.pop(var, None)
        for l in LANGS:
            grupa = "vlastite_" + l
            args = [sys.executable, "-B", str(BASE / "testovi/izvrsi.py"), grupa, "brzi_qaet.py",
                    "--lang", l, "--offline", "--cold", "--timeout", "260"]
            proc = subprocess.run(args, cwd=out, env=env)
            status["obrađeno"][grupa] = {"kraj": now(), "izlaz": proc.returncode, "gotov": proc.returncode == 0}
            upisi()
    with (out / "MATRICA_TESTOVA.csv").open(encoding="utf-8-sig", newline="") as f:
        redovi = list(csv.DictReader(f))
    status["preostalo"] = [k for k, v in status["obrađeno"].items() if not v["gotov"]]
    status["ishodi"] = dict(Counter(r["Status"] for r in redovi))
    status["kraj"] = now()
    status["završen"] = not status["preostalo"] and set(r["ID"] for r in redovi) == {"DUP-vlastite_" + l for l in LANGS}
    upisi()
    print(status)
    return int(not status["završen"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--source", type=Path, default=BASE.parents[1])
    sys.exit(run(**vars(parser.parse_args())))
