"""Oštećenje vidljivih fajlova, nestali resursi WebEnginea i vraćanje izvornih bajtova u kopiji."""
from matematika import *
from okvir import progress
from slojevi import x

def scenario(main):
    assert APP.is_relative_to(TEMP) and OUT!=APP
    source="podaci/kontrola/hidro.csv"
    def rec(tag,where,case,expect,got,ok,shot):
        check("RUB-"+LANG+"-"+tag,where,case,expect,got,ok,kind="GUI · nedostupne datoteke",proof=shot,data=source)
    name="QA Rubovi"
    p=project(name,OUT/source)
    path=p.calculations.project
    assert path.is_relative_to(APP/"projects")
    close_project(p)
    for key,file in (("opis","data.json"),("knjiga","data.xlsx"),("uredeno","inputs.json"),("kolone","inputs.json")):
        fail=(path/file)
        previous=fail.read_bytes() if fail.exists() else None
        try:
            fail.write_bytes(b'{}' if key=="kolone" else b'{"nepotpuno":')
            menu("Ctrl+O")
            w=visible("OpenProjectWindow")
            item=next(w.project_list.item(i) for i in range(w.project_list.count()) if w.project_list.item(i).text()==name)
            scroll_item(w.project_list,item)
            label=w.label_project_description.text()
            if key=="opis":
                rec("liste","Otvori projekat","Opis skraćenog data.json u listi","Greška u opisu i oznaka projekta",
                   label,tr("Data error") in label and item.isSelected(),snap("lista",w))
            def msg(d):
                text=d.text()
                QTest.qWait(310)
                snap(key,d)
                rec(key+"-poruka","Otvori projekat","Identifikacija greške · "+key,"Ime oštećene datoteke i opis na jeziku sučelja",
                    text,file in text and (LANG=="en" or not any(k in text for k in ("Expecting","not a zip file","line ","column "))),"snimci/"+CASE+"/"+key+".png")
                b=d.button(QMessageBox.StandardButton.Ok)
                pt=b.mapToGlobal(b.rect().center())
                fg=QApplication.widgetAt(pt)
                physical=snap(key+"-ekran",d,full=True)
                stack=[windows(),x("getactivewindow"),x("getwindowname",x("getactivewindow")),type(fg).__name__]
                x("mousemove",pt.x(),pt.y(),"click",1)
                QTest.qWait(230)
                rec(key+"-miš","Otvori projekat","Vidljivo upozorenje · "+key,"Klik na U redu zatvara poruku",
                    [stack,fg is b,d.isVisible()],not d.isVisible(),physical)
                if d.isVisible():QTest.keyClick(d,K.Key_Escape)
                return [text,stack]
            text,stack=modal(lambda:click(w.buttonOpenProject),msg,QMessageBox)
            QTest.qWait(150)
            rec(key,"Otvori projekat","Neispravan "+file+" · "+key,"Poslije upozorenja ostaje lista, bez otvorenog projekta",
                [text,windows()],bool(text) and w.isVisible() and not findwin("ProjectWindow",name),snap(key+"-poslije",w,full=True))
            click(w.buttonCancel)
        finally:
            if previous is not None:fail.write_bytes(previous)
            else:fail.unlink(missing_ok=True)
    p=open_project(name)
    method(p.central_widget,"q24")
    z=calculate(p)
    vals=[a["value"] for a in z.result["rows"]]
    rec("oporavak","Otvori projekat","Ponovo otvori ispravan projekat i izračunaj q₂₄","Četiri puta 0,1",
        vals,len(vals)==4 and all(math.isclose(v,.1,abs_tol=1.e-12) for v in vals),snap("oporavak",p))
    close_project(p)
    c=catalog("Ctrl+T",main)
    search(c,"q24")
    fixed=files()["q24"][0]
    old=sha(fixed)
    for code,filename in (("html","editor.html"),("js","editor.js"),("oporavljeno",None)):
        if filename:
            page=APP/"srclet/formula"/filename
            previous=page.read_bytes()
            page.unlink()
        try:
            def edit(f):
                if filename:
                    if code=="html":
                        wait(lambda:f.status.text() or f.ready,"Poruka za nestali HTML",12)
                    else:
                        wait(lambda:js(f.web,"document.readyState==='complete' && document.getElementById('field')!==null"),"loadFinished",15)
                    controls=js(f.web,"[document.readyState,typeof openFormula,typeof readFormula]")
                    assert controls[1:] == ["undefined","undefined"],controls
                    push(f,"Test formula")
                    QTest.qWait(120)
                    rec("formula-"+code,"Editor formule","Nedostaje "+filename+" · otvori i isprobaj",
                        "Jasno označena nedostupna komponenta i mogućnost izlaska",
                        [controls,f.ready,f.status.text()],not f.ready and bool(f.status.text()),snap("formula-"+code,f))
                else:
                    ready(f)
                    rec("formula-oporavak","Editor formule","Ponovo otvori nakon restauracije","Formula dostupna",
                        [f.ready,f.status.text()],f.ready and not f.status.text(),snap("formula-oporavak",f))
                push(f,"Cancel")
            modal(lambda:push(c,"Edit formula…"),edit,FormulaEditor,timeout=30)
        finally:
            if filename:page.write_bytes(previous)
    rec("formula-disk","Editor formule","Poslije odustajanja","Isti sadržaj q24.json",
        [old,sha(fixed)],old==sha(fixed),snap("formula-disk",c))
    push(c,"Close")
    progress(10,"Ulaz u oštećene projekte i nedostupni resursi editora "+LANG)
if __name__=="__main__":start(scenario)
