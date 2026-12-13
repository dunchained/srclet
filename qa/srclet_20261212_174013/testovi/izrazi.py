"""Direktna proba svih operatora. Slučajevi su definirani nezavisno u reference/izrazi.py."""
from okvir import *
from plambas.formulas import walk,legacy_expression,symbols_used,FUNCTIONS,ALIASES
def run():
    verify()
    cases=read("podaci/izrazi.json")
    assert (set(FUNCTIONS)|set(ALIASES)|{"Group","Which"}) <= {x["id"] for x in cases}
    report={}
    for x in cases:
        try:
            node=legacy_expression(x["izraz"]) if x["vrsta"]=="tekst" else x["izraz"]
            symbolic=symbols_used(node)
            walk(node,symbolic,check=True)
            y=walk(node,x["kontekst"])
            report[x["id"]]={"rezultat":y,"simboli":sorted(symbolic),"čvor":node}
        except Exception as exc:
            report[x["id"]]={"greška":type(exc).__name__+" · "+str(exc)}
    dump("logovi/izrazi.json",report)
if __name__=="__main__":run()
