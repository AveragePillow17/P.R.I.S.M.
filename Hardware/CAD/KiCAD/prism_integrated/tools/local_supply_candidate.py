"""Local supply copper candidate; preserves GND planes and all existing tracks.
No current/transient/thermal qualification is implied by connectivity.
"""
from pathlib import Path
import sys,json,shutil,hashlib
import pcbnew
root=Path(__file__).resolve().parents[1]
src=root/(sys.argv[1] if len(sys.argv)>1 else 'prism_integrated.kicad_pcb')
dest=root/'routing/local_supplies.kicad_pcb';b=pcbnew.LoadBoard(str(src));mm=pcbnew.FromMM
regions={
    'USB_3V3':(pcbnew.In2_Cu,[(224,132),(269,132),(269,174),(224,174)]),
    'FT_1V8':(pcbnew.In3_Cu,[(239,150),(255,150),(255,170),(239,170)]),
    '+1V8_AON':(pcbnew.In3_Cu,[(185,95),(272,95),(272,142),(185,142)])
}
added=[];seen=set()
for p in b.GetPads():
    if p.GetNetname() not in regions or p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD:continue
    key=(p.GetParentFootprint().GetReference(),p.GetNumber())
    if key in seen:continue
    seen.add(key)
    if any(isinstance(t,pcbnew.PCB_VIA) and t.GetPosition()==p.GetPosition() and t.GetNetCode()==p.GetNetCode() for t in b.GetTracks()):continue
    diameter,drill=(.45,.2) if min(pcbnew.ToMM(p.GetSize().x),pcbnew.ToMM(p.GetSize().y))>=.45 else (.35,.15)
    v=pcbnew.PCB_VIA(b);v.SetPosition(p.GetPosition());v.SetWidth(mm(diameter));v.SetDrill(mm(drill));v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNetCode(p.GetNetCode())
    v.SetFillingMode(pcbnew.FILLING_MODE_FILLED);v.SetCappingMode(pcbnew.CAPPING_MODE_CAPPED);b.Add(v)
    added.append({'ref':key[0],'pin':key[1],'net':p.GetNetname(),'uuid':v.m_Uuid.AsString()})
for net,(layer,points) in regions.items():
    z=pcbnew.ZONE(b);z.SetLayer(layer);z.SetNetCode(b.FindNet(net).GetNetCode());z.SetZoneName('LOCAL_SUPPLY_'+net);z.SetAssignedPriority(10);z.SetLocalClearance(mm(.15));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL);z.SetMinThickness(mm(.15))
    q=z.Outline();q.NewOutline()
    for x,y in points:q.Append(mm(x),mm(y))
    b.Add(z)
b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(str(dest),b)
for ext in ('kicad_pro','kicad_dru'):shutil.copyfile(src.with_suffix('.'+ext),dest.with_suffix('.'+ext))
fresh=pcbnew.LoadBoard(str(dest));fresh.BuildConnectivity();fresh.GetConnectivity().RecalculateRatsnest()
report={'status':'ISOLATED CANDIDATE; DRC and supply continuity/width checks required','source':str(src),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'added_vias':added,'regions':{n:{'layer':pcbnew.LayerName(l),'polygon_mm':pts} for n,(l,pts) in regions.items()},'uncapped_missing_connections':fresh.GetConnectivity().GetUnconnectedCount(False)}
dest.with_suffix('.json').write_text(json.dumps(report,indent=2));print('Supply candidate:',len(added),'vias,',report['uncapped_missing_connections'],'missing connections')
