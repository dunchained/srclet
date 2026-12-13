"""Dopuna popisa. Dodatni dijalozi i meni projekta na dvije fizičke rezolucije."""
from prikaz import view,measurements
from unos import *
from okvir import progress,write_table
import gui
def scenario(main):
    def box(name,d):
        view(name,d)
        snap("detalj-"+name,d)
        click(d.button(QMessageBox.StandardButton.No))
    def file(name,d):
        view(name,d)
        snap("detalj-"+name,d)
        key(d,K.Key_Escape)
    for kind,seq in [("basic","Ctrl+B"),("changable","Ctrl+R")]:
        c=catalog(seq)
        if os.environ["QA_SIZE"]=="1920x1080":
            hit=0
            for i,(_,src) in enumerate(c.items):
                scroll_item(c.list,c.list.item(i))
                code=src["symbol"]
                assert c.fields["symbol"].text()==code
                snap("parametar-"+kind+"-"+code,c,settle=16)
                hit+=1
            check("DOD-"+LANG+"-"+kind,"Katalog parametara","Puni prikaz parametara",
                  "Snimljena popunjena forma za svaki zapis",hit,hit==c.list.count(),
                  proof="logovi/"+CASE+"_prikaz.jsonl",kind="Snimanje")
        if kind=="basic":
            parameter(c,"QAbox","Test QA čćđ","Kontrolna definicija")
            saved(c,"QAbox","parameters")
            modal(lambda:push(c,"Delete selected parameter"),lambda d:box("potvrda-parametra",d),QMessageBox)
            assert "QAbox" in files("parameters")
        push(c,"Close")
    c=catalog()
    search(c,"q24")
    modal(lambda:click(c.example),lambda d:file("primjer",d),QFileDialog)
    begin(c,"others","QAsnimak","mm","QQ","D")
    saved(c,"QAsnimak")
    modal(lambda:click(c.delete),lambda d:box("potvrda-metode",d),QMessageBox)
    assert "QAsnimak" in files()
    push(c,"Close")
    menu("Ctrl+O")
    o=visible("OpenProjectWindow")
    modal(lambda:push(o,"Open folder…"),lambda d:file("vanjski",d),QFileDialog)
    wrong=APP/"prazan"
    wrong.mkdir()
    def warn(m):
        view("upozorenje",m)
        snap("detalj-upozorenje",m)
        click(m.button(QMessageBox.StandardButton.Ok))
    modal(lambda:file_dialog(lambda:push(o,"Open folder…"),wrong),warn,QMessageBox)
    click(o.buttonCancel)
    p=project("Dodatni",OUT/"podaci/kontrola/hidro.csv")
    method(p.central_widget,"q24")
    calc=calculate(p)
    path=APP/"ponavljanje.csv"
    path.write_text("QA")
    def save(d):
        e=d.findChild(QLineEdit,"fileNameEdit")
        fill(e,str(path),paste=True)
        QTest.qWait(83)
        modal(lambda:key(e,K.Key_Return),lambda m:box("prepisivanje",m),QMessageBox)
        key(d,K.Key_Escape)
    modal(lambda:click(calc.export),save,QFileDialog)
    assert path.read_text()=="QA"
    menu("Ctrl+Q",root=p,shots="meni-zatvori")
    assert not p.isVisible()
    write_table("logovi/"+CASE+"_dopunske.csv",["Stanje","Jezik","Pikseli","Mjerilo","Radna površina","Okvir",
         "Minimum","Maksimiziran","Nedostupna dugmad","Prekratki natpisi","Snimak"],measurements)
    progress(10,"Dodatni dijalozi "+CASE)
if __name__=="__main__":start(scenario)
