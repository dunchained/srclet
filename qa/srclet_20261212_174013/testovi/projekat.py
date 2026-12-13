"""Novi i postojeći projekti, potrošne kopije za brisanje, ručni mjesečni unos."""
import shutil
from openpyxl import load_workbook
import gui
from gui import *
from okvir import progress
from uvoz import saved

D=OUT/"podaci"
P=APP/"projects"
archive=OUT/"projekti"/CASE
archive.mkdir(exist_ok=True)

def test(ident,area,action,want,got,ok,path=None,shot=None):
    check("PR-"+LANG+"-"+ident,area,action,want,got,ok,proof=shot or ACTIONS,
          data=rel(path) if path else "Sintetički unos")
def preserve(p):
    shutil.copytree(p,archive/p.name,dirs_exist_ok=True)

def wizard(main):
    menu("Ctrl+N")
    w=visible("ProjectImport")
    for k,text in (("prazno",""),("razmaci","   "),("tacka","."),("dva",".."),("kosa","x/y"),("obrnuta","x\\y")):
        fill(w.name,text)
        click(w.next)
        test("ime-"+k,"Novi projekat","Naziv "+repr(text),"Ostaje na prvom koraku, jasna poruka",w.error.text(),
             bool(w.error.text()) and w.pages.currentIndex()==0,shot=snap("ime-"+k,w))
    name="QA čćžšđ sa razmacima"
    fill(w.name,name)
    file_dialog(lambda:push(w,"Browse…"),None)
    test("odustani-folder","Novi projekat","Odustajanje od izbora foldera","Početni folder",w.folder.text(),w.folder.text()==str(P))
    fill(w.metadata["weather_station_latitude"],"99")
    fill(w.metadata["weather_station_longitude"],"-199")
    fill(w.metadata["weather_station_elevation"],"99999")
    fill(w.metadata["project_description"],"Čćžšđ · testni opis")
    click(w.next)
    test("koordinate","Novi projekat","Koordinate 99°, −199°, 99999 m","Upozorenje",
        f"Otvorena stranica {w.pages.currentIndex()+1} · {w.error.text()}",bool(w.error.text()),shot=snap("koordinate",w))
    click(w.save)
    test("prazan-unos","Novi projekat","Čuvanje bez mjerenja","Jasna poruka",w.error.text(),
          bool(w.error.text()) and not (P/name).exists(),shot=snap("prazan-unos",w))
    file_dialog(lambda:push(w,"Choose data file…"),None,shot="otkaz-fajl")
    test("otkaz-fajl","Novi projekat","Esc u dijalogu datoteke","Nema podataka",len(w.rows),not w.rows)
    preview(w,D/"formati/isti.csv")
    old=len(w.rows)
    preview(w,D/"greske/neispravan.xlsx")
    err=w.error.text()
    shot=snap("ostecen-nakon-dobrog",w)
    click(w.save_close)
    test("zamjena","Novi projekat","Odaberi neispravan fajl nakon valjanog","Nema starih podataka ni čuvanja",
        f"Prije {old}, sada {len(w.rows)}, poruka {err}, nakon pokušaja {w.error.text()}",
        old==36 and not w.rows and not w.table.rowCount() and not (P/name).exists(),D/"greske/neispravan.xlsx",shot)
    click(w.back)
    test("nazad","Novi projekat","Nazad","Svi podaci sačuvani u formi",w.name.text(),
         w.name.text()==name and w.metadata["weather_station_latitude"].text()=="99",shot=snap("nazad",w))
    for k in ("weather_station_latitude","weather_station_longitude","weather_station_elevation"):fill(w.metadata[k],"")
    click(w.next)
    raw=preview(w,D/"greske/rucno.csv")
    for i,key_id in enumerate(["Year","Month","Deficit"]):
        w.table.scrollTo(w.table.model().index(0,i))
        select(w.table.cellWidget(0,i),key_id)
    shot=snap("rucno-mapiranje",w)
    click(w.save_close)
    rows=saved(P/name)
    test("mapiranje","Novi projekat","Ručno mapiranje, preskoči zadnju kolonu, Sačuvaj i zatvori",
        "Jedan red 2024-02, 34 mm, bez teksta i otvaranja prozora",rows,
        rows==[{"Year":2024,"Month":2,"Deficit":34}] and not findwin("ProjectWindow"),D/"greske/rucno.csv",shot)
    preserve(P/name)
    menu("Ctrl+N")
    w=visible("ProjectImport")
    fill(w.name,name)
    click(w.next)
    test("duplo-ime","Novi projekat","Ime koje postoji","Odbijanje i očuvanje podataka",w.error.text(),
        bool(w.error.text()) and saved(P/name)==rows,shot=snap("duplo-ime",w))
    fill(w.name,"a"*260)
    click(w.next)
    if w.pages.currentIndex()==1:
        preview(w,APP/"examples/mliniste.csv")
        click(w.save_close)
    test("dugo","Novi projekat","Naziv od 260 znakova","Kontrolisano odbijanje",w.error.text(),
        w.isVisible() and bool(w.error.text()),shot=snap("predugo-ime",w))
    shot=snap("ime-izvan-ekrana",w,full=True)
    inside=w.screen().availableGeometry().contains(w.frameGeometry())
    test("sirina","Novi projekat","Poruka nakon predugog naziva","Poruka i komande cijele na ekranu",
         f"Prozor {coords(w.frameGeometry())} na ekranu {coords(w.screen().availableGeometry())}",inside,shot=shot)
    closed=close_x(w) if inside else False
    if not closed:key(w,K.Key_Escape)
    menu("Ctrl+N")
    w=visible("ProjectImport")
    shot=snap("novi-x",w,full=True)
    closed=close_x(w)
    test("x","Novi projekat","Zatvaranje na X","Nema novog projekta",closed,
        closed and len(list(P.iterdir()))==1 if closed else "BLOCKED",shot=shot)
    if not closed:key(w,K.Key_Escape)
    w=new("QA odustajanje")
    preview(w,D/"formati/isti.csv")
    push(w,"Cancel")
    test("otkaz","Novi projekat","Odustani u pregledu","Nema foldera","Folder postoji "+str((P/"QA odustajanje").exists()),
         not (P/"QA odustajanje").exists() and not w.isVisible())
    w=new("QA bez foldera")
    click(w.back)
    fill(w.folder,"")
    click(w.next)
    if w.pages.currentIndex()==1:
        preview(w,APP/"examples/mliniste.csv")
        click(w.save_close)
    test("prazan-folder","Novi projekat","Prazno polje foldera","Jasno određeno odredište ili poruka",
         f"Sačuvano u direktoriju aplikacije {(APP/'QA bez foldera').exists()} · {w.error.text()}",
         not (APP/"QA bez foldera").exists() and bool(w.error.text()),shot=snap("prazan-folder",w if w.isVisible() else main))
    if w.isVisible():push(w,"Cancel")
    external=APP.parent/"vanjski"
    external.mkdir()
    w=new("Drugi",folder=external)
    preview(w,APP/"examples/mliniste.csv")
    click(w.save_close)
    second=external/"Drugi"
    preserve(second)
    menu("Ctrl+O")
    op=visible("OpenProjectWindow")
    scroll_item(op.project_list,op.project_list.item(0))
    test("opis","Otvori projekat","Lista, tekst i vanjski folder","Samo interni projekat, pun opis",
         op.label_project_description.text(),op.project_list.count()==1 and op.label_project_description.text()=="Čćžšđ · testni opis",
         shot=snap("opis",op))
    file_dialog(lambda:push(op,"Open folder…"),None)
    test("odustani-vanjski","Otvori projekat","Odustani od foldera","Lista ostala otvorena",op.isVisible(),op.isVisible())
    def warn(folder,code):
        def handle(msg):
            shot=snap(code,msg)
            test(code,"Otvori projekat","Otvaranje nepotpunog foldera","Upozorenje i ostanak na listi",msg.text(),
                bool(msg.text()) and op.isVisible(),shot=shot)
            click(msg.button(QMessageBox.StandardButton.Ok))
        modal(lambda:file_dialog(lambda:push(op,"Open folder…"),folder),handle,QMessageBox)
    bad=external/"nedostaje"
    bad.mkdir()
    warn(bad,"bez-oba")
    shutil.copy2(second/"data.json",bad/"data.json")
    warn(bad,"bez-xlsx")
    (bad/"data.json").unlink()
    shutil.copy2(second/"data.xlsx",bad/"data.xlsx")
    warn(bad,"bez-json")
    file_dialog(lambda:push(op,"Open folder…"),second,shot="vanjski-folder")
    one=visible("ProjectWindow","Drugi")
    test("vanjski","Otvori projekat","Otvori vanjski folder","Naslov i broj mjeseci",one.windowTitle(),
        Path(one.project_path)==second and len(one.calculations.rows)==1,shot=snap("vanjski",one))
    bring(main)
    two=open_project(name)
    n=one.isVisible()+two.isVisible()
    test("dva","Projekat","Drugi projekat uz prvi","Oba prozora otvorena",n,n==2,shot=snap("dva-projekta",two,full=True))
    close_project(two)
    test("poslije-dva","Projekat","Zatvori samo drugi projekat","Prvi može nastaviti",windows(),one.isVisible())
    if one.isVisible():close_project(one)
    progress(5,"Čarobnjak, mapa, folderi i više projekata "+LANG)

