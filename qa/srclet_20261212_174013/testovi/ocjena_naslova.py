"""Uporedi dokaz očitane ćelije i sačuvane slike u izvornom QA krugu."""
from pathlib import Path

from naslovi import OUT, QImage, headers_on_screen, read, rel, sha, write_table


def verify():
    assert OUT.name == "srclet_20261212_174013"
    assert not (OUT / "logovi/paket.json").exists()
    old = OUT / "logovi/pokusaji/naslovi_prvi"
    rows = []
    for lang in ("ba", "en", "fr"):
        name = "naslovi_" + lang + "_zaglavlja.json"
        first = read(old / lang / name)
        after = read("logovi/" + name)
        assert len(first) == len(after) == 28
        for a, b in zip(first, after, strict=True):
            mid = a[0]
            assert a == b and a[6], (a, b)
            original = Path("snimci/naslovi_prvi_" + lang) / (mid + ".png")
            new = Path(b[5])
            present = []
            for file in (original, new):
                photo = QImage(str(OUT / file))
                assert not photo.isNull(), str(file)
                present.append(headers_on_screen(photo))
            assert present[1], (lang, mid)
            rows.append(["LOH-" + lang + "-" + mid, mid, lang, a[3], b[3], *present, original,
                         sha(OUT / original), new, sha(OUT / new)])
    write_table("inventar/obnova_naslova.csv",
                ["ID", "Metoda", "Jezik", "Prvo čitanje ćelije", "Ponovljeno čitanje ćelije",
                 "Prvi snimak ima tabelu", "Ponovljeni snimak ima tabelu", "Prvi snimak",
                 "Prvi SHA256", "Ponovljeni snimak", "Ponovljeni SHA256"], rows)
    print("Snimci s tabelom", sum(r[5] for r in rows), sum(r[6] for r in rows), "od", len(rows))


if __name__ == "__main__":
    verify()
