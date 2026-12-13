"""Stvarni klikovi u WebEngineu. JavaScript čita samo vidljivu geometriju i stanje DOM-a."""
from gui import *
from okvir import progress
import gui

def hit(web,selector):
    proxy=web.focusProxy() or web
    query="(()=>{let el=document.querySelector("+json.dumps(selector)+");if(!el)return null;let r=el.getBoundingClientRect();return [r.left,r.top,r.width,r.height,innerWidth,innerHeight,scrollY]})()"
    for _ in range(35):
        rect=js(web,query)
        if rect is None:
            raise LookupError(selector)
        x,y,w,h,vw,vh,sy=rect
        if min(y+h,vh)-max(0,y)>12:
            pt=QPoint(round((max(x,0)+min(x+w,vw))/2*web.width()/vw),
                      round((max(0,y)+min(y+h,vh))/2*web.height()/vh))
            event("WebEngine klik",selector,rect)
            click(proxy,pt,pause=100)
            return
        # kretanje za 1 ili 3 reda preko stvarnog točkića virtualnog miša
        pos=web.mapToGlobal(web.rect().center())*web.devicePixelRatioF()
        subprocess.run(["xdotool","mousemove",str(pos.x()),str(pos.y()),"click","--repeat",
            "3" if y>vh+240 or y+h < -240 else "1","5" if y>=vh-12 else "4"],check=True)
        QTest.qWait(110)
    raise TimeoutError((selector,rect))

def verify_manual(main):
    menu("Ctrl+S")
    s=visible("SettingsWindow")
    bring(main)
    menu("F1",shots="meni-pomoc")
    w=visible("ManualWindow")
    web=w.page
    wait(lambda:w.ready and js(web,"document.readyState")=="complete","sadržaj priručnika",18)
    chapters=js(web,"Array.from(document.querySelectorAll('details'),d=>[d.id,d.querySelector('summary').innerText,d.querySelectorAll('li').length,d.querySelector('img').naturalWidth])")
    dump(f"logovi/{CASE}_poglavlja.json",chapters)
    check("HELP-"+LANG+"-start","Uputstvo","Offline učitavanje","Devet poglavlja i devet slika",
          chapters,len(chapters)==9 and all(c[3]>0 for c in chapters),proof=snap("uputstvo",w,settle=400))
    for i,(cid,title,n,width) in enumerate(chapters):
        exp=f"document.querySelector('#{cid}').open"
        if js(web,exp):
            hit(web,"#"+cid+" summary")
            wait(lambda:not js(web,exp),"sklapanje")
        hit(web,"#"+cid+" summary")
        wait(lambda:js(web,exp),"otvaranje "+cid)
        shot=snap(cid,w)
        test=js(web,"document.querySelector('#"+cid+" ol').innerText")
        check("HELP-"+LANG+"-"+cid,"Uputstvo","Otvori "+cid,"Naslov, koraci i slika",
            f"{title} · {n} koraka · širina {width}",bool(title and n>=3 and width>0 and len(test)>100),proof=shot)
        hit(web,"#"+cid+" figure button")
        wait(lambda:js(web,"document.querySelector('dialog').open && document.querySelector('dialog img').naturalWidth>0"),"uvećanje")
        source=js(web,"document.querySelector('dialog img').src.split('/').pop()")
        shot=snap(cid+"-slika",w,settle=100)
        if i%2:
            key(web.focusProxy() or web,K.Key_Escape)
        else:
            hit(web,"dialog button")
        wait(lambda:not js(web,"document.querySelector('dialog').open"),"zatvaranje slike")
        check("HELP-"+LANG+"-"+cid+"-zoom","Uputstvo","Uvećaj i zatvori","Slika odgovara poglavlju",source,
              source==cid+".png",proof=shot)
        hit(web,"#"+cid+" summary")
        wait(lambda:not js(web,exp),"zatvaranje "+cid)
    for cid in ["settings","formula"]:
        hit(web,"#"+cid+" summary")
    opened=lambda:js(web,"Array.from(document.querySelectorAll('details[open]'),d=>d.id)")
    before=opened()
    for j,code in enumerate(("ba","en","fr","ba")):
        bring(s)
        language(s,code)
        bring(w)
        wait(lambda:w.ready and web.url().path().endswith("/"+code+"/index.html")
            and js(web,"document.documentElement.lang")=={"ba":"bs","fr":"fr","en":"en"}[code],"promjena sadržaja",12)
        QTest.qWait(175)
        after=opened()
        check("HELP-"+LANG+"-live-"+str(j),"Uputstvo","Jezik sa dva otvorena poglavlja",before,after,
          before==after==["settings","formula"],lang=code,proof=snap("uzivo-"+str(j)+"-"+code,w))
    bring(s)
    language(s,LANG)
    push(s,"Close")
    bring(w)
    wait(lambda:w.ready and web.url().path().endswith("/"+LANG+"/index.html"),"povratak")
    video=APP/"video_url.txt"
    for name,value,show in [("prazan","",False),("valjan","https://example.org/qa?v=1&v2=2",True),
          ("nevaljan","ftp://example.org/video",False),("bez-hosta","https:///qa",False),
          ("tekst","ovo nije URL",False),("izmjena","http://example.org/drugi",True),("obrisan",None,False),
          ("obnovljen","https://example.org/obnova",True)]:
        if value is None:video.unlink()
        elif name in ("izmjena","nevaljan"):
            tmp=video.with_suffix(".qa")
            tmp.write_text(value)
            tmp.replace(video)
        else:video.write_text(value)
        try:
            wait(lambda: w.video.isVisible()==show and (not show or value.split("?")[0] in w.video.text()),"video",2)
        except TimeoutError:pass
        QTest.qWait(130)
        check("HELP-"+LANG+"-video-"+name,"Uputstvo","Promjena video_url.txt · "+name,
            f"Vidljivost {show}",f"{w.video.isVisible()} · {w.video.text()}",
            w.video.isVisible()==show and (not show or value.split("?")[0] in w.video.text()),proof=snap("video-"+name,w))
    closed=close_x(w)
    check("HELP-"+LANG+"-x","Uputstvo","Zatvori na X","Zatvoreno",closed,closed if closed else "BLOCKED",proof=ACTIONS)
    progress(5,"Uputstvo i video adresa "+LANG)

if __name__=="__main__": start(verify_manual)
