"""Unos, proba, izmjena i trajni rezultat izraza i koraka preko WebEngine-a."""
from matematika import *
from widgets.formula_editor import FormulaEditor
from PyQt6.QtWidgets import QDialog
import gui

TYPED=["$D","@Ctrl+A","!Fraction","2",K.Key_Right,"+","!Root","9",K.Key_Right,"+","!Power","(2.5+1)",K.Key_Tab,"2",K.Key_Right]
EXPR="D/2+sqrt(9)+(2.5+1)^2"
KNOWN=19.25

def assess(tag,title,expect,got,success,shot):
    check("VIS-"+LANG+"-"+tag,"Editor formule",title,expect,got,success,kind="GUI editor",proof=shot)
def viewedit(c,func):
    def f(ed):
        ready(ed)
        return func(ed)
    return modal(lambda:push(c,"Edit formula…"),f,FormulaEditor)
def persist(c,tag):
    d=saved(c,tag)
    dump("logovi/"+CASE+"_"+tag+".json",d)
    shot=snap(tag+"-zapis",c)
    assess(tag+"-latex","Vidljivi i snimljeni izraz "+tag,"Isti LaTeX prije i poslije snimanja",
           [d["latex"],d["expression"]],c.formula.text()==d["latex"] and d["expression"] is not None,shot)
    return d

