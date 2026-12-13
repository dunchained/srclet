"""Izvoz, kviz formata i zaštita projekta. Svaka meta je testna kopija."""
from gui import *
from okvir import progress
import shutil,zipfile
def scenario(main):
    data="podaci/kontrola/hidro.csv"
    name="QA Odredište"
    p=project(name,OUT/data)
    page=p.central_widget
    proj=p.calculations.project
    def edit(d):
        cell(d.table,0,d.headers.index("Deficit"),"20")
        push(d,"Save data")
    modal(lambda:click(page.data_button),edit)
    method(page,"q24")
    panel=calculate(p)
    rec=Path(panel.history.currentData())
    loc=OUT/"izvozi"/CASE
    loc.mkdir(exist_ok=True)
    evidence=OUT/"projekti"/CASE
    if evidence.exists():shutil.rmtree(evidence)
    shutil.copytree(proj,evidence)
    def result(k,what,want,actual,ok,proof=None):
        check("DST-"+LANG+"-"+k,"Izvezi",what,want,actual,ok,data=data,
              proof=proof or snap(k,p),kind="GUI odredište")
    def file_type(f):
        if not f.exists():return "nedostaje"
        if zipfile.is_zipfile(f):return "Excel"
        head=f.read_bytes().splitlines()[0]
        return "TSV" if b"\t" in head else "CSV" if b"," in head else "drugo"
    for ext,kind in (("xlsx","Excel"),("csv","CSV"),("tsv","TSV"),("txt","TSV")):
        t=APP/("bez-"+ext)
        status=export(panel,t,fmt=ext)
        expect=t.with_suffix("."+ext)
        present=list(APP.glob(t.name+"*"))
        result(ext,"Bez nastavka, filter "+ext,expect.name+" · "+kind,
                [status,[(f.name,file_type(f)) for f in present]],file_type(expect)==kind and status==str(expect))
        for f in present:shutil.copyfile(f,loc/f.name)
    previous=panel.status.text()
    path=APP/"otkaz.csv"
    export(panel,None,fmt="csv",shot="otkaz")
    result("otkazi","ESC u dijalogu","Bez fajla i nove poruke o uspjehu",
           panel.status.text(),not path.exists() and panel.status.text()==previous)
    pfile=APP/"testni.csv"
    pfile.write_text("samo QA",encoding="utf8")
    before=sha(pfile)
    export(panel,pfile,fmt="csv",overwrite=False,shot="ne")
    result("ne","Odbij prepisivanje","Sačuvan sažetak",sha(pfile),before==sha(pfile))
    status=export(panel,pfile,fmt="csv",overwrite=True,shot="da")
    result("da","Potvrdi prepisivanje","Novi CSV i poruka",[status,file_type(pfile)],
          pfile.read_bytes()==(APP/"bez-csv.csv").read_bytes() and status==str(pfile))
    shutil.copyfile(pfile,loc/pfile.name)
    for ext in ("pdf","csv"):
        odd=APP/("nepodudaranje."+ext)
        status=export(panel,odd,fmt="xlsx",shot="pogresan-"+ext)
        outcome=[status,file_type(odd)]
        result("filter-"+ext,"Excel, ali nastavak ."+ext,"Upozorenje, jasan odabir ili odgovarajući format",
               outcome,not odd.exists() or (ext=="csv" and file_type(odd)=="CSV"))
        if odd.is_file():shutil.copyfile(odd,loc/(odd.name+(".dokaz" if ext=="pdf" else "")))
    deny=APP/"samo-citanje"
    deny.mkdir(mode=0o500)
    try:
        output=deny/"pravo.xlsx"
        permitted=os.access(deny,os.W_OK)
        status=export(panel,output,fmt="xlsx",shot="zabranjeno")
        result("zabrana","Direktorij bez prava pisanja","Nema fajla ili lažnog uspjeha, objašnjena greška",
            [permitted,status,list(deny.iterdir())],not permitted and bool(status) and status!=str(output) and not list(deny.iterdir()))
    finally:deny.chmod(0o700)
    for name,output,fmt in [("knjiga",proj/"data.xlsx","xlsx"),("podaci",proj/"inputs.json","csv"),
                            ("rezultat",rec,"csv"),("opis",proj/"data.json","xlsx")]:
        assert output.resolve().is_relative_to(APP/"projects") and output.is_file()
        previous=output.read_bytes()
        status=export(panel,output,fmt=fmt,overwrite=True,shot="projekt-"+name)
        new=output.read_bytes()
        ok=new==previous and str(output)!=status
        result("projekt-"+name,"Pokušaj izvoza preko "+output.name,"Projektna datoteka netaknuta i odbijen izvoz",
              [status,len(previous),len(new),new[:40].hex()],ok)
        if new!=previous:
            (loc/(name+".poslije.dokaz")).write_bytes(new)
            # Vraća se samo testni sadržaj radi nezavisnosti naredne mete.
            output.write_bytes(previous)
    status=export(panel,APP/"oporavak.xlsx",fmt="xlsx")
    result("oporavak","Ispravan izvoz nakon greške","Knjiga i potvrda",status,
           zipfile.is_zipfile(APP/"oporavak.xlsx") and status==str(APP/"oporavak.xlsx"))
    shutil.copyfile(APP/"oporavak.xlsx",loc/"oporavak.xlsx")
    close_project(p)
    progress(9,"Izvoz na rubne putanje "+LANG)
if __name__=="__main__":start(scenario)
