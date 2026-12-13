"""Prilagodi lokacije novih kopija opisa izvora. Potpuni i pojedinačni krug imaju različit popis proizvedenih datoteka."""
from pathlib import Path
import shutil,re
from urllib.parse import unquote
def reference(base,out,pojedinacni=False):
    folder=out/"reference"
    if not folder.exists():return
    name="README_izvor.txt"
    if not (folder/name).exists():shutil.copyfile(base/"reference"/name,folder/name)
    text=(base/"reference/IZVORI.md").read_text(encoding="utf-8")
    def adapt(m):
        label,target=m.group(1),unquote(m.group(2))
        if target.startswith(("https://","http://","#")) or (folder/target).exists():return m[0]
        if target.startswith("../../../docs/"):
            return label+" (izvor u "+target[9:]+" u repozitoriju)"
        if pojedinacni:return label+" (datoteka cijelog paketa, "+target+")"
        return m[0]
    copy=re.sub(r"\[([^\n\]]+)\]\(([^)\n]+)\)",adapt,text)
    (folder/"IZVORI.md").write_text(copy,encoding="utf-8")
