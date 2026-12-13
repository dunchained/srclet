"""Dodatni snimci brisanja, položaja dijaloga i identiteta projekta."""
from dodatni_listovi import mini,QGuiApplication
from okvir import *
def run():
    app=QGuiApplication(["QA","-platform","offscreen"])
    base=OUT/"snimci"
    second=sorted(p for p in base.rglob('*.png') if p.parent.name.startswith(('potvrde','i3_potvrde','ime_')) or (p.parent.name=="oznake" and p.stem.startswith(('I3-','POT-'))))
    rows=mini('potvrde_dodatak',second,4,20,346,194)
    write_table('inventar/listovi_potvrde.csv',['Grupa','List','PNG','SHA256'],rows)
    print(len(rows))
if __name__=="__main__":run()
