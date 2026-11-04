"""Place rev 0.03 additions; reserve mechanical clearances; set review rules.

This is a placement and routing-constraint candidate, not an autorouted board.
"""
from pathlib import Path
import json,math
import pcbnew
from sexpr import read,write,child,children,a,Atom
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT.parents[1]/'Case/prism_v003_parameters.json').read_text())
DATA=json.loads((ROOT/'verification/prism_integrated_design_data.json').read_text())
b=pcbnew.LoadBoard(str(ROOT/'prism_integrated.kicad_pcb'));mm=pcbnew.FromMM
fp={f.GetReference():f for f in b.GetFootprints()}
def put(ref,x,y,angle=0):
    f=fp[ref];f.SetOrientationDegrees(angle);f.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y)))
def bounds(f):
    q=f.GetBoundingBox(False,False)
    return tuple(pcbnew.ToMM(v) for v in (q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom()))
def overlaps(a,b,gap=.25):return a[0]<b[2]+gap and a[2]>b[0]-gap and a[1]<b[3]+gap and a[3]>b[1]-gap
fixed={'U1','U2','IC1','IC2','U3','U8','J1','J201','U201','U101','U102','U103','U104','IC102'}
for i,(x,y) in enumerate(CFG['pcb']['mount_centers_mm']):
    put(f'H{i+1}',x+76,y+55);fixed.add(f'H{i+1}')
seeds={'U3':(162,157.2,0),'J201':(251,179.325,0),'J101':(250,130,0),'J103':(249,139,0),'J801':(173,162,0),'J102':(235,140,0),
 'U601':(240,119,0),'L601':(246,119,0),'U551':(174,119,0),'Y501':(142,110,0),
 'Y701':(109,82,0),'U701':(116,82,0),
 'T901':(139,94,0),'J901':(147,94,0),'T902':(140,84,0),'J902':(148,84,0),
 'T903':(125,68,0),'J903':(125,60,0),'T904':(137,71,0),'J904':(145,71,0),'T905':(114,71,0),'J905':(106,71,0)}
for ref,p in seeds.items():put(ref,*p)
for ref,p in {'L907':(139,105,0),'L908':(150,114,0)}.items():
    if ref in fp:put(ref,*p)
for i in range(5):
    if f'D{901+i}' in fp:
        x,y,_=seeds[f'J{901+i}'];put(f'D{901+i}',x+3,y,90)
