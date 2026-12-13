"""Zabilježi stvarno vraćene tekstove servisa i dobavljive opise komandi."""
from gui import *
import gui
from okvir import progress,write_table
from mortys.language_morty import MESSAGES,SOURCES,language as strings
from PyQt6.QtGui import QFontMetrics
import re
def scenario(main):
    all_text={}
    for lang in ("ba","en","fr"):
        set_language(main,lang)
        assert read_language()==lang
        data={k:tr(k) for k in MESSAGES}
        support={c:QFontMetrics(main.font()).inFont(c) for c in "čćžšđČĆŽŠĐêôçâœèéΦ₀₂₄²°CL/s/ha"}
        shot=snap("glavni-"+lang,main)
        bar=main.menuBar()
        tips={}
        for j,a in enumerate(bar.actions()):
            menu=a.menu()
            if not menu:continue
            click(bar,bar.actionGeometry(a).center())
            wait(menu.isVisible)
            for q in menu.actions():
                if q.isSeparator():continue
                if not q.menu():
                    pos=menu.mapToGlobal(menu.actionGeometry(q).center())
                    subprocess.run(["xdotool","mousemove",str(pos.x()),str(pos.y())],timeout=4,check=True)
                    QTest.qWait(810)
                    covers=[z for z in gui.app.topLevelWidgets() if z.isVisible() and z.windowType()==Qt.WindowType.ToolTip]
                    if covers:
                        snap("opis-"+lang+"-"+q.shortcut().toString(),covers[0],full=True)
                        event("opis mišem",q.text(),getattr(covers[0],"text",lambda:"")())
                    tips[q.text()]=[q.toolTip(),q.statusTip(),menu.toolTipsVisible(),q.shortcut().toString()]
            snap("meni-"+str(j)+"-"+lang,menu,full=True)
            key(menu,K.Key_Escape)
        all_text[lang]={"ključevi":data,"stari":strings().copy(),"font":support,"savjeti":tips}
        check("L10N-"+lang+"-znakovi","Glavni prozor","Dostupnost znakova osnovnog fonta","Svi znakovi",
           [k for k,v in support.items() if not v] or "Svi traženi znakovi",all(support.values()),
           kind="Font",lang=lang,proof="inventar/jezici.json")
        check("L10N-"+lang+"-naslovi","Glavni meni","Tekst i metapodatak kratkog opisa","Bez prefiksa Tooltip",
           tips,all("Tooltip " not in v[0] for v in tips.values()),lang=lang,kind="Qt svojstvo",proof="inventar/jezici.json")
    dump("inventar/jezici.json",all_text)
    keys=[]
    for i,(src,expected) in enumerate(MESSAGES.items(),1):
        values=[all_text[code]["ključevi"][src] for code in ("ba","en","fr")]
        tokens=lambda s:sorted(re.findall(r'\{[^{}]*\}|%[sd]|%\d+',s))
        valid=all(v.strip() and tokens(v)==tokens(src) and '�' not in v for v in values) and [values[0],values[2]]==expected
        label=f"TXT-{i:03d}"
        keys.append([label,src,*values,"PASS" if valid else "FAIL"])
        check(label,"Rječnik interfejsa",src,"Neprazne vrijednosti, isti argumenti, BA i FR iz rječnika",
              values,valid,lang="ba/en/fr",kind="Rječnik",proof="inventar/jezici.json")
    write_table("inventar/rjecnik.csv",["ID","Izvor","BA","EN","FR","Struktura"],keys)
    write_table("inventar/stari_kljucevi.csv",["Ključ","Izvor","BA","EN","FR","Ulaz u interface.json"],
       [[k,src,*[all_text[c]["stari"].get(k,"") for c in ("ba","en","fr")],src.strip() in MESSAGES] for k,src in SOURCES.items()])
    progress(6,"Lokalizacija, rječnik i Qt opisi")
if __name__=="__main__":start(scenario)
