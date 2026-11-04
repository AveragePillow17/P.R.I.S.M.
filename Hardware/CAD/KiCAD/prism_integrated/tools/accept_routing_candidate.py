"""Accept a checked copper-only candidate, preserving an exact rollback checkpoint."""
from pathlib import Path
from datetime import datetime
import json,sys,shutil,hashlib
import pcbnew

root=Path(__file__).resolve().parents[1]
src=(root/sys.argv[1]).resolve();report=(root/sys.argv[2]).resolve()
active=root/'prism_integrated.kicad_pcb'
assert src!=active and src.is_relative_to(root/'routing')
assert report.stat().st_mtime>=src.stat().st_mtime,'Stale DRC report'
drc=json.loads(report.read_text());assert not drc['violations'],'Candidate has DRC findings'
assert not drc.get('schematic_parity',[]),'Candidate has parity findings'
def signature(b):
    return sorted((f.GetReference(),str(f.GetFPIDAsString()),f.GetPosition().x,f.GetPosition().y,f.GetOrientationDegrees(),f.GetLayer(),tuple(sorted((p.GetNumber(),p.GetPosition().x,p.GetPosition().y,p.GetNetname()) for p in f.Pads()))) for f in b.GetFootprints())
def missing(b):
    b.BuildConnectivity();b.GetConnectivity().RecalculateRatsnest();return b.GetConnectivity().GetUnconnectedCount(False)
old=pcbnew.LoadBoard(str(active));new=pcbnew.LoadBoard(str(src))
assert signature(old)==signature(new),'Component position/pad net changed'
before,after=missing(old),missing(new);assert after<before,(before,after)
backup=root/'backups'/('before_copper_'+datetime.now().strftime('%Y%m%d_%H%M%S'));backup.mkdir()
for ext in ('kicad_pcb','kicad_pro','kicad_dru'):
    shutil.copyfile(active.with_suffix('.'+ext),backup/('prism_integrated.'+ext))
    shutil.copyfile(src.with_suffix('.'+ext),active.with_suffix('.'+ext))
p=json.loads(active.with_suffix('.kicad_pro').read_text());p['meta']['filename']='prism_integrated.kicad_pro'
active.with_suffix('.kicad_pro').write_text(json.dumps(p,indent=2))
summary={'before_uncapped':before,'after_uncapped':after,'closed_connections':before-after,'candidate':str(src),'sha256':hashlib.sha256(active.read_bytes()).hexdigest(),'backup':str(backup),'status':'Copper-only checkpoint accepted; connectivity milestone incomplete; not for fabrication'}
(root/'verification/latest_routing_progress.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
