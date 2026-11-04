"""Isolated plane-based FPGA/DDR supply routing; does not qualify the PDN."""
from pathlib import Path
import pcbnew,json,shutil,hashlib
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'routing';src=R/'ground_connected.kicad_pcb'
b=pcbnew.LoadBoard(str(src));mm=pcbnew.FromMM
rails={'+1V0_CORE':pcbnew.In2_Cu,'+1V8_SOC':pcbnew.In3_Cu,'+1V5_DDR':pcbnew.B_Cu}
added=[];seen_pins=set()
for p in b.GetPads():
    net=p.GetNetname()
    if net not in rails or p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD or not p.IsOnLayer(pcbnew.F_Cu):continue
    key=(p.GetParentFootprint().GetReference(),p.GetNumber())
    if key in seen_pins:continue
    seen_pins.add(key)
    diameter,drill=(.45,.2) if min(pcbnew.ToMM(p.GetSize().x),pcbnew.ToMM(p.GetSize().y))>=.45 else (.35,.15)
    v=pcbnew.PCB_VIA(b);v.SetPosition(p.GetPosition());v.SetWidth(mm(diameter));v.SetDrill(mm(drill));v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNetCode(p.GetNetCode())
    v.SetFillingMode(pcbnew.FILLING_MODE_FILLED);v.SetCappingMode(pcbnew.CAPPING_MODE_CAPPED);v.SetFrontTentingMode(pcbnew.TENTING_MODE_NOT_TENTED);v.SetBackTentingMode(pcbnew.TENTING_MODE_NOT_TENTED);b.Add(v)
    added.append({'reference':p.GetParentFootprint().GetReference(),'pin':p.GetNumber(),'net':net,'via_uuid':v.m_Uuid.AsString()})
for net,layer in rails.items():
    z=pcbnew.ZONE(b);z.SetLayer(layer);z.SetNetCode(b.FindNet(net).GetNetCode());z.SetZoneName('SUPPLY_DISTRIBUTION_'+net);z.SetLocalClearance(mm(.15));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL);z.SetMinThickness(mm(.15))
    q=z.Outline();q.NewOutline()
    for x,y in [(76.5,55.5),(279.5,55.5),(279.5,182.5),(76.5,182.5)]:q.Append(mm(x),mm(y))
    b.Add(z)
# Target I/O supply stays outside the RF front-end area. DDR termination gets
# a local, higher-priority pour around its actual pads and output capacitors.
for net,priority in [('+3V3_TARGET',0),('+0V75_DDR_VTT',5)]:
    z=pcbnew.ZONE(b);z.SetLayer(pcbnew.F_Cu);z.SetNetCode(b.FindNet(net).GetNetCode());z.SetZoneName('SUPPLY_DISTRIBUTION_'+net);z.SetAssignedPriority(priority);z.SetLocalClearance(mm(.15));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL);z.SetMinThickness(mm(.15))
    if net=='+3V3_TARGET':points=[(76.5,105),(155,105),(155,55.5),(279.5,55.5),(279.5,182.5),(76.5,182.5)]
    else:
        ps=[p for p in b.GetPads() if p.GetNetname()==net];xs=[pcbnew.ToMM(p.GetPosition().x) for p in ps];ys=[pcbnew.ToMM(p.GetPosition().y) for p in ps]
        x0,x1,y0,y1=min(xs)-1,max(xs)+1,min(ys)-1,max(ys)+1;points=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    q=z.Outline();q.NewOutline()
    for x,y in points:q.Append(mm(x),mm(y))
    b.Add(z)
b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones());dest=R/'power_distribution.kicad_pcb';pcbnew.SaveBoard(str(dest),b)
p=json.loads(src.with_suffix('.kicad_pro').read_text());p['meta']['filename']='power_distribution.kicad_pro';dest.with_suffix('.kicad_pro').write_text(json.dumps(p,indent=2));shutil.copyfile(src.with_suffix('.kicad_dru'),dest.with_suffix('.kicad_dru'))
fresh=pcbnew.LoadBoard(str(dest));fresh.BuildConnectivity();fresh.GetConnectivity().RecalculateRatsnest()
report={'status':'ISOLATED CANDIDATE; needs DRC and PDN/thermal validation','source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'supply_layers':{n:pcbnew.LayerName(l) for n,l in rails.items()},'added_vias':added,'unconnected_after':fresh.GetConnectivity().GetUnconnectedCount(False),'notes':'Continuous GND reference layers unchanged. Supply pours are split by other-net clearances; inspect bottlenecks and DC/transient impedance before release. Explicit filled/capped via-in-pad fabrication required.'}
(R/'power_distribution_summary.json').write_text(json.dumps(report,indent=2));print('Added',len(added),'supply vias; missing connections',report['unconnected_after'])
