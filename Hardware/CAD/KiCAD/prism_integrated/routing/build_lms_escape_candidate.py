"""Isolated filled/capped via-in-pad feasibility study; never edits active PCB."""
from pathlib import Path
import json,hashlib,shutil
import pcbnew
ROOT=Path(__file__).resolve().parents[1];OUT=Path(__file__).resolve().parent
src=ROOT/'prism_integrated.kicad_pcb';dest=OUT/'lms_escape_candidate.kicad_pcb'
baseline_hash=hashlib.sha256(src.read_bytes()).hexdigest()
project=json.loads((ROOT/'prism_integrated.kicad_pro').read_text())
project['meta']['filename']='lms_escape_candidate.kicad_pro'
project['board']['design_settings']['rules'].update(min_via_diameter=.35,min_through_hole_diameter=.15)
(OUT/'lms_escape_candidate.kicad_pro').write_text(json.dumps(project,indent=2))
shutil.copyfile(ROOT/'prism_integrated.kicad_dru',OUT/'lms_escape_candidate.kicad_dru')
(OUT/'fp-lib-table').write_text((ROOT/'fp-lib-table').read_text().replace('${KIPRJMOD}/footprints/','${KIPRJMOD}/../footprints/'))
b=pcbnew.LoadBoard(str(src));b.BuildConnectivity();conn=b.GetConnectivity();conn.RecalculateRatsnest();before=conn.GetUnconnectedCount(False)
f=next(f for f in b.GetFootprints() if f.GetReference()=='U2');cx,cy=f.GetPosition().x,f.GetPosition().y
added=[];skipped=[]
for p in f.Pads():
    number=p.GetNumber();net=p.GetNetname()
    if number=='262':skipped.append({'pad':number,'reason':'Central thermal pad requires a separate thermal-via design'});continue
    if not net or net.startswith('unconnected-'):continue
    x,y=p.GetPosition().x,p.GetPosition().y
    radial=max(abs(pcbnew.ToMM(x-cx)),abs(pcbnew.ToMM(y-cy)))
    if radial>4.99:continue # outer two staggered rows remain candidates for surface escape
    if net=='GND' and len(conn.GetConnectedTracks(p)):
        skipped.append({'pad':number,'reason':'Existing GND track fanout retained'});continue
    v=pcbnew.PCB_VIA(b);v.SetPosition(p.GetPosition());v.SetWidth(pcbnew.FromMM(.35));v.SetDrill(pcbnew.FromMM(.15))
    v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNetCode(p.GetNetCode())
    v.SetFillingMode(pcbnew.FILLING_MODE_FILLED);v.SetCappingMode(pcbnew.CAPPING_MODE_CAPPED)
    v.SetFrontTentingMode(pcbnew.TENTING_MODE_NOT_TENTED);v.SetBackTentingMode(pcbnew.TENTING_MODE_NOT_TENTED)
    b.Add(v);added.append({'pad':number,'net':net,'x_mm':pcbnew.ToMM(x),'y_mm':pcbnew.ToMM(y),'via_uuid':v.m_Uuid.AsString()})
b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.GetConnectivity().RecalculateRatsnest()
pcbnew.SaveBoard(str(dest),b)
# SaveBoard copies the source project settings to the destination basename.
# Restore this isolated candidate's manufacturing dimensions only afterwards.
(OUT/'lms_escape_candidate.kicad_pro').write_text(json.dumps(project,indent=2))
fresh=pcbnew.LoadBoard(str(dest));fresh.BuildConnectivity();fresh.GetConnectivity().RecalculateRatsnest()
after=fresh.GetConnectivity().GetUnconnectedCount(False)
manifest={'status':'ISOLATED MANUFACTURING FEASIBILITY CANDIDATE; NOT RELEASED','source_sha256':baseline_hash,'source':str(src),'uncapped_unconnected_before':before,'uncapped_unconnected_after':after,'added_vias':len(added),'via_diameter_mm':.35,'drill_mm':.15,'annular_ring_mm':.10,'filled':True,'capped':True,'front_tented':False,'back_tented':False,'minimum_via_to_nearest_land_copper_gap_mm':.47093311627-(.35+.3556)/2,'minimum_drill_to_nearest_land_copper_gap_mm':.47093311627-.15/2-.3556/2,'minimum_drill_edge_to_drill_edge_if_adjacent_mm':.47093311627-.15,'added':added,'skipped':skipped}
(OUT/'lms_escape_manifest.json').write_text(json.dumps(manifest,indent=2))
assert hashlib.sha256(src.read_bytes()).hexdigest()==baseline_hash,'Active PCB changed during candidate creation'
print(json.dumps({k:v for k,v in manifest.items() if k not in ('added','skipped')},indent=2))
