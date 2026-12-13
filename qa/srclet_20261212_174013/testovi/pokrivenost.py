"""Kontrola inventara prema stvarnim mjerenjima, snimcima i ID-jevima.
Kategorije se ne sabiraju u ukupan broj testova. Isti je dokaz često relevantan za više radnji.
"""
from collections import Counter,defaultdict
from itertools import product
import re,html
from okvir import *
from opseg import SURFACES,ACTIONS,TABS,MENUS
LANGS=["ba","en","fr"]
def entries(text):
    for row in text.splitlines():yield row.split("|")
def status(values):
    x=set(values)
    return next((y for y in ["NOT RUN","BLOCKED","FAIL","PASS","N/A"] if y in x),"NOT RUN")
def summary(d):
    return dict(sorted(Counter(d).items()))

def run():
    matrix_data=matrix()
    missed=set()
    def state(ids,lang):
        items=ids.replace("#",lang).split()
        missed.update("ID "+key for key in items if key not in matrix_data)
        return status(matrix_data.get(k,[None]*8+["NOT RUN"])[8] for k in items)
    def addfile(file):
        if not file or not (OUT/file).is_file():
            missed.add("Datoteka "+str(file))
            return False
        return True
    def shot(lang,key):
        if "/" in key:return "snimci/"+key.replace("#",lang)+".png"
        return views[lang,key]["slika"]
    def cp(key,text):
        return text.replace("#",key)
    views={}
    clicks=defaultdict(Counter)
    menus=defaultdict(Counter)
    for p in sorted((OUT/"logovi").glob("*_akcije.jsonl")):
        for a in map(json.loads,load(p).splitlines()):
            if a[2]=="meni":menus[a[1]][a[3][-1].replace("&","")]+=1
            if a[2]=="klik" and a[3] in ("QPushButton","QCheckBox"):clicks[a[1]][a[4]]+=1
    combos=[]
    controls=[]
    for l in LANGS:
        for name,prefix in [("ekran_1920_100_",""),("dodatni_1920_","+")]:
            path="logovi/"+name+l+"_prikaz.jsonl"
            if not addfile(path):continue
            for a in map(json.loads,load(path).splitlines()):
                key=prefix+a["naziv"]
                if key.startswith(("+detalj-","+parametar-","cijeli-")):continue
                views[l,key]=a
        for (lang,k),s in views.items():
            if l!=lang:continue
            for i,b in enumerate(s["kontrole"]):
                options=b.get("opcije",[])
                if "opcije" in b:
                    combos.append([l,k,s["prozor"],b["tip"],i,b["ime"],b.get("odabir"),len(options),
                                   json.dumps(options,ensure_ascii=False),s["slika"]])
                controls.append([l,k,s["prozor"],b["tip"],i,b["tekst"],b.get("prikaz",b.get("odabir","")),
                                 b.get("aktivan"),b["pozicija"],s["slika"]])
    write_table("inventar/opcije.csv",["Jezik","Stanje","Prozor","Tip","Redni broj u obrascu","Ime","Odabrano","Broj","Opcije početnog prikaza","Snimak"],combos)
    write_table("inventar/kontrole_gui.csv",["Jezik","Stanje","Prozor","Tip","Indeks","Ključ","Prikaz","Aktivna","Položaj","Snimak"],controls)
    surfaces=[]
    commands=[]
    tabdata=[]
    menusdata=[]
    buttons=[]
    notes=[]
    options=[]
    roles={role:label for role,label,*_ in entries(SURFACES)}
    roleviews=defaultdict(list)
    for role,label,cls,key,easy,expanded in entries(SURFACES):
        roleviews[role].append(key)
        for l in LANGS:
            if "/" not in key and ((l,key) not in views or views[l,key]["prozor"]!=cls):
                missed.add(f"Prozor {l} {key} {cls}")
                continue
            p=shot(l,key)
            basic=state(easy,l) if addfile(p) else "NOT RUN"
            full=status([basic,state(expanded,l)])
            surfaces.append([role,label,l,cls,basic,full,cp(l,easy),cp(l,expanded),p])
    for role,additional in [("novi","novi"),("katalog","katalog-1"),("katalog","katalog-2"),
               ("katalog","katalog-3"),("projekat","rezultati"),("opcije","koeficijenti")]:
        roleviews[role].append(additional)
    for l in LANGS:
        seen=set()
        action_list=list(entries(ACTIONS))
        for idx,(role,key,ids,*viewkey) in enumerate(action_list,1):
            available=viewkey or roleviews[role]
            matches=[(k,b) for k in available for b in views.get((l,k),{}).get("kontrole",[])
                    if b["tip"] in ("QPushButton","QCheckBox") and b["tekst"]==key]
            hit=clicks[l][key]
            if not matches or not hit:
                missed.add(f"Dugme {key} {role} {l}, prikaz {bool(matches)}, klikovi {hit}")
                continue
            seen.update((k,key) for k,b in matches)
            screen,b=matches[0]
            file=shot(l,screen)
            commands.append([f"B{idx:02}",b["tip"],role,screen,l,key,b["prikaz"],"",hit,
                             state(ids,l) if addfile(file) else "NOT RUN",cp(l,ids),file])
        for role,keys in roleviews.items():
            for k in keys:
                for b in views.get((l,k),{}).get("kontrole",[]):
                    if b["tip"] not in ("QPushButton","QCheckBox"):continue
                    key=b["tekst"]
                    cls=views[l,k]["prozor"]
                    if cls in ("QFileDialog","QMessageBox"):
                        buttons.append([l,role,k,cls,b["prikaz"],b["aktivan"],shot(l,k)])
                    elif (k,key) not in seen:missed.add("Komanda nije mapirana "+repr((l,role,k,key)))
        for idx,(role,k,ids) in enumerate(entries(TABS),1):
            rec=views.get((l,k),{})
            cards=next((g["kartice"] for g in rec.get("kontrole",[]) if "kartice" in g),[])
            n=int(k[-1]) if k[-1].isdigit() else int(k=="rezultati")
            if not cards or n>=len(cards):
                missed.add(f"Kartica {l} {k}")
                continue
            tabdata.append([f"T{idx:02}",role,k,l,cards[n],state(ids,l),cp(l,ids),shot(l,k)])
        ordered=[c for c in csvdata("inventar/meni.csv") if c["Prečica"]]
        menuIDs={a["Prečica"]:("A%02d"%(i+1),a["Ključ"]) for i,a in enumerate(ordered)}
        for j,k in enumerate(MENUS,1):
            menu=views.get((l,k),{}).get("kontrole",[])
            if not menu or "stavke" not in menu[0]:
                missed.add(f"Meni {l} {k}")
                continue
            m=menu[0]
            children=[]
            for label,tip,short in m["stavke"]:
                if not short:continue
                role="projekat" if k.startswith("+") else "glavni"
                if role=="projekat":
                    idx,key="A12","Close"
                    ids="UI-#-project-Ctrl+Q"
                else:
                    idx,key=menuIDs.pop(short)
                    ids=" ".join(f"UI-#-{f}-{short}" for f in ("key","project","text"))
                    ids+=dict(zip(("Ctrl+E","Ctrl+W","Ctrl+T"),(" CAT-#-meni-eto"," CAT-#-meni-wb"," CAT-#-meni-others"))).get(short,"")
                total=menus[l][label.replace("&","")]
                if not total:missed.add("Izbor menija "+str((l,k,label)))
                result=state(ids,l)
                children.append(result)
                commands.append([idx,"QAction",role,k,l,key,label,short,total,result,cp(l,ids),shot(l,k)])
            menusdata.append([f"M{j:02}",k,l,m["tekst"]," | ".join(v[0] for v in m["stavke"]),
                "PASS" if m["stavke"] and m["aktivan"] and addfile(shot(l,k)) else "NOT RUN",
                status(children) if children else "N/A",shot(l,k)])
        if menuIDs:missed.add("Nepovezane akcije "+str((l,menuIDs)))
    write_table("inventar/prozori.csv",["Uloga","Opis","Jezik","Qt ili Web","Osnovno","Sa dodatnim provjerama","ID osnovno","ID dodatno","Snimak"],surfaces)
    write_table("inventar/komande.csv",["ID","Vrsta","Uloga","Stanje","Jezik","Izvornik","Tekst","Prečica","Klikovi po ključu ukupno","Status","Testovi","Snimak"],sorted(commands))
    write_table("inventar/kartice.csv",["ID","Uloga","Stanje","Jezik","Naziv","Status","Testovi","Snimak"],tabdata)
    write_table("inventar/meniji.csv",["ID","Stanje","Jezik","Ključ","Vidljive stavke","Prikaz","Provjera komandi","Snimak"],menusdata)
    write_table("inventar/sistemska_dugmad.csv",["Jezik","Uloga","Stanje","Klasa","Prikaz","Aktivno","Snimak"],buttons)
    lessons={
        "settings":("TOK-#-01 LIVE-#-zastala-poruka LIVE-#-history-2","Postavke se primjenjuju. Neke već ispisane poruke i sažetak zadržavaju stari jezik."),
        "import":("TOK-#-02 TOK-#-03 TOK-#-04 PR-#-mapiranje","Čarobnjak, putanja i oznake postoje. Učitati primjer workflow.csv."),
        "data":("RUC-#-unos PR-#-ponovo PR-#-ocuvano PR-#-refresh","Dvoklik, dodavanje, validacija ponavljanja i očuvanje originalne knjige rade."),
        "parameters":("OWN-#-unesi-Xqa OWN-#-unesi-Kqa OWN-#-preuzmi","Katalog je u glavnom meniju. Ručni unos naziva i unaprijed odabran koeficijent su mogući."),
        "selection":("TOK-#-05-fao56 TOK-#-05-mccabe2007 TOK-#-05-q24 TOK-#-06 DOC-#-izracun","Uključiti McCabe nakon ET₀. Manjak se prenosi bez dodatnog klika na kolonu."),
        "catalog":("OWN-#-kopija OWN-#-stanje-stanje EX-#-mccabe2007-csv","Koraci, međurezultati i izvoz postoje. Za ostale metode ručno podesiti filter."),
        "formula":("DOC-#-mjesec MATH-#-mliniste DOC-#-sacuvaj DOC-#-ponovo","Izbor mjeseca iz projekta nije ponuđen. Ručni D=34 i d=31 daju 0,12694146."),
        "frequency":("TOK-#-10 SEL-#-N SEL-#-N1 DIST-#-weibull_normal-normal","Izbor perioda ograničen je brojem godina za odabrani mjesec. Za promjenu raspodjele otvoriti parametre prije dodavanja."),
        "results":("TOK-#-09 TOK-#-10 TOK-#-11 VIDEO-# NAST-#-mijesanje","Nastavak na nepromijenjenim ulazima i izvoz rade. Promijenjeni ulazi i stari rezultati mogu se pomiješati.")}
    for l in LANGS:
        source=ROOT/f"srclet/manual/{l}/index.html"
        markup=load(source)
        content=dict(re.findall(r'<details id="(.*?)"[^>]*>(.*?)</details>',markup,re.S))
        if set(content)!=set(lessons):missed.add("Poglavlja "+l)
        for key,area in content.items():
            title=html.unescape(re.search(r"<summary>(.*?)</summary>",area).group(1))
            cmd,desc=lessons[key]
            opentest=f"HELP-{l}-{key}"
            observe=state(opentest,l)
            if not matrix_data.get(opentest,[""]*8)[7].startswith(title):
                missed.add("Naslov "+key+" "+l)
            zoom=state(opentest+"-zoom",l)
            notes.append([key,l,title,len(re.findall(r"<li>",area)),observe,zoom,state(cmd,l),
                          desc,cp(l,cmd),f"snimci/pomoc_{l}/{key}.png",f"snimci/pomoc_{l}/{key}-slika.png"])
    write_table("inventar/uputstvo.csv",["ID","Jezik","Naslov","Koraka","Otvaranje","Uvećanje i zatvaranje","Opisani tok i nastavak","Zapažanje","Testovi","Prikaz","Uvećano"],notes)
    param=[]
    for d in csvdata("inventar/parametri.csv"):
        group,sym=d["Katalog"],d["Oznaka"]
        for l in LANGS:
            key=f"CAT-{l}-{group}-{sym}"
            p=f"snimci/dodatni_1920_{l}/parametar-{group}-{sym}.png"
            param.append([group,sym,l,key,state(key,l) if addfile(p) else "NOT RUN",p])
    write_table("inventar/provjere_parametara.csv",["Katalog","Oznaka","Jezik","ID","Status","Snimak"],param)
    examples=[]
    dist=[]
    methods={r["ID"]:r["Grupa"] for r in csvdata("inventar/metode.csv")}
    nums=csvdata("PRORACUNI.csv")
    for mid,gr in methods.items():
        cases=[r for r in nums if r["Metoda"]==mid and r["Vrsta"]=="Numerika"]
        grtest=[r for r in cases if r["Grupa"] in ("granice","raspodjele","velicina","hladno","domena","kontrola","uparivanje","trajanje","bilans")]
        badtest=[r for r in cases if r["Grupa"]=="neispravno" or r["ID"].startswith(("NUM-PAIR-bezpara-","NUM-PAIR-razdvojeni-","NUM-PAIR-dupli-"))]
        if not grtest or not badtest:missed.add(f"Granični ili neispravni {mid} {len(grtest)} {len(badtest)}")
        for l in LANGS:
            gui=f"EX-{l}-{mid}-run"
            ex=f"NG-{l}-EX-{mid}"
            mini=f"NUM-MIN-{mid}"
            output=state(" ".join("IZV-metode-"+l+"-"+mid+"-"+kind for kind in ("csv","tsv","txt","xlsx")),l)
            examples.append([mid,gr,l,state(gui,l),state(ex,l),state(mini,l),len(grtest),len(badtest),output,gui,ex,
                " ".join(x["ID"] for x in grtest+badtest),matrix_data.get(gui,[""]*11)[10]])
    for rank,law in product([k for k,v in methods.items() if v=="frequency"],["normal","lognormal","weibull","gamma","gumbel","exponential"]):
        cases=[r for r in nums if r["Metoda"]==rank and r["Varijanta"]==law and r["Vrsta"]=="Numerika"]
        grid=[r for r in cases if r["Grupa"]=="pozitivni"]
        edge=[r for r in cases if r["Grupa"]=="raspodjele"]
        periods={(json.loads(r["Postavke"])["month"],json.loads(r["Postavke"])["years"]) for r in grid}
        if periods!=set(product(range(1,13),(2,5,10,20,30))) or len(grid)!=60 or not edge:missed.add("Mreža "+str((rank,law,len(grid),len(edge))))
        gui=f"DIST-#-{rank}-{law}"
        num=f"NG-#-F-{rank}-{law}-mreza-02-10"
        dist.append([rank,law,*[state(gui,l) for l in LANGS],*[state(num,l) for l in LANGS],
               len(grid),sum(r["Status"]=="PASS" for r in grid),len(edge),sum(r["Status"]=="PASS" for r in edge),
               " ".join(r["ID"] for r in edge if r["Status"]!="PASS")," ".join(cp(l,gui+" "+num) for l in LANGS)])
    write_table("inventar/provjere_metoda.csv",["ID","Grupa","Jezik","GUI","Referenca primjera","Minimalni","Granični","Neispravni","Četiri izvoza","GUI test","Numerički test","Granični i negativni ID","Snimak"],examples)
    write_table("inventar/provjere_ucestalosti.csv",["Rangiranje","Raspodjela","GUI BA","GUI EN","GUI FR","Broj BA","Broj EN","Broj FR","Mreža","Mreža PASS","Dodatni","Dodatni PASS","Dodatni odstupanja","Testovi GUI"],dist)
    out={"nepovezano":sorted(missed),"svojstva":len(controls),"izbori":len(combos),"sistemska_dugmad":len(buttons),
        "prozori_osnovno":summary(r[4] for r in surfaces),"prozori_dodatno":summary(r[5] for r in surfaces),
        "komande":summary(r[9] for r in commands),"dugmad":summary(r[9] for r in commands if r[0][0]=="B"),
        "akcije":summary(r[9] for r in commands if r[0][0]=="A"),"kartice":summary(r[5] for r in tabdata),
        "meniji":summary(r[5] for r in menusdata),"poglavlja":summary(r[4] for r in notes),"slike":summary(r[5] for r in notes),
        "uputstvo":summary(r[6] for r in notes),"parametri":summary(r[4] for r in param),
        "metode":summary(r[3] for r in examples),"nezavisni_primjeri":summary(r[4] for r in examples),
        "varijante":summary(status(r[2:8]) for r in dist)}
    dump("inventar/pokrivenost.json",out)
    print(json.dumps(out,ensure_ascii=False,indent=1))
    if missed:raise ValueError("Nepovezano stavki "+str(len(missed)))
    progress(10,"Inventar GUI-ja kontrolisan kroz meni, komande, snimke, korisničke provjere i rezultate.")
if __name__=="__main__":run()
