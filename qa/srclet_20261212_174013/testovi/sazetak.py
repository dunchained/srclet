"""Sažetak zatečenog stanja s automatskim provjerama nazivnika i veza. Primjenjiv je samo na ovaj krug."""
import re,sys
from collections import Counter,defaultdict
from okvir import *

def n(v):
    return format(v,",").replace(",",".")
def table(titles,rows,numeric=0):
    def row(values):return "| "+" | ".join(map(str,values))+" |"
    return "\n".join([row(titles),row(["---"]*(len(titles)-numeric)+["---:"]*numeric),*(row(r) for r in rows)])
def dist(rows):
    s=Counter(rows)
    return [n(sum(s.values())),*(n(s[k]) for k in ("PASS","FAIL","BLOCKED","NOT RUN","N/A"))]

def calculations(c):
    totals=defaultdict(list)
    for r in c:totals[r["Vrsta"]].append(r["Status"])
    methods=csvdata("inventar/metode.csv")
    summary=[]
    source=csvdata("inventar/provjere_metoda.csv")
    for ref in methods:
        mid=ref["ID"]
        ex=[r for r in source if r["ID"]==mid]
        dat=[r for r in c if r["Metoda"]==mid]
        assert len(ex)==3 and {r["Jezik"] for r in ex}=={"ba","en","fr"}
        values=[sum(r[name]=="PASS" for r in ex) for name in ("GUI","Referenca primjera","Minimalni","Četiri izvoza")]
        assert values==[3]*4,(mid,values)
        assert all(int(r[k])>0 for r in ex for k in ("Granični","Neispravni"))
        s=Counter(r["Status"] for r in dat)
        assert s["PASS"]>0
        failed=[r["ID"] for r in dat if r["Status"]=="FAIL"]
        summary.append([mid,ref["Naziv"],ref["Grupa"],ref["Jedinica"],ref["Primjer"],3,*values[:2],
                       ex[0]["Minimalni"],ex[0]["Granični"],ex[0]["Neispravni"],values[-1],
                       len(dat),s["PASS"],s["FAIL"],s["N/A"]," ".join(failed)])
    write_table("inventar/ishodi_metoda.csv",["ID","Naziv","Grupa","Jedinica","Primjer","Jezika",
            "Izvršen GUI","Nezavisno potvrđen primjer","Minimalni ulaz","Granični","Neispravni","Po četiri izvoza",
            "Svi slučajevi po ID metode","PASS","FAIL","N/A","Izdvojiti u PRORACUNI po ID provjere"],summary)
    assert len(summary)==28 and len(c)==7059
    assert sum(int(r["Provjera"]) for r in c)==3474884 and sum(int(r["Neuspjeha"]) for r in c)==431
    assert sum(r["Status"]=="FAIL" and r["Glavni izlaz"]=="PASS" for r in c)==60
    assert sum(int(r["Neuspjeha"]) for r in c if r["Status"]=="N/A")==24
    assert sum(r["Grupa"]=="Vlastite" and r["Status"]=="PASS" for r in c)==150
    assert sum(r["Grupa"]=="pozitivni" and r["Vrsta"]=="Numerika" and r["Status"]=="PASS" for r in c)==2160
    body=[[k,*dist(values)] for k,values in sorted(totals.items())]
    body.append(["**Ukupno**",*dist(r["Status"] for r in c)])
    return table(["Vrsta zapisa u PRORACUNI","Ukupno","PASS","FAIL","BLOCKED","NOT RUN","N/A"],body,6)
