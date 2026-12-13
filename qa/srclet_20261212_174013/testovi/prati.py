"""Neobavezan trag izvršenih redova na CPythonu 3.12+. Bez promjene izvornih datoteka."""
from collections import defaultdict
import os,runpy,sys,json
from pathlib import Path

def runner():
    script=sys.argv.pop(1)
    sys.argv[0]=script
    m=sys.monitoring
    tool=m.COVERAGE_ID
    m.use_tool_id(tool,"SRCLET QA")
    base=str(Path.cwd())+os.sep
    visited=defaultdict(set)
    def opened(code,at):
        if code.co_filename.startswith(base):
            m.set_local_events(tool,code,m.events.LINE)
        return m.DISABLE
    def line(code,n):
        if code.co_filename.startswith(base):
            visited[code.co_filename[len(base):]].add(n)
        return m.DISABLE
    m.register_callback(tool,m.events.PY_START,opened)
    m.register_callback(tool,m.events.LINE,line)
    m.set_events(tool,m.events.PY_START)
    try:
        runpy.run_path(script,run_name="__main__")
    finally:
        m.set_events(tool,0)
        m.free_tool_id(tool)
        path=Path(os.environ["QA_OUT"])/"logovi"/(os.environ["QA_CASE"]+"_redovi.json")
        path.write_text(json.dumps({k:sorted(v) for k,v in sorted(visited.items())},ensure_ascii=False),encoding="utf-8")
if __name__=="__main__":runner()
