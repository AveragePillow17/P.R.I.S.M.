"""Merge only reviewed control-net routing and grounded LMS escape vias.

Writes an isolated candidate; a clean KiCad DRC is required before promotion.
"""
from pathlib import Path
import json,hashlib,shutil
import pcbnew
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'routing'
manifest=json.loads((OUT/'control_manifest.json').read_text())
source=ROOT/'prism_integrated.kicad_pcb'
assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['baseline_sha256'],'Active board changed; rebase routing first'
imported=pcbnew.LoadBoard(str(source))
assert pcbnew.ImportSpecctraSES(imported,str(OUT/'control_candidate.ses')),'Session import failed'
b=pcbnew.LoadBoard(str(source));selected=set(manifest['selected_nets']);added=[]
for t in imported.GetTracks():
    if t.GetNetname() not in selected:continue
    assert t.IsOnLayer(pcbnew.F_Cu) or t.IsOnLayer(pcbnew.In2_Cu) or t.IsOnLayer(pcbnew.In3_Cu) or t.IsOnLayer(pcbnew.B_Cu)
    if not isinstance(t,pcbnew.PCB_VIA):assert t.GetLayer() not in (pcbnew.In1_Cu,pcbnew.In4_Cu),'Signal track on reference plane'
    new=t.Duplicate();new.SetNetCode(b.FindNet(t.GetNetname()).GetNetCode())
    if not isinstance(new,pcbnew.PCB_VIA):new.SetWidth(max(new.GetWidth(),pcbnew.FromMM(.1)))
    b.Add(new)
    added.append({'net':t.GetNetname(),'kind':'via' if isinstance(t,pcbnew.PCB_VIA) else 'segment'})
escape=json.loads((OUT/'lms_escape_manifest.json').read_text());ground_vias=0
for info in escape['added']:
    if info['net']!='GND':continue
    v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(info['x_mm']),pcbnew.FromMM(info['y_mm'])))
    v.SetWidth(pcbnew.FromMM(.35));v.SetDrill(pcbnew.FromMM(.15));v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNetCode(b.FindNet('GND').GetNetCode())
    v.SetFillingMode(pcbnew.FILLING_MODE_FILLED);v.SetCappingMode(pcbnew.CAPPING_MODE_CAPPED)
    v.SetFrontTentingMode(pcbnew.TENTING_MODE_NOT_TENTED);v.SetBackTentingMode(pcbnew.TENTING_MODE_NOT_TENTED);b.Add(v);ground_vias+=1
b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones())
dest=OUT/'control_merged.kicad_pcb';pcbnew.SaveBoard(str(dest),b)
pro=json.loads((ROOT/'prism_integrated.kicad_pro').read_text());pro['meta']['filename']='control_merged.kicad_pro'
pro['board']['design_settings']['rules'].update(min_via_diameter=.35,min_through_hole_diameter=.15)
(OUT/'control_merged.kicad_pro').write_text(json.dumps(pro,indent=2))
shutil.copyfile(ROOT/'prism_integrated.kicad_dru',OUT/'control_merged.kicad_dru')
(OUT/'fp-lib-table').write_text((ROOT/'fp-lib-table').read_text().replace('${KIPRJMOD}/footprints/','${KIPRJMOD}/../footprints/'))
fresh=pcbnew.LoadBoard(str(dest));fresh.BuildConnectivity();fresh.GetConnectivity().RecalculateRatsnest()
report={'before_unconnected':manifest['baseline_missing_connections'],'after_unconnected':fresh.GetConnectivity().GetUnconnectedCount(False),'control_added_items':len(added),'grounded_vip_vias':ground_vias,'routed_nets':sorted({i['net'] for i in added}),'status':'UNVALIDATED CANDIDATE until KiCad DRC reviewed'}
(OUT/'control_merged_summary.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