def positive(main):
    c=catalog()
    begin(c,"others","QAVIS","mm","QAvid","")
    def entry(f):
        webkeys(f,*TYPED)
        sample(f,"D","8,0")
        valid=verifytrial(f,"slozena",KNOWN,EXPR)
        if not valid:
            clear(f)
            webkeys(f,"$D","@Ctrl+A","!Fraction","2",K.Key_Right,"+","!Root","9",K.Key_Right,"+","(2.5+1)","^2")
            valid=verifytrial(f,"slozena-tastatura",KNOWN,EXPR)
        latex=state(f)[0]
        for li,lang in enumerate(("ba","en","fr","ba")):
            language(f,lang)
            QTest.qWait(100)
            now=state(f)
            assess("jezik-"+str(li),"Promjena jezika sa unesenim razlomkom i probnim vrijednostima",
                "Neizmijenjen sadržaj, lokalizovan rezultat, MathLive locale",[now,f.status.text()],
                latex==now[0] and now[5]==("bs" if lang=="ba" else lang) and f.last_value==KNOWN and
                f.status.text().startswith(tr("Result")),snap("uzivo-"+str(li),f))
        language(f,LANG)
        if not valid:
            push(f,"Cancel")
            return None
        accepted=apply(f)
        if not accepted:push(f,"Cancel")
        return latex
    lt=viewedit(c,entry)
    assess("potvrda","Primijeni složenu formulu","Zatvoreno i izraz u katalogu",c.formula.text(),
           bool(lt) and lt==c.formula.text(),snap("prenesena",c))
    if lt:initial=persist(c,"QAVIS")
    else:
        fill(c.formula,EXPR,paste=True)
        initial=persist(c,"QAVIS")
        assess("alternativa","Nastavak tekstualno","Vraćen izraz","Tekstualna varijanta",True,snap("alternativa",c))
    def back(f):
        sample(f,"D","8")
        verifytrial(f,"ponovo",KNOWN,"Ponovno otvaranje vizuelnog zapisa")
        clear(f)
        webkeys(f,"999")
        verifytrial(f,"promjena",999,"Proba prije odustajanja")
        push(f,"Cancel")
    viewedit(c,back)
    assess("otkazi","Odustani iz editora","Stari izraz i sačuvani zapis",[c.formula.text(),initial["latex"]],
           initial["latex"]==c.formula.text() and initial==files()["QAVIS"][1],snap("odustajanje",c))
    fill(c.formula,"D/2 + 3",True)
    def text(f):
        sample(f,"D","8")
        verifytrial(f,"tekst",7,"Ručni izraz D/2 + 3 otvara se u editoru")
        webkeys(f,"@Ctrl+End","+1")
        verifytrial(f,"tekst-izmjena",8,"Izmjena rukom unesenog izraza u vizuelnom editoru")
        if not apply(f):push(f,"Cancel")
    viewedit(c,text)
    push(c,"Duplicate method")
    populate(c,dict(symbol="QAMOD",output="QAmod",name="QA izmjena"))
    persist(c,"QAMOD")
    begin(c,"others","QACASE","1","QAcond","")
    def conditional(f):
        webkeys(f,"!Cases","1",K.Key_Tab,"D>0",K.Key_Tab,"2")
        sample(f,"D","8")
        verifytrial(f,"grana1",1,"Prva grana D > 0")
        sample(f,"D","0")
        verifytrial(f,"grana2",2,"Inače, kada je D = 0")
        sample(f,"D","-4")
        verifytrial(f,"grana3",2,"Inače, kada je D < 0")
        if not apply(f):push(f,"Cancel")
    viewedit(c,conditional)
    if c.formula.text():persist(c,"QACASE")
    begin(c,"others","QABRACE","mm","QAbrace","")
    def braces(f):
        webkeys(f,"!Braces","D+1",K.Key_Right,"*2")
        sample(f,"D","8")
        verifytrial(f,"viticaste",18,"Vitičaste zagrade, množenje nakon sabiranja")
        if not apply(f):push(f,"Cancel")
    viewedit(c,braces)
    if c.formula.text():persist(c,"QABRACE")
    begin(c,"others","QASTEP","mm","QAstep","Kkorak + 1")
    def add(d):
        sym,expr=d.findChildren(QLineEdit)
        fill(sym,"Kkorak")
        click(d.findChild(QCheckBox))
        def edit(f):
            webkeys(f,"$D","@Ctrl+A","!Fraction","2",K.Key_Right,"+","!Root","9")
            sample(f,"D","8")
            verifytrial(f,"korak",7,"Proba pojedinačnog koraka")
            if not apply(f):push(f,"Cancel")
        viewedit(d,edit)
        snap("korak-preneseno",d)
        push(d,"Apply")
    modal(lambda:push(c,"Add formula step"),add)
    persist(c,"QASTEP")
    scroll_item(c.steps,c.steps.item(0))
    def again(d):
        def reopen(f):
            sample(f,"D","8")
            verifytrial(f,"korak-ponovo",7,"Sačuvani međukorak poslije otvaranja editora")
            key(f,K.Key_Escape)
        viewedit(d,reopen)
        key(d,K.Key_Escape)
    modal(lambda:push(c,"Edit step"),again)
    push(c,"Close")
    p=project("QA vizuelni",OUT/"podaci/kontrola/hidro.csv")
    page=p.central_widget
    seq=[("QAVIS",lambda x:x/2+15.25),("QAMOD",lambda x:x/2+4),("QACASE",lambda x:1 if x>0 else 2),
         ("QABRACE",lambda x:2*(x+1)),("QASTEP",lambda x:x/2+4)]
    raw=[24.192,25.056,25.92,26.784]
    for sym,fn in seq:
        target=[fn(x) for x in raw]
        tab(p.tabs,0)
        choose(page.sources,0)
        if sym not in files() or files()[sym][1]["id"] not in tree_items(page):
            assess("rez-"+sym,"Metoda u projektu",target,"Nije dostupna",False,snap("nema-"+sym,p))
            continue
        method(page,files()[sym][1]["id"])
        panel=calculate(p)
        actual=[r["value"] for r in panel.result["rows"]]
        stepvals=[r["outputs"]["Kkorak"] for r in panel.result["rows"]] if sym=="QASTEP" else []
        assess("rez-"+sym,"Proračun nakon čuvanja "+sym,target,[actual,stepvals],
            len(actual)==len(target) and all(math.isclose(v,x,abs_tol=1e-11,rel_tol=1e-11) for v,x in zip(actual,target))
            and (not stepvals or all(abs(v-x+1)<1e-11 for v,x in zip(stepvals,target))),snap("rezultat-"+sym,p))
    close_project(p)
    shutil.copytree(APP/"projects",OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(7,"Vizuelne formule, primjena i mjesečni rezultat "+LANG)
if __name__=="__main__":start(positive)
