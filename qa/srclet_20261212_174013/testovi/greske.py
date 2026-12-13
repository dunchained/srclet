"""Generiši registar pregledanog kruga i usporedbu već prikupljenih dokaza.
Ne pretpostavlja vizuelni pregled novog snimka niti ponovo prijavljuje stare greške za noviji kod.
"""
import ast,re,sys,collections
from urllib.parse import quote
from okvir import *
from registar import items

def clean(value):
    text=str(value)
    text=re.sub(r"/var/tmp/srclet[^/ ]+/[^/ ]+/srclet/","<kopija>/",text)
    text=re.sub(r"/var/tmp/srclet[^/ ]+/[^/ ]+/profil/","<profil>/",text)
    return text

def link(label,path):
    assert not Path(path).is_absolute() and (OUT/path).exists(),str(path)
    from dokaz_objave import za_objavu
    asset=za_objavu(OUT,path)
    if asset!=Path(path):
        label+=" (ponovljeni snimak)"
    return "["+label+"]("+quote(str(asset),safe="/._-")+")"
def graph(path):
    from PyQt6.QtGui import QImage
    im=QImage(str(path))
    assert im.width()>=1750 and im.height()>=696,path
    region=im.copy(420,158,1330,538).convertToFormat(QImage.Format.Format_RGBA8888)
    return hashlib.sha256(region.constBits().asstring(region.sizeInBytes())).hexdigest()

def kontrola_natpisa(b):
    podaci=[]
    for lang,br in (("ba",5),("en",6),("fr",6)):
        status=read(b/"logovi"/f"vlastite_{lang}_qaet.json")
        imena=collections.Counter(r["natpis"] for r in status["rezultati"])
        assert len(imena)==status["različiti_natpisi"]==br
        assert status["izvršenja"]==status["različite_datoteke"]==len(status["rezultati"])==8
        assert len({v["datoteka"] for v in status["rezultati"]})==8
        for i,red in enumerate(status["rezultati"],1):
            put=b/red["datoteka"]
            assert sha(OUT/put)==red["sha256"]
            zapis=read(put)
            assert zapis["timestamp"]==red["vrijeme"] and zapis["method"]["name"]==red["naziv"]
            assert red["vrijeme"] in red["natpis"] and red["naziv"] in red["natpis"]
            assert red["Kqa"]==zapis["method"]["parameters"]["Kqa"]==1.25
            assert [p["value"] for p in zapis["rows"]]==red["rezultati"]==[25,50,37.5,12.5]
            podaci.append([lang,i,red["vrijeme"],red["natpis"],imena[red["natpis"]],red["Kqa"],
                           red["rezultati"],str(put),red["sha256"],str(b/status["snimak"])])
    write_table("inventar/brza_serija.csv",["Jezik","Redni broj","UTC","Natpis","Zapisa s tim natpisom",
                "Kqa","Iznosi","Datoteka","SHA256","Snimak"],podaci)

