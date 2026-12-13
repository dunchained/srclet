"""Kontrolne vrijednosti prema literaturi, bez uvoza SRCLET ili učitavanja definicija metoda."""
from calendar import monthrange
from datetime import date
from math import sin,cos,asin,pi,radians,exp,expm1,sqrt,log,fsum
from statistics import fmean
from functools import lru_cache
from collections import defaultdict
from ucestalost import analyse,POZICIJE

ET=("fao56","thor","thor_printed","turc","hs","traj","ahs","atraj")
WB=("thor_wb","palmer","alley","dingman","mccabe2007")
STATS=("mbe","sd2","mae","rmse","r2")
SOURCES={
    "fao56":"D40–45 (2–23), FAO 56 pogl. 3–4","thor":"D59 §5.1.5, PyETo 0.2",
    "thor_printed":"D46 (24–26)","turc":"D46 (27)","hs":"D47 (28)","traj":"D47 (29)",
    "ahs":"D47 (28), D83 T16","atraj":"D47 (29), D83 T16","q24":"D53 (37)","q_daily":"D53 (36)",
    "ea_tmin":"D56 (43)","rs_est":"D56 (44)","thor_wb":"D48 sl. 11, zaliha","palmer":"D48–49 sl. 12, P7 (1–2)",
    "alley":"D49–50 sl. 13, TM i A84","dingman":"D50–51 sl. 14, DG315 7B3-2…11",
    "mccabe2007":"D51 sl. 15, USGS str. 1–3","mbe":"D55 (38)","sd2":"D55 (38–39)",
    "rmse":"D55 (40)","mae":"D55 (41)","r2":"D55 (42)",
    **{name:"D52–53 ("+str(i)+"), QP" for i,name in enumerate(POZICIJE,30)}}
# Prepisano iz slike tabele, štampana str. 83, red Sanski M. proširen na puno ime.
STATIONS={"Mostar":(.16,23.5),"Bijeljina":(.12,13.6),"Banja Luka":(.13,15.5),"Doboj":(.12,13.8),
          "Sanski Most":(.12,14.2),"Jajce":(.13,15.5),"Zenica":(.12,14.2),"Tuzla":(.13,14.4),
          "Sarajevo":(.14,17.6),"Bugojno":(.13,14.8),"Bihać":(.14,16.7),"Livno":(.14,18.1),
          "Drvar":(.13,15.4),"Sokolac":(.13,15),"Ivan Sedlo":(.15,15.4),"Bjelašnica":(.20,24.3)}
def period(r):return f"{int(r['Year']):04}-{int(r['Month']):02}"
def days(r):return monthrange(int(r["Year"]),int(r["Month"]))[1]
def temp(r):
    if r.get("Tmean") is not None:return r["Tmean"]
    if None not in (r.get("Tmax"),r.get("Tmin")):return (r["Tmax"]+r["Tmin"])/2
def index(r):return int(r["Year"])*12+int(r["Month"])
def mean_or(a,b):return a if a is not None else b

@lru_cache(maxsize=50000)
def sun(year,month,lat,day=15):
    """D41–43. Ugao dobiven preko arcsin umjesto arccos."""
    if not -90<=lat<=90:raise ValueError("Širina")
    j=(date(year,month,day)-date(year,1,1)).days+1
    theta=pi*j/182.5
    dec=.409*sin(theta-1.39)
    p=radians(lat)
    u=sin(p)*sin(dec)
    v=cos(p)*cos(dec)
    h=pi/2+asin(min(1,max(-1,u/v)))
    hours=h*24/pi
    solar=60*.082*(1+.033*cos(theta))*(hours*u+(24/pi)*v*sin(h))
    return solar,hours

def vapor(t,coef=.6108):
    return coef*exp(17.27*(1-237.3/(237.3+t)))

