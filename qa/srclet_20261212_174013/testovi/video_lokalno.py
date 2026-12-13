"""Provjera otvaranja video linka u lokalnom Firefoxu. Samo lo, bez pristupa internetu."""
from gui import *
import gui,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from okvir import progress
def scenario(main):
    assert os.environ["DISPLAY"]!=":0"
    assert Path.home()==APP.parent/"profil"
    assert set(s.split(":")[0].strip() for s in Path("/proc/net/dev").read_text().splitlines()[2:])=={"lo"}
    reports=[]
    class Local(BaseHTTPRequestHandler):
        def do_GET(self):
            reports.append((self.path,self.headers.get("User-Agent")))
            body=("<!doctype html><html><title>SRCLET QA video "+LANG+"</title><body><h2>SRCLET</h2><p>QA · "+LANG+" · lokalni test URL</p></body></html>").encode()
            self.send_response(200)
            self.send_header("Content-type","text/html; charset=UTF-8")
            self.send_header("Content-Length",str(len(body)))
            self.end_headers()
            self.wfile.write(body)
    # Standardni preglednik se bira samo za ovaj privatni profil.
    profile=Path.home()/"test-firefox"
    profile.mkdir()
    (profile/"user.js").write_text('user_pref("browser.shell.checkDefaultBrowser",false);\nuser_pref("browser.startup.page",0);\nuser_pref("browser.aboutwelcome.enabled",false);\nuser_pref("browser.startup.homepage_override.mstone","ignore");\n')
    cmd=Path.home()/"qa-firefox"
    cmd.write_text('#!/bin/sh\nexec /usr/bin/firefox --no-remote --profile "' +str(profile)+'" "$@"\n')
    cmd.chmod(0o700)
    os.environ.update(BROWSER=str(cmd),MOZ_ENABLE_WAYLAND="0",MOZ_CRASHREPORTER_DISABLE="1")
    srv=ThreadingHTTPServer(("127.0.0.1",0),Local)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    path="/video?qa="+LANG+"&m=8"
    url=f"http://127.0.0.1:{srv.server_port}"+path
    (APP/"video_url.txt").write_text(url)
    menu("F1")
    win=visible("ManualWindow")
    wait(lambda:win.ready and win.video.isVisible() and str(srv.server_port) in win.video.text(),"vidljiv video URL",20)
    tag=snap("link",win)
    link=win.video
    hits=[]
    link.linkHovered.connect(lambda s:hits.append(s))
    for y in (link.height()//2,link.height()//4,link.height()*3//4):
        for x in range(4,link.width(),12):
            QTest.mouseMove(link,QPoint(x,y),delay=3)
            QTest.qWait(5)
            if hits and hits[-1]:break
        if hits and hits[-1]:break
    if hits and hits[-1]:
        click(link,QPoint(x,y))
    else:
        click(link,QPoint(link.fontMetrics().horizontalAdvance(tr("Video guide")+" · ")+22,link.height()//2))
    end=time.monotonic()+35
    title="SRCLET QA video "+LANG
    wid=""
    while time.monotonic()<end:
        winlist=subprocess.run(["xdotool","search","--onlyvisible","--name",title],timeout=4,capture_output=True,text=True)
        if winlist.stdout.strip():
            wid=winlist.stdout.splitlines()[0]
            break
        QTest.qWait(200)
    if wid:
        QTest.qWait(500)
        tag=snap("preglednik",win,full=True)
        subprocess.run(["xdotool","windowactivate",wid,"key","ctrl+q"],timeout=5)
        QTest.qWait(600)
    srv.shutdown()
    srv.server_close()
    dump("logovi/"+CASE+"_http.json",dict(URL=url,prelaz=hits,zahtjevi=reports,naslov=title if wid else None))
    check("VIDEO-"+LANG,"Uputstvo","Klik na link u SRCLET-u, učitavanje lokalne testne stranice u pregledniku",
          path+" u Firefoxu",[hits,reports,wid],(any(req==path and "Firefox" in agent for req,agent in reports) if wid else "BLOCKED"),
          lang=LANG,proof=tag,kind="GUI X11")
    progress(10,"Uputstvo → Firefox kroz privatni loopback, bez vanjske mreže "+LANG)
if __name__=="__main__":start(scenario)