def matrix_text(data):
    names=sorted({r[9] for r in data.values()})
    write_table("inventar/statusi.csv",["Vrsta provjere","Ukupno","PASS","FAIL","BLOCKED","NOT RUN","N/A"],
        [[key,*(str(x).replace(".","") for x in dist(r[8] for r in data.values() if r[9]==key))] for key in names])
    gui=dist(r[8] for r in data.values() if r[9].startswith("GUI"))
    items=[["Vrste s početkom GUI",*gui],["Sve vrste, uključujući provjere brojeva i dokaza",*dist(r[8] for r in data.values())]]
    po_jeziku = [[lang.upper(), *dist(r[8] for r in data.values() if r[9].startswith("GUI") and r[3] == lang)]
                 for lang in ("ba", "en", "fr")]
    assert all(r[3] in ("ba", "en", "fr") for r in data.values() if r[9].startswith("GUI"))
    return (table(["Zapisi matrice","Ukupno","PASS","FAIL","BLOCKED","NOT RUN","N/A"],items,6)
            + "\n\n" + table(["GUI po jeziku","Ukupno","PASS","FAIL","BLOCKED","NOT RUN","N/A"],po_jeziku,6)
            + "\n\nNa svakom od tri jezika potvrđeno je 25/26 osnovnih scenarija prozora, 6/26 uz dodatne rizike, "
              "52/77 komandi, prikaz 7/7 menija i 6/10 kartica sa svim pridruženim provjerama. "
              "Brojevi redova GUI razlikuju se jer pojedinačne dijagnostičke i dodatne provjere zavise od jezika i ishoda.")+"""

Red GUI obuhvata vrste čiji naziv počinje sa GUI. Mjerenja okvira X11, nezavisna numerika na kliknutim rezultatima, geometrija i jezička ocjena imaju odvojene redove u [raspodjeli po vrstama](inventar/statusi.csv). Matrica broji stabilne provjere glavnog kruga. Ne sabira istu stavku više puta zbog ponavljanja na istom jeziku. Broj neuspjelih ID-jeva je veći od broja različitih problema."""
def protection(strict):
    if not (OUT/"logovi/poslije.json").exists():
        assert not strict
        return "U pripremi je završna kontrola otisaka."
    before=read("logovi/prije.json")
    after=read("logovi/poslije.json")
    a,b=before["content"],after["content"]
    same=all(b.get(k)==v for k,v in a.items()) and all(before[k]==after[k] for k in ("head","branch","diff","staged"))
    assert same
    extra=sorted(set(b)-set(a))
    return (f"Prije objave podudaraju se putanje, sadržaj, prava i vrijeme izmjene svih **{sum(x['count'] for x in a.values())}** ranije zabilježenih datoteka u {len(a)} grupa, uključujući {a['projects']['count']} projektnih datoteka. Početna grana, HEAD, praćene lokalne i pripremljene izmjene podudaraju se. Iz otiska su izuzeti Git metapodaci, virtualna okruženja, predmemorije i izlazni direktorij QA. "+
            ("Tokom provjere izvan QA dodano je " + ", ".join(chr(96)+k+chr(96) for k in extra)+". Sadržaj te nove datoteke nije korišten za promjenu obima zadatka." if extra else "Nema novih datoteka izvan ovog izuzetka.")+
            " Naknadno je zatražen commit i push rezultata. Prikazani HEAD uvijek označava verziju koja je testirana.")
def visual(strict):
    states=csvdata("inventar/vizuelni_pregled.csv")
    marked=sum(len(csvdata(p)) for p in (OUT/"inventar").glob("oznake*.csv"))
    viewed=sum(r["Način provjere"]!="Samo snimljeno" for r in states)
    nthumb=sum(r["Način provjere"].startswith("Dopunski pregled") for r in states)
    assert marked==len(list((OUT/"snimci/oznake").glob("*.png")))
    if strict:
        assert viewed==len(states) and all(len(r["SHA256"])==64 for r in states)
    return (f"Glavni krug ima **{n(len(states))} izvornih PNG**. Vizuelno je pregledano {n(viewed)}/{n(len(states))}, od toga {n(nthumb)} kroz dopunski pregled rasporeda na umanjenim listovima. Samo snimljeno je {len(states)-viewed}. Jednake slike vezane su istim SHA-256. Svaki osnovni ekran i bitno stanje pregledani su uz podatke o geometriji i sadržaju kontrola. Kritični detalji i grafikoni imaju zaseban pregled. Umanjeni listovi služe pregledu rasporeda i vidljivosti. Ne omogućavaju čitanje svakog sitnog slova na svakom ponovljenom snimku. [Popis pregleda i kontrolni zbirovi](inventar/vizuelni_pregled.csv).\\n\\n"+
         f"Izdvojeno je **{marked} označenih kopija** uz originalne slike, koordinatu i razlog. [Osnovne oznake](inventar/oznake.csv) · [Dodatne lokacije](inventar/oznake_dodatne.csv) · [Potvrde](inventar/oznake_potvrde.csv) · [Grafikoni](inventar/oznake_grafikona.csv) · [Zaglavlja](inventar/oznake_naslova.csv). Snimci iz drugih krugova ne preuzimaju ručnu ocjenu prvoga.").replace("\\n","\n")