def records(roots,strict=False):
    a=matrix()
    selected={k:r for k,r in sorted(a.items()) if r[8] in ("FAIL","BLOCKED") and k!="START-windows"}
    mapping=collections.defaultdict(list)
    by_key={}
    for k in selected:
        matches=[d for d in items if re.fullmatch(d.regex,k)]
        assert len(matches)==1,(k,[d.key for d in matches])
        d=matches[0]
        mapping[d.key].append(k)
        by_key[k]=d.key
    assert all(mapping[d.key] for d in items),[d.key for d in items if not mapping[d.key]]
    extra=[]
    matches=collections.defaultdict(list)
    compare_graphs=[]
    compare_titles=[]
    from kolone_calc import proof_id
    reviewed={r["PNG"]:r["SHA256 polja"] for l in ("ba","en","fr")
              for r in csvdata("inventar/celije_"+l+".csv")}
    summary={}
    owners={}
    different=[]
    roots=[Path(b) for b in roots]
    for n,b in enumerate(roots):
        name="R"+str(n+1)
        status=read(b/"logovi/paket.json")
        if status["izbor"]=="brza serija QAET":kontrola_natpisa(b)
        if strict:assert status["završen"] and not status["preostalo"],b
        cases={r["ID"]:r for r in csvdata(b/"MATRICA_TESTOVA.csv")}
        invalid={}
        if (OUT/b/"inventar/prikaz.csv").is_file():
            for r in csvdata(b/"inventar/prikaz.csv"):
                if min(ast.literal_eval(r["Okvir"])[2:])<20:invalid[r["ID"]]=r["Okvir"]
        lang={}
        if (OUT/b/"PREVODI.csv").is_file():
            lang={r["ID"]:r for r in csvdata(b/"PREVODI.csv")}
        prim={r["ID"]:r for r in csvdata("PREVODI.csv")}
        actuals=collections.Counter()
        for k,v in cases.items():
            if k in invalid:
                different.append([name,k,"Preskočeno",invalid[k],"Prolazni okvir prije mjerenja X11",str(b/v["Dokaz"])])
                continue
            if k in a and a[k][8]!=v["Status"]:
                different.append([name,k,a[k][8],v["Status"],clean(v["Stvarno"]),str(b/v["Dokaz"])])
            elif k not in a and v["Status"] in ("FAIL","BLOCKED"):
                different.append([name,k,"Nije u prvom krugu",v["Status"],clean(v["Stvarno"]),str(b/v["Dokaz"])])
        for k,row in a.items():
            if k in invalid:continue
            test=""
            proof=""
            if k.startswith("CIT-"):
                if not (OUT/b/row[10]).is_file():continue
                original=reviewed[row[10]]
                replay=proof_id(OUT/b/row[10])
                compare_titles.append([name,k,row[10],str(b/row[10]),original,replay,original==replay])
                if replay!=original:
                    why="Nedostaje prikaz ćelije" if replay is None else "Sadržaj ili prikaz polja se razlikuje"
                    different.append([name,k,row[8],why,"Bez automatizovane ocjene",str(b/row[10])])
                    continue
                value=row[8]
                test="isti pikseli pregledanog zaglavlja"
                proof=str(b/row[10])
            elif k.startswith("GLED-"):
                if not (OUT/b/row[10]).is_file():continue
                original=graph(OUT/row[10])
                replay=graph(OUT/b/row[10])
                compare_graphs.append([name,k,row[10],str(b/row[10]),original,replay,original==replay])
                if replay!=original:
                    different.append([name,k,row[8],"Druga slika","Bez automatizovane ocjene",str(b/row[10])])
                    continue
                value=row[8]
                test="isti pikseli grafikona"
                proof=str(b/row[10])
            elif k not in selected:continue
            elif k.startswith("DUP-") and k not in cases:
                meta="META-"+k[4:]
                if meta not in cases:continue
                proof=str(b/cases[meta]["Dokaz"])
                test="uzorak je provjeren, nema istovremene oznake"
                value="PASS"
            elif k not in cases:continue
            else:
                value=cases[k]["Status"]
                proof=str(b/cases[k]["Dokaz"])
                test=("izdvojena brza serija iste QAET metode i Kqa, osam zapisa" if status["izbor"]=="brza serija QAET"
                      else "ponovljena provjera")
                if k.startswith("PRE-"):
                    if k not in lang or any(prim[k][field]!=lang[k][field] for field in ("Lokacija","Ključ","BA","EN","FR")):
                        different.append([name,k,row[8],value,"Nije isti tekst ili mjesto. Nije ubrojano.",proof])
                        continue
                    if not (OUT/proof).is_file():continue
                    test="isti zapisi teksta uz obnovljen dokaz, ista stručna ocjena"
                if k.startswith("UT-"):
                    test="izvršen neizmijenjeni unittest"
            if k not in selected:continue
            if value not in ("PASS","FAIL","BLOCKED"):continue
            assert (OUT/proof).is_file(),proof
            matches[k].append((name,value,test,proof))
            actuals["uporedivo"]+=1
            actuals["isto" if value==row[8] else "razlika"]+=1
        summary[name]={"putanja":str(b),"cjelina":status["izbor"],"završen":status["završen"],
                     "gotovo":sum(bool(x["gotov"]) for x in status["obrađeno"].values()),"izostavljeno":invalid,
                     "prije":status["početak"],"poslije":status.get("kraj",""),**actuals}
    failed=[]
    missing=[]
    for k,r in selected.items():
        allruns=matches[k]
        again=sum(v[1]==r[8] for v in allruns)
        if not allruns:missing.append(k)
        elif not again:failed.append(k)
        bytest={a:(b,c,p) for a,b,c,p in allruns}
        extra.append([by_key[k],k,r[8],r[3],r[1],r[2],clean(r[6]),clean(r[7]),r[10],len(allruns),again,
                      *[bytest.get(label,("—","—","—"))[index] for label in summary for index in range(3)]])
    table=["Problem","ID","Status","Jezik","Prozor ili metoda","Radnja","Očekivano","Stvarno","Dokaz","Uporedivih ponavljanja","Isti ishod"]
    write_table("inventar/veze_gresaka.csv",table+[label+" "+f for label in summary for f in ("ishod","način","dokaz")],extra)
    write_table("inventar/razlike_krugova.csv",["Krug","ID","Glavni","Ponovljeni","Razlog ili ishod","Dokaz"],different)
    write_table("inventar/poredenje_grafikona.csv",["Krug","ID","Prvi","Drugi","Početni SHA256","Ponovljeni SHA256","Jednako"],compare_graphs)
    write_table("inventar/poredenje_zaglavlja.csv",["Krug","ID","Prvi","Drugi","Početni SHA256","Ponovljeni SHA256","Jednako"],compare_titles)
    collection=dict(ista_polja=sum(v[-1] for v in compare_titles),polja=len(compare_titles),obuhvat=summary,bez_ponavljanja=missing,bez_istog_ishoda=failed,ukupno=len(selected),iste_slike=sum(v[-1] for v in compare_graphs),
                   slike=len(compare_graphs),prioriteti=dict(collections.Counter(d.priority for d in items)))
    dump("logovi/usporedba.json",collection)
    print(collection["prioriteti"],"ukupno",len(selected),"bez ponavljanja",len(missing),missing[:12],"drugačije",failed[:18])
    if strict:assert not missing,missing
    return selected,mapping,matches,collection

