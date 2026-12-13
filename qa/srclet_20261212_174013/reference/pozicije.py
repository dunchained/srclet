"""Ručni simetrični primjer. Nema uvoza SRCLET-a niti čitanja njegovih formula."""
from statistics import NormalDist
from pathlib import Path
import json,math
def kontrola():
    # Uzlazni uzorak 10, 20, 30, 40, 50. Normalni kvantili -a, -b, 0, b, a.
    # Odsječak je 30, nagib se određuje iz dva simetrična para.
    z=NormalDist().inv_cdf
    a,b=z(5/6),z(4/6)
    rate=(20*a+10*b)/(a*a+b*b)
    rmse=math.sqrt((2*(20-rate*a)**2+2*(10-rate*b)**2)/5)
    output={}
    for years in (2,5):
        x=30 if years==2 else 30+rate*z(4/5)
        output[str(years)]={"vrijednost":x,"RMSE":rmse,"q":x/267.84,
                            "parovi":[[60-10*j,j/6] for j in range(1,6)]}
    return output
if __name__=="__main__":
    p=Path(__file__).parent/"pozicije.json"
    p.write_text(json.dumps(kontrola(),ensure_ascii=False,indent=2),encoding="utf8")
