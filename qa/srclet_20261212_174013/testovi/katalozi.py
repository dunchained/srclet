"""Zatvorene instance i dva otvorena urednika u potrošnoj kopiji."""
from gui import *
import gui,gc
from okvir import write_table,progress
from unos import search
def catalogs():
    return [w for w in gui.app.topLevelWidgets() if type(w).__name__=="MethodCatalog"]
def rss():
    return round(int(next(x for x in Path("/proc/self/status").read_text().splitlines() if x.startswith("VmRSS:")).split()[1])/1024,2)
def scenario(main):
    saved_path=APP/"methods/others/q24.json"
    before=read(saved_path)
    menu("Ctrl+T")
    first=visible("MethodCatalog")
    search(first,"q24")
    fill(first.fields["source"],"QA opis iz prvog")
    bring(main)
    menu("Ctrl+T")
    second=next((w for w in catalogs() if w.isVisible() and w!=first),None)
    if second:
        search(second,"q24")
        fill(second.formula,"2 * D")
        snap("drugi-prije",second)
        click(second.save)
        changed=read(saved_path)
        assert changed["latex"]=="2 * D",second.status.text()
        push(second,"Close")
        bring(first)
        pre=snap("prvi-prije",first)
        click(first.save)
        after=read(saved_path)
        note=[changed["latex"],after["latex"],after["source"],first.status.text()]
        check("KAT2-"+LANG+"-sukob","Dva kataloga","Promjena formule u drugom pa opisa u prvom",
              "Upozorenje o konfliktu ili obje promjene na disku",note,
              bool(first.status.text()) or after["latex"]==changed["latex"],proof=snap("konflikt",first),kind="GUI stres")
        dump("logovi/"+CASE+"_promjene.json",[before,changed,after])
    else:
        check("KAT2-"+LANG+"-sukob","Dva kataloga","Otvori drugi nad istom metodom",
              "Jedan aktivan urednik ili zaštita promjena",len(catalogs()),len(catalogs())==1,proof=snap("jedan",first),kind="GUI stres")
    push(first,"Close")
    rows=[]
    def count(i):
        QTest.qWait(55)
        gc.collect()
        gui.app.processEvents()
        c=catalogs()
        rows.append([i,len(c),sum(x.isVisible() for x in c),len(gui.app.topLevelWidgets()),rss()])
    count(0)
    n=24 if LANG=="ba" else 8
    for i in range(1,n+1):
        menu("Ctrl+T")
        w=visible("MethodCatalog")
        if i%2:key(w,K.Key_Escape)
        else:push(w,"Close")
        count(i)
    result="logovi/"+CASE+"_instance.csv"
    write_table(result,["Ciklus","Živi katalozi","Vidljivi katalozi","Qt prozori","RSS MiB"],rows)
    check("KAT2-"+LANG+"-instance","Katalog metoda","Otvori i zatvori "+str(n)+" puta, pusti red događaja i provjeri instance",
          "Broj skrivenih kataloga se stabilizuje",[rows[0],rows[-1]],rows[-1][1]-rows[0][1]<=1 and not rows[-1][2],
          proof=result,kind="Qt svojstvo")
    progress(9,"Istovremeni katalozi i zadržane instance "+LANG)
if __name__=="__main__":start(scenario)