def report(selected,mapping,matches,collection):
    count=collection["prioriteti"]
    content=["# SRCLET · pojedinačni nalazi",
      "**"+str(len(items))+" nalaza** za provjereno radno stanje. "+" · ".join(f"{key} {count[key]}" for key in sorted(count))+".",
      "Svaki nalaz grupiše jedan problem. Redovi u [vezi s testovima](inventar/veze_gresaka.csv) daju svaki povezani ID, postupak, stvarni ishod i putanje dokaza za svaki krug. Ukupan broj tih redova je "+str(len(selected))+". Jedan problem se može vidjeti u više jezika, proračuna ili rezolucija. Blokirani Windows je ograničenje okruženja.",
      "[Dokazi za svaki pad i blokadu](izdanje/padovi.csv) dostupni su po ID-ju provjere. Za javno preuzimanje pogledati kolone Arhiva i Javna datoteka, naročito tamo gdje se snimak razlikuje od lokalne kopije zbog prikazane korisničke putanje.",
      "Frekvencija govori koliko je provjera ponovilo isti neuspjeh ili istu blokadu među uporedivim pokušajima. Obuhvata početni krug i samo one dodatne krugove u kojima je ista stavka izvršena. Ne predstavlja vjerovatnoću da će korisnik naići na kvar. Kod kratkih vremenskih razmaka izostanak kolizije broji se kao uspješan pokušaj samo ako je provjerena ista zbirka.",
      "Za statičku ili jezičku ocjenu broje se ponovo prikupljeni dokazi istog teksta i mjesta, uz isti kriterij ocjene. U Calcu se druga slika računa samo uz identične piksele pregledanog područja [grafikona](inventar/poredenje_grafikona.csv) ili [zaglavlja](inventar/poredenje_zaglavlja.csv). To ne predstavlja drugo ručno čitanje. [Razlike i izuzeci](inventar/razlike_krugova.csv) uključuju neupotrebljiva mjerenja okvira iz prvog ponavljanja.",
      "**Siguran postupak.** Pokretanje u nastavku znači pokretanje iz nove, zasebne kopije sa sintetičkim projektima kako je opisano u [PONOVI.md](PONOVI.md). Za direktne računske provjere i testove pokreće se odgovarajući testni proces. Ne pokušavati prekid upisa, brisanje ili zamjenu datoteka na stvarnom projektu.",
      "## Pregled", "| Oznaka | Prioritet | Problem | Redovi | Isti ishod / pokušaji |\n|---|---|---|---:|---:|"]
    details=[]
    izdvojeni={r["Problem"]:r for r in csvdata("inventar/kriticni.csv")} if (OUT/"inventar/kriticni.csv").is_file() else {}
    for d in sorted(items,key=lambda x:(x.priority,x.key)):
        linked=mapping[d.key]
        hits=len(linked)+sum(v[1]==selected[k][8] for k in linked for v in matches[k])
        total=len(linked)+sum(len(matches[k]) for k in linked)
        summary=f"{hits}/{total}"
        ratio=collections.Counter(selected[k][8] for k in linked)
        frequency=", ".join(f"{v} {k}" for k,v in sorted(ratio.items()))
        content[-1]+=f"\n| [{d.key}](#{d.key.lower()}) | {d.priority} | {d.label} | {len(linked)} | {summary} |"
        path=Path(d.fixture)
        if not (OUT/path).exists():path=Path("../..")/path
        proof=d.evidence or selected[linked[0]][10]
        samples=[link(str(proof),proof)]
        proof2=next((selected[k][10] for k in linked if selected[k][10]!=proof and selected[k][10].endswith(".png")),None)
        if proof2:samples.append(link("snimak",proof2))
        if d.key=="G01":samples.append(link("Poređenje tri načina rada","inventar/trag_verzija.csv"))
        if d.key in {"G75", "G61"}:
            radnja = "objasnjenje" if d.key == "G75" else "status"
            samples.extend([link("Dodatno provjerene poruke", "poruke/PREVODI.csv"),
                            link("Zasebna provjera poruke", "poruke/prvi/snimci/poruke_rub_ba/"+radnja+".png")])
        if d.key=="G53":
            samples.extend([link("Iz projekta","uzorak/snimci/uzorak_ba/mliniste-aktivni-editor.png"),
                            link("Zasebno pozvana komponenta","uzorak/snimci/uzorak_ba/mliniste-08.png"),
                            link("Provjere svih mjeseci","uzorak/inventar/uzorak.csv")])
        if d.key=="G35":
            samples.extend([link("Mjerenja pri uvozu","putanje/inventar/putanje.csv"),
                            link("Vidljivi ekran","putanje/snimci/putanja_1_ba/projekat.png"),
                            link("Označena granica ekrana","putanje/snimci/putanja_1_ba/projekat-raspored.png")])
        if d.key in {"G10","G11"}:
            samples.append(link("Ponovni račun gama i Weibullove raspodjele","inventar/prilagodbe.csv"))
            name={"G10":"ekstrem","G11":"pola_nula"}[d.key]
            base="izvozi/repovi_ba/weibull_normal-"+name
            rows=[r for r in csvdata("inventar/svi_izvozi.csv") if r["Izvoz"]==base+".xlsx"]
            result,=rows
            samples.extend([link("Sačuvani rezultat", result["Izvor"]), link("CSV",base+".csv"),
                            link("XLSX",base+".xlsx")])
        if d.key=="G28" and (OUT/"inventar/brza_serija.csv").is_file():
            samples.append(link("Brza serija QAET","inventar/brza_serija.csv"))
            samples.append(link("Ponovi QAET","testovi/ponovi_qaet.py"))
        if len(linked)<=12:
            examples=", ".join("`"+k+"`" for k in linked)
        else:
            examples=", ".join("`"+k+"`" for k in linked[:4])+f" i još {len(linked)-4}"
        examples+=" · "+link("sve veze za "+d.key+" u koloni Problem","inventar/veze_gresaka.csv")
        details.extend([f'<a id="{d.key.lower()}"></a>',f"## {d.key} · {d.priority} · {d.label}",
            f"**Učestalost**  {summary} usporedivih pokušaja. Prvi krug ima {frequency}.",
            "**Ulaz ili skripta**  "+link(d.fixture,path),
            "**Ponavljanje**  "+("Pokreni SRCLET u zasebnoj kopiji. " if d.key not in {"G45","G46","G47","G48","G49","G50","G51"} else "")+d.route,
            "**Očekivano**  "+d.want, "**Dobijeno**  "+d.got, "**Uticaj**  "+d.impact,
            "**Dokaz**  "+" · ".join(samples), "**Povezani testovi**  "+examples,
            "**Mjesto u kodu ili podacima**  "+d.site,"**Osnova ocjene**  "+d.basis,
            "**Preporučena izmjena**  "+d.remedy, "**Regresijska provjera**  "+d.test])
        if d.key in izdvojeni:
            test=izdvojeni[d.key]
            assert test["ID"] in linked and d.priority=="P0"
            details.append("**Zasebna provjera**  Iz korijena repozitorija pokreni `"+test["Komanda"]+
                           "`. U novoj matrici pogledaj `"+test["ID"]+"`. Ishod izdvojenog pokušaja u ovoj verziji je "+
                           test["Pojedinačni"]+". "+link("Popis komandi i dokaza","inventar/kriticni.csv")+".")
    (OUT/"GRESKE.md").write_text("\n\n".join(content+details)+"\n",encoding="utf-8")

if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("krug",nargs="+")
    ap.add_argument("--konacno",action="store_true")
    a=ap.parse_args()
    assert OUT.name=="srclet_20261212_174013" and not (OUT/"logovi/paket.json").exists()
    report(*records(a.krug,a.konacno))
