"""Preostale grane potvrde otkrivene posmatranjem izvršenih naredbi."""
from matematika import *
from okvir import progress,ROOT
def test(main):
    def verify_case(tag,window,action,want,got,ok,shot):
        check("POR-"+LANG+"-"+tag,window,action,want,got,ok,proof=shot,data="podaci/trajanje/m24.csv" if tag not in ("veliko","malo") else "D × D",kind="GUI grane")
    c=catalog()
    begin(c,"others","QAVeliko","mm","QAOut","D * D")
    def edit(f):
        ready(f)
        sample(f,"D","1e200")
        v=trial(f)
        msg=f.status.text()
        verify_case("veliko","Editor formule","Unesi D=1e200 i probaj kvadrat","Upozorenje bez brojčanog rezultata",
                    [v,msg],v is None and bool(msg),snap("veliko",f))
        sample(f,"D","3,5")
        v=trial(f)
        verify_case("malo","Editor formule","Ispravi na D=3,5 pa izračunaj","12,25",
                    [v,f.status.text()],v==12.25,snap("malo",f))
        push(f,"Cancel")
    modal(lambda:push(c,"Edit formula…"),edit,FormulaEditor)
    push(c,"Close")
    bring(main)
    name="QA Kružni"
    p=project(name,OUT/"podaci/trajanje/m24.csv")
    method(p.central_widget,"hs")
    panel=calculate(p)
    path=Path(panel.history.currentData())
    obj=read(path)
    close_project(p)
    # Jedini namjerno oštećeni podatak je upućivanje rezultata na samog sebe.
    assert APP!=ROOT and APP.is_relative_to(TEMP) and path.is_relative_to(APP/"projects")
    original=path.read_bytes()
    obj["input_result"]=path.name
    path.write_text(json.dumps(obj,ensure_ascii=False),encoding="utf-8")
    dump("logovi/"+CASE+"_ciklus.json",obj)
    p=open_project(name)
    page=p.central_widget
    select(page.sources,str(path))
    shown=page.message.text()
    other=p.calculations.status.text()
    methods=sorted(tree_items(page))
    verify_case("krug","Odabir metoda","Odaberi HS sa kružnom vezom na sebe",
        "Odbijen izvor, vidljivo upozorenje ili obustava nastavka",
        [shown,other,methods],bool(shown) or not methods,snap("krug",p))
    tab(p.tabs,1)
    verify_case("status","Sačuvani rezultati","Nakon izbora nevaljalog izvora pogledaj drugu karticu",
        "Otkrivena kružna veza u historiji",p.calculations.status.text(),
        "Invalid result history" in other,snap("status",p))
    close_project(p)
    path.write_bytes(original)
    p=open_project(name)
    select(p.central_widget.sources,str(path))
    methods=sorted(tree_items(p.central_widget))
    verify_case("popravljen","Odabir metoda","Vrati originalnu vezu i ponovo otvori","Moguć nastavak bilansom",
        methods,"thor_wb" in methods,snap("popravljen",p))
    close_project(p)
    # Potpuno prazan katalog u zasebnoj kopiji. Nema pristupa korisničkom katalogu.
    methods=APP/"methods"
    methods.rename(APP/"puni_katalog")
    methods.mkdir()
    p=open_project(name)
    page=p.central_widget
    list_now=tree_items(page)
    verify_case("prazan","Odabir metoda","Otvori valjan projekat nakon gubitka sadržaja kataloga metoda",
       "Objašnjen prazan izbor bez mogućnosti upisa", [page.message.text(),p.calculations.status.text(),len(list_now),page.save.isEnabled()],
       bool(page.message.text()) and not list_now and not page.save.isEnabled(),snap("prazan",p))
    close_project(p)
    progress(10,"Kružna historija, numeričko prekoračenje i prazan katalog "+LANG)
if __name__=="__main__":start(test)
