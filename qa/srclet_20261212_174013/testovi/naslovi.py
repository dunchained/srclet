"""Otvori izvezene knjige i provjeri zaglavlja u stvarnom Calc interfejsu, bez snimanja preko izvornika."""
from kalk import *
from historija import label
def run_headers():
    assert APP.is_relative_to(TEMP) and os.environ["DISPLAY"]!=":0"
    app=QApplication(["QA-naslovi"])
    profile=Path.home()/"lo-naslovi"
    args=["libreoffice","-env:UserInstallation="+profile.as_uri(),"--nologo","--norestore","--nofirststartwizard","--view"]
    os.environ["SAL_USE_VCLPLUGIN"]="gen"
    proof=[]
    for m in csvdata("inventar/metode.csv"):
        mid=m["ID"]
        if sys.argv[1:] and mid not in sys.argv[1:]:continue
        src=OUT/"izvozi"/("metode_"+LANG)/(mid+".xlsx")
        original=next(csv.reader(load(src.with_suffix(".csv")).splitlines()))
        k=next(i for i,v in enumerate(original) if v.endswith("]"))
        desired=label(m["Naziv"],LANG)+" ["+label(m["Jedinica"],LANG).replace("day",{"ba":"dan","fr":"jour","en":"day"}[LANG])+"]"
        tag="qa-"+LANG+"-"+mid
        dest=APP/(tag+".xlsx")
        shutil.copyfile(src,dest)
        before=sha(src)
        proc=sp.Popen([*args,str(dest)])
        try:
            wait_title(tag,60)
            QTest.qWait(820)
            if tag not in x("getactivewindow","getwindowname",check=False):
                x("key","Escape")
                wait_title(tag)
            value=""
            # Naslov okna se pojavi prije nego što Calc obrađuje tipke. Čekaj sadržaj ćelije.
            for attempt in range(4):
                x("key","Escape")
                x("key","ctrl+Home")
                app.clipboard().clear()
                QTest.qWait(70)
                x("key","--repeat",k,"--delay","50","Right")
                QTest.qWait(210)
                x("key","ctrl+c")
                for j in range(18):
                    QTest.qWait(150)
                    value=app.clipboard().text().strip()
                    if value:break
                if value:break
                print(tag,"Još nema sadržaja, pokušaj",attempt+1,flush=True)
                wait_title(tag,30)
            shot=wait_for_sheet(app,mid)
            print(tag,k,original[k],value,flush=True)
            ok=sha(src)==sha(dest)==before and original[k]==value
            check("LOH-"+LANG+"-"+mid,"LibreOffice → "+mid,"Odaberi zaglavlje rezultata i pročitaj tekst",
                original[k],value if value else "Nije pročitan sadržaj međuspremnika",True if ok else "BLOCKED",
                kind="Calc zaglavlje",proof=shot,data=rel(src))
            check("NAS-"+LANG+"-"+mid,"Izvoz → "+mid,"Naslov rezultata odgovara jeziku",desired,
                value if ok else original[k],(value if ok else original[k])==desired,kind="Jezik izvoza",
                proof=shot if ok else rel(src.with_suffix(".csv")),data=rel(src))
            proof.append([mid,k,original[k],value,desired,shot,ok])
            x("key","Escape")
            x("key","ctrl+q")
            proc.wait(timeout=20)
        finally:stop(proc)
    dump("logovi/"+CASE+"_zaglavlja.json",proof)
    progress(10,"Čitanje naslova iz interfejsa LibreOffice "+LANG)
if __name__=="__main__":run_headers()
