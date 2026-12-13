"""Spajanje tragova CPythona za dodatno traženje nedostupnih poruka.
Obilazak reda ne dokazuje da je na ekranu ispisan određeni tekst.
"""
from collections import defaultdict
import ast,sys,re
from okvir import *

def entry(tree,node):
    return next((n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)
                and n.lineno<=node.lineno<=n.end_lineno),"—")
def audit(roots):
    runs=defaultdict(lambda:defaultdict(set))
    sources=[]
    for b in roots:
        for p in sorted((OUT/b/"logovi").glob("*_redovi.json")):
            case=p.stem[:-7]
            for key,lines in read(p).items():
                if not (ROOT/key).is_file():continue
                for n in lines:runs[key][n].add(case)
            sources.append(rel(p))
    controls=[]
    messages=[]
    statuses=[]
    actions=[]
    summaries=[]
    for record in csvdata("inventar/izvori.csv"):
        file=record["Datoteka"]
        used=runs[file]
        active=record["Status pri pokretanju"]=="učitan"
        mode=("Pri pokretanju" if active else "Učitan naknadno" if used else "Nije učitan tokom praćenih testova")
        statuses.append([file,mode,len(used),record["Klase"]])
        if not active and not used:continue
        tree=ast.parse(load(ROOT/file))
        calls=sorted([n for n in ast.walk(tree) if hasattr(n,"lineno")],key=lambda n:n.lineno)
        for n in calls:
            args=[]
            if isinstance(n,ast.Raise):
                others=messages
                symbol="raise"
            elif isinstance(n,ast.Call):
                symbol=ast.unparse(n.func).split(".")[-1]
                if symbol in ("warning","question","critical","information","setStatusTip","setToolTip","setText"):
                    others=messages
                elif symbol in ("bind","bind_key","QDialog","getOpenFileName","getSaveFileName","getExistingDirectory","button",
                                "QPushButton","QCheckBox","QLineEdit","QAction","QMenu","addAction","QLabel","addRow",
                                "QTreeWidget","QListWidget","QTableWidget","QTabWidget","QTabBar","QSpinBox","QComboBox","QDoubleSpinBox"):
                    others=controls
                elif symbol in ("connect","setShortcut"):
                    others=actions
                else:continue
            else:continue
            cases=used.get(n.lineno,set())
            fn=entry(tree,n)
            typ="izvršen red" if cases else "pogledati"
            if file=="windows/project/calculations.py" and fn in ("choose_symbol","configure_parameters","edit_formula","run_method","select_method"):
                typ="skriveno u results_only" if not cases else "izvršen red, provjeriti kontekst"
            if file=="plambas/hydrology.py" and fn in ("frequency_rows",):
                typ="odvojena računska provjera" if cases else "stari kod"
            args=[file,n.lineno,fn,symbol,ast.unparse(n)[:500],typ,len(cases)," ".join(sorted(cases))]
            others.append(args)
    write_table("inventar/aktivnost.csv",["Datoteka","Status","Broj fizičkih redova u tragu","Klase"],statuses)
    for label,data in [("poruke",messages),("kontrole",controls),("veze",actions)]:
        write_table("inventar/trag_"+label+".csv",["Datoteka","Red","Metoda","Izraz","Tekst poziva","Obuhvat","Broj grupa","Grupe"],data)
        summaries.append([label,len(data),sum(r[-2]>0 for r in data)])
    dump("logovi/pracenje.json",dict(izvori=sources,obuhvat=summaries))
    print(len(sources),summaries)
if __name__=="__main__":audit(sys.argv[1:] or ["."])
