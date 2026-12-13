"""Jezička ocjena dodatnih provjera. Izvornik se čuva, privremene putanje prikazujemo skraćeno."""
from okvir import *
import re,functools
LANGS=("ba","en","fr")
@functools.lru_cache(None)
def views(case):
    return {r["naziv"]:r for s in load(f"logovi/{case}_prikaz.jsonl").splitlines() if (r:=json.loads(s))}
def more(issue):
    for seq in ("Ctrl+B","Ctrl+R","Ctrl+E","Ctrl+W","Ctrl+T"):
        rows=[read("logovi/podmeniji_"+l+"_tekst.json")[seq] for l in LANGS]
        if rows[1][2].startswith("Tooltip "):
            issue("Prilagodi → "+seq+" → opis mišem",rows[1][1],[r[2] for r in rows],"en",
                  "Korisnik vidi tehnički prefiks u engleskom opisu.",rows[1][2][8:],rows[1][3])
    def status(area,key,case,state,bad,reason,want,find=""):
        def message(language):
            q=views(case+"_"+language)[state]
            values=[a["prikaz"] for a in q["kontrole"] if a["tip"]=="QLabel" and not a["tekst"] and a.get("prikaz") and find in a["prikaz"]]
            s=values[0]
            if "[Errno" in s and ": '" in s:s=s.split(": '")[0]+" …"
            return s
        issue(area,key,[message(l) for l in LANGS],bad,reason,want,"snimci/"+case+"_ba/"+state+".png")
    machine="Sirova poruka računskog modula umjesto upute šta promijeniti."
    for name,op,reason,want in [
        ("nula","Divide",machine,"Dijeljenje nulom. Provjerite nazivnik. / Division by zero. Check the denominator. / Division par zéro. Vérifiez le dénominateur."),
        ("negativan","Sqrt",machine,"Kvadratni korijen traži broj ≥ 0. / Enter a non-negative radicand. / Le radicande doit être positif ou nul."),
        ("log","Ln",machine,"Argument logaritma mora biti pozitivan. / Enter a positive argument. / L’argument du logarithme doit être strictement positif."),
        ("nedovrsen","Sequence","Naziv čvora izraza ne objašnjava prazno mjesto poslije znaka +.","Dovršite izraz. / Complete the expression. / Complétez l’expression."),
        ("prazno","Nothing","Prazan unos se tretira kao nepoznati simbol.","Unesite formulu. / Enter a formula. / Saisissez une formule.")]:
        status("Vizuelni editor → Isprobaj formulu → "+name,op,"math_lose",name,"ba/en/fr",reason,want)
    grammar="Provjerite sintaksu i dovršite formulu. / Check the syntax and complete the formula. / Vérifiez la syntaxe et complétez la formule."
    number="Unesite broj. / Enter a number. / Saisissez un nombre."
    finite="Unesite konačan broj. / Enter a finite number. / Saisissez un nombre fini."
    for key,area,case,s,want in [
        ("SyntaxError","Metoda → izraz","neispravno_method","nedovrsena-poruka",grammar),
        ("SyntaxError","Metoda → prazan izraz","neispravno_method","prazna-poruka","Unesite formulu. / Enter a formula. / Saisissez une formule."),
        ("SyntaxError","Dodaj korak → izraz","neispravno_step","step-txt",grammar),
        ("float","Promjenjivi parametar → slova","neispravno_param","slova-poruka",number),
        ("float","Metoda → koeficijent","neispravno_step","losbroj-poruka",number),
        ("Divide","Metoda → početno stanje","neispravno_step","stanje0-poruka","Početno stanje sadrži dijeljenje nulom. / Initial state includes division by zero. / L’état initial contient une division par zéro."),
        ("nan","Promjenjivi parametar","neispravno_param","nan-poruka",finite),
        ("inf","Promjenjivi parametar","neispravno_param","beskonacno-poruka",finite),
        ("JSON nan","Metoda → koeficijent","neispravno_step","nan-metoda-poruka",finite),
        ("JSON inf","Metoda → koeficijent","neispravno_step","inf-metoda-poruka",finite)]:
        status(area,key,case,s,"ba/en/fr",machine if key not in ("nan","inf") else "Prikazana je samo ponovljena vrijednost bez dijagnostike.",want)
    for place,tag,case,shot,want in [
        ("Otvaranje vanjskog foldera","2","wizard","bez-json","Nedostaje data.json. / Missing data.json. / Fichier data.json manquant."),
        ("Otvaranje vanjskog foldera","2","wizard","bez-xlsx","Nedostaje data.xlsx. / Missing data.xlsx. / Fichier data.xlsx manquant."),
        ("Novi projekat → naziv","36","wizard","predugo-ime","Skratite naziv projekta. / Shorten the project name. / Raccourcissez le nom du projet."),
        ("Izvoz","13","odrediste","zabrana","Odaberite folder u koji možete pisati. / Choose a writable folder. / Choisissez un dossier accessible en écriture."),
        ("Novi projekat → uvoz","13","konflikti","zabrana-uvoz","Nema dozvole za upis. / Write permission denied. / Écriture refusée."),
        ("Novi projekat → ručni unos","13","konflikti","zabrana-rucno","Nema dozvole za upis. / Write permission denied. / Écriture refusée.")]:
        status(place,"OSError "+tag,case,shot,"ba/en/fr","Sistemska poruka bez prilagođene upute. Tri tačke ovdje zamjenjuju privremenu putanju.",want,"[Errno")
    for key,where,name,want in [
        ("value","kvar_ostecen","bez-polja","U zapisu nedostaje rezultat. / Missing result in record. / Résultat absent de l’enregistrement."),
        ("outputs","praznine","sredina-rezultat","Za ovaj mjesec nema međurezultata. / No intermediate result this month. / Aucun résultat intermédiaire ce mois-ci.")]:
        status("Sačuvani rezultati → nepotpun red",key,where,name,"ba/en/fr","Naveden je samo interni naziv ključa.",want,"'"+key+"'")
    for mid,unit in (("rs_est","MJ/m²/day"),("mae","mm/day"),("mbe","mm/day"),("rmse","mm/day"),("sd2","(mm/day)²")):
        shown=[read(f"logovi/primjeri_{l}_{mid}_tabela.json")["rows"][0][2] for l in LANGS]
        issue("Sačuvani rezultati → "+mid+" → prva vrijednost",unit,shown,"ba/fr","Vremenska jedinica je na engleskom jeziku.",
              unit.replace("day","dan")+" / "+unit.replace("day","jour"),"snimci/primjeri_ba/rezultat-"+mid+".png")
    for key,unit in [("ST","mm"),("q24","L/s/ha"),("qDay","L/s/ha")]:
        def label(l):
            row=next(json.loads(r) for r in load("provjere/jedinice_"+l+".jsonl").splitlines() if json.loads(r)[0]=="DIM-"+l+"-"+key)
            return row[7][2]
        issue("Učestalost → Weibull → "+key+" → rezultat","Jedinica niza",[label(l) for l in LANGS],"ba/en/fr",
              "Greška određivanja fizičke veličine propagira se kroz sva tri prevoda.",unit,
              "snimci/jedinice_ba/"+key+"-zapis.png")
    headers=[]
    for method in csvdata("inventar/metode.csv"):
        mid=method["ID"]
        actual=[];desired=[]
        for l in LANGS:
            q=read("logovi/primjeri_"+l+"_"+mid+"_tabela.json")
            caption=q["details"].split(" · ")
            unit=method["Jedinica"]
            s=method["Naziv"]+" ["+unit+"]"
            values=next(csv.reader(load(f"izvozi/metode_{l}/{mid}.csv").splitlines()))
            v=next(h for h in values if h==s or h.endswith("]"))
            tr=read("inventar/jezici.json")[l]["ključevi"]
            u=tr.get(unit,unit).replace("day",{"ba":"dan","fr":"jour","en":"day"}[l])
            expect=tr.get(method["Naziv"],method["Naziv"])+" ["+u+"]"
            headers.append([mid,l,v,expect,"PASS" if v==expect else "FAIL","izvozi/metode_"+l+"/"+mid+".csv"])
            desired.append(expect);actual.append(v)
        if actual!=desired:
            issue("Izvoz → "+mid+" → naziv i jedinica glavnog rezultata","Složeni naslov",actual,
                  "/".join(l for l,v,w in zip(LANGS,actual,desired) if v!=w),
                  "Složeni naslov zadržava izvorni naziv ili englesku jedinicu. Stabilne oznake ostalih kolona nisu sporni prevodi.",
                  "BA "+desired[0]+" · FR "+desired[2],f"snimci/naslovi_ba/{mid}.png")
    write_table("inventar/naslovi_izvoza.csv",["Metoda","Jezik","Naslov","Prijedlog","Status","Datoteka"],headers)
    # Složena poruka nije dio standardnog skupa statusnih oznaka.
    shown=[next(a["prikaz"] for a in views("dodatni_1366_"+l)["detalj-prepisivanje"]["kontrole"] if a["tip"]=="QLabel" and "ponavljanje.csv" in a.get("prikaz","")) for l in LANGS]
    if shown[0]==shown[1]:
        issue("Izvoz → odabrana postojeća datoteka → pitanje","QFileDialog / QMessageBox",shown,"ba",
              "Nepovratno prepisivanje se potvrđuje na engleskom iako su dugmad na bosanskom.",
              "Datoteka ponavljanje.csv već postoji. Želite li je zamijeniti?","snimci/dodatni_1366_ba/detalj-prepisivanje.png")
    # Vrijednost u datoteci može ostati stabilna. Razlikovati to od vidljivog teksta naziva i dimenzije.
    def unitlabel(unit,l):
        if l=="en":return unit
        if unit=="decimal degrees":return "decimalni stepeni" if l=="ba" else "degrés décimaux"
        return unit.replace("㎡","m²").replace("month","mjesec" if l=="ba" else "mois").replace("day","dan" if l=="ba" else "jour")
    all_names=[]
    def dimensions(place,sym,unit,names,shown,pics,earlier=False):
        desired=[unitlabel(unit,l) for l in LANGS]
        bad="/".join(l for l,v,w in zip(LANGS,shown,desired) if v!=w)
        for l,title,u,w,pic in zip(LANGS,names,shown,desired,pics):
            all_names.append([place,sym,l,title,u,w,"FAIL" if u!=w else "PASS",pic])
        if bad and not earlier:
            issue(place+" → "+sym+" → Jedinica",unit,shown,bad,
                  "Kod fizičke jedinice prikazan bez lokalizovanog objašnjenja. Ovdje je riječ o tekstu dana, mjeseca ili stepena. Standardni simboli ostaju nepromijenjeni.",
                  "BA "+desired[0]+" · FR "+desired[2]+". Čuvati izvorni kod u datoteci.",pics[0])
    params=[csvdata("logovi/katalog_"+l+"_parametri.csv") for l in LANGS]
    for group in zip(*params,strict=True):
        rec=group[0]
        key=rec["Oznaka"]
        folder=rec["Grupa"]
        assert all(item["Oznaka"]==key and item["Grupa"]==folder for item in group)
        dimensions("Osnovni parametri" if folder=="basic" else "Promjenjivi parametri",key,rec["Jedinica"],
               [it["Naziv"] for it in group],[it["Jedinica"] for it in group],
               [f"snimci/dodatni_1920_{l}/parametar-{folder}-{key}.png" for l in LANGS],key=="Deficit")
    for m in csvdata("inventar/metode.csv"):
        mid=m["ID"]
        src=[views("primjeri_"+l)["definicija-"+mid] for l in LANGS]
        values=[[k["prikaz"] for k in record["kontrole"] if k["tip"]=="QLineEdit"] for record in src]
        assert all(v[1]==m["Simbol"] for v in values)
        dimensions("Katalog metoda",mid,m["Jedinica"],[v[0] for v in values],[v[2] for v in values],[v["slika"] for v in src])
    write_table("inventar/lokalizacija_kataloga.csv",["Katalog","Oznaka ili ID","Jezik","Naziv","Jedinica","Predloženi prikaz","Status prikaza jedinice","Snimak"],all_names)
    # Nazivi autora i fizičkih veličina ostaju nepromijenjeni. Opis n je vremensko trajanje.
    for sym,key,langs,description,wish in [
       ("n","Insolation","en","Oznaka n ima jedinicu h/day. Sam izraz ne razlikuje trajanje od energije.","Sunshine duration"),
       ("offset","Station temperature offset","ba/fr","Radi se o aditivnom pomaku u stepenima, a u drugom katalogu naziv je već precizniji.",
        "Temperaturni pomak stanice / Décalage de température de la station")]:
        actual=[next(row["Naziv"] for row in items if row["Oznaka"]==sym and row["Grupa"]=="basic") for items in params]
        issue("Osnovni parametri → "+sym+" → naziv",key,actual,langs,description,wish,
             "snimci/dodatni_1920_"+langs[:2]+"/parametar-basic-"+sym+".png")
    texts=[]
    for lang in LANGS:
        area=load(ROOT/"srclet/manual"/lang/"index.html")
        text=area.split('<details id="formula"')[1].split('</details>')[0]
        texts.append(re.findall(r"<li>(.*?)</li>",text)[1])
    issue("Pomoć → Uputstvo → formula → korak 2","formula",texts,"ba/en/fr",
          "Ponuđen je izbor mjeseca koji se ne pojavljuje ni kad se katalog otvori iz projekta Mlinište s dostupnim mjesecom.",
          "Unesite probne vrijednosti. / Enter sample values. / Saisissez les valeurs d’essai. Dodati izbor mjeseca tek kada postane dostupan.",
          "snimci/pomoc_ba/formula.png")
