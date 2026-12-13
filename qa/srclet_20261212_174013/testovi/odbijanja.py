"""Granice kataloga. Svaka grupa radi s novom kopijom i samo sa sintetičkim projektima."""
from unos import *
from okvir import progress
import shutil

def assertion(tag,area,goal,actual,valid,shot,task=None):
    return check("CATNEG-"+LANG+"-"+tag,area,task or tag,goal,actual,valid,proof=shot,kind="GUI katalog")

def hashes(*parts):
    return {str(p.relative_to(APP)):sha(p) for part in parts for p in (APP/part).glob("*/*.json")}

def invalid(c,tag,title,kind="methods",ambiguity=False):
    area="Parametri" if kind=="parameters" else "Katalog metoda"
    old=hashes(kind)
    shot=snap(tag+"-unos",c)
    push(c,"Save changes")
    new=hashes(kind)
    diff=[p for p in new if old.get(p)!=new.get(p)]
    actual=[c.status.text(),diff]
    if diff:
        dump("logovi/"+CASE+"_"+tag+".json",[read(APP/p) for p in diff])
    assertion(tag,area,"Odbijanje i neizmijenjen disk" if not ambiguity else "Upozorenje na konflikt ili onemogućavanje upisa",
         actual,old==new and bool(c.status.text()),snap(tag+"-poruka",c),title)
    return old!=new

def params(main):
    c=catalog("Ctrl+B")
    for tag,symbol,title,unit in [("bez-oznake","","Test","mm"),("bez-imena","QAP","","mm"),
        ("los-simbol","1-qa","Pogrešna","mm"),("dupli-param","PRCP","Duplikat","mm"),("bez-jedinice","QAB","Bez jedinice","")]:
        parameter(c,symbol,title,"Test čćžšđ",unit)
        invalid(c,tag,"Novi osnovni parametar · "+tag,"parameters")
    parameter(c,"QAX","Pokus é","Unos u mm")
    a=saved(c,"QAX","parameters")
    field=c.fields["symbol"]
    assertion("procitaj","Parametri","Simbol postojeće definicije zaključan",field.isReadOnly(),field.isReadOnly(),snap("postojeci",c))
    path=files("parameters")["QAX"][0]
    old=sha(path)
    fill(c.fields["name"],"Odbaci mene")
    if not close_x(c):shortcut(c,"Alt+F4")
    c=catalog("Ctrl+B",main)
    search(c,"QAX")
    assertion("odustani","Parametri","X odbacuje promjene tekstualnog polja",c.fields["name"].text(),
        sha(path)==old and c.fields["name"].text()==a["name"],snap("vraceno",c))
    fill(c.fields["name"],"Novo ime ć")
    fill(c.fields["description"],"Veća zaliha · été")
    select(c.category,"rain")
    changed=saved(c,"QAX","parameters")
    assertion("uredi","Parametri","Sačuvana izmjena i ista putanja",changed,
        changed["category"]=="rain" and read(path)["name"]=="Novo ime ć" and changed["description"]=="Veća zaliha · été",snap("uredi",c))
    wipe(c,False,"odbij-brisanje")
    assertion("ne-brisi","Parametri","Parametar ostaje nakon Ne",path.is_file(),path.is_file(),snap("ostaje",c))
    wipe(c,True,"potvrdi-brisanje")
    assertion("brisi","Parametri","Nestaje sa diska i iz liste","QAX" in files("parameters"),
        not path.exists() and not any(c.list.item(i).text().startswith("QAX ·") for i in range(c.list.count())),snap("obrisano",c))
    parameter(c,"q24","Sudar s metodom","Samo test")
    invalid(c,"sudar-metoda","Parametar istog simbola kao metoda q24","parameters",True)
    push(c,"Close")
    c=catalog("Ctrl+R",main)
    for tag,sym,val in [("slova","QAK","ali"),("prazna-vrijednost","QAK",""),("beskonacno","QAK","inf"),
                        ("nan","QAK","NaN"),("dupli-koef","capacity","130"),("sudar-osnovni","PRCP","2")]:
        parameter(c,sym,"Sintetički član","Greška","1",val)
        invalid(c,tag,"Koeficijent · "+tag,"parameters",tag=="sudar-osnovni")
    parameter(c,"QAK","Ispravka","Oporavak","1","1,75")
    a=saved(c,"QAK","parameters")
    assertion("ispravka-koef","Parametri","Prihvaćen decimalni zarez",a,a["value"]=="1,75",snap("zarez",c))
    push(c,"Close")
    progress(7,"Katalog parametara, greške i oporavak "+LANG)