for i in range(24):put(f'R{550+i}',167+(i%3)*2.3,110+(i//3)*2.4,0)
for i in range(7):put(f'R{502+i}',139+(i%4)*2.2,123+(i//4)*2.4,90)
for i in range(6):put(f'R{510+i}',103+(i%3)*2.2,144+(i//3)*2.4,90)
for i in range(6):
    enc='U3' if i<3 else 'U8';q=fp[enc].GetPosition();x=pcbnew.ToMM(q.x)-8;y=pcbnew.ToMM(q.y)-6+(i%3)*2.5
    put(f'R{530+i}',x,y);put(f'C{530+i}',x-2,y)
for i in range(6):put(f'C{551+i}',177+(i%2)*3,112+(i//2)*3)
for i in range(10):put(f'C{601+i}',234+(i%4)*3,113+(i//4)*3)
put('R601',238,124);put('R602',240,124);put('R501',137,110);put('C501',142,107)
put('C502',138,113);put('C503',138,116);put('R516',119,111);put('R574',164,131);put('R575',164,128)
for i in range(10):put(f'C{701+i}',106+(i%5)*2.4,87+(i//5)*2.5)
for i in range(4):put(f'R{701+i}',113+i*2.3,77)
for i in range(9):put(f'R{801+i}',170+(i%5)*2.4,157-(i//5)*2.5)
put('C801',183,158)
for i in range(5):
    tx=i<2;cx,cy=seeds[f'T{901+i}'][:2];base=901+10*i
    for j in range(5):put(f'C{base+j}',cx-5+(j%3)*2,cy-2+(j//3)*4,90)
    if tx:
        put(f'L{base}',cx-5,cy+5);put(f'L{base+1}',cx-3,cy+5);put(f'C{base+5}',cx-1,cy+5)
for i in range(3):
    if f'R{951+i}' in fp:put(f'R{951+i}',117+i*2.3,94)
for i in range(12):put(f'TP{1001+i}',270,101+i*4.5)
# RF internal-LDO decouplers are adjacent to U2 but still require pad-by-pad
# placement/routing review, including back-side mounting where beneficial.
for i,r in enumerate(sorted((r for r in fp if r.startswith('C4') and r[1:].isdigit()),key=lambda r:int(r[1:]))):put(r,110+(i%7)*3,96+(i//7)*3)
occupied=[]
for ref in fixed:
    if ref.startswith('H'):
        p=fp[ref].GetPosition();x,y=pcbnew.ToMM(p.x),pcbnew.ToMM(p.y);occupied.append((x-4,y-4,x+4,y+4))
    else:occupied.append(bounds(fp[ref]))
priority=set(seeds)-fixed
movable=[f for r,f in fp.items() if r not in fixed]
movable.sort(key=lambda f:(0 if f.GetReference() in priority else 1,-(bounds(f)[2]-bounds(f)[0])*(bounds(f)[3]-bounds(f)[1])))
changes=[]
for f in movable:
    p=f.GetPosition();ox,oy=pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)
    def valid():
        q=bounds(f)
        return q[0]>=77 and q[2]<=279 and q[1]>=57 and q[3]<=181 and not any(overlaps(q,o) for o in occupied)
    if not valid():
        found=False
        for radius in range(1,130):
            offsets=[(x,y) for x in range(-radius,radius+1) for y in (-radius,radius)]
            offsets += [(x,y) for y in range(-radius+1,radius) for x in (-radius,radius)]
            offsets.sort(key=lambda q:q[0]*q[0]+q[1]*q[1])
            for dx,dy in offsets:
                f.SetPosition(pcbnew.VECTOR2I(mm(ox+dx*.5),mm(oy+dy*.5)))
                if valid():found=True;break
            if found:break
        if not found:raise RuntimeError('No clear placement for '+f.GetReference())
        changes.append({'reference':f.GetReference(),'from_mm':[ox,oy],'to_mm':[pcbnew.ToMM(f.GetPosition().x),pcbnew.ToMM(f.GetPosition().y)]})
    occupied.append(bounds(f))
for f in fp.values():
    f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(.8),mm(.8)));f.Reference().SetTextThickness(mm(.12))
    f.Value().SetVisible(False)
    # Tiny reference labels belong on the assembly drawing, where they remain
    # readable without crossing neighboring solder-mask openings.
    if f.GetReference().startswith(('C','R','L','FB')):f.Reference().SetLayer(pcbnew.F_Fab)
    for item in f.GraphicalItems():
        if item.GetClass()=='PCB_TEXT' and item.GetLayer() in (pcbnew.B_Fab,pcbnew.B_SilkS):item.SetMirrored(True)
    if DATA['parts'][f.GetReference()].get('dnp'):f.SetDNP(True)
pcbnew.SaveBoard(str(ROOT/'prism_integrated.kicad_pcb'),b)
pcb=read(ROOT/'prism_integrated.kicad_pcb');setup=child(pcb,'setup');stack=child(setup,'stackup')
for n in children(stack,'layer'):
    if n[1].startswith('dielectric'):
        idx=int(n[1].split()[-1]);child(n,'thickness')[1]=Atom(str(.97 if idx==3 else .10));child(n,'epsilon_r')[1]=Atom('4.3')
        child(n,'type')[1]='core' if idx==3 else 'prepreg'
child(stack,'copper_finish')[1]='ENIG'
for layer in children(child(pcb,'layers'), '4'):pass
for i,(x,y) in enumerate(CFG['pcb']['mount_centers_mm']):
    cx,cy=x+76,y+55
    pts=[a('xy',round(cx+4*math.cos(k*math.pi/16),5),round(cy+4*math.sin(k*math.pi/16),5)) for k in range(32)]
    pcb.append([Atom('zone'),a('net',0),[Atom('net_name'),''],[Atom('layers'),'F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu'],[Atom('name'),f'M3_H{i+1}_COPPER_KEEPOUT'],a('hatch','edge',.5),[Atom('connect_pads'),a('clearance',.5)],a('min_thickness',.25),[Atom('keepout'),a('tracks','not_allowed'),a('vias','not_allowed'),a('pads','allowed'),a('copperpour','not_allowed'),a('footprints','allowed')],[Atom('polygon'),[Atom('pts'),*pts]]])
for text in children(pcb,'gr_text'):
    text[1]=text[1].replace('v0.02','v0.03').replace('BOM / PLACEMENT REVIEW','PLACEMENT / MECHANICAL PROTOTYPE')
    if child(text,'layer')[1]=='F.SilkS':child(text,'layer')[1]='Dwgs.User'
write(ROOT/'prism_integrated.kicad_pcb',pcb)
project=json.loads((ROOT/'prism_integrated.kicad_pro').read_text());r=project['board']['design_settings']['rules']
r.update(min_clearance=.1,min_track_width=.1,min_through_hole_diameter=.2,min_via_diameter=.45,min_via_annular_width=.1,min_hole_to_hole=.25,min_hole_clearance=.2,min_copper_edge_clearance=.5)
default=project['net_settings']['classes'][0];default.update(clearance=.1,track_width=.2,via_diameter=.5,via_drill=.25)
classes=[default];patterns=[]
for name,width,gap,patterns_for in [('RF50_PRELIM',.18,.2,['TX_*','RX_*']),('DDR40_PRELIM',.25,.2,['DQL*','DQU*','DQS*','A?','A??','BA?','CAS','RAS','WE','CS','CKE','ODT','CKP','CKN','DM0','DM1','DM2','DM3','DDR_RESET_N']),('LMS_DIGITAL',.18,.18,['DIQ*','MCLK*','FCLK*','EN_IQSEL*']),('USB90_PRELIM',.15,.15,['USB_DP','USB_DM']),('POWER',.6,.2,['+*','SYS_BAT','CELL_POS','CELL_NEG'])]:
    c=dict(default);c.update(name=name,track_width=width,diff_pair_width=width,diff_pair_gap=gap,priority=len(classes));classes.append(c)
    patterns += [{'netclass':name,'pattern':p} for p in patterns_for]
project['net_settings'].update(classes=classes,netclass_patterns=patterns)
project['text_variables']={'DESIGN_STATUS':'ENGINEERING PROTOTYPE - NOT FOR FABRICATION','REVISION':'v0.03'}
(ROOT/'prism_integrated.kicad_pro').write_text(json.dumps(project,indent=2)+'\n')
(ROOT/'prism_integrated.kicad_dru').write_text('''(version 1)
# 1.6mm hole radius + 2.4mm copper clearance = 4.0mm screw keepout.
# The NPTH mounting feature itself is permitted; other copper is not.
(rule "M3 screw copper clearance"
  (condition "A.Type == 'Pad' && A.Reference == 'H*'")
  (constraint hole_clearance (min 2.4mm)))
''')
(ROOT/'verification/prism_integrated_placement_adjustments.json').write_text(json.dumps(changes,indent=2))
positions=[{'reference':r,'value':DATA['parts'][r]['value'],'x_mm':pcbnew.ToMM(f.GetPosition().x),'y_mm':pcbnew.ToMM(f.GetPosition().y),'rotation_deg':f.GetOrientationDegrees(),'bounds_mm':bounds(f)} for r,f in fp.items()]
(ROOT/'verification/prism_integrated_placements.json').write_text(json.dumps(positions,indent=2))
print('Placed',len(fp),'components; adjusted',len(changes),'; six mounting keepouts; preliminary six-layer rules set')
