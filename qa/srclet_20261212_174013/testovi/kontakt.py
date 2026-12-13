"""Kontaktne kopije iz već snimljenih PNG za uporedni vizuelni pregled. Originali ostaju sačuvani."""
import argparse, json, subprocess
from okvir import *
def contact(group,states,cols=3,width=435,height=290,whole=False,output=None):
    views={row['naziv']:row for row in [json.loads(x) for x in load("logovi/"+group+"_prikaz.jsonl").splitlines()]}
    pieces=[]
    for state in states.split(","):
        row=views[state]
        frame=row["okvir"]
        if not whole and min(frame[2:])<40 and (OUT/"logovi"/(group+"_x11.jsonl")).exists():
            frame=next(json.loads(v)["logicki"] for v in load("logovi/"+group+"_x11.jsonl").splitlines()[::-1] if json.loads(v)["stanje"]==state)
        x,y,w,h=[round(v*row["skala"]) for v in frame]
        fw,fh=[round(v*row["skala"]) for v in row["ekran"][2:]]
        left=max(x-3,0)
        top=max(y-3,0)
        right=min(x+w+3,fw)
        bottom=min(y+h+3,fh)
        cut=[] if whole or state in ("glavni","brisanje") or not group.startswith("ekran_") else [
           "-crop",f"{right-left}x{bottom-top}+{left}+{top}","+repage"]
        pieces+=["(", str(OUT/row["slika"]),*cut,"-set","label",state,")"]
    dest=output or TEMP/"kontakt.jpg"
    subprocess.run(["magick","montage","-font","DejaVu-Sans","-pointsize","14",*pieces,
          "-background","#e4e7ed","-tile",str(cols)+"x","-geometry",f"{width}x{height}+3+3","-quality","93",str(dest)],check=True)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("group")
    p.add_argument("states")
    p.add_argument("cols",type=int)
    p.add_argument("width",type=int)
    p.add_argument("height",type=int)
    p.add_argument("--whole",action="store_true")
    contact(**vars(p.parse_args()))