def deletion(main):
    for suffix in ("A","B"):
        w=new("Za brisanje "+suffix)
        preview(w,APP/"examples/mliniste.csv")
        click(w.save_close)
    menu("Ctrl+S")
    settings=visible("SettingsWindow")
    bring(main)
    menu("Ctrl+O")
    op=visible("OpenProjectWindow")
    for pos,suffix in enumerate(("A","B")):
        item=next(op.project_list.item(i) for i in range(op.project_list.count()) if op.project_list.item(i).text().endswith(suffix))
        scroll_item(op.project_list,item)
        if pos:
            bring(settings)
            new_lang={"ba":"en","en":"fr","fr":"ba"}[LANG]
            language(settings,new_lang)
            bring(op)
        for yes in (False,True):
            keyid=suffix+"-"+("ok" if yes else "otkazi")
            def confirm(d):
                sn=snap("potvrda-"+keyid,d)
                button=d.button(QMessageBox.StandardButton.Ok if yes else QMessageBox.StandardButton.Cancel)
                text=button.text()
                click(button)
                return sn,text
            shot,txt=modal(lambda:click(op.buttonDeleteProject),confirm,QMessageBox)
            left=[op.project_list.item(i).text() for i in range(op.project_list.count())]
            on_disk=sorted(p.name for p in P.iterdir())
            test("brisanje-"+keyid,"Otvori projekat","Potvrda brisanja "+txt+" · "+read_language(),
                 "Lista i disk jednaki, mijenjaju se samo nakon potvrde",f"{left} / {on_disk}",
                 left==on_disk and (("Za brisanje "+suffix) in left)==(not yes),shot=shot)
        snap("nakon-"+suffix,op)
    click(op.buttonCancel)
    push(settings,"Close")
    progress(5,"Potvrda brisanja i jezik "+LANG)

