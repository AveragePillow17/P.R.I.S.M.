"""Keep the major source placements; resolve component courtyard collisions."""
from pathlib import Path
import json,math
import pcbnew
ROOT=Path(__file__).resolve().parents[1]
BOARD=pcbnew.LoadBoard(str(ROOT/'prism_integrated.kicad_pcb'))
MM=pcbnew.FromMM
fixed={'U1','U2','IC1','IC2','U3','U8','J1','J201','U201','U101','U102','U103','U104','IC102'}
def bounds(f):
    # Exclude text, but retain pads, body and courtyard geometries.
    b=f.GetBoundingBox(False,False)
    return (pcbnew.ToMM(b.GetLeft()),pcbnew.ToMM(b.GetTop()),pcbnew.ToMM(b.GetRight()),pcbnew.ToMM(b.GetBottom()))
def overlaps(a,b,gap=.30):
    return a[0]<b[2]+gap and a[2]>b[0]-gap and a[1]<b[3]+gap and a[3]>b[1]-gap
occupied=[]
for f in BOARD.GetFootprints():
    if f.GetReference() in fixed: occupied.append(bounds(f))
movable=[f for f in BOARD.GetFootprints() if f.GetReference() not in fixed]
movable.sort(key=lambda f: -((bounds(f)[2]-bounds(f)[0])*(bounds(f)[3]-bounds(f)[1])))
changes=[]
for f in movable:
    old=f.GetPosition();ox,oy=pcbnew.ToMM(old.x),pcbnew.ToMM(old.y)
    b=bounds(f)
    if any(overlaps(b,o) for o in occupied):
        found=False
        for radius in range(1,71):
            step=.5
            offsets=[(x,y) for x in range(-radius,radius+1) for y in (-radius,radius)]
            offsets += [(x,y) for y in range(-radius+1,radius) for x in (-radius,radius)]
            offsets.sort(key=lambda p:p[0]*p[0]+p[1]*p[1])
            for dx,dy in offsets:
                f.SetPosition(pcbnew.VECTOR2I(MM(ox+dx*step),MM(oy+dy*step)))
                b=bounds(f)
                if b[0]<77 or b[2]>279 or b[1]<69 or b[3]>181: continue
                if not any(overlaps(b,o) for o in occupied): found=True;break
            if found: break
        if not found: raise RuntimeError('No safe placement found for '+f.GetReference())
        changes.append({'reference':f.GetReference(),'from_mm':[ox,oy],'to_mm':[pcbnew.ToMM(f.GetPosition().x),pcbnew.ToMM(f.GetPosition().y)]})
    occupied.append(bounds(f))
pcbnew.SaveBoard(str(ROOT/'prism_integrated.kicad_pcb'),BOARD)
(ROOT/'verification/prism_integrated_placement_adjustments.json').write_text(json.dumps(changes,indent=2))
print('Resolved bounding-box collisions for',len(changes),'components')
