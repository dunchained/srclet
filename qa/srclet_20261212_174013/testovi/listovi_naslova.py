"""Listovi dokaznih snimaka sa prvim redom tabele za završni vizuelni pregled."""
from okvir import OUT, rel, sha, write_table
from PyQt6.QtGui import QGuiApplication, QImage, QPainter, QFont, QColor
from PyQt6.QtCore import Qt
import sys


def make(lang):
    photos = sorted((OUT / ("snimci/naslovi_" + lang)).glob("*.png"))
    assert len(photos) == 28
    listing = []
    for section in range(2):
        batch = photos[14*section:14*(section+1)]
        width = 1420
        canvas = QImage(width, 14 * 96, QImage.Format.Format_RGB32)
        canvas.fill(QColor("#dbe6f2"))
        g = QPainter(canvas)
        g.setFont(QFont("DejaVu Sans", 9))
        name = "naslovi_" + lang + "_" + str(section+1)
        file = OUT / ("snimci/listovi/" + name + ".jpg")
        for index, p in enumerate(batch):
            image = QImage(str(p))
            assert (image.width(), image.height()) == (1920, 1080)
            g.drawText(4, index * 96 + 14, lang + " " + p.stem)
            part = image.copy(0, 105, 1920, 102)
            scaled = part.scaledToWidth(width, Qt.TransformationMode.SmoothTransformation)
            g.drawImage(0, index * 96 + 18, scaled)
            listing.append([name, rel(file), index+1, rel(p), sha(p)])
        g.end()
        assert canvas.save(str(file), "JPEG", 96)
    write_table("inventar/listovi_naslova_" + lang + ".csv",
                ["List", "Datoteka", "Polje", "PNG", "SHA256"], listing)


if __name__ == "__main__":
    qt = QGuiApplication(["QA", "-platform", "offscreen"])
    for language in sys.argv[1:] or ("ba", "en", "fr"):
        make(language)
