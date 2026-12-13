"""Provjera popunjenih kontrola parametara na osnovu kontaktnog pregleda, nije poređenje po ključu."""
from nalazi_jezika import views, LANGS
from okvir import *
def extra(issue):
    data=[]
    for l in LANGS:
        for k,v in views("dodatni_1920_"+l).items():
            if not k.startswith("parametar-"):continue
            _,kind,sym=k.split("-",2)
            fields=[o["prikaz"] for o in v["kontrole"] if o["tip"]=="QLineEdit"]
            cat=next(o for o in v["kontrole"] if o["tip"]=="QComboBox")
            assert len(fields) in (4,5) and fields[1]==sym
            data.append([kind,sym,l,*fields[:4],fields[4] if len(fields)>4 else "—",cat["odabir"],cat["opcije"],v["slika"]])
    assert len(data)==138
    write_table("inventar/prikaz_parametara.csv",["Katalog","Oznaka","Jezik","Naziv","ID","Jedinica","Opis","Zadano","Kategorija","Izbor","Dokaz"],data)
    def at(typ,sym,idx):
        return [next(r[idx] for r in data if r[0]==typ and r[1]==sym and r[2]==l) for l in LANGS]
    field=at("changable","capacity",8)
    affected=sorted({r[1] for r in data if r[2]=="ba" and r[8]=="Water balance"})
    if field[0]==field[1] or field[1]==field[2]:
        issue("Promjenjivi parametri → "+", ".join(affected)+" → Kategorija","wb · Water balance",field,"ba/fr",
            "Naziv kategorije ostaje na engleskom u popunjenim obrascima i u listi izbora.","Vodni bilans / Water balance / Bilan hydrique",
            at("changable","capacity",10)[0])
    for key,preferred in (("Tmax","Mean monthly maximum air temperature in degrees Celsius"),
                          ("Tmean","Mean monthly air temperature in degrees Celsius"),
                          ("Tmin","Mean monthly minimum air temperature in degrees Celsius")):
        texts=at("basic",key,6)
        if " in degree Celsius" in texts[1]:
            issue("Osnovni parametri → "+key+" → Opis",texts[1],texts,"en","Poslije in ovdje je potrebna množina degrees Celsius.",preferred,at("basic",key,10)[1])
    for key,want in (("M","Calendar month number (1–12)."),("Y","Calendar year of the calculation.")):
        texts=at("basic",key,6)
        if texts[1].startswith("Ordinal number"):
            issue("Osnovni parametri → "+key+" → Opis",texts[1],texts,"en","Nepotrebno zamršen opis. Korisniku je bitan očekivani oblik kalendarskog podatka.",want,at("basic",key,10)[1])
    for key,want in (("uz","Mean daily wind speed at the measurement height in m/s."),
                     ("Φ","Latitude in decimal degrees, positive north of the equator and negative south of it.")):
        texts=at("basic",key,6)
        if '"zu"' in texts[1] or "northern latitude" in texts[1]:
            issue("Osnovni parametri → "+key+" → Opis",texts[1],texts,"en","Nedorečen opis mjerne visine ili predznaka koordinate.",want,at("basic",key,10)[1])
    for key in ("Deficit","dailyDepth"):
        texts=at("basic",key,8)
        if texts[1]=="Rain":
            issue("Osnovni parametri → "+key+" → Kategorija","rain",texts,"ba/en/fr","Kategorija kiše za manjak ili potrebnu dubinu navodnjavanja može se pogrešno tumačiti kao očekivanje mjerenja padavina.",
                "Bilans vode i navodnjavanje / Water balance and irrigation / Bilan hydrique et irrigation",at("basic",key,10)[0])