def methods(main):
    c=catalog()
    for tag,sym,unit,output,formula in [
       ("simbol","Q-1","mm","QAres","D"),("jedinica","QAN","","QAres","D"),("izlaz","QAN","mm","1:","D"),
       ("dupla-metoda","q24","mm","QAres","D"),("nepoznat","QAN","mm","QAres","StoNema + 1"),
       ("nedovrsena","QAN","mm","QAres","D +"),("prazna","QAN","mm","QAres",""),("poziv","QAN","mm","QAres","tan(D)"),
       ("sudar-parametar","PRCP","mm","QAres","D+1"),("samosvoj","QASELF","mm","Deficit","Deficit+1")]:
        begin(c,"others",sym,unit,output,formula)
        invalid(c,tag,"Nova metoda · "+tag,ambiguity=tag in ("sudar-parametar","samosvoj"))
    begin(c,"wb","QANEW","mm","Deficit","max(0, ET0 - PRCP)")
    fill(c.fields["name"],"")
    invalid(c,"ime","Metoda bez imena")
    fill(c.fields["name"],"Oporavak · QA")
    m=saved(c,"QANEW")
    path=files()["QANEW"][0]
    assertion("nakon-greske","Katalog metoda","Nastavak poslije ispravke",m["name"],
               m["name"]=="Oporavak · QA" and path.is_file(),snap("oporavak",c))
    fill(c.formula,"QnewUnknown")
    invalid(c,"zamjena","Neispravnom formulom preko ispravne")
    assert read(path)==m
    key(c,K.Key_Escape)
    if c.isVisible():push(c,"Close")
    c=catalog(w=main)
    search(c,"QANEW")
    assertion("esc","Katalog metoda","Neizmijenjen zapis nakon Escape",c.formula.text(),
       c.formula.text()==m["latex"] and read(path)==m,snap("staro",c))
    select(c.group,"others")
    fill(c.fields["source"],"Premješteni zapis")
    moved=saved(c,"QANEW")
    after=files()["QANEW"][0]
    assertion("premjesti","Katalog metoda","Samo nova grupa i isti ID",
       [after.parent.name,moved["group"],path.exists()],not path.exists() and after.parent.name==moved["group"]=="others" and
       moved["id"]==m["id"] and moved["source"]=="Premješteni zapis",snap("premjesten",c))
    wipe(c,False,"odustani")
    assertion("odustani-metoda","Katalog metoda","Definicija ostaje na disku i listi",after.exists(),
          after.is_file() and c.fields["symbol"].text()=="QANEW",snap("ostaje",c),task="Brisanje, korisnik bira Ne")
    wipe(c,True,"brisanje")
    assertion("brisi-metoda","Katalog metoda","Nestaje samo izabrana definicija",after.exists(),
          not after.exists() and "QANEW" not in files(),snap("obrisano",c))
    search(c,"q24")
    initial=files()["q24"][1]
    fill(c.fields["source"],"Sintetička izmjena dokumentacije")
    fill(c.formula,"D * 10000 / (d * 86400)")
    saved(c,"q24")
    push(c,"Close")
    c=catalog(w=main)
    search(c,"q24")
    mod=files()["q24"][1]
    assertion("isporucena","Katalog metoda","Isti ID i izmijenjena formula pod istom oznakom",
              [mod["id"],mod["latex"],c.fields["source"].text()],mod["id"]==initial["id"] and mod["latex"]==
              "D * 10000 / (d * 86400)" and c.fields["source"].text().startswith("Sintetička"),snap("izmjena-ugradene",c))
    push(c,"Close")
    p=project("QA ugrađena",OUT/"podaci/kontrola/hidro.csv")
    method(p.central_widget,"q24")
    panel=calculate(p)
    v=[r["value"] for r in panel.result["rows"]]
    assertion("isporucena-racun","Odabir metoda","Četiri vrijednosti 0,1 poslije uređivanja",v,
       len(v)==4 and all(abs(a-.1)<1e-11 for a in v),snap("izmjena-racun",p))
    close_project(p)
    progress(7,"Neispravne definicije, izmjena, premještanje i brisanje "+LANG)

