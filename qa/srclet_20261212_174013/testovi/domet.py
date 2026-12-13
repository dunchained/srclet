"""Pokušaj ponavljanja domenskih nalaza modula s podacima koji se mogu uvesti."""
from okvir import *
# Izostavljene su oznake koje nisu u katalogu za uvoz. Očuvane su sve komponente predmetnog izraza.
CASES=[
("D-1","dnevni","Year Month dailyDepth","q_daily","dailyDepth = −1 mm/dan"),
("fao-rn-ea","para","Year Month z Rn ea u2 Tmax Tmin G","fao56","ea = −1 kPa"),
("fao-zracenje","zracenje","Year Month Tmax Tmin Φ z u2 RHmean G Rs","fao56","Rs = −5 MJ/m²/dan"),
("pogresno-turc","turc","Year Month Tmax Tmin Tmean RHmean Rs","turc","Rs = −1 MJ/m²/dan"),
("pogresno-hs","ra","Year Month Tmax Tmin Tmean Ra kRs offset","hs ahs traj atraj rs_est","Ra = −5 MJ/m²/dan"),
("pogresno-ahs","krs","Year Month Tmax Tmin Tmean Ra kRs","ahs","kRs = −1"),
("mraz-hs","hladno","Year Month Tmax Tmin Tmean Ra kRs offset","hs ahs traj atraj","Tmean = −24 °C, formula daje negativnu ET"),
("pogresno-thor_printed","indeks","Year Month Tmax Tmin Tmean heatIndex","thor_printed","I = 0 uz Tmean = 16 °C")]
def create():
    directory=OUT/"podaci/domet"
    directory.mkdir(exist_ok=True)
    inputs=read("podaci/serije.json")
    rows=[]
    for source,key,fields,codes,why in CASES:
        filename=directory/(key+".csv")
        header=fields.split()
        with filename.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=header,extrasaction="ignore")
            writer.writeheader()
            for r in inputs[source]:
                assert all(k in r for k in header)
                writer.writerow(r)
        rows.append([key,rel(filename),source,codes,why,"sintetički",sha(filename)])
    write_table("podaci/domet/opis.csv",["Test","Ulaz","Ključ u serije.json","Metode","Razlog","Porijeklo","SHA256"],rows)
if __name__=="__main__":create()
