"""Negativni ulazi dostupni kroz CSV i posljedica na stvarno sačuvani rezultat."""
from domet import CASES
from gui import *
from okvir import progress
import shutil,math
def scenario(main):
    dest=OUT/"izvozi"/CASE
    dest.mkdir(exist_ok=True)
    for source,tag,fields,codes,reason in CASES:
        file="podaci/domet/"+tag+".csv"
        name="QA Domena "+tag
        w=new(name)
        preview(w,OUT/file)
        snap(tag+"-unos",w)
        click(w.save)
        saved=not w.isVisible()
        msg=w.error.text()
        if not saved:
            shot=snap(tag+"-odbijeno",w)
            for mid in codes.split():
                check(f"GR-{LANG}-{tag}-{mid}",mid,reason,"Odbijanje ili upozorenje prije upotrebe",
                       msg,bool(msg),data=file,proof=shot,kind="GUI domena")
            push(w,"Cancel")
            continue
        p=visible("ProjectWindow",name)
        page=p.central_widget
        initially=list(tree_items(page))
        record=snap(tag+"-ponuda",p)
        for mid in codes.split():
            code=f"GR-{LANG}-{tag}-{mid}"
            if mid not in initially:
                check(code,mid,reason,"Bez nesigurnog proračuna",
                   ["Izostavljen iz liste",initially,page.message.text()],True,proof=record,kind="GUI domena",data=file)
                continue
            method(page,mid)
            text=page.message.text()
            panel=calculate(p)
            obj=read(Path(panel.history.currentData()))
            row=obj["rows"][0]
            val=row["value"]
            contents=panel.table.item(0,2).text()
            details=panel.result_details.text()
            shot=snap(tag+"-"+mid,p)
            filename=APP/(tag+"-"+mid+".csv")
            export(panel,filename,fmt="csv")
            if filename.is_file():shutil.copyfile(filename,dest/filename.name)
            check(code,mid,reason,"Ne dopustiti rezultat bez upozorenja. Kod mraza objasniti granicu primjenjivosti.",
                 [text,row,contents,details,filename.is_file()],val is None or (tag=="hladno" and val>=0),
                 data=file,proof=shot,kind="GUI domena")
            if len(codes.split())>1:
                close_project(p)
                p=open_project(name)
                page=p.central_widget
        close_project(p)
    shutil.copytree(APP/"projects",OUT/"projekti"/CASE,dirs_exist_ok=True)
    progress(10,"Fizičke granice dostupne kroz čarobnjak "+LANG)
if __name__=="__main__":start(scenario)
