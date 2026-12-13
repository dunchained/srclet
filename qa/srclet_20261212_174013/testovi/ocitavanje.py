"""Potpis ocjene pregledanih PNG. Ocjene vrijede samo za pregledane slike i ne prenose se na nove snimke."""
from okvir import *
import ast
from collections import Counter
from oznake import mark

def assess():
    assert OUT.name=="srclet_20261212_174013" and not (OUT/"logovi/paket.json").exists()
    observed={}
    effects={
       "metode-fao56":(True,"Prati mjesece. Ose, naziv i jedinica čitljivi.",[]),
       "metode-mccabe2007":(False,"Između zadnje dvije oznake ST linija se podiže iznad nivoa 100, iako su obje vrijednosti 100. Uočljivo tek na uvećanju.",[1286,259,130,88]),
       "metode-rmse":(False,"Jedan stub, nedostaje jedinica mjere na osi.",[515,219,104,449]),
       "metode-weibull_normal":(True,"Vidi se opadajući niz po vjerovatnoći prevazilaženja, nazivi i jedinica.",[]),
       "raspodjele-weibull_normal-gamma":(False,"Ispravne empirijske tačke. Skala se nastavlja do 120 %. Naslov navodi rangiranje Weibull. Iz grafikona se ne vidi izbor gama raspodjele.",[1315,554,131,104]),
       "jedinice-q24":(False,"Skala vjerovatnoće ide do 120 %. Na vertikalnoj osi se uz q₂₄ koristi mm/mjesec umjesto L/s/ha.",[659,298,160,220]),
       "tok-mccabe2007":(True,"Dugačak niz. Guste oznake i više krivih, vidljive razlike i vremenski redoslijed. Pregled rasporeda, vrijednosti zasebno provjerene u XML-u.",[]),
       "vlastite-QAFAO-QAFAO":(True,"Jedan mjesec, vidljiva jedna označena tačka u ispravnoj skali.",[]),
       "vlastite-stanje-QASTATE":(False,"Za 0, 45, 0, 0 vidi se zaglađeni luk. Dvije posljednje tačke su na osi bez jasno vidljive spojnice. Ne tvrdi se da je zapisan negativan broj.",[1079,519,348,125])}
    findings=[]
    marked=[]
    name="gledano"
    (OUT/"provjere/gledano.jsonl").unlink(missing_ok=True)
    for lang in ("ba","en","fr"):
        for test,(ok,note,loc) in effects.items():
            family,label=test.split("-",1)
            img="snimci/kalk/"+family+"-"+lang+"-"+label+"-graf.png"
            ident="GLED-"+lang+"-"+test
            assert (OUT/img).is_file()
            observed[img]="Pregled grafikona u Calcu"
            path=""
            if loc:
                row=mark([img,ident,*loc,note])
                marked.append(row)
                path=row[-1]
                if family=="jedinice":
                    marked.append(mark([img,ident+"-x",1315,554,131,104,"Gornji kraj skale vjerovatnoće"]))
            book=next(r["Izvoz"] for r in csvdata("inventar/grafikoni.csv") if r["ID"]=="GRAF-"+family+"-"+lang+"-"+label)
            check(ident,"LibreOffice Calc","Vizuelno očitaj grafikon "+label,"Vjeran oblik, jedinica, osi i smislen raspon",note,ok,lang=lang,
                  kind="Vizuelno Calc",data=book,proof=img,group=name,scenario="kalk")
            findings.append([ident,lang,book,img,"PASS" if ok else "FAIL",note,path])
        for prefix,states,description in [
                ("editor",("slozena","grana1","viticaste","korak"),"Detalj formule"),
                ("vlastite",("unos-Xqa","unos-Kqa","unos-QASTATE","Sqa10","rezultat-QAFREQ-QAFREQ"),"Popunjena definicija ili rezultat"),
                ("repovi",("weibull_normal-ekstrem-rezultat","weibull_normal-pola_nula-rezultat"),"Izdvojeni rezultat učestalosti"),
                ("jedinice",("q24-zapis","hs-rezultat"),"Vrijednost ili jedinica rezultata"),
                ("math_lose",("nedovrsen-stepen","eksponent-ponovo","pogresan-rezultat"),"Nepotpuni izraz i obračun"),
                ("ekran_1366_100",("meni-datoteka-0","meni-projekat-0","meni-pomoc-0","meni-metode-1","meni-osnovni-1"),"Kontaktni pregled menija")]:
            for s in states:
                img=f"snimci/{prefix}_{lang}/{s}.png"
                assert (OUT/img).is_file(),img
                observed[img]=description
        for width in (1366,1920):
            case=f"dodatni_{width}_{lang}"
            for label in [*["detalj-"+r["Stanje"] for r in csvdata("logovi/"+case+"_dopunske.csv")],"meni-zatvori-0"]:
                observed[f"snimci/{case}/{label}.png"]="Kontaktni pregled dijaloga ili menija projekta"
    rows=csvdata("inventar/prikaz.csv")
    for r in rows:
        observed[r["Snimak"]]="Kontaktni pregled rasporeda poslije provjere položaja X11"
        r["Vizuelni pregled"]=observed[r["Snimak"]]
    write_table("inventar/prikaz.csv",list(rows[0]),[r.values() for r in rows])
    write_table("inventar/ocjena_grafikona.csv",["ID","Jezik","Knjiga","Dokaz","Status","Opažanje","Oznaka"],findings)
    write_table("inventar/oznake_grafikona.csv",["Oznaka","Izvor","x","y","Širina","Visina","Razlog","Označena slika"],marked)
    if (OUT/"logovi/dodatno_procitano.json").is_file():
        observed.update(read("logovi/dodatno_procitano.json"))
    for img in observed:assert (OUT/img).is_file(),img
    allshots=sorted(rel(s) for s in (OUT/"snimci").rglob("*.png") if s.parent.name!="oznake")
    verdicts=[(i,observed.get(i,"Samo snimljeno"),sha(OUT/i)) for i in allshots]
    old=OUT/"inventar/vizuelni_pregled.csv"
    if old.exists():
        prev={r['PNG']:r["SHA256"] for r in csvdata(old)}
        for i,v,digest in verdicts:
            if i in prev and i in observed:assert prev[i]==digest,"Snimak promijenjen. Ponovi vizuelnu provjeru "+i
    write_table(old,["PNG","Način provjere","SHA256"],verdicts)
    print(len(allshots),len(observed),Counter(observed.values()))
    progress(10,"Ručna ocjena rasporeda i grafikona povezana s otiskom pregledanih PNG. Ostalo izričito označeno.")
if __name__=="__main__":assess()
