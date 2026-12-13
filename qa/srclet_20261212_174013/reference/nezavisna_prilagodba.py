"""Drugi način računanja nelinearnih prilagodbi. Standardna biblioteka, bez SciPy-ja.

Ulazi su samo plan i mjesečne serije. Postavke potiču iz ugovora u IZVORI.md.
Prvo izvesti ovaj program pa drugim programom čitati i usporediti izlaze.
"""
import csv
from decimal import Decimal as D, localcontext
from functools import lru_cache
import json
from pathlib import Path
import sys


BAZA = Path(__file__).resolve().parents[1]
B = ((1, 6), (-1, 30), (1, 42), (-1, 30), (5, 66), (-691, 2730), (7, 6),
     (-3617, 510), (43867, 798), (-174611, 330))
TWO_PI = D("6.28318530717958647692528676655900576839433879875021")
JEDAN, NULA = D(1), D(0)
PREC = 42
INVERZIJA = D("1e-29")
RASPOLOVLJAVANJA = 48


@lru_cache(maxsize=4096)
def konstante(a):
    # ln Gamma(1+a), psi(1+a). DLMF 5.5.1–2 i 5.11.1–2.
    z, proizvod, recip = a + 1, JEDAN, NULA
    while z < 64:
        proizvod *= z
        recip += 1 / z
        z += 1
    lg = (z - D("0.5")) * z.ln() - z + TWO_PI.ln() / 2 - proizvod.ln()
    psi = z.ln() - 1 / (2*z) - recip
    for i, (broj, nazivnik) in enumerate(B, 1):
        clan = D(broj) / (nazivnik * (2*i) * z**(2*i))
        psi -= clan
        lg += clan*z / (2*i - 1)
    return lg, psi


@lru_cache(maxsize=220000)
def gama(a, p):
    """Inverzija u log x. Drugi rezultat je d(log x)/d(log a) uz stalan p."""
    if not (0 < p < 1 and a > 0):
        raise ValueError((a, p))
    lg, psi = konstante(a)
    cilj = p.ln() + lg
    # Iz definicije integrala slijedi P(a,x) <= x^a / Gamma(1+a).
    t = cilj / a
    for _ in range(80):
        x = t.exp()
        # DLMF 8.7.1. S = 1 + x/(a+1) + x²/((a+1)(a+2)) + ...
        # ds je parcijalni izvod S po a pri istom x.
        s = clan = JEDAN
        ds = dclan = NULA
        for k in range(1, 1000):
            v = a + k
            clan *= x / v
            dclan = (dclan * x - clan) / v
            s += clan
            ds += dclan
            if v > 2*x and max(abs(clan), abs(dclan)) < s*D("1e-38"):
                break
        else:
            raise ArithmeticError(("red", a, p, t))
        # d log P / dt = a / S. Nema prelaska na float ni za donji rep.
        greska = a*t - x + s.ln() - cilj
        if abs(greska) < INVERZIJA:
            return x, (psi-t)*s - ds, abs(greska)
        t -= greska*s/a
    raise ArithmeticError(("inverzija", a, p))


@lru_cache(maxsize=220000)
def kvantil(vrsta, a, p):
    if vrsta == "gamma":
        return gama(a, p)
    if vrsta != "weibull":
        raise ValueError(vrsta)
    t = baza_weibull(p)/a
    x = t.exp()
    return x, -t, abs(a*x.ln()-baza_weibull(p))


@lru_cache(maxsize=1024)
def baza_weibull(p):
    return (-(1-p).ln()).ln()


def pozicija(ime, r, n):
    # Silazni rang, definicije D52 (30–35).
    i, broj = D(r), D(n)
    u, v = {"california": ("0", "0"), "hazen": ("0.5", "0"),
            "weibull_normal": ("0", "1"), "cunnane": ("0.4", "0.2"),
            "sevruk": ("0.44", "0.12"), "adamowski": ("0.26", "0.5")}[ime]
    return (i-D(u))/(broj+D(v))


