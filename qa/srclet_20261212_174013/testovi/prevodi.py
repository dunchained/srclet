"""Tekstovi iz stvarnih prozora, dijagnostike, rječnika i uočenih propusta."""
from collections import defaultdict,Counter
from okvir import *
import re

def run():
    (OUT/"provjere/prevodi.jsonl").unlink(missing_ok=True)
    dictionary=read("inventar/jezici.json")
    langs=("ba","en","fr")
    matches=defaultdict(Counter)
    paths={}
    contexts=defaultdict(set)
    visible={}
    for f in sorted((OUT/"logovi").glob("*_prikaz.jsonl")):
        for rec in load(f).splitlines():
            r=json.loads(rec)
            if not isinstance(r,dict) or r.get("jezik") not in langs:continue
            c=f.stem[:-7]
            if c.startswith("ekran_1366_100_"):visible[c[-2:],r["naziv"]]=r
            for item in r["kontrole"]:
                if item["tekst"] and "prikaz" in item:
                    key=item["tekst"]
                    text=item["prikaz"]
                    if key not in dictionary["ba"]["ključevi"]:continue
                    label=(key,r["jezik"],r["prozor"]+" → "+item["tip"])
                    contexts[key].add(label[2])
                    matches[label][text]+=1
                    paths[label,text]=r["slika"]
    table=[]
    for (src,lang,location),entries in sorted(matches.items()):
        expected=dictionary[lang]["ključevi"][src]
        for text,count in entries.items():
            table.append([location,lang,src,expected,text,count,"PASS" if text==expected else "FAIL",paths[(src,lang,location),text]])
    write_table("inventar/tekst_kontrola.csv",["Lokacija","Jezik","Ključ","Rječnik","Prikaz","Pojave","Slaže se","Dokaz"],table)
    print("Kontrole",len(contexts),Counter(v[-2] for v in table))
    findings=[]
    def issue(place,key,texts,bad,reason,solution,evidence):
        num=f"PRE-{len(findings)+1:02d}"
        assert len(texts)==3
        assert (OUT/evidence).is_file(),evidence
        findings.append([num,place,key,*texts,bad,reason,solution,evidence])
        check(num,place,"Prikaz i značenje",solution,str(texts)+" · "+reason,False,lang=bad,
              kind="Jezički nalaz",proof=evidence,scenario="Prikaz i sadržaj",group="prevodi")
    def get(state,fieldfn):
        return [fieldfn(visible[lang,state]["kontrole"]) for lang in langs]
    def mapped(key):
        return [dictionary[lang]["ključevi"][key] for lang in langs]
    base="snimci/ekran_1366_100_"
    proof=lambda n,l="ba":base+l+"/"+n+".png"
    def customerror(case):
        return [next(json.loads(r)[7] for r in load("provjere/lose_"+lang+".jsonl").splitlines() if json.loads(r)[0]=="BAD-"+lang+"-"+case) for lang in langs]
    for name,repair in [("dug","Red 37 ima 8 umjesto 7 kolona. / La ligne 37 contient 8 colonnes au lieu de 7."),
                         ("kratak","Red 37 ima 6 umjesto 7 kolona. / La ligne 37 contient 6 colonnes au lieu de 7."),
                         ("navodnik","Nedostaje završni navodnik. / Guillemet de fermeture manquant."),
                         ("kodiranje","Znak nije čitljiv. Sačuvajte kao UTF-8. / Caractère illisible. Enregistrez en UTF-8."),
                         ("neispravan","Neispravna XLSX datoteka. / Classeur XLSX non valide.")]:
        issue("Novi projekat → Uvoz → "+name,"Izuzetak čitača",customerror(name),"ba/fr",
              "Engleska dijagnostika u BA i FR, za neke kvarove bez upute za oporavak.",repair,"snimci/lose_ba/"+name+"-pregled.png")
    issue("Uvoz → nedostaje godina","Year / Month",customerror("bez_godine"),"ba/en/fr",
           "Prikazuje internu vrijednost None. Zaglavlja su stabilne oznake, ali poruci nedostaje opis.",
           "Red 2, nedostaje godina (Year). / Row 2, missing year. / Ligne 2, année manquante.","snimci/lose_ba/bez_godine-poruka.png")
    issue("Novi projekat → Pregledaj → filter","QFileDialog",["Directories","Directories","Dossiers"],"ba",
          "Filter foldera ostaje na engleskom.","Folderi",proof("folder"))
    issue("Novi projekat → Pregledaj → lijeva traka","QFileDialog",["Computer","Computer","Ordinateur"],"ba",
          "Qt prikazuje engleski naziv za računar.","Računar",proof("folder"))
    issue("Postojeći projekat → grupa akcija","Do something with selected project...",mapped("Do something with selected project..."),
          "en","Neodređen tekst koji liči na radnu bilješku.","Project actions",proof("otvori","en"))
    issue("Ručni unos i uređivanje → izbor kolone","mm/month",
          get("rucni",lambda c:next(o["odabir"] for o in c if "Deficit" in o.get("odabir",""))),
          "ba/fr","Opis je preveden, vremenska jedinica je ostala engleska.",
          "Koristiti mm/mjesec i mm/mois kao u rezultatima. Deficit ostaje identifikator.",proof("rucni","fr"))
    issue("Osnovni parametri → Deficit → Jedinica","mm/month",["mm/month"]*3,"ba/fr",
          "Polje prikazuje internu jedinicu čak i uz preveden opis.","Zadržati kod pri snimanju, prikazati mm/mjesec i mm/mois.",proof("osnovni"))
    for symbol,meaning in [("Deficit","Manjak vode / Water deficit / Déficit hydrique"),("ET0","Referentna ET / Reference ET / ET de référence")]:
        issue("Editor formule → simbol "+symbol,"Opis izlaza",get("formula",lambda c:next(a for o in c for a in o.get("opcije",[]) if a.startswith(symbol+"  ·"))),
              "ba/en/fr","Zajednički izlaz se opisuje imenom jedne od više metoda koje ga mogu proizvesti.",
              meaning,"snimci/oznake/detalj-formula-ba.png" if symbol=="Deficit" else "snimci/dijalozi_ba/oznaka-ET0.png")
    issue("Novi projekat → naziv → prebacivanje s BA","Invalid project name.",["Naziv projekta nije ispravan.","—","Naziv projekta nije ispravan."],
          "fr","Prilikom prelaska s BA na FR greška je ostala na BA. EN u tom koraku nije prikazan.",
          mapped("Invalid project name.")[2],"snimci/uzivo_ba/poruka-fr.png")
    issue("Editor formule → promjena jezika → Tmax","Maximum temperature",["Tmax  ·  Maksimalna temperatura"]*3,"en/fr",
          "Lista je ostala na početnom jeziku.","Tmax · Maximum temperature / Tmax · Température maximale","snimci/uzivo_ba/simbol-2.png")
    issue("Sačuvani rezultati → historija, promjena s BA","Irrigation hydromodule",["Hidromodul navodnjavanja"]*3,"en/fr",
          "Prethodno popunjene stavke nisu osvježene. Vremena su izostavljena u ovom izvodu.",
          "Irrigation hydromodule / Débit spécifique d’irrigation","snimci/uzivo_ba/historija-2.png")
    issue("Katalog → Prethodni mjesec → prvi naslov","State symbol",get("katalog-2",lambda c:next(o['zaglavlje'][0] for o in c if 'zaglavlje' in o)),
          "ba/en/fr","Naslov širine 100 px skraćen bez dovoljno konteksta. U kolonama je dat puni tekst Qt objekta.",
          "Oznaka / Symbol / Symbole uz opis pri prelasku mišem ili automatski prilagoditi širinu.","snimci/oznake/detalj-katalog-2-fr.png")
    issue("Katalog → Dodaj korak → naslov","QDialog.windowTitle",["Prazan naslov"]*3,"ba/en/fr",
          "Polje naslova je prazno pa upravitelj prozora prikazuje naziv procesa.",
          "Korak formule / Formula step / Étape de calcul",proof("korak","fr"))
    for key,short in (("Settings","Ctrl+S"),("Exit","Ctrl+Q"),("New project","Ctrl+N"),("Open existing project","Ctrl+O"),("About","Ctrl+A"),("Manual","F1")):
        shown=[next(o[0] for o in dictionary[lang]["savjeti"].values() if o[3]==short) for lang in langs]
        if shown[1].startswith("Tooltip "):
            screenshot="snimci/jezik/opis-en-"+short+".png"
            issue("Glavni meni → "+short+" → opis mišem","Tooltip "+key,shown,"en","Tehnički prefiks na engleskom jeziku.",
                  shown[1][8:],screenshot if (OUT/screenshot).exists() else "inventar/jezici.json")
    from nalazi_jezika import more
    more(issue)
    from jezicke_dopune import extra
    extra(issue)
    from novi_prevodi import extra as recent
    recent(issue)
    from dokaz_objave import za_objavu
    findings=[[*r,str(za_objavu(OUT,r[-1]))] for r in findings]
    write_table("PREVODI.csv",["ID","Lokacija","Ključ","BA","EN","FR","Pogođeni jezici","Opis i razlog","Predložena ispravka","Snimak ili zapis","Snimak za javni pregled"],findings)
    progress(6,"Izvori prevoda i stvarni prikaz. Rječnik odvojen od jezičke ocjene.")
if __name__=="__main__":run()
