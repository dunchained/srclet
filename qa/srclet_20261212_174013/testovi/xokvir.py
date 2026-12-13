"""Mjerenje vanjskog okvira na privatnom X serveru. Xlib je sistemska biblioteka Qt xcb okruženja."""
from ctypes import CDLL,c_void_p,c_char_p,c_int,c_uint,c_ulong,POINTER,byref
from PyQt6.QtCore import QRect
import os,subprocess,re
from okvir import line,CASE
lib=CDLL('libX11.so.6')
def proto(name,result,*args):
    f=getattr(lib,name)
    f.restype=result
    f.argtypes=args
    return f
P=c_void_p
I=c_int
U=c_uint
W=c_ulong
open_display=proto("XOpenDisplay",P,c_char_p)
get_geometry=proto("XGetGeometry",I,P,W,*[POINTER(t) for t in [W,I,I,U,U,U,U]])
translate=proto("XTranslateCoordinates",I,P,W,W,I,I,POINTER(I),POINTER(I),POINTER(W))
close_display=proto("XCloseDisplay",I,P)
root_window=proto("XDefaultRootWindow",W,P)

def xframe(w,state):
    assert os.environ["DISPLAY"]!=":0"
    win=int(w.winId())
    dp=open_display(None)
    assert dp
    try:
        root=root_window(dp)
        rx,ry,child=I(),I(),W()
        assert translate(dp,win,root,0,0,byref(rx),byref(ry),byref(child))
        fields=[t() for t in [W,I,I,U,U,U,U]]
        assert get_geometry(dp,win,*[byref(t) for t in fields])
        props=subprocess.check_output(["xprop","-id",str(win),"_NET_FRAME_EXTENTS"],text=True,timeout=3)
        edges=list(map(int,re.findall(r"\d+",props.split("=")[-1])))
        if len(edges)!=4:edges=[0,0,0,0]
        l,r,t,b=edges
        rect=[rx.value-l,ry.value-t,fields[3].value+l+r,fields[4].value+t+b]
    finally:close_display(dp)
    scale=w.devicePixelRatioF()
    frame=w.frameGeometry().getRect()
    measured=tuple(round(x/scale) for x in rect)
    diff=max(abs(a-b) for a,b in zip(frame,measured))
    line("logovi/"+CASE+"_x11.jsonl",dict(stanje=state,Qt=frame,X11=rect,skala=scale,rub=edges,
          logicki=measured,razlika=diff,izvor="X11" if diff>2 else "Qt"))
    return QRect(*measured) if diff>2 else QRect(*frame)
