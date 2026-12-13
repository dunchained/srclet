"""Mlinište iz priručnika uz provjeru uzorka iz stvarnog projekta i stanja na disku."""
from matematika import *
from windows.methods.catalog import MethodCatalog

def scenario(main):
    target=34*10000/(86400*31)
    subject="examples/mliniste.csv"
    def rec(tag,what,want,actual,ok,shot):
        check("DOC-"+LANG+"-"+tag,"Uputstvo · q₂₄",what,want,actual,ok,proof=shot,data=subject,kind="GUI priručnik")
    name="QA Mlinište"
    p=project(name,APP/subject,shot="uvoz")
    loc=APP/"projects"/name
    def catalog_test(c):
        select(c.filter,"hydro")
        search(c,"q24")
        original=files()["q24"][0]
        old=sha(original)
        def test(f):
            ready(f)
            rec("mjesec","Odaberi raspoloživi mjesec u editoru iz kataloga projekta",
                "Dostupan avgust 2000. u polju za izbor",[f.period.count(),f.period.isVisible(),len(f.samples)],
                f.period.isVisible() and f.period.count()>0,snap("izbor-mjeseca",f))
            sample(f,"D","34")
            sample(f,"d","31")
            verifytrial(f,"mliniste",target,"D i d iz uputstva za Mlinište")
            if not apply(f):push(f,"Cancel")
        modal(lambda:push(c,"Edit formula…"),test,FormulaEditor,timeout=25)
        snap("primijeni",c)
        push(c,"Save changes")
        rec("sacuvaj","Primijeni i sačuvaj neizmijenjenu metodu","Isti identitet i sačuvana formula",
            [old==sha(original),c.status.text(),c.fields["symbol"].text()],
            files()["q24"][0]==original and not c.status.text() and c.fields["symbol"].text()=="q24",snap("zapis",c))
        dump("logovi/"+CASE+"_q24.json",read(original))
        push(c,"Close")
    modal(lambda:click(p.central_widget.editors),catalog_test,MethodCatalog,timeout=50)
    method(p.central_widget,"q24")
    z=calculate(p)
    result=z.result["rows"]
    rec("izracun","Izračun nakon primjene formule","0,126941457586619 L/s/ha",result,
        len(result)==1 and math.isclose(target,result[0]["value"],abs_tol=1e-12,rel_tol=1e-12),snap("izracun",p))
    close_project(p)
    p=open_project(name)
    tab(p.tabs,1)
    r=p.calculations.result or {}
    actual=r.get("rows",[])
    rec("ponovo","Ponovno otvaranje istog rezultata","Isti red iz avgusta",actual,
        bool(actual) and actual==result,snap("ponovo",p))
    close_project(p)
    shutil.copytree(loc,OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(10,"Priručnik, izbor mjeseca, ručna proba i ponavljanje računa Mlinište "+LANG)
if __name__=="__main__":start(scenario)
