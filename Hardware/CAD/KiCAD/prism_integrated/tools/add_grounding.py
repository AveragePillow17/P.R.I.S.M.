"""Add two continuous reference planes and conservative local GND fanouts.
No signal/power routing or controlled-impedance performance is claimed.
"""
from pathlib import Path
import pcbnew,math,json
ROOT=Path(__file__).resolve().parents[1];mm=pcbnew.FromMM;to=pcbnew.ToMM
b=pcbnew.LoadBoard(str(ROOT/'prism_integrated.kicad_pcb'))
ground=b.FindNet('GND');gid=ground.GetNetCode()
if list(b.GetTracks()) or any(not z.GetIsRuleArea() for z in b.Zones()):
    raise RuntimeError('Existing routing or copper pours found. Preserving the board; additive review is required.')
pads=list(b.GetPads());rects=[];holes=[]
for p in pads:
    q=p.GetBoundingBox();rect=(to(q.GetLeft()),to(q.GetTop()),to(q.GetRight()),to(q.GetBottom()))
    rects.append((rect,p.GetNetCode()))
    d=p.GetDrillSize()
    if d.x or d.y:holes.append((to(p.GetPosition().x),to(p.GetPosition().y),max(to(d.x),to(d.y))/2))
mounts=[(82,61),(178,61),(274,61),(82,177),(178,177),(274,177)]
keepouts=[]
for f in b.GetFootprints():
    for z in f.Zones():
        if z.GetIsRuleArea():
            q=z.GetBoundingBox();keepouts.append((to(q.GetLeft()),to(q.GetTop()),to(q.GetRight()),to(q.GetBottom())))
vias=[];tracks=[]
def inbox(x,y,q,pad=0):return q[0]-pad<=x<=q[2]+pad and q[1]-pad<=y<=q[3]+pad
def local_safe(x,y,r=.225):
    if not (76.6+r<x<279.4-r and 55.6+r<y<182.4-r):return False
    if any(math.hypot(x-hx,y-hy)<4+r+.05 for hx,hy in mounts):return False
    if any(inbox(x,y,q,r+.12) for q in keepouts):return False
    # Keep vias outside paste lands, including same-net lands.
    if any(inbox(x,y,q,r+.12) for q,_ in rects):return False
    if any(math.hypot(x-hx,y-hy)<hr+.1+.26 for hx,hy,hr in holes):return False
    return not any(math.hypot(x-vx,y-vy)<.51 for vx,vy in vias)
def clear_trace(x0,y0,x1,y1):
    n=max(1,math.ceil(math.hypot(x1-x0,y1-y0)/.04))
    for i in range(n+1):
        x=x0+(x1-x0)*i/n;y=y0+(y1-y0)*i/n
        if any(inbox(x,y,q,.18) for q,net in rects if net!=gid):return False
        if any(inbox(x,y,q,.18) for q in keepouts):return False
        if any(math.hypot(x-hx,y-hy)<4.12 for hx,hy in mounts):return False
    return True
def via(x,y):
    v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y)));v.SetWidth(mm(.45));v.SetDrill(mm(.2));v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNetCode(gid);b.Add(v);vias.append((x,y))
def track(x,y,vx,vy):
    t=pcbnew.PCB_TRACK(b);t.SetStart(pcbnew.VECTOR2I(mm(x),mm(y)));t.SetEnd(pcbnew.VECTOR2I(mm(vx),mm(vy)));t.SetWidth(mm(.15));t.SetLayer(pcbnew.F_Cu);t.SetNetCode(gid);b.Add(t);tracks.append((x,y,vx,vy))
missed=[]
for p in pads:
    if p.GetNetCode()!=gid or p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD or not p.IsOnLayer(pcbnew.F_Cu):continue
    x,y=to(p.GetPosition().x),to(p.GetPosition().y);found=False
    for radius in [.55,.75,1.0,1.3,1.6]:
        for i in range(16):
            vx,vy=x+radius*math.cos(i*math.pi/8),y+radius*math.sin(i*math.pi/8)
            if local_safe(vx,vy) and clear_trace(x,y,vx,vy):via(vx,vy);track(x,y,vx,vy);found=True;break
        if found:break
    if not found:missed.append(p.GetParentFootprint().GetReference()+'.'+p.GetNumber())
# Reference-plane stitching fence around the RF region. Empty sites are skipped
# rather than crossing a pad, connector keepout, or future mounting screw.
for x in range(102,155,2):
    for y in [57,102]:
        if local_safe(x,y):via(x,y)
for y in range(59,102,2):
    for x in [102,154]:
        if local_safe(x,y):via(x,y)
for layer in [pcbnew.In1_Cu,pcbnew.In4_Cu]:
    z=pcbnew.ZONE(b);z.SetLayer(layer);z.SetNetCode(gid);z.SetZoneName('CONTINUOUS_GND_REFERENCE');z.SetLocalClearance(mm(.15));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL);z.SetMinThickness(mm(.15))
    poly=z.Outline();poly.NewOutline()
    for x,y in [(76.5,55.5),(279.5,55.5),(279.5,182.5),(76.5,182.5)]:poly.Append(mm(x),mm(y))
    b.Add(z)
b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(str(ROOT/'prism_integrated.kicad_pcb'),b)
(ROOT/'verification/grounding_progress.json').write_text(json.dumps({'ground_vias':len(vias),'ground_fanout_segments':len(tracks),'ground_smd_pads_without_direct_fanout':missed,'note':'Remaining pads may share copper in later layout; every unconnected pad still requires routing. This script creates only GND fanouts and reference planes.'},indent=2))
print('Added',len(vias),'GND vias,',len(tracks),'short GND traces, two filled planes;',len(missed),'GND pads still need local escape review')
