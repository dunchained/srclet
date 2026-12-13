"""Nezavisna statička analiza učestalosti. Bez uvoza aplikacije i njenih kataloga."""
from functools import lru_cache
from math import exp,log,log1p,sqrt,fsum,isfinite,lgamma
from statistics import NormalDist
from scipy.special import gammaincinv,gammainc

# Koeficijenti kao razlomci s cjelobrojnim brojiocima i imeniocima, Čadro str. 52 (30–35).
POZICIJE={"california":(1,0,0),"hazen":(2,1,0),"weibull_normal":(1,0,1),
          "cunnane":(5,2,1),"sevruk":(25,11,3),"adamowski":(50,13,25)}
RASPODJELE=("normal","lognormal","weibull","gamma","gumbel","exponential")
def pex(key,r,n):
    a,b,c=POZICIJE[key]
    return (r*a-b)/(n*a+c)

def norm(kind,p,alpha=1):
    if kind in ("normal","lognormal"):return NormalDist().inv_cdf(p)
    if kind=="gumbel":return -log(-log(p))
    if kind=="gamma":return float(gammaincinv(alpha,p))
    if kind=="weibull":return exp(log(-log1p(-p))/alpha)
    if kind=="exponential":return -log1p(-p)
    raise ValueError(kind)

def fitcurve(kind,ps,ys):
    def projected(logshape):
        a=exp(logshape)
        try:
            h=[norm(kind,x,a) for x in ps]
            mx=max(h)
            h=[v/mx for v in h]
            coef=fsum(v*y for v,y in zip(h,ys))/fsum(v*v for v in h)
            sse=fsum((coef*v-y)**2 for v,y in zip(h,ys))
            return sse,coef/mx,a
        except (ArithmeticError,ValueError):
            return float("inf"),0,a
    # Eliminacija skale projekcijom uklanja drugu numeričku nepoznatu.
    # Široka početna mreža na logaritamskoj osi pa sužavanje zlatnim rezom.
    grid=[i/4 for i in range(-28,37)]
    score,index=min((projected(point)[0],i) for i,point in enumerate(grid))
    left=grid[max(0,index-1)]
    right=grid[min(len(grid)-1,index+1)]
    k=(sqrt(5)-1)/2
    a=right-k*(right-left)
    b=left+k*(right-left)
    va,vb=projected(a)[0],projected(b)[0]
    it=0
    while right-left>2e-11 and it<100:
        if va<vb:
            right,b,vb=b,a,va
            a=right-k*(right-left)
            va=projected(a)[0]
        else:
            left,a,va=a,b,vb
            b=left+k*(right-left)
            vb=projected(b)[0]
        it+=1
    midpoint=(left+right)/2
    sse,scale,shape=projected(midpoint)
    delta=1e-5
    check=min(projected(midpoint-delta)[0],projected(midpoint+delta)[0],score)
    # Za x ispod najmanjeg predstavljivog broja 0 nije valjana provjera inverzije.
    # Integral e^(-t) t^(a-1) je između e^(-x) x^a/a i x^a/a.
    # Računamo log(x) i potvrđujemo da je čak i gornja granica x izvan double.
    inv=0.
    logtails=[]
    if kind=="gamma":
        for p in ps:
            x=norm(kind,p,shape)
            if x==0.:
                lower=(log(p)+lgamma(1+shape))/shape
                upper=lower+1e-100
                if upper < log(5e-324)-1:
                    logtails.append([p,lower])
                    inv=max(inv,abs(exp(shape*lower-lgamma(1+shape))-p))
                    continue
            inv=max(inv,abs(float(gammainc(shape,x))-p))
    ok=(isfinite(sse) and scale>0 and it<100 and right-left<=2e-11 and
        sse<=check+1e-10*max(1,check) and 0<index<len(grid)-1 and inv<1e-8)
    return scale,shape,{"koraci":it,"konvergira":ok,"širina":right-left,"SSE":sse,"oblik":shape,
                       "skala":scale,"rub":index in (0,len(grid)-1),"inverzija":inv,"rep_log":logtails}

@lru_cache(maxsize=8192)
def fit(rank,dist,sample):
    """Prilagodba pozitivnom dijelu. Prvi i drugi momenti za regresiju, bez polyfit."""
    pairs=[(1-pex(rank,i,len(sample)),v) for i,v in enumerate(sample,1)]
    pairs=[(p,x) for p,x in pairs if 0<p<1]
    if len(pairs)<2:raise ValueError("Manje od dvije unutrašnje pozicije")
    ps,y=zip(*pairs)
    diag={}
    alpha,origin=1,0
    if dist in ("weibull","gamma"):
        slope,alpha,diag=fitcurve(dist,ps,y)
    elif dist=="exponential":
        h=[norm(dist,p) for p in ps]
        slope=fsum(x*v for x,v in zip(h,y))/fsum(x*x for x in h)
    else:
        h=[norm(dist,p) for p in ps]
        ys=[log(v) for v in y] if dist=="lognormal" else y
        avg=fsum(h)/len(h)
        b=fsum(ys)/len(ys)
        slope=fsum((x-avg)*(v-b) for x,v in zip(h,ys))/fsum((x-avg)**2 for x in h)
        origin=b-slope*avg
    def quantile(p):
        value=origin+slope*norm(dist,p,alpha)
        return exp(value) if dist=="lognormal" else value
    err=sqrt(fsum((quantile(p)-v)**2 for p,v in pairs)/len(ps))
    return quantile,err,diag

def analyse(rank,dist,rows,month,years,field="Deficit"):
    samples=sorted((int(r["Year"]),r[field]) for r in rows if r["Month"]==month and r.get(field) is not None)
    n=len(samples)
    if n!=len(set(y for y,v in samples)):raise ValueError("Ponovljena godina")
    if not 2<=years<=n or not 1<=month<=12:raise ValueError("Trajanje izvan raspona uzorka")
    arr=tuple(sorted((x for y,x in samples),reverse=True))
    signed=arr[-1]<0
    if signed and dist not in ("normal","gumbel"):raise ValueError("Negativna vrijednost za nenegativnu raspodjelu")
    active=arr if signed else tuple(x for x in arr if x!=0)
    nz=len(active)
    zero=(n-nz)/n
    # P(X>x)=1/T. Pri masi u nuli vrijedi P(X>x | X>0) = N/(T*Npoz).
    zero_quantile=not nz or years*nz<=n
    diag={}
    if nz==0 or active[0]==active[-1]:
        est,rmse=(0. if zero_quantile else active[0]),0.
    else:
        try:
            q,rmse,diag=fit(rank,dist,active)
        except ValueError:
            if not zero_quantile:raise
            q,rmse=None,None
        est=0. if zero_quantile else q(1-n/(years*nz))
        if not signed:est=max(0,est)
    out={"value":est,"n":n,"period":years,"udio_nula":arr.count(0)/n,"masa":zero,"RMSE":rmse,
         "pozicije":[[x,pex(rank,k,n)] for k,x in enumerate(arr,1)],"parovi":samples,"opt":diag}
    if field=="Deficit":
        for d in (28,29) if month==2 else (30,) if month in (4,6,9,11) else (31,):
            out[f"q24 ({d} d, L/s/ha)"]=est/(8.64*d)
    return out