def trace():
    stats=read("logovi/pracenje.json")
    files=csvdata("inventar/aktivnost.csv")
    ct=Counter(r["Status"] for r in files)
    open_items=[]
    for label,total,seen in stats["obuhvat"]:
        for r in csvdata("inventar/trag_"+label+".csv"):
            if int(r["Broj grupa"]):continue
            fn=r["Metoda"]
            path=r["Datoteka"]
            line=int(r["Red"])
            desc="Izvan traga. Provjeriti u pripadnoj grupi."
            if path.endswith("formula_editor.py"):
                if line in (72,118):desc="U aktivnom katalogu nije proslijeđen probni period. G53."
                if line>=178:desc="FormulaField iz ranijih obrazaca. Nije dio aktivne putanje."
                if line==152:desc="Dodatno provjereno u DP-*-parser. U kopiji bez biblioteke LatexSyntax ispisuje se ReferenceError."
                if line==156:desc="Dodatno provjereno u DP-*-prazno. Kopija q24 s računskim izrazom i razmakom umjesto LaTeX-a."
            if path.endswith("/calculations.py"):
                if fn in {"choose_symbol","edit_formula","run_method","configure_parameters"}:
                    desc="Integracijski u G53 ili dopuni DP. Projekat otvara results_only=True. Vidi trag_dodatni.csv."
                if fn=="export_file":desc="Provjereno u GUI testovima odredišta i izvoza. Ova izvedba nije u tragu."
                if fn=="view_saved":desc="Provjereno u testu oštećenog izlaza. Ova izvedba nije u tragu."
            if path.endswith("/monthly_import.py"):desc="Potvrđeno u korisničkom testu greške upisa ručnog unosa."
            if path.endswith("/method_selection.py"):desc="Provjereno integracijski simulacijom greške drugog upisa."
            open_items.append([label,path,line,fn,r["Tekst poziva"],desc])
    write_table("inventar/izvan_traga.csv",["Grupa","Putanja","Red","Metoda","Poziv","Tumačenje"],open_items)
    hit={k:f"{v}/{t}" for k,t,v in stats["obuhvat"]}
    return f"""**Kod u odnosu na dostupne kontrole.** Pregledano je {len(files)} izvornih datoteka, {ct['Pri pokretanju']} je učitano pri pokretanju, {ct['Učitan naknadno']} naknadno, a {ct['Nije učitan tokom praćenih testova']} nije zabilježeno tokom praćenih putanja. [Izvori](inventar/izvori.csv) i [aktivnost](inventar/aktivnost.csv). Stari prozori za izdvojene grupe metoda, FormulaField i raniji postupak računanja iz panela rezultata ne predstavljaju dodatne dostupne korisničke komande. Aktivni projekat stvara MonthlyCalculations sa results_only=True. Uzorci za odabir probnog mjeseca stižu iz skrivenog puta. Postojeći katalog otvara editor bez njih.

U spojenom tragu procesa zabilježeni su redovi za {hit['kontrole']} [konstrukcija i vezivanja kontrola](inventar/trag_kontrole.csv), {hit['veze']} [veza i prečica](inventar/trag_veze.csv) i {hit['poruke']} [mogućih poruka i izuzetaka](inventar/trag_poruke.csv). To su pozivi iz analize koda, uključujući ugniježđene pozive na istom redu. Izvršenje reda ne garantuje da korisnik vidi poruku. [Razlozi i ograničenja za pozive izvan traga](inventar/izvan_traga.csv). Nema nepovezanih stavki u [kontrolisanom inventaru aktivnog toka](inventar/pokrivenost.json).

Pri dodatnoj provjeri je svih 18 izravnih provjera starijih rutina, neispravnih podataka i simulacije konflikta prošlo. U programu se brojčano prekoračenje pri kvadriranju 10²⁰⁰ odbija i kasnija ispravka na 3,5 daje 12,25. Potpuno prazan katalog pravilno zaustavlja račun. Ciklična veza u historiji je prepoznata, ali 15 osnovnih metoda je ostalo dostupno, uz upozorenje na drugoj kartici [G08](GRESKE.md#g08)."""
def repeats(strict):
    s=read("logovi/usporedba.json")
    if strict:
        assert not s["bez_ponavljanja"]
        assert all(v["završen"] for v in s["obuhvat"].values())
    rows=[]
    for name,v in s["obuhvat"].items():
        rows.append([name,v["cjelina"],Path(v["putanja"]).name,v["gotovo"],
                     "završeno" if v["završen"] else "u toku",v.get("isto",0),v.get("uporedivo",0)])
    x=s["ukupno"]
    yes=x-len(s["bez_ponavljanja"])-len(s["bez_istog_ishoda"])
    coll=s["bez_istog_ishoda"]
    note=("" if not coll and yes==x else
          ("Bez istog ishoda u ponavljanju ostaju " + ", ".join(chr(96)+k+chr(96) for k in coll)+".") if coll else "")
    return (f"""Za **{n(x-len(s['bez_ponavljanja']))}/{n(x)}** neuspjelih i blokiranih provjera osim nedostupne platforme postoji ponavljanje, uz isti ishod barem jednom za **{n(yes)}/{n(x)}**.{(" "+note) if note else ""} Kolizija oznaka zavisi od brzine i sekunde upisa. Namjenska brza serija ima zaseban dokaz. Ponovo je izveden korisnički postupak ili direktan numerički slučaj. Kod prijedloga prevoda upoređen je ponovo prikupljeni dokaz uz isti stručni kriterij. Za grafikone je jednako {s['iste_slike']}/{s['slike']} poređenih područja. Kod zaglavlja se poklapa {s['ista_polja']}/{s['polja']} uzoraka. Različiti ili prerano snimljeni prikazi nisu preuzeli vizuelnu ocjenu prvog kruga. [Pregled po krugovima](logovi/usporedba.json).

"""+table(["Krug","Izbor","Direktorij pod ponavljanje/","Grupe","Stanje","Isti ishod","Uporedivo"],rows,2)+"""

Broj grupa se mijenjao kako su u desetoj fazi dodavane kontrolne provjere. Krug R1 je raniji puni obuhvat s naknadnim dopunama. R2 uključuje praćenje redova. R5 je potpuna provjera komande iz odvojene kopije s novim virtualnim okruženjem. Kratki, nezavisni prolazi za provjeru samih komandi i oporavka nisu dodati broju pojava pojedinačnog problema.""")
def kriticni(strict):
    if not (OUT/"inventar/kriticni.csv").is_file():
        assert not strict
        return "Provjera zasebnih naredbi je u toku."
    from kriticni import provjeri
    rez=provjeri()
    assert rez["nalaza"]==22
    return (f"**Zasebne komande za P0.** Za svaki od {rez['nalaza']} nalaza izabran je jedan stvarni korisnički postupak na bosanskom jeziku. "
            f"U {rez['zasebnih_poziva']} zasebnih poziva iz nove instalacije ponovljeno je {rez['potvrđeno']}/{rez['nalaza']} odabranih padova. "
            "Jedna grupa može otkriti više kvarova. [Popis komandi s ID-jevima](inventar/kriticni.csv), "
            "[zasebne matrice, snimci i dnevnici](izdanje/kriticni.zip) i [otisci](izdanje/kriticni.csv) "
            "omogućavaju ponavljanje po nalazu. Zaštita izvora ISO-04 provjerena je u svakom pozivu. "
            "Ovi dodatni pokušaji prikazani su zasebno i nisu dodati učestalosti u registru ni broju provjera glavnog kruga.")