def pm(r,tmap,meta,p):
    t=temp(r)
    low=r.get("Tmin")
    high=r.get("Tmax")
    z=mean_or(r.get("z"),meta.get("weather_station_elevation"))
    lat=mean_or(r.get("Φ"),meta.get("weather_station_latitude"))
    if None in (t,low,high,z):return None
    z=float(z)
    if not -500<=z<=9000 or high<low:raise ValueError("Temperatura ili visina")
    # FAO pogl. 3, (7), (8), (11)–(13) i (17)–(19).
    P=101.3*(1-z*.0065/293)**5.26
    psych=P*665/1e6
    slope=(4098/(t+237.3)**2)*vapor(t)
    lo,hi=vapor(low),vapor(high)
    es=fmean((lo,hi))
    ea=r.get("ea")
    if ea is None:
        if r.get("Tdew") is not None:ea=vapor(r["Tdew"])
        elif r.get("RHmax") is not None and r.get("RHmin") is not None:
            ea=fmean((r["RHmax"]*lo,r["RHmin"]*hi))*.01
        elif r.get("RHmean") is not None:ea=r["RHmean"]*.01*es
    wind=r.get("u2")
    if wind is None and r.get("uz") is not None:wind=r["uz"]/(log(67.8*p.get("wind_height",2)-5.42)/4.87)
    g=r.get("G")
    if g is None:
        before=tmap.get(index(r)-1)
        after=tmap.get(index(r)+1)
        if before is not None:g=.14*((t if after is None else fmean((before,after)))-before)
    if None in (ea,wind,g):return None
    rn=r.get("Rn")
    details={"P":P}
    if rn is None:
        if lat is None:return None
        ra,length=sun(r["Year"],r["Month"],float(lat))
        rs=r.get("Rs")
        if rs is None:
            if r.get("n") is None:return None
            rs=ra*(p.get("as",.25)+p.get("bs",.50)*r["n"]/length)
        rso=ra*(.75+z*.00002)
        short=.77*rs
        frac=min(1,rs/rso)
        long=4.903e-9*fmean([(u+273.16)**4 for u in (high,low)])*(.34-.14*sqrt(ea))*(1.35*frac-.35)
        rn=short-long
        details.update(Ra=ra,N=length,Rs=rs,Rso=rso,Rns=short,Rnl=long)
    # Dva sabirka prema FAO primjeru 17, dnevna vrijednost pa zbir za mjesec.
    weight=1/(1+psych*(1+.34*wind)/slope)
    rad=weight*.408*(rn-g)
    aero=(weight*psych/slope)*(es-ea)*(900/(273+t))*wind
    return dict(value=(rad+aero)*days(r),d=days(r),dnevno=rad+aero,T=t,es=es,ea=ea,gamma=psych,
                slope=slope,u2=wind,G=g,Rn=rn,energija=rad,aerodinamika=aero,**details)

def meteorology(code,rows,meta,p):
    tmap={index(r):temp(r) for r in rows}
    heat={year:fsum((max(0,t)*.2)**1.514 for t in seq)
          for year in set(r["Year"] for r in rows) if None not in (seq:=[tmap.get(year*12+m) for m in range(1,13)])}
    station=str(meta.get("weather_station","")).strip().casefold()
    coeff=next((pair for k,pair in STATIONS.items() if k.casefold()==station),(None,None))
    for r in rows:
        y,m=r["Year"],r["Month"]
        t=tmap[index(r)]
        d=days(r)
        a={"d":d,"Tmean":t}
        val=None
        if code=="fao56":
            yield (pm(r,tmap,meta,p) or {"value":None})
            continue
        if code=="ea_tmin":
            if r.get("Tmin") is not None:val=vapor(r["Tmin"],.611)
        elif code in ("thor","thor_printed"):
            total=mean_or(r.get("heatIndex"),heat.get(y))
            if t is not None and total is not None:
                a["heatIndex"]=total
                corrected=code=="thor"
                coefficient=.01792 if corrected else .017912
                exponent=.49239+total*(coefficient+total*(-7.71e-5+6.75e-7*total))
                factor=1.
                if corrected:
                    n=r.get("daylight")
                    if n is None:
                        phi=mean_or(r.get("Φ"),meta.get("weather_station_latitude"))
                        if phi is None:
                            yield {**a,"value":None}
                            continue
                        n=fmean(sun(y,m,float(phi),j)[1] for j in range(1,d+1))
                    factor=d*n/360
                    a["daylight"]=n
                val=0. if t<=0 or total==0 else 16*factor*((10 if corrected else 1)*t/total)**exponent
        elif code=="turc":
            h=r.get("RHmean")
            s=r.get("Rs")
            if None not in (h,s,t):
                corr=1+max(50-h,0)/70
                val=0. if t<=0 else d*.013*corr*(23.8856*s+50)/(p.get("latent",2.45)*(1+15/t))
        elif code in ("rs_est","hs","ahs","traj","atraj"):
            ra=r.get("Ra")
            if ra is None:
                lat=mean_or(r.get("Φ"),meta.get("weather_station_latitude"))
                if lat is not None:ra=sun(y,m,float(lat))[0]
            if None not in (ra,r.get("Tmin"),r.get("Tmax")):
                a["Ra"]=ra
                spread=r["Tmax"]-r["Tmin"]
                if spread<0:raise ValueError("Tmin > Tmax")
                k=mean_or(r.get("kRs"),coeff[0]) if code=="ahs" else p.get("kRs",.17)
                b=mean_or(r.get("offset"),coeff[1]) if code=="atraj" else p.get("offset",17.8)
                if code=="rs_est":val=k*ra*sqrt(spread)
                elif code in ("hs","ahs") and k is not None:
                    val=.005508*(t+17.8)*(ra*sqrt(spread)*k)*d
                    a.update(kRs=k)
                elif code in ("traj","atraj") and b is not None:
                    val=.0009384*(t+b)*(ra*spread**.424)*d
                    a.update(offset=b)
        else:raise ValueError(code)
        if code in ET and val is not None:a["dnevno"]=val/d
        yield dict(a,value=val)

