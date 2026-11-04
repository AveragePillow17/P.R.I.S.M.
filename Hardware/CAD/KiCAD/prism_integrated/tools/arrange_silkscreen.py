"""Place major assembly references in clear nearby space; retain dense labels on Fab.

Does not alter copper, components, electrical rules or DRC exclusions.
"""
from pathlib import Path
import json,math
import pcbnew
ROOT=Path(__file__).resolve().parents[1]
b=pcbnew.LoadBoard(str(ROOT/'prism_integrated.kicad_pcb'))
mm=pcbnew.FromMM;to=pcbnew.ToMM
def rect(item):
    q=item.GetBoundingBox()
    return [to(q.GetLeft()),to(q.GetTop()),to(q.GetRight()),to(q.GetBottom())]
def overlap(a,c,g=.20):return a[0]<c[2]+g and a[2]>c[0]-g and a[1]<c[3]+g and a[3]>c[1]-g
obstacles=[];labels=[];notes=[]
for f in b.GetFootprints():
    if f.Reference().GetLayer()==pcbnew.F_SilkS:
        labels.append(f);f.Reference().SetLayer(pcbnew.F_Fab)
    for p in f.Pads():
        if p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.F_Mask):obstacles.append(rect(p))
    for g in f.GraphicalItems():
        if g.GetLayer()!=pcbnew.F_SilkS:continue
        # Recovered BGA row/column annotations belong on the assembly drawing.
        if isinstance(g,pcbnew.PCB_TEXT) and f.GetReference() in ('U1','U2'):
            g.SetLayer(pcbnew.F_Fab)
        else:obstacles.append(rect(g))
for g in b.GetDrawings():
    if g.GetLayer()==pcbnew.F_SilkS:obstacles.append(rect(g))
for f in b.GetFootprints():
    if f.GetReference().startswith('H'):
        p=f.GetPosition();x,y=to(p.x),to(p.y);obstacles.append([x-4,y-4,x+4,y+4])
for f in sorted(labels,key=lambda q:q.GetReference()):
    ref=f.Reference();ref.SetTextSize(pcbnew.VECTOR2I(mm(.8),mm(.8)));ref.SetTextThickness(mm(.13));ref.SetTextAngle(pcbnew.EDA_ANGLE(0,pcbnew.DEGREES_T));ref.SetKeepUpright(True)
    p=f.GetPosition();x,y=to(p.x),to(p.y)
    offsets=[(dx*.5,dy*.5) for dx in range(-20,21) for dy in range(-20,21)]
    offsets.sort(key=lambda q:q[0]*q[0]+q[1]*q[1])
    placed=False
    for dx,dy in offsets:
        ref.SetPosition(pcbnew.VECTOR2I(mm(x+dx),mm(y+dy)));q=rect(ref)
        if not (q[0]>76.7 and q[2]<279.3 and q[1]>55.7 and q[3]<182.3):continue
        if not any(overlap(q,o) for o in obstacles):
            ref.SetLayer(pcbnew.F_SilkS);obstacles.append(q);placed=True;break
    if not placed:ref.SetPosition(p)
    notes.append({'reference':f.GetReference(),'silkscreen':placed,'x_mm':to(ref.GetPosition().x),'y_mm':to(ref.GetPosition().y)})
pcbnew.SaveBoard(str(ROOT/'prism_integrated.kicad_pcb'),b)
(ROOT/'verification/silkscreen_placement.json').write_text(json.dumps(notes,indent=2))
print('Major references on clear silk:',sum(n['silkscreen'] for n in notes),'of',len(notes))
