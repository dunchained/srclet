"""Ručne kontrole za strukturirani i stari tekstualni oblik. Ne uvozi evaluator."""
import math,json,os
from pathlib import Path
OUT=Path(os.getenv("QA_OUT",Path(__file__).resolve().parents[1]))
rows=[]
def task(name,expr,y=None,values=None,*,mode="MathJSON",error=False):
    rows.append(dict(id=name,izraz=expr,kontekst=values or {},vrsta=mode,ocekivano=y,odbij=error))
def cases():
    for op,params,y in [
        ("Add",[1,2,-4,8],7),("Subtract",[2,-1],3),("Negate",[-5],5),("Multiply",[2,3,5],30),
        ("Divide",[7,8],.875),("Power",[2,-3],.125),("Sqrt",[25],5),("Root",[64,3],4),
        ("Exp",[1],2.718281828459045),("Ln",["ExponentialE"],1),("Log",[1000],3),
        ("Sin",[["Divide","Pi",6]],.5),("Cos",["Pi"],-1),("Tan",[["Divide","Pi",4]],1),
        ("Abs",[-3.14],3.14),("Min",[2,-3,0],-3),("Max",[-2,-4,0],0),
        ("Less",[1,1],False),("Greater",[2,-9],True),("LessEqual",[1,1],True),
        ("GreaterEqual",[2,3],False),("Equal",[.125,["Divide",1,8]],True),("NotEqual",[1,0],True),
        ("Delimiter",[5],5),("Group",[4],4),("Set",[2],2),("InvisibleOperator",[10,7],70),
        ("Which",[["Less",1,0],-2,"otherwise",3],3)]:
        task(op,[op,*params],y)
    task("decimalni",{"num":"0.0125"},1/80)
    task("fiksna-baza",["Log",32,2],5)
    task("preskoci-drugu",["Which","True",9,"True",["Divide",4,0]],9)
    task("slova",["Multiply","Φ","ž"],7.5,{"Φ":3,"ž":2.5})
    task("root-neparan",["Root",-8,3],-2)
    for i,expr in enumerate([["Power",0,-2],["Divide",1,0],["Sqrt",-1],["Ln",0],["Root",1,0],["Log",0],
        ["Log",1,1],["Exp",1024],["Min",1],["Negate",1,2],["Which",0,1],["Which",0,1,"True"],
        ["Power",2],[],["Fiz",1],"xyz",{"num":"nan"},{"num":"inf"},{"a":2},[12],["Group"],["Add",3,None]]):
        task("neispravno-"+str(i),expr,error=True)
    a=0
    for step in range(65):
        a=["Group",a]
        if step==63:task("dubina64",a,0)
    task("dubina65",a,error=True)
    for i,(s,val) in enumerate([("2 + 3*4",14),("(2+3)*4",20),("2^3^2",512),("-2^2",-4),("D/2+sqrt(9)+(2.5+1)^2",19.25),
        ("D if D > 7 else -D",8),("D if D >= 9 else -D",-8),("1 if D<=8 else 2",1),("D if D == 1 else 3",3),
        ("min(1,2)+max(2,4)+abs(-5)",10),("exp(log(2))",2),("d",29)]):
        task("tekst-"+str(i),s,val,{"D":8,"d":29},mode="tekst")
    for i,s in enumerate(["","1+","sqrt(-1)","log(0)","1/0","a[1]","abs()","1 and 2","sqrt(x=1)","()"]):
        task("tekst-odbij-"+str(i),s,mode="tekst",error=True)
    (OUT/"podaci/izrazi.json").write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding="utf8")
if __name__=="__main__":cases()