def balance(code,rows,p,variant=""):
    """Eksterni tokovi i promjena zaliha. Gubici tla izvode se iz početnog i krajnjeg stanja."""
    cap=p.get("capacity",100)
    top,bottom=p.get("surface",25.4),p.get("lower",74.6)
    start=p.get("initial",100)
    if code=="palmer":cap=start=top+bottom
    alpha=p.get("direct",.076) if code in ("alley","mccabe2007") else 0
    lamb=p.get("runoff",.61 if code=="alley" else .75) if code in ("alley","mccabe2007") else 1
    tlo=p.get("snow_temp",0 if code=="dingman" else -10)
    thi=p.get("rain_temp",6 if code=="dingman" else 3.3)
    meltcoef=p.get("melt",.5) if code=="mccabe2007" else 1
    if cap<=0 or not 0<=start<=cap or not 0<=alpha<=1 or not 0<=lamb<=1 or not 0<=meltcoef<=1 or thi<=tlo:
        raise ValueError("Koeficijenti bilansa")
    soil=start
    soil1=top
    soil2=bottom
    ice=transit=0.
    prev=None
    for r in sorted(rows,key=index):
        if prev is not None and index(r)!=prev+1:raise ValueError("Prekid niza")
        prev=index(r)
        if r.get("PRCP") is None or r.get("ET0") is None:raise ValueError("Prazno P ili ET0")
        pcp,pet=r["PRCP"],r["ET0"]
        if min(pcp,pet)<0:raise ValueError("Negativne padavine ili ET")
        st0,liq0,ice0=soil,transit,ice
        frac=1.
        if code in ("dingman","mccabe2007"):
            t=temp(r)
            if t is None:raise ValueError("Nema temperature")
            frac=0 if t<=tlo else 1 if t>=thi else (t-tlo)/(thi-tlo)
            if code=="dingman" and variant=="DG-otisak" and 0<t<6:frac=.167*t
        fell=pcp*(1-frac)
        bypass=pcp*frac*alpha
        thaw=(fell+ice)*frac*meltcoef
        ice+=fell-thaw
        # Dostupni dotok prema skladištu je ostatak padavina nakon promjene snijega i direktnog oticaja.
        supply=pcp+ice0-ice-bypass
        delta=supply-pet
        drainage=0.
        if code=="palmer":
            if delta>=0:
                to_top=min(delta,top-soil1)
                to_bottom=min(delta-to_top,bottom-soil2)
                soil1+=to_top
                soil2+=to_bottom
                drainage=delta-to_top-to_bottom
            else:
                first=min(-delta,soil1)
                soil1-=first
                second=soil2*min(1.,(-delta-first)/cap)
                soil2-=second
            soil=soil1+soil2
        elif delta>=0:
            available=soil+delta
            soil=min(available,cap)
            drainage=available-soil
        elif code=="thor_wb":soil=max(0,soil+delta)
        elif code=="mccabe2007" or (code=="alley" and variant=="linearno"):
            soil*=max(0,1+delta/cap)
        else:
            soil*=exp(delta/cap)
        # Egzaktna nula ima posebno značenje pri rangiranju. Zato vanjske tokove
        # računamo eksplicitno. Oduzimanje dvije gotovo jednake ukupne zalihe
        # ostavilo bi ostatke ~1e-14 koji bi bili protumačeni kao nova mjerenja.
        if delta>=0:
            deficit=0.
        elif code=="palmer":
            deficit=max(0.,-delta-first-second)
        elif code=="thor_wb":
            deficit=max(0.,-delta-st0)
        elif code=="mccabe2007" or (code=="alley" and variant=="linearno"):
            deficit=-delta-st0 if -delta>=cap else -delta*(1-st0/cap)
        else:
            deficit=-delta+st0*expm1(delta/cap)
        aet=pet-deficit
        transit=(liq0+drainage)*(1-lamb)
        stream=bypass+lamb*(liq0+drainage)
        entry={"value":deficit,"ST":soil,"AET":aet,"RO":stream,"ST0":st0,"PACK0":ice0,"CARRY0":liq0,
            "početak":st0+ice0+liq0,"kraj":soil+ice+transit,"PRCP":pcp,"ET0":pet}
        if code=="palmer":entry.update(SS=soil1,SU=soil2)
        else:entry.update(W=supply,SURPLUS=drainage)
        if code in ("mccabe2007","alley"):entry.update(CARRY=transit,DRO=bypass)
        if code in ("mccabe2007","dingman"):entry.update(SNOW=fell,MELT=thaw,PACK=ice,Tmean=temp(r))
        yield entry

