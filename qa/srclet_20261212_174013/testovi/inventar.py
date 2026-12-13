"""Popis izvora, učitanih definicija i kontrola dostupnih iz glavnog menija."""
import ast
import csv
import json
import sys
from pathlib import Path
from gui import *
from okvir import write_table,progress
from plambas.monthly_results import project_methods
from plambas.monthly_data import catalog
from plambas.method_series import method_inputs

def static():
    paths = [Path("srclet.py")] + sorted(p for folder in ("windows","widgets","variables","mortys","plambas")
                                for p in Path(folder).rglob("*.py"))
    controls=[]
    graph=[]
    strings=[]
    imported={Path(m.__file__).resolve() for m in list(sys.modules.values()) if getattr(m,"__file__",None)}
    for p in paths:
        text=p.read_text(encoding="utf8")
        try:
            tree=ast.parse(text)
        except SyntaxError as error:
            graph.append([p,"neispravan Python",str(error),"",""])
            continue
        defined=[n.name for n in ast.walk(tree) if isinstance(n,ast.ClassDef)]
        loaded=p.resolve() in imported
        graph.append([p,"učitan" if loaded else "izvan glavnog toka"," / ".join(defined),
                      ", ".join(sorted(set(n.module or "" for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)))),
                      ", ".join(n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef))])
        if not loaded: continue
        for n in ast.walk(tree):
            if isinstance(n,ast.Call):
                call=ast.unparse(n.func)
                if call.split(".")[-1] in ("bind","bind_key","button","setShortcut","addAction","addMenu","addTab",
                            "addItem","setText","setToolTip","setWindowTitle","getOpenFileName","getExistingDirectory",
                            "getSaveFileName","question","warning","QAction","QPushButton","QCheckBox","QComboBox",
                            "QLineEdit","QLabel","QTableWidget","QTreeWidget","QListWidget","QTabWidget","QDialog",
                            "QSpinBox","QDoubleSpinBox","connect","setEnabled","setVisible","raise_"):
                    controls.append([p,n.lineno,call,ast.unparse(n)])
                if call in ("ValueError","tr","TypeError","KeyError","FileExistsError","SyntaxError","bind_key","bind"):
                    strings.append([p,n.lineno,call,ast.unparse(n)])
    write_table("inventar/izvori.csv",["Datoteka","Status pri pokretanju","Klase","Uvozi","Funkcije"],graph)
    write_table("inventar/kontrole_kod.csv",["Datoteka","Red","Poziv","Kod"],controls)
    write_table("inventar/poruke_kod.csv",["Datoteka","Red","Poziv","Poruka"],strings)

def inventory(main):
    static()
    menus=[]
    def listing(parent,path):
        for a in parent.actions():
            if a.isSeparator():continue
            here=path+[a.text()]
            menus.append([" → ".join(here),a.shortcut().toString(),a.toolTip(),a.isEnabled(),source(a)])
            if a.menu():listing(a.menu(),here)
    listing(main.menuBar(),[])
    write_table("inventar/meni.csv",["Putanja","Prečica","Opis","Aktivno","Ključ"],menus)
    check("ISO-03","Putanje","Moduli, profil i putanje","Kod iz kopije i profil u zasebnom folderu",
          f"{len(verify())} modula",True,kind="Integritet",proof=f"logovi/{CASE}_moduli.json")
    methods=project_methods()
    ids=[m["id"] for m in methods]
    disk={p:json.loads(p.read_text()) for p in sorted(Path("methods").glob("*/*.json"))}
    menu("Ctrl+T",shots="meni")
    win=visible("MethodCatalog")
    snap("metode",win)
    actual=[win.list.item(i).text() for i in range(win.list.count())]
    records=[]
    for p,m in disk.items():
        mid=m.get("id",p.stem)
        ex=Path("examples/methods")/(mid+".csv")
        desc="; ".join(s["symbol"] for s in m.get("steps",[]) if s.get("publish"))
        records.append([mid,p,m.get("group"),m.get("name"),m.get("symbol"),m.get("engine",m.get("prepare","mjesečna")),
                        ", ".join(sorted(method_inputs(m))),m.get("parameters"),m.get("state"),m.get("output") or "zbirni",
                        desc,m.get("unit"), str(ex) if ex.exists() else "—",
                        ex.read_text().splitlines()[0] if ex.exists() else "",m.get("source"),ids.count(mid),
                        actual.count(tr(m["name"])),m.get("distribution"),m.get("latex")])
        check("INV-M-"+mid,mid,"Disk, katalog, GUI i primjer","Jedan isti ID i naziv, postoji CSV",
              f"{ids.count(mid)} u katalogu, {actual.count(tr(m['name']))} u listi, primjer {ex.exists()}",
              ids.count(mid)==1 and actual.count(tr(m["name"]))==1 and ex.is_file(),
              data=p,kind="Inventar",proof="inventar/metode.csv")
    write_table("inventar/metode.csv",["ID","Putanja","Grupa","Naziv","Simbol","Priprema","Ulazi izraza","Koeficijenti",
         "Stanje","Izlaz","Međurezultati","Jedinica","Primjer","Kolone CSV","Izvor","Katalog","GUI","Raspodjela","Formula"],records)
    dump("inventar/definicije.json",methods)
    dump("inventar/razlike.json",dict(preskoceni=[str(p) for p,m in disk.items() if m.get("id",p.stem) not in ids],
        primjeri_bez_metode=[p.name for p in Path("examples/methods").glob("*.csv") if p.stem not in ids],
        katalog_bez_primjera=[i for i in ids if not (Path("examples/methods")/(i+".csv")).exists()]))
    push(win,"Close")
    params=[]
    for kind,seq in [("basic","Ctrl+B"),("changable","Ctrl+R")]:
        menu(seq)
        win=visible("ParameterCatalog")
        snap(kind,win)
        names=[win.list.item(i).text() for i in range(win.list.count())]
        items=sorted((Path("parameters")/kind).glob("*.json"))
        for p in items:
            m=json.loads(p.read_text())
            sym=m["symbol"]
            key={"Y":"Year","M":"Month"}.get(sym,sym)
            params.append([p,kind,sym,m.get("name"),m.get("unit"),m.get("value"),m.get("description"),
              m.get("category"),any(s.startswith(sym+" · ") for s in names),key in catalog() if kind=="basic" else "—"])
        check("INV-P-"+kind,kind,"Broj definicija na disku i u GUI","Jednak broj",f"{len(items)} / {len(names)}",
              len(items)==len(names),kind="Inventar",proof="inventar/parametri.csv")
        push(win,"Close")
    write_table("inventar/parametri.csv",["Putanja","Katalog","Oznaka","Naziv","Jedinica","Vrijednost",
                "Opis","Kategorija","GUI","Uvoz"],params)
    progress(2,"Upoređen disk, učitani katalog, glavni meni, primjeri i GUI")
if __name__=="__main__":
    start(inventory)
