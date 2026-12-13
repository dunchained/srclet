"""MathLive na stvarnom WebEngine prikazu. JS samo očitava DOM bez upisivanja ili pokretanja komandi."""
from unos import *
from widgets.formula_editor import FormulaEditor
from okvir import progress
import shutil
import math

def state(f,tag="stanje"):
    data=js(f.web,"[field.value,field.position,field.lastOffset,field.selection.ranges,document.activeElement.id,MathfieldElement.locale]")
    print(tag,data,flush=True)
    event("MathLive "+tag,*data)
    return data

def ready(f):
    wait(lambda:f.ready and js(f.web,"typeof initialLatex==='string' && !!field && field.hasFocus()"),"MathLive spreman",12)
    QTest.qWait(150)
    state(f,"otvoreno")

def webkeys(f,*keys):
    for action in keys:
        widget=f.web.focusProxy()
        if isinstance(action,Qt.Key): key(widget,action)
        elif action.startswith("!"):
            push(f,action[1:])
            QTest.qWait(80)
        elif action.startswith("$"):
            select(f.symbol,action[1:])
            push(f,"Insert symbol")
            QTest.qWait(100)
        elif action.startswith("@"):
            shortcut(widget,action[1:])
        else:
            QTest.keyClicks(widget,action,delay=12)
            QTest.qWait(70)
        state(f,str(action))

def clear(f):
    webkeys(f,"@Ctrl+A",K.Key_Backspace)

def sample(f,k,v):
    i=next(i for i in range(f.values.rowCount()) if f.values.item(i,0).text()==k)
    cell(f.values,i,1,str(v))

def trial(f):
    before=f.status.text()
    push(f,"Test formula")
    # Očitavanje nakon obrađenog klika na istom kanalu. Izbjegava čitanje starog rezultata.
    js(f.web,"field.value")
    QTest.qWait(150)
    wait(lambda:bool(f.status.text()),"odgovor test formule",3)
    print("TEST",f.last_value,f.status.text())
    return f.last_value

def pilot(main):
    c=catalog()
    begin(c,"others","QAEDIT","mm","Vqa","")
    def work(f):
        ready(f)
        webkeys(f,"$D","@Ctrl+A","!Fraction","2",K.Key_Right,"+","!Root","9",K.Key_Right,"+","(", "2.5","+","1",")","!Power","2",K.Key_Right)
        sample(f,"D",8)
        trial(f)
        snap("test",f)
        clear(f)
        webkeys(f,"!Cases","1",K.Key_Tab,"D>0",K.Key_Tab,"2")
        trial(f)
        snap("cases",f)
        clear(f)
        webkeys(f,"!Braces","2+1",K.Key_Right)
        trial(f)
        snap("braces",f)
        push(f,"Cancel")
    modal(lambda:push(c,"Edit formula…"),work,FormulaEditor)
def verifytrial(f,tag,goal,what):
    value=trial(f)
    lat=state(f)[0]
    shot=snap(tag,f)
    correct=bool(f.status.text()) and (value is None if goal is None else value is not None and math.isclose(
        value,goal,abs_tol=1e-11,rel_tol=1e-11) and tr("Result") in f.status.text())
    check("MATH-"+LANG+"-"+tag,"MathLive",what,"Poruka, bez rezultata" if goal is None else str(goal),
          [value,f.status.text(),lat],correct,proof=shot,kind="GUI editor")
    return correct

def apply(f):
    push(f,"Apply")
    js(f.web,"field.value")
    QTest.qWait(140)
    return not f.isVisible()