def steps(main):
    c=catalog()
    begin(c,"others","QASTEPBAD","mm","QAstep","D+1")
    def badstep(d):
        sym,formula=d.findChildren(QLineEdit)
        for marker,name,txt in [("step-sym","1X","D"),("step-txt","Xkorak","D+")]:
            fill(sym,name)
            fill(formula,txt)
            push(d,"Apply")
            errors=[e.text() for e in d.findChildren(QLabel) if not source(e) and e.text()]
            assertion(marker,"Korak formule","Ispravka je moguća uz poruku",errors,d.isVisible() and bool(errors),snap(marker,d))
        fill(formula,"D * 2")
        push(d,"Apply")
    modal(lambda:push(c,"Add formula step"),badstep)
    assertion("step-repair","Korak formule","Dodan ispravan korak",c.steps.item(0).text(),
           c.steps.count()==1 and "D * 2" in c.steps.item(0).text(),snap("korak-valja",c))
    step(c,"Xkorak","D * 3",False,index=0,cancel=True,shot="korak-odustani")
    assertion("step-esc","Korak formule","Nema izmjene poslije Escape",c.steps.item(0).text(),
           c.steps.count()==1 and "D * 2" in c.steps.item(0).text(),snap("korak-poslije",c))
    scroll_item(c.steps,c.steps.item(0))
    push(c,"Remove row")
    assertion("step-remove","Korak formule","Prazna lista koraka",c.steps.count(),not c.steps.count(),snap("uklonjen",c))
    step(c,"Prviqa","Drugiqa + 1")
    step(c,"Drugiqa","D * 2")
    fill(c.formula,"Prviqa")
    invalid(c,"redoslijed","Korak prije definicije vrijednosti")
    begin(c,"others","QADUPSTEP","mm","QAdup","Oqa")
    step(c,"Oqa","D + 1")
    step(c,"Oqa","2 * D")
    invalid(c,"dvaput","Dva koraka sa istom oznakom",ambiguity=True)
    begin(c,"others","QACYCLE","mm","QAc","Xsljed")
    step(c,"Xsljed","Xsljed + D")
    invalid(c,"rekurzija","Samoreferentan korak bez početnog stanja")
    for tag,idx,k,v in [("bezvrijednosti",1,"k",""),("losbroj",1,"k","abc"),("lose-stanje",2,"QAs","xyNE"),
                         ("stanje0",2,"QAs","1/0"),("ponovljen",1,"k",4),("isti",2,"QAs",7),
                         ("nan-metoda",1,"k","nan"),("inf-metoda",1,"k","inf")]:
        begin(c,"others","QA"+tag.replace("-",""),"mm","QAval","D")
        row(c,idx,k,v)
        if tag in ("ponovljen","isti"):row(c,idx,k,v)
        invalid(c,tag,"Neispravan unos u tabeli · "+tag)
        pairs=c.params if idx==1 else c.state
        if pairs.table.rowCount():
            n=pairs.table.rowCount()
            click(pairs.table.viewport(),pairs.table.visualRect(pairs.table.model().index(0,0)).center())
            push(c,"Remove row")
            assertion(tag+"-remove","Katalog metoda","Uklonjen jedan red s kartice "+str(idx),pairs.table.rowCount(),
                      pairs.table.rowCount()==n-1,snap(tag+"-remove",c))
    push(c,"Close")
    progress(7,"Redoslijed, stanje i granične vrijednosti "+LANG)

def dependency(main):
    c=catalog("Ctrl+B")
    parameter(c,"QATestX","Vlastita vrijednost","Zavisnost")
    saved(c,"QATestX","parameters")
    x=files("parameters")["QATestX"][0]
    push(c,"Close")
    c=catalog(w=main)
    begin(c,"others","QAPRODUCE","mm","PodQA","QATestX + 1")
    upstream=saved(c,"QAPRODUCE")
    begin(c,"others","QACONSUME","mm","PotrosnjaQA","PodQA + 1")
    downstream=saved(c,"QACONSUME")
    push(c,"Close")
    c=catalog("Ctrl+B",main)
    search(c,"QATestX")
    wipe(c,True,"brisi-param-zavisni")
    assertion("zavisi-param","Parametri","Upozoriti na QAPRODUCE ili spriječiti gubitak parametra",
              [x.is_file(),c.status.text()],x.exists() or "QAPRODUCE" in c.status.text(),snap("poslije-param",c))
    push(c,"Close")
    c=catalog(w=main)
    search(c,"QAPRODUCE")
    old=files()["QAPRODUCE"][0]
    wipe(c,True,"brisi-zavisni")
    assertion("zavisi-metoda","Katalog metoda","Spriječiti brisanje ili upozoriti na QACONSUME",
              [old.exists(),c.status.text()],old.exists() or "QACONSUME" in c.status.text(),snap("poslije-metoda",c))
    search(c,"QACONSUME")
    push(c,"Save changes")
    observed=c.status.text()
    assertion("nestalo","Katalog metoda","Prepoznata nepostojeća zavisnost pri ponovnom čuvanju",
            observed,bool(observed) and "PodQA" in observed,snap("nestala-zavisnost",c))
    push(c,"Close")
    dump("logovi/"+CASE+"_odnosi.json",{"prije":[upstream,downstream],"poslije":[m for s,(p,m) in files().items() if s.startswith("QA")]})
    progress(7,"Brisanje korištenih definicija "+LANG)
if __name__=="__main__":start({"param":params,"method":methods,"step":steps,"dependency":dependency}[sys.argv[1]])