def manual_fields(d,fields,rows):
    for ident in fields:
        select(d.field,ident)
        push(d,"Add column")
    for i,row in enumerate(rows):
        if i:push(d,"Add row")
        for j,value in enumerate(row):cell(d.table,i,j,value)

def manual(main):
    name="Ručni unos "+LANG
    w=new(name)
    modal(lambda:push(w,"Enter data manually"),lambda d:key(d,K.Key_Escape))
    test("odustani-rucno","Ručni unos","Esc","Povratak bez čuvanja",w.isVisible(),w.isVisible() and not (P/name).exists())
    def fill_data(d):
        manual_fields(d,["Deficit"],[[2023,12,"3,5"],[2024,1,"0"],[2024,2,"25.056"]])
        shot=snap("rucni-unos",d)
        push(d,"Add row")
        click(d.table.viewport(),d.table.visualRect(d.table.model().index(3,0)).center())
        push(d,"Remove row")
        test("ukloni-red","Ručni unos","Dodaj i ukloni red","Tri preostala reda",d.table.rowCount(),d.table.rowCount()==3,shot=shot)
        cell(d.table,1,1,13)
        push(d,"Save data")
        test("neispravan","Ručni unos","Pokušaj čuvanja sa mjesecom 13","Poruka i ostale vrijednosti prisutne",d.error.text(),
            bool(d.error.text()) and d.table.item(2,2).text()=="25.056",shot=snap("mjesec-13",d))
        cell(d.table,1,1,1)
        push(d,"Save data")
    modal(lambda:push(w,"Enter data manually"),fill_data)
    proj=visible("ProjectWindow",name)
    page=proj.central_widget
    loc=P/name
    orig={f:sha(loc/f) for f in ("data.json","data.xlsx")}
    original=saved(loc)
    test("rucni","Ručni unos","Brojevi s tačkom i zarezom","3,5 / 0 / 25,056",
        original,[r["Deficit"] for r in original]==[3.5,0,25.056])
    method(page,"q24")
    panel=calculate(proj)
    old=Path(panel.history.currentData())
    previous=sha(old)
    tab(proj.tabs,0)
    before=set(tree_items(page))
    def remove_all(d):
        for _ in range(3):
            click(d.table.viewport(),d.table.visualRect(d.table.model().index(0,0)).center())
            push(d,"Remove row")
        push(d,"Save data")
        test("zadnji","Uredi podatke","Ukloni sve redove i snimi","Odbijanje praznog skupa bez izmjene",d.error.text(),
            bool(d.error.text()) and not (loc/"inputs.json").exists(),shot=snap("zadnji-red",d))
        key(d,K.Key_Escape)
    modal(lambda:click(page.data_button),remove_all)
    def edit(d):
        fill(d.metadata["weather_station_latitude"],"-95")
        push(d,"Save data")
        test("koordinate-uredi","Uredi podatke","Ispravka latitude","Validacija, sačuvani ostali redovi",d.error.text(),
            bool(d.error.text()) and d.table.rowCount()==3,shot=snap("greska-koordinate",d))
        fill(d.metadata["weather_station_latitude"],"43,55")
        fill(d.metadata["weather_station_elevation"],"410")
        cell(d.table,0,2,"8.75")
        select(d.field,"Tmin")
        push(d,"Add column")
        for i,v in enumerate((-2,0,3)):cell(d.table,i,3,v)
        snap("nakon-unosa",d)
        push(d,"Save data")
    modal(lambda:click(page.data_button),edit)
    now=set(tree_items(page))
    doc=read(loc/"inputs.json")
    test("refresh","Uredi podatke","Prikaz dodatne metode za Tmin","Dostupna procjena pritiska pare",
         f"prije {sorted(before)}, poslije {sorted(now)}","ea_tmin" not in before and "ea_tmin" in now,shot=snap("osvjezeno",proj))
    test("ocuvano","Uredi podatke","Kontrolni sažeci prije i poslije","Isti data.json, data.xlsx i prethodni rezultat",
        orig,all(sha(loc/f)==h for f,h in orig.items()) and sha(old)==previous)
    close_project(proj)
    proj=open_project(name)
    row=proj.calculations.rows[0]
    test("ponovo","Uredi podatke","Ponovno otvaranje","Izmjene iz inputs.json i izvorni Excel",
        f"{row}, {doc['metadata']}",row==doc["rows"][0] and row["Deficit"]==8.75 and row["Tmin"]==-2
        and saved(loc)==original and proj.calculations.meta["weather_station_latitude"]=="43,55",
        shot=snap("ponovo",proj))
    page=proj.central_widget
    method(page,"q24")
    panel=calculate(proj)
    test("novi-proracun","Uredi podatke","Stari i novi obračun","Prvi manjak sada 8,75, stari 3,5",
        [panel.result["rows"][0]["inputs"]["D"],read(old)["rows"][0]["inputs"]["D"]],
        panel.result["rows"][0]["inputs"]["D"]==8.75 and read(old)["rows"][0]["inputs"]["D"]==3.5,
        shot=snap("nakon-proracuna",proj))
    close_project(proj)
    preserve(loc)
    progress(5,"Ručni unos, osvježavanje i ponovno otvaranje "+LANG)
if __name__=="__main__":
    start({"wizard":wizard,"delete":deletion,"manual":manual}[sys.argv[1]])
