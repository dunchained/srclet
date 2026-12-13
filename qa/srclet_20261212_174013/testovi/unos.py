"""Samo korisničke interakcije za definicije. Disk se koristi za nezavisno očitanje i provjeru."""
from gui import *
import gui

def files(kind="methods",folder="*"):
    return {a["symbol"]:(path,a) for path in sorted((APP/kind).glob(folder+"/*.json")) if (a:=read(path)).get('symbol')}

def search(c,sym):
    if hasattr(c,"filter"):
        index=next((i for i,m in enumerate(c.items) if m["symbol"]==sym),-1)
    else:index=next((i for i,(_,m) in enumerate(c.items) if m["symbol"]==sym),-1)
    assert index>=0,(sym,[c.list.item(i).text() for i in range(c.list.count())])
    if c.list.currentRow()==index and not c.list.item(index).isSelected() and c.list.count()>1:
        scroll_item(c.list,c.list.item(1 if not index else 0))
    scroll_item(c.list,c.list.item(index))
    assert c.fields["symbol"].text()==sym,(sym,c.fields["symbol"].text())

def populate(c,fields):
    for k,value in fields.items():
        e=c.fields[k]
        if e.text()!=str(value):fill(e,value)

def catalog(key="Ctrl+T",w=None):
    if w:bring(w)
    menu(key)
    return visible("ParameterCatalog" if key in ("Ctrl+B","Ctrl+R") else "MethodCatalog")

def parameter(c,sym,name,desc,unit="mm",val=None):
    push(c,"New parameter")
    populate(c,dict(name=name,symbol=sym,description=desc,unit=unit,**({"value":val} if val is not None else {})))
    select(c.category,"other")

def begin(c,group,symbol,unit,output,formula,prep="",name=None,desc="Sintetički izraz · čćžšđ, été"):
    select(c.filter,group)
    push(c,"New method")
    populate(c,dict(name=name or "QA "+symbol+" · Račun čćžšđ",symbol=symbol,output=output,source=desc,unit=unit))
    select(c.group,group)
    select(c.prepare,prep)
    tab(c.tabs,0)
    fill(c.formula,formula,paste=True)

def row(c,idx,symbol,val):
    pairs=c.params if idx==1 else c.state
    tab(c.tabs,idx)
    i=pairs.table.rowCount()
    push(c,"Add row")
    cell(pairs.table,i,0,symbol)
    cell(pairs.table,i,1,val)

def coefficient(c,symbol):
    tab(c.tabs,1)
    index=next(i for i in range(c.coefficients.count()) if c.coefficients.itemData(i)[0]==symbol)
    choose(c.coefficients,index)
    push(c,"Use catalog coefficient")

def step(c,symbol=None,formula=None,publish=True,*,index=None,shot=None,cancel=False):
    tab(c.tabs,0)
    if index is not None:scroll_item(c.steps,c.steps.item(index))
    def work(d):
        sym,eq=d.findChildren(QLineEdit)
        if symbol is not None:fill(sym,symbol)
        if formula is not None:fill(eq,formula,paste=True)
        chk=d.findChild(QCheckBox)
        if publish!=chk.isChecked():click(chk)
        if shot:snap(shot,d)
        if cancel:key(d,K.Key_Escape)
        else:
            push(d,"Apply")
            if d.isVisible():raise ValueError([e.text() for e in d.findChildren(QLabel)])
    modal(lambda:push(c,"Add formula step" if index is None else "Edit step"),work)

def saved(c,symbol,group="methods"):
    push(c,"Save changes")
    path,data=files(group).get(symbol,(None,None))
    if not data or c.status.text():
        snap("odbijeno-"+symbol,c)
        raise AssertionError((symbol,c.status.text(),str(path)))
    return data

def wipe(c,confirmation=True,shot=None):
    def confirm(d):
        if shot:snap(shot,d)
        click(d.button(QMessageBox.StandardButton.Yes if confirmation else QMessageBox.StandardButton.No))
    modal(lambda:push(c,"Delete selected method" if hasattr(c,"filter") else "Delete selected parameter"),confirm,QMessageBox)
