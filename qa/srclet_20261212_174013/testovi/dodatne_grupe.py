"""Dodatne grupe faze 10 za nepokrivene slučajeve pronađene kontrolom inventara."""
def dodatne(add,gui,tri,local,ref,core):
    for name in ("dijalozi","podmeniji","konflikti"):tri(name)
    for kind in ("metoda","osnovni","koef"):tri("ostecen_"+kind,"katalog_kvar",kind)
    tri("praznine")
    langs=("ba","en","fr")
    add(*(core("rucnitok_"+l,"serija",l,"rucnitok",seconds=1350) for l in langs))
    local("dodatni_lanci")
    for size in ("1366x768","1920x1080"):
        tri("dodatni_"+size.split("x")[0],"dodatni_prikaz",size=size)
    for l in langs:
        add(gui("naslovi_"+l,"naslovi",l,timeout=1200))
    tri("radnje")
    for l in langs:
        add(gui("video_lokalno_"+l,"video_lokalno",l,timeout=210))
    tri("prirucnik")
    local("domet")
    tri("granice")
    tri("mjesec")
    local("detalji")
    for width,pixels,scale in ((1920,"1920x1080","1"),(1366,"1366x768","1"),(1280,"1280x720","1.5")):
        tri("velicina_"+str(width),"velicina",size=pixels,scale=scale)
    tri("obrasci")
    for kind in ("metoda","osnovni","koef"):tri("zastita_brisanja_"+kind,"zastita_brisanja",kind)
    tri("rubovi")
    tri("prenos")
    tri("sadrzaj",size="1366x768")
    tri("stupci")
    tri("dijagnostika")
    add(gui("grane",window=False,cold=False))
    add(ref("pozicije"))
    local("provjeri_rang")
    tri("potvrde")
    tri("potvrde_768","potvrde",size="1366x768")
    import shutil
    if shutil.which("i3"):
        tri("i3_potvrde","potvrde",size="1366x768")
        tri("i3_potvrde_1080","potvrde")
    local("odluke")
    for k in ("uredi","opet"):tri("ime_"+k,"ponovno_ime",k,timeout=250)
    tri("skrivene_poruke")
    local("pregled_svih")