def compare(code,rows):
    pairs=[(r["FAOPM"]/days(r),r["EstimateET"]/days(r)) for r in rows
           if r.get("FAOPM") is not None and r.get("EstimateET") is not None]
    n=len(pairs)
    if n<2:raise ValueError("Premalo parova")
    x,y=zip(*pairs)
    err=[b-a for a,b in pairs]
    avg=fmean(err)
    centered=fsum((d-avg)**2 for d in err)
    # Iz (38) i (39) proizlazi dodatak 4 n mean² u odnosu na centriranu sumu kvadrata.
    mbe=-avg
    if code=="mbe":value=mbe
    elif code=="sd2":value=(centered+4*n*avg**2)/(n-1)
    elif code=="mae":value=fmean(map(abs,err))
    elif code=="rmse":value=sqrt(centered/n+avg*avg)
    elif code=="r2":
        if len(set(x))<2 or len(set(y))<2:raise ValueError("Nema varijacije")
        xc,yc=fmean(x),fmean(y)
        cross=fsum((a-xc)*(b-yc) for a,b in pairs)
        value=cross**2/(fsum((a-xc)**2 for a in x)*fsum((b-yc)**2 for b in y))
    return {"value":value,"n":n,"parovi":pairs,"sd2_centrirano":centered/(n-1)}

def evaluate(code,rows,meta=None,p=None,field="Deficit",dist="normal",variant=""):
    meta,p=meta or {},p or {}
    if code in STATS:return {"zbir":compare(code,rows)}
    if code in POZICIJE:
        return {"zbir":analyse(code,dist,rows,int(p.get("month",8)),p.get("years",10),field)}
    if code in WB:
        results=list(balance(code,rows,p,variant))
        return {period(r):a for r,a in zip(sorted(rows,key=index),results)}
    if code in ("q24","q_daily"):
        output={}
        for r in rows:
            m=code=="q24"
            depth=r.get("Deficit" if m else "dailyDepth")
            ts=86400*days(r) if m else p.get("seconds",86400)
            if ts<=0 or (depth is not None and depth<0):raise ValueError("Domena hidromodula")
            value=None if depth is None else depth/(ts/1e4)
            output[period(r)]={"value":value,"D" if m else "dailyDepth":depth,"d":days(r)}
        return output
    return {period(r):v for r,v in zip(rows,meteorology(code,rows,meta,p))}
