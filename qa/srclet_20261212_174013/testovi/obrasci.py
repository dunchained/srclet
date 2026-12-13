"""Popunjene forme, neuspješan upis i zaštita projekta pri izvozu primjera iz kataloga."""
from unos import *
from okvir import progress,write_table
import shutil,os
def scenario(main):
    source=OUT/"podaci/kontrola/hidro.csv"
    assert APP.is_relative_to(TEMP) and APP!=OUT
    def note(key,place,what,expected,out,success,w,detail="GUI dopunske forme"):
        check("OBR-"+LANG+"-"+key,place,what,expected,out,success,kind=detail,
              proof=snap(key,w),data="podaci/kontrola/hidro.csv")
    text=[]
    for prefix,seq in (("basic","Ctrl+B"),("changable","Ctrl+R")):
        c=catalog(seq,main)
        for i,(f,obj) in enumerate(c.items):
            item=c.list.item(i)
            scroll_item(c.list,item)
            symbol=obj["symbol"]
            assert c.fields["symbol"].text()==symbol
            for label in ("name","description","unit"):
                e=c.fields[label]
                actual=e.text()
                minimum=e.fontMetrics().horizontalAdvance(actual)
                width=e.contentsRect().width()
                text.append([prefix,symbol,LANG,label,actual,minimum,width,e.cursorPosition(),"Šire" if minimum>width else "Unutar procjene",
                            f"snimci/dodatni_1920_{LANG}/parametar-{prefix}-{symbol}.png"])
        symbol="Φ" if prefix=="basic" else "direct"
        search(c,symbol)
        field=c.fields["description"]
        start_text=field.text()
        measured=field.fontMetrics().horizontalAdvance(start_text)
        width=field.contentsRect().width()
        before=field.cursorPosition()
        note(prefix+"-sirina","Parametri","Opis prije fokusiranja "+symbol,"Tekst stane ili postoji vidljiv pregled cijelog opisa",
             [start_text,measured,width,before,field.toolTip()],measured<=width or field.toolTip()==start_text,c)
        click(field)
        key(field,K.Key_Home)
        front=field.cursorPosition()==0
        snap(prefix+"-pocetak",c)
        key(field,K.Key_End)
        note(prefix+"-navigacija","Parametri","Home i End u opisu","Nema gubitka teksta ili izmjene datoteke",
             [field.text(),field.cursorPosition()],front and field.cursorPosition()==len(start_text) and field.text()==start_text and not field.isModified(),c)
        val=c.fields["name"]
        old=val.text()
        original=sha(c.path)
        c.path.parent.chmod(0o500)
        try:
            fill(val,"QA Provjera upisa")
            push(c,"Save changes")
            note(prefix+"-zastita","Parametri","Upis u zaključanu mapu","Poruka, sačuvan prethodni fajl, izmjena još u polju",
                 [c.status.text(),sha(c.path)==original,val.text()],bool(c.status.text()) and sha(c.path)==original and val.text()=="QA Provjera upisa",c)
        finally:c.path.parent.chmod(0o700)
        fill(val,old)
        push(c,"Close")
    write_table("inventar/sirine_"+LANG+".csv",["Katalog","Oznaka","Jezik","Polje","Tekst","Font px","Polje px","Kursor","Širina","Snimak"],text)
    p=project("QA Primjer",source)
    original_project=p.calculations.project
    close_project(p)
    c=catalog("Ctrl+T",main)
    search(c,"q24")
    mpath=files()["q24"][0]
    original=sha(mpath)
    initial=c.fields["source"].text()
    fill(c.fields["source"],"QA novo izdanje")
    mpath.parent.chmod(0o500)
    try:
        push(c,"Save changes")
        note("metoda-zastita","Metode","Upis metode bez dozvole","Poruka i nepromijenjena definicija",
              [c.status.text(),sha(mpath)==original],bool(c.status.text()) and sha(mpath)==original,c)
    finally:mpath.parent.chmod(0o700)
    fill(c.fields["source"],initial)
    push(c,"Close")
    c=catalog("Ctrl+T",main)
    search(c,"q24")
    folder=APP/"zabranjeno"
    folder.mkdir(mode=0o500)
    try:
        file_dialog(lambda:click(c.example),folder/"primjer.csv",shot="zabranjen-dijalog")
        note("primjer-zastita","Metode","Izvoz primjera bez dozvole","Poruka i bez novog fajla",c.status.text(),
             bool(c.status.text()) and not (folder/"primjer.csv").exists(),c)
    finally:folder.chmod(0o700)
    dest=APP/"ispravno.csv"
    src=APP/"examples/methods/q24.csv"
    file_dialog(lambda:click(c.example),dest)
    note("primjer-oporavak","Metode","Valjan izvoz nakon odbijanja","Tačan CSV, očišćena prethodna greška",
         [dest.is_file() and sha(dest)==sha(src),c.status.text()],dest.is_file() and sha(dest)==sha(src) and not c.status.text(),c)
    place=OUT/"izvozi"/CASE
    place.mkdir(exist_ok=True)
    shutil.copy2(dest,place/dest.name)
    push(c,"Close")
    c=catalog("Ctrl+T",main)
    search(c,"q24")
    for target in ("data.xlsx","data.json"):
        real=original_project/target
        assert real.is_relative_to(APP/"projects") and real.is_file()
        previous=real.read_bytes()
        before_hash=sha(real)
        try:
            file_dialog(lambda:click(c.example),real,overwrite=True,shot="preko-"+target)
            new=sha(real)
            filename=target+".poslije.dokaz"
            shutil.copyfile(real,place/filename)
            note("primjer-"+target,"Metode","Izvoz primjera preko "+target,"Blokiran izbor projekta i nepromijenjen fajl",
                 [before_hash,new,sha(src)==new,c.status.text()],before_hash==new,c)
        finally:
            real.write_bytes(previous)
            assert before_hash==sha(real)
    push(c,"Close")
    p=open_project("QA Primjer")
    method(p.central_widget,"q24")
    panel=calculate(p)
    note("obnova","Projekat","Nakon vraćanja zaštićenih izvornika","Četiri mjeseca",
         panel.table.rowCount(),panel.table.rowCount()==4,p)
    close_project(p)
    shutil.copytree(original_project,OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(10,"Provjereni dodatni obrasci i čuvanje "+LANG)
if __name__=="__main__":start(scenario)
