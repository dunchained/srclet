"""Premještanje u drugi katalog dok je prvobitni samo za čitanje. Test duplog identiteta u proračunu."""
from unos import *
from okvir import progress
import shutil,os,math
from pathlib import Path
def scenario(main):
    assert APP.is_relative_to(TEMP)
    folder=OUT/"projekti"/CASE
    folder.mkdir(parents=True,exist_ok=True)
    source="podaci/kontrola/hidro.csv"
    def rec(tag,where,case,expect,got,ok,w):
        check("PRN-"+LANG+"-"+tag,where,case,expect,got,ok,kind="GUI katalog i račun",proof=snap(tag,w),data=source)
    userdesc="QA čćžšđ · changable/2024"
    c=catalog("Ctrl+B",main)
    parameter(c,"QATEXT","Rain",userdesc)
    saved(c,"QATEXT","parameters")
    push(c,"Close")
    c=catalog("Ctrl+B",main)
    search(c,"QATEXT")
    path,initial=files("parameters")["QATEXT"]
    actual=[c.fields[k].text() for k in ("name","description")]
    rec("opis","Parametri","Ponovo otvori korisničke nazive i opise",["Rain",userdesc],actual,actual==["Rain",userdesc],c)
    push(c,"Save changes")
    after=read(path)
    rec("disk","Parametri","Ponovo upiši bez promjene polja",["Rain",userdesc],[after["name"],after["description"]],
        initial==after and after["name"]=="Rain" and after["description"]==userdesc,c)
    shutil.copy2(path,folder/"QATEXT.json")
    push(c,"Close")
    c=catalog("Ctrl+T",main)
    begin(c,"eto","QAMOVE","mm","QAizlaz","D",name="QA1")
    m=saved(c,"QAMOVE")
    ident=m["id"]
    path=files()["QAMOVE"][0]
    assert path.is_relative_to(APP/"methods/eto")
    original=sha(path)
    select(c.group,"others")
    fill(c.fields["name"],"QA2")
    fill(c.formula,"2 * D")
    path.parent.chmod(0o500)
    try:
        assert not os.access(path.parent,os.W_OK)
        push(c,"Save changes")
        copies=list(sorted((APP/"methods").glob("*/"+path.name)))
        dest=[(x.parent.name,read(x)["name"],read(x)["latex"]) for x in copies]
        rec("upis","Metode","Promijeni QA1 u QA2, grupu i formulu. Sačuvaj uz zabranu brisanja.",
             "Neuspjelo premještanje ostavlja samo prethodnu datoteku",
             [dest,c.status.text()],len(copies)==1 and path.exists() and sha(path)==original and bool(c.status.text()),c)
        for f in copies:shutil.copyfile(f,folder/(f.parent.name+".json"))
    finally:path.parent.chmod(0o700)
    push(c,"Close")
    c=catalog("Ctrl+T",main)
    both=[i for i,d in enumerate(c.items) if d["id"]==ident]
    scroll_item(c.list,c.list.item(both[0]))
    rec("ponovo","Metode","Ponovo otvori katalog","Jedno ime po identitetu",[c.list.item(i).text() for i in both],len(both)==1,c)
    push(c,"Close")
    p=project("QA Prenos",OUT/source)
    page=p.central_widget
    allitems=[top.child(i) for top in [page.tree.topLevelItem(j) for j in range(page.tree.topLevelItemCount())] for i in range(top.childCount()) if top.child(i).data(0,ROLE)==ident]
    choices=[a.text(0) for a in allitems]
    target=next(x for x in allitems if x.text(0)=="QA1")
    scroll_item(page.tree,target)
    assert page.tree.currentItem()==target
    snap("izbor",p)
    click(page.add)
    rec("izbor1","Odabir metoda","Dodaj označenu metodu QA1","Plan s QA1",[choices,page.queue.item(0).text()],
        page.queue.item(0).text().startswith("QA1 "),p)
    z=calculate(p)
    vals=[r["value"] for r in z.result["rows"]]
    want=[24.192,25.056,25.920,26.784]
    rec("brojevi","Rezultati","Sačuvaj i očitaj rezultat za odabranu QA1",want,
        [z.result["method"]["name"],vals],len(vals)==4 and all(math.isclose(a,b,abs_tol=1.e-12) for a,b in zip(vals,want)),p)
    close_project(p)
    shutil.copytree(APP/"projects/QA Prenos",folder/"QA Prenos",dirs_exist_ok=True)
    progress(10,"Premještanje s neuspjelim brisanjem "+LANG)
if __name__=="__main__":start(scenario)
