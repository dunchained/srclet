"""Prikazi poruka iz dopunske grupe s tri zasebna pokretanja."""
from okvir import *
def extra(issue):
    langs=("ba","en","fr")
    def rows(case):
        return {r[0]:r for l in langs for r in map(json.loads,load("provjere/"+case+"_"+l+".jsonl").splitlines())}
    if not (OUT/"provjere/prenos_fr.jsonl").exists():return
    rub=rows("rubovi")
    for key,file,correction in (
        ("opis","data.json","Nečitljiv opis projekta / Cannot read project details / Description du projet illisible"),
        ("knjiga","data.xlsx","Oštećena radna knjiga / Damaged workbook / Classeur endommagé"),
        ("uredeno","inputs.json","Nečitljiv izmijenjeni niz / Cannot read edited data / Données modifiées illisibles"),
        ("kolone","inputs.json","Nedostaju oznake kolona / Missing column labels / En-têtes de colonnes manquants")):
        tests=[rub["RUB-"+l+"-"+key+"-poruka"] for l in langs]
        if any(t[8]=="FAIL" for t in tests):
            issue("Postojeći projekat → Otvori → "+file+" · "+key,"str(error)",[t[7] for t in tests],"ba/en/fr",
                "Ne imenuje fajl. BA i FR pokazuju izvorni tekst izuzetka. Kod nedostajuće strukture svi jezici pokazuju samo interni ključ.",
                file+" · "+correction,tests[0][-1])
    prn=rows("prenos")
    texts=[prn["PRN-"+l+"-opis"][7] for l in langs]
    if any(t[0]!="Rain" for t in texts):
        issue("Osnovni parametri → QATEXT → Naziv","Korisnički naziv",[t[0] for t in texts],"ba/fr",
              "Korisnik je unio vlastiti naziv Rain. Pri otvaranju se prevodi kao sistemski ključ. Na disku ostaje Rain.",
              "Rain na sva tri prikaza za ovu korisničku definiciju.",prn["PRN-ba-opis"][-1])
    if any("changable" not in t[1] for t in texts):
        issue("Osnovni parametri → QATEXT → Opis","Korisnički tekst",[t[1] for t in texts],"en",
              "Promijenjen dio korisničke oznake u prikazu, na disku ostaje ispravan.",
              "QA čćžšđ · changable/2024 bez zamjene riječi.",prn["PRN-en-opis"][-1])
    forms=rows("obrasci")
    messages=[forms["OBR-"+l+"-changable-zastita"][7][0] for l in langs]
    if any("adjustable" in m for m in messages):
        issue("Promjenjivi parametri → Sačuvaj bez ovlasti → lokacija","OSError 13",
              [m.split(":")[0].strip()+" …/parameters/"+m.split("/parameters/")[-1].split("/")[0]+"/…" for m in messages],
              "en","Nepromjenjivi dio stvarne putanje changable prikazan je kao adjustable. Promjenjivi dijelovi skraćeni su znakom ….",
              "Access denied in parameters/changable/…",forms["OBR-en-changable-zastita"][-1])
    for suffix,where in (("basic-zastita","Osnovni parametri → Sačuvaj"),("changable-zastita","Promjenjivi parametri → Sačuvaj"),
                         ("metoda-zastita","Metode → Sačuvaj"),("primjer-zastita","Metode → Izvezi primjer")):
        tests=[forms["OBR-"+l+"-"+suffix] for l in langs]
        text=[a[7][0] if type(a[7])==list else a[7] for a in tests]
        if any("Permission denied" in a for a in text):
            issue(where+" → zabrana upisa","OSError 13",[a.split(":")[0]+" …" for a in text],
                  "ba/fr","Sirova engleska poruka za grešku pristupa. Izostavljena je samo promjenjiva putanja.",
                  "Nemate dozvolu za upis u ovu mapu. / Vous n’avez pas l’autorisation d’écrire dans ce dossier.",tests[0][-1])
    if (OUT/"provjere/potvrde_fr.jsonl").exists():
        for tag,caption,key,target,wording in (
          ("projekat","Postojeći projekat → Obriši","open_project_delete_message","QA Brisanje 729 č",
           "Trajno obrisati projekat «{naziv}» i sve njegove rezultate? / Permanently delete the project “{name}” and all its results? / Supprimer définitivement le projet « {nom} » et tous ses résultats ?"),
          ("parametra","Osnovni parametri → Obriši","Are you sure you want to delete selected parameter?","QAbox",
           "Obrisati parametar {oznaka}? / Delete the parameter {symbol}? / Supprimer le paramètre {symbole} ?"),
          ("metode","Metode → Obriši","Are you sure you want to delete selected method?","QAsnimak",
           "Obrisati metodu {oznaka}? / Delete the method {symbol}? / Supprimer la méthode {symbole} ?")):
            values=[]
            for lang in langs:
                k="potvrde_" if tag=="projekat" else "dodatni_1366_"
                n="sadrzaj" if tag=="projekat" else "potvrda-"+tag
                shot=next(r for r in map(json.loads,load("logovi/"+k+lang+"_prikaz.jsonl").splitlines()) if r["naziv"]==n)
                values.append(next(b["prikaz"] for b in shot["kontrole"] if b["tip"]=="QLabel" and b.get("prikaz")))
            if any(target not in t for t in values):
                issue(caption+" → Potvrda",key,values,"ba/en/fr","Izostavlja naziv ili oznaku "+target+
                      (". Engleski završava dvotačkom bez naziva." if tag=="projekat" else ". Engleskoj rečenici nedostaje član the."),wording,shot["slika"])
    if (OUT/"provjere/ime_opet_fr.jsonl").is_file():
        cases=rows("ime_opet")
        test=[cases["IME-"+k+"-prije"] for k in langs]
        if all("No such file" in r[7][1] for r in test):
            issue("Odabir metoda → Izračunaj nakon brisanja otvorenog projekta","FileNotFoundError",
                  [r[7][1].split(": '")[0]+": '…/projects/QA Isti naziv/results'" for r in test],"ba/fr",
                  "Ostaje engleski izuzetak. Skraćena je privremena putanja. Za sve jezike jasno povezati grešku s uklonjenim projektom.",
                  "Projekat više ne postoji. / The project no longer exists. / Le projet n’existe plus.",test[0][-1])
    if (OUT/"provjere/skrivene_poruke_fr.jsonl").is_file() and (OUT/"provjere/ime_opet_fr.jsonl").is_file():
        hits=rows("skrivene_poruke")
        t=[hits["POR-"+l+"-veliko"] for l in langs]
        issue("Editor formule → Isprobaj formulu → D × D, D = 1e200","Non-finite result.",[r[7][1] for r in t],
              "ba/fr","Tehnička poruka o prekoračenju je na engleskom.",
              "Rezultat množenja je izvan brojčanog opsega. / Le résultat de la multiplication dépasse la plage numérique.",t[0][-1])
        t=[hits["POR-"+l+"-status"] for l in langs]
        issue("Sačuvani rezultati → Status → kružna veza","Invalid result history.",[r[7] for r in t],"ba/en/fr",
              "Izostavljena je priroda greške. Tekst je ostao na engleskom i vidi se tek na drugoj kartici.",
              "Prethodni rezultati čine krug. Odaberi drugi izvor. / A result refers back to itself. Choose another source. / Les résultats forment une boucle. Choisissez une autre source.",t[0][-1])