def negatives(main):
    c=catalog()
    begin(c,"others","QAEDGE","mm","QAD","D + 1")
    forms=[("nedovrsen",["1+"],"Nedovršen zbir"),
          ("nedovrsen-stepen",["2","@Ctrl+A","!Power"],"Ostavljen prazan eksponent"),
          ("prazan-razlomak",["!Fraction","1"],"Razlomak bez nazivnika"),
          ("prazno",[],"Brisanje sadržaja"),
          ("nepoznat",["Z"],"Nepoznat simbol"),
          ("indeks",["D","@Ctrl+A","!Subscript","4"],"Indeks nije novi poznati simbol"),
          ("nedostaje",["D+1"],"Probna vrijednost D nije unesena"),
          ("nula",["1","@Ctrl+A","!Fraction","0"],"Dijeljenje nulom"),
          ("negativan",["!Root","-1"],"Korijen iz negativnog broja"),
          ("log",["ln(0)"],"Prirodni logaritam nule")]
    for tag,keys,title in forms:
        fill(c.formula,"D + 1",True)
        def work(f):
            ready(f)
            clear(f)
            webkeys(f,*keys)
            verifytrial(f,tag,None,title)
            if tag in ("nedovrsen","nedovrsen-stepen","prazan-razlomak","prazno","nepoznat","indeks"):
                stored=apply(f)
                check("MATH-"+LANG+"-sacuvaj-"+tag,"MathLive","Primijeni · "+title,"Editor ostaje otvoren s porukom",
                      "Prihvaćeno" if stored else f.status.text(),not stored and bool(f.status.text()),
                      proof=snap(tag+"-primijeni",c if stored else f),kind="GUI editor")
                if stored:return
            clear(f)
            webkeys(f,"2+3")
            verifytrial(f,tag+"-ispravka",5,"Oporavak nakon greške · "+title)
            push(f,"Cancel")
        modal(lambda:push(c,"Edit formula…"),work,FormulaEditor)
        if c.formula.text()!="D + 1":
            push(c,"Save changes")
            a=files().get("QAEDGE")
            if a:dump("logovi/"+CASE+"_"+tag+".json",a[1])
            check("MATH-"+LANG+"-disk-"+tag,"Katalog metoda","Čuvanje nedovršenog izraza",
                  "Odbijeno",a[1]["expression"] if a else c.status.text(),not a,proof=snap(tag+"-disk",c),kind="GUI editor")
            if a and tag=="nedovrsen-stepen":
                push(c,"Close")
                p=project("QA eksponent",OUT/"podaci/kontrola/hidro.csv")
                page=p.central_widget
                identifier=a[1]["id"]
                allowed=identifier in tree_items(page)
                shot=snap("pogresna-metoda",p)
                values=[]
                if allowed:
                    method(page,identifier)
                    panel=calculate(p)
                    values=[r["value"] for r in panel.result["rows"]]
                    shot=snap("pogresan-rezultat",p)
                    for ext in ("xlsx","csv","tsv","txt"):
                        path=APP/("QAEDGE."+ext)
                        export(panel,path,fmt=ext)
                        (OUT/"izvozi"/CASE).mkdir(exist_ok=True)
                        shutil.copyfile(path,OUT/"izvozi"/CASE/path.name)
                    shutil.copytree(APP/"projects",OUT/"projekti"/CASE,dirs_exist_ok=True)
                check("MATH-"+LANG+"-obracun-eksponent","Odabir metoda","Obračun nedovršene metode nakon čuvanja",
                      "Nije dopušten bez popune ili objašnjenja",values or "Nije ponuđena",not allowed,
                      proof=shot,kind="GUI editor",data="podaci/kontrola/hidro.csv")
                close_project(p)
                c=catalog(w=main)
                search(c,"QAEDGE")
                def review(f):
                    ready(f)
                    verifytrial(f,"eksponent-ponovo",None,"Ponovno otvaranje metode s praznim eksponentom")
                    push(f,"Cancel")
                modal(lambda:push(c,"Edit formula…"),review,FormulaEditor)
            if a:wipe(c)
            begin(c,"others","QAEDGE","mm","QAD","D + 1")
    push(c,"Close")
    progress(7,"Neispravne formule i oporavak "+LANG)
if __name__=="__main__":start(negatives if sys.argv[1:] else pilot)