def render(strict):
    assert OUT.name=="srclet_20261212_174013" and not (OUT/"logovi/paket.json").exists()
    data=matrix()
    cases=csvdata("PRORACUNI.csv")
    lang=csvdata("PREVODI.csv")
    assert len(lang)==153 and all(r["Snimak ili zapis"].endswith(".png") for r in lang)
    if strict:
        assert all(data[k][8]==v for k,v in {"UT-pocetak":"FAIL","UT-sinteticni":"PASS","UT-kraj":"FAIL",
                 "UT-kraj_sinteticni":"PASS","ISO-04":"PASS"}.items())
        assert Counter(r[8] for k,r in data.items() if k.startswith("CIT-"))=={"PASS":3,"FAIL":81}
        assert read("logovi/usporedba.json")["prioriteti"]=={"P0":22,"P1":19,"P2":33,"P3":11}
        assert read("logovi/usporedba.json")["ukupno"]==sum(r[8] in ("FAIL","BLOCKED") and k!="START-windows" for k,r in data.items())
    fields=dict(matrica=matrix_text(data),numerika=calculations(cases),zastita=protection(strict),
               pregled=visual(strict),ponavljanje=repeats(strict),kriticni=kriticni(strict),trag=trace(),izdanje=load("testovi/izdanje.txt").strip())
    article=load("testovi/izvjestaj.predlozak")
    for name,val in fields.items():
        marker="@@"+name+"@@"
        assert article.count(marker)==1
        article=article.replace(marker,val)
    assert not re.search(r"@@\w+@@",article)
    (OUT/"IZVJESTAJ.md").write_text(article,encoding="utf8")
    print(len(article),dist(r[8] for r in data.values()))
if __name__=="__main__":render("--konacno" in sys.argv)
