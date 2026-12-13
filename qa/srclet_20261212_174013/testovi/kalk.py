"""LibreOffice Calc, zaseban X11 prikaz. Isključivo kopije sintetičkih radnih knjiga."""
from okvir import *
import re
def x(*args,check=True):
    return sp.run(["xdotool",*map(str,args)],text=True,capture_output=True,timeout=4,check=check).stdout.strip()
def wait_title(tag,seconds=28):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        title=x("getactivewindow","getwindowname",check=False)
        if tag.casefold() in title.casefold():return title
        time.sleep(.15)
    raise TimeoutError(x("search","--onlyvisible","--name",".","getwindowname","%@",check=False))
def snap(name):
    path=OUT/"snimci"/CASE/(name+".png")
    path.parent.mkdir(exist_ok=True)
    sp.run(["magick","import","-window","root",str(path)],check=True,timeout=10)
    return rel(path)
from PyQt6.QtWidgets import QApplication
from PyQt6.QtTest import QTest
from PyQt6.QtGui import QImage

def headers_on_screen(image):
    # Dok Calc obrađuje Ctrl+C sadržaj tabele još može biti skriven sivom pozadinom.
    if image.isNull() or image.height()<450 or image.width()<650:return False
    area=image.copy(70,140,min(1500,image.width()-130),240).convertToFormat(QImage.Format.Format_Grayscale8)
    pixels=area.constBits().asstring(area.sizeInBytes())
    return pixels.count(255)>len(pixels)//5 and sum(pixels.count(c) for c in range(0,140,4))>150

def wait_for_sheet(app,mid,timeout=20):
    until=time.monotonic()+timeout
    screen=app.primaryScreen()
    while time.monotonic()<until:
        QTest.qWait(200)
        if headers_on_screen(screen.grabWindow(0).toImage()):
            path=snap(mid)
            if headers_on_screen(QImage(str(OUT/path))):
                return path
    raise TimeoutError("Sadržaj tabele se ne vidi na snimku "+mid)

def select_sheet(app,tag,expected,step,seconds=28):
    """Stvarnim Ctrl+C potvrdi list. Boja okvira ni različiti snimci to ne dokazuju."""
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        wait_title(tag,10)
        x("key","Escape")
        if step:
            x("key","ctrl+Page_Down")
        x("key","ctrl+Home")
        QTest.qWait(170)
        app.clipboard().clear()
        x("key","ctrl+c")
        value=""
        for _ in range(22):
            QTest.qWait(100)
            value=app.clipboard().text().strip()
            if value:break
        x("key","Escape")
        print(tag,"List",step+1,"A1",value,"očekivano",expected,flush=True)
        if value==expected:
            QTest.qWait(650)
            return value
    raise TimeoutError("Calc nije potvrdio prvo polje lista "+tag+" "+expected)

def run():
    assert APP.is_relative_to(TEMP) and os.environ["DISPLAY"]!=":0"
    from openpyxl import load_workbook
    app=QApplication(["QA-grafikoni"])
    profile=Path.home()/"lo-calc"
    args=["libreoffice","-env:UserInstallation="+profile.as_uri(),"--nologo","--norestore","--nofirststartwizard","--view"]
    samples=[("metode","fao56"),("metode","mccabe2007"),("metode","weibull_normal"),("metode","rmse"),
             ("tok","mccabe2007"),("vlastite","stanje-QASTATE"),("raspodjele","weibull_normal-gamma"),
             ("jedinice","q24"),("vlastite","QAFAO-QAFAO")]
    print(sp.check_output(["libreoffice","--version"],text=True))
    os.environ["SAL_USE_VCLPLUGIN"]="gen"
    for lang in ("ba","en","fr"):
        for d,f in samples:
            tag=d+"-"+lang+"-"+f
            if sys.argv[1:] and tag not in sys.argv[1:]:continue
            src=OUT/"izvozi"/(d+"_"+lang)/(f+".xlsx")
            dest=APP/(tag+".xlsx")
            shutil.copyfile(src,dest)
            ch=sha(src)
            parsed=load_workbook(src,read_only=True,data_only=True)
            try:
                first,second=[sheet["A1"].value for sheet in parsed.worksheets]
            finally:parsed.close()
            assert first and second and first!=second
            proc=sp.Popen([*args,str(dest)])
            try:
                title=wait_title(tag)
                time.sleep(.8)
                actual=x("getactivewindow","getwindowname")
                print(title,actual,flush=True)
                if tag not in actual:
                    snap(tag+"-poruka")
                    x("key","Escape")
                    wait_title(tag)
                a=select_sheet(app,tag,first,0)
                front=wait_for_sheet(app,tag+"-tabela")
                b=select_sheet(app,tag,second,1)
                plot=wait_for_sheet(app,tag+"-graf")
                same=sha(src)==ch==sha(dest)
                ok=sha(OUT/front)!=sha(OUT/plot)
                check("LO-"+tag,"LibreOffice","Otvori kopiju i pređi na drugi list preko Ctrl+PageDown",
                      "Otvorena knjiga, različiti prikazi, bez promjene fajla",[title,ok,same,a,b],ok and same,lang=lang,
                      kind="Calc otvaranje",proof=plot,data=rel(src))
                x("key","ctrl+q")
                proc.wait(timeout=12)
            except Exception:
                print("Problem",tag,snap(tag+"-stanje"),flush=True)
                raise
            finally:stop(proc)
    progress(9,"LibreOffice · stvarno otvaranje radnih knjiga i odabir lista")
if __name__=="__main__":run()
