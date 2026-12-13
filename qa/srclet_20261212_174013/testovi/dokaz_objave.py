"""Izdvojeni snimci za javno čitanje. Izvorna slika i kontrolni zbir ostaju u prvom krugu."""
from pathlib import Path


def za_objavu(base, path):
    f = Path(path)
    if f.is_absolute() or ".." in f.parts:
        return f
    additional = Path("izdanje") / "ponovljeno" / f
    return additional if (base / additional).is_file() else f
