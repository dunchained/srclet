"""Provjera strukture PNG slika i oznaka kraja JPEG-a. Ne daje ocjenu prikazanog sadržaja."""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct
import zlib


def provjeri(ime, b):
    if str(ime).lower().endswith(".jpg"):
        if not (b.startswith(b"\xff\xd8") and b.endswith(b"\xff\xd9")):
            raise ValueError(f"{ime} · oznake JPEG")
        return
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{ime} · potpis PNG")
    v = memoryview(b)
    j = 8
    kljucevi = Counter()
    while j < len(b):
        n, kind = struct.unpack_from(">I4s", b, j)
        crc = struct.unpack_from(">I", b, j+8+n)[0]
        if zlib.crc32(v[j+4:j+8+n]) != crc:
            raise ValueError(f"{ime} · CRC")
        if kind == b"IHDR":
            w, h = struct.unpack_from(">II", b, j+8)
            if w*h < 1 or j != 8:
                raise ValueError(f"{ime} · dimenzije ili zaglavlje")
        kljucevi[kind] += 1
        j += 12+n
    if (j != len(b) or kljucevi[b"IHDR"] != 1 or not kljucevi[b"IDAT"] or kljucevi[b"IEND"] != 1
            or b[-8:-4] != b"IEND"):
        raise ValueError(f"{ime} · struktura blokova")


def pregled(folder):
    if not folder.is_dir():
        raise ValueError(folder)
    ukupno = Counter()
    for p in folder.rglob("*"):
        if p.suffix.lower() not in (".png", ".jpg") or "pokusaji" in p.parts:
            continue
        provjeri(p, p.read_bytes())
        ukupno[p.suffix.lower()] += 1
    return ukupno


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("putanja", type=Path, nargs="+")
    grupe = {str(p): pregled(p) for p in cli.parse_args().putanja}
    print(json.dumps({"grupe": grupe, "ukupno": sum(grupe.values(), Counter())}, indent=2))