@lru_cache(maxsize=1024)
def procijeni(vrsta, ime, uzorak):
    parovi = [(1-pozicija(ime, i, len(uzorak)), x) for i, x in enumerate(uzorak, 1)]
    parovi = [(p, x) for p, x in parovi if 0 < p < 1]
    if len(parovi) < 2 or len({x for _, x in parovi}) < 2:
        return None

    def tacka(a):
        # Istovremeni uslovi za skalu i oblik. Drugi uslov je derivacija SSE
        # po log a jer prvi garantuje ortogonalnost reziduala na jedinične kvantile.
        v = [(y, *kvantil(vrsta, a, p)) for p, y in parovi]
        skala = sum(y*q for y, q, _, _ in v) / sum(q*q for _, q, _, _ in v)
        nagib = 2*sum((skala*q-y)*skala*q*z for y, q, z, _ in v)
        sse = sum((skala*q-y)**2 for y, q, _, _ in v)
        return nagib, skala, sse, max(e for _, _, _, e in v), min(q for _, q, _, _ in v)

    # Od a=1, pravac određuje predznak derivacije. Vrijednosti iz programa
    # i prvog kontrolnog pristupa nisu dostupne za postavljanje intervala.
    lijevo = desno = JEDAN
    gl = gd = tacka(lijevo)[0]
    for _ in range(12):
        if gl <= 0 <= gd and lijevo != desno:
            break
        if gl >= 0:
            desno, gd = lijevo, gl
            lijevo /= 2
            gl = tacka(lijevo)[0]
        elif gd <= 0:
            lijevo, gl = desno, gd
            desno *= 2
            gd = tacka(desno)[0]
    else:
        raise ArithmeticError(("interval", vrsta, ime, uzorak, gl, gd))
    for _ in range(RASPOLOVLJAVANJA):
        sredina = (lijevo + desno)/2
        g = tacka(sredina)[0]
        if g < 0:
            lijevo, gl = sredina, g
        else:
            desno, gd = sredina, g
    a = (lijevo + desno)/2
    _, skala, sse, greska, minimum = tacka(a)
    okolni = [tacka(a*(1+x))[2] for x in (D("-1e-5"), D("1e-5"))]
    if not (gl <= 0 <= gd and min(okolni) > sse and skala > 0 and (desno-lijevo)/a < D("1e-14")):
        raise ArithmeticError(("minimum", vrsta, ime, a, gl, gd, sse, okolni))
    return {"oblik": a, "skala": skala, "RMSE": (sse/len(parovi)).sqrt(), "SSE": sse,
            "tačaka": len(parovi), "donji_oblik": lijevo, "gornji_oblik": desno,
            "donji_nagib": gl, "gornji_nagib": gd, "bliži_SSE": min(okolni),
            "najmanji_kvantil": minimum, "greška_inverzije": greska}


def primjer(r, podaci):
    mjesec, t = r["p"]["month"], r["p"]["years"]
    polje = r["field"]
    redovi = [x for x in podaci if x["Month"] == mjesec and x.get(polje) is not None]
    if len({x["Year"] for x in redovi}) != len(redovi):
        raise ValueError(r["id"])
    n = len(redovi)
    if not (2 <= t <= n and all(x[polje] >= 0 for x in redovi)):
        return None
    uzorak = tuple(sorted((D(x[polje]) for x in redovi if x[polje] > 0), reverse=True))
    if len(set(uzorak)) < 2:
        return None
    opt = procijeni(r["dist"], r["method"], uzorak)
    if opt is None:
        return None
    p = 1-D(n)/(len(uzorak)*t)
    iznos, greska = NULA, NULA
    if p > 0:
        q, _, greska = kvantil(r["dist"], opt["oblik"], p)
        iznos = q*opt["skala"]
    return {"ID": "NUM-"+r["id"], "Raspodjela": r["dist"], "Rangiranje": r["method"],
            "Mjesec": mjesec, "T": t, "N": n, "Pozitivnih": len(uzorak),
            "Vrijednost": iznos, **opt, "greška_kvantila": greska}


def provjeri_osnovu():
    # Za oblik 1 gama i Weibull svode se na eksponencijalnu.
    if abs(konstante(JEDAN)[0]) > D("1e-32"):
        raise ValueError("ln Gamma(2)")
    for p in map(D, ("0.001", "0.04", "0.5", "0.75", "0.99")):
        for vrsta in ["gamma", "weibull"]:
            q, _, _ = kvantil(vrsta, JEDAN, p)
            if abs(q + (1-p).ln()) > D("1e-25"):
                raise ValueError((p, q))
        # CDF za oblik 2 = 1 − exp(−x)(1+x).
        x = gama(D(2), p)[0]
        if abs(1-(-x).exp()*(1+x)-p) > D("1e-25"):
            raise ValueError((p, x))


def main(izlaz, oznake):
    with localcontext() as ctx:
        ctx.prec = PREC
        provjeri_osnovu()
        plan, serije = [json.loads((BAZA / ("podaci/" + f + ".json")).read_text(encoding="utf-8-sig"),
                                    parse_float=D) for f in ("slucajevi", "serije")]
        count = 0
        with izlaz.open("x", encoding="utf-8-sig", newline="") as f:
            for r in plan:
                if r["dist"] not in ("gamma", "weibull"):
                    continue
                if oznake and r["method"] not in oznake:
                    continue
                red = primjer(r, serije[r["data"]])
                if red is None:
                    continue
                if not count:
                    writer = csv.DictWriter(f, fieldnames=list(red))
                    writer.writeheader()
                writer.writerow(red)
                count += 1
                if count % 50 == 0:
                    f.flush()
                    print(count, r["id"], flush=True)
        print(count, procijeni.cache_info())


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
