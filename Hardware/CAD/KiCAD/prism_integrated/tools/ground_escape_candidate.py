"""Connect isolated ground lands with explicitly filled/capped vias.
Candidate only; DRC review is mandatory before promotion.
"""
from pathlib import Path
import pcbnew,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'routing';src=ROOT/'prism_integrated.kicad_pcb'
b=pcbnew.LoadBoard(str(src));b.BuildConnectivity();c=b.GetConnectivity();mm=pcbnew.FromMM
isolated=[p for p in b.GetPads() if p.GetNetname()=='GND' and not any(isinstance(i,pcbnew.ZONE) for i in c.GetConnectedItems(p))]
added=[]
for p in isolated:
    ref=p.GetParentFootprint().GetReference();pin=p.GetNumber();pos=p.GetPosition()
    thermal=ref=='U2' and pin=='262'
    offsets=[(i*1.2,j*1.2) for i in range(-2,3) for j in range(-2,3)] if thermal else [(0,0)]
    diameter,drill=(.45,.2) if min(pcbnew.ToMM(p.GetSize().x),pcbnew.ToMM(p.GetSize().y))>=.45 else (.35,.15)
    for dx,dy in offsets:
        v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pos.x+mm(dx),pos.y+mm(dy)));v.SetWidth(mm(diameter));v.SetDrill(mm(drill));v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNetCode(p.GetNetCode())
        v.SetFillingMode(pcbnew.FILLING_MODE_FILLED);v.SetCappingMode(pcbnew.CAPPING_MODE_CAPPED);v.SetFrontTentingMode(pcbnew.TENTING_MODE_NOT_TENTED);v.SetBackTentingMode(pcbnew.TENTING_MODE_NOT_TENTED);b.Add(v)
        added.append({'reference':ref,'pin':pin,'uuid':v.m_Uuid.AsString(),'diameter_mm':diameter,'drill_mm':drill})
b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones());dest=R/'ground_connected.kicad_pcb';pcbnew.SaveBoard(str(dest),b)
p=json.loads((ROOT/'prism_integrated.kicad_pro').read_text());p['meta']['filename']='ground_connected.kicad_pro';(R/'ground_connected.kicad_pro').write_text(json.dumps(p,indent=2));shutil.copyfile(ROOT/'prism_integrated.kicad_dru',R/'ground_connected.kicad_dru')
fresh=pcbnew.LoadBoard(str(dest));fresh.BuildConnectivity();fresh.GetConnectivity().RecalculateRatsnest()
report={'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'added_vias':added,'isolated_ground_pads_before':len(isolated),'unconnected_after':fresh.GetConnectivity().GetUnconnectedCount(False),'status':'ISOLATED CANDIDATE; DRC review pending; VIPPO fabrication required'}
(R/'ground_connected_summary.json').write_text(json.dumps(report,indent=2));print('Added',len(added),'vias for',len(isolated),'ground pads; remaining connections',report['unconnected_after'])
