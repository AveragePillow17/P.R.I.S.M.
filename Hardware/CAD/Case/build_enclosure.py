"""Build FreeCAD solids, a STEP assembly, and printable mesh parts.
Run with FreeCAD 1.0's Python. Dimensions are shared with KiCad.
"""
from pathlib import Path
import json,math
import FreeCAD as App
import Part,Mesh
from FreeCAD import Vector as V
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'prism_v003_parameters.json').read_text())
OUT=ROOT/'prism_v003';OUT.mkdir(exist_ok=True)
doc=App.newDocument('PRISM_v003_enclosure')
objects={};print_parts={}
def box(w,d,h,x=0,y=0,z=0):return Part.makeBox(w,d,h,V(x,y,z))
def cyl(r,h,x,y,z,axis=V(0,0,1)):return Part.makeCylinder(r,h,V(x,y,z),axis)
def rounded(w,d,h,r,x=0,y=0,z=0):
    shapes=[box(w-2*r,d,h,x+r,y,z),box(w,d-2*r,h,x,y+r,z)]
    shapes += [cyl(r,h,x+dx,y+dy,z) for dx in (r,w-r) for dy in (r,d-r)]
    return shapes[0].multiFuse(shapes[1:]).removeSplitter()
def hexcut(af,h,x,y,z):
    r=af/math.sqrt(3);pts=[V(x+r*math.cos(i*math.pi/3),y+r*math.sin(i*math.pi/3),z) for i in range(6)]
    return Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,h))
def add(name,shape,printable=False,board_plan_coordinates=True):
    # KiCad plan coordinates increase downward. STEP uses right-handed XY,
    # with PCB Y negative. Reflect all plan-based solids together; translating
    # KiCad STEP by (5, D-5, 32) then aligns its bottom with the board supports.
    if board_plan_coordinates:shape=shape.mirror(V(0,D/2,0),V(0,1,0))
    shape=shape.removeSplitter();obj=doc.addObject('PartDesign::Feature',name);obj.Label=name.replace('_',' ');obj.Shape=shape;objects[name]=obj
    if printable:print_parts[name]=shape
    return obj
W,D,H=P['case']['size_mm'];wall=P['case']['wall_mm'];floor=P['case']['floor_mm'];top=P['case']['base_height_mm']
base=rounded(W,D,top,4).cut(rounded(W-2*wall,D-2*wall,top,1.6,wall,wall,floor))
posts=[];cuts=[]
for x,y in P['pcb']['mount_centers_mm']:
    x+=5;y+=5
    posts.append(cyl(4.0,32-floor,x,y,floor))
    cuts += [cyl(1.7,10,x,y,25),hexcut(5.7,2.8,x,y,29.3)]
for x,y in P['case']['lid_fasteners_mm']:
    posts.append(cyl(2.2,top-floor,x,y,floor));cuts.append(cyl(.8,9,x,y,top-8.5))
tray_fasteners=[(112,32),(206,32),(112,100),(206,100)]
for x,y in tray_fasteners:
    posts.append(cyl(3,3-floor,x,y,floor));cuts.append(cyl(.8,2.6,x,y,.5))
base=base.multiFuse(posts)
for x,y,z in P['rf']['bulkhead_centers_mm']:cuts.append(cyl(P['rf']['hole_diameter_mm']/2,wall+2,x,-1,z,V(0,1,0)))
# Broad access wells let plug overmolds/fingers reach recessed connectors.
cuts += [box(20,12,12,170,D-10,29.5),box(16,22,7,-1,87,32)]
for y in range(30,82,5):
    if abs(y+1.5-69)<5:continue
    cuts.append(box(wall+2,3,5,-1,y,39));cuts.append(box(wall+2,3,5,W-wall-1,y,39))
for c in cuts:base=base.cut(c)
add('base',base,True)
lid=rounded(W,D,2.4,4,0,0,top)
for x in (3.0,W-4.2):
    for y in (27,78):lid=lid.fuse(box(1.2,22,2.4,x,y,top-2.4))
for x,y in P['case']['lid_fasteners_mm']:lid=lid.cut(cyl(1.1,5,x,y,top-1))
gx,gy,gz=P['display']['glass_origin_mm'];gw,gd=P['display']['glass_size_mm'];ww,wd=P['display']['window_size_mm']
lid=lid.cut(box(gw+.8,gd+.8,.8,gx-.4,gy-.4,top-.1))
lid=lid.cut(box(ww,wd,5,gx+(gw-ww)/2,gy+(gd-wd)/2,top-1))
for x,y in P['encoder']['shaft_centers_mm']:lid=lid.cut(cyl(4.75,6,x,y,top-2))
clamp_centers=[(gx-4,gy+8),(gx-4,gy+gd-8),(gx+gw+4,gy+8),(gx+gw+4,gy+gd-8)]
for x,y in clamp_centers:
    lid=lid.fuse(cyl(3,9.6,x,y,top-9.6));lid=lid.cut(cyl(.8,10,x,y,top-9.7))
add('lid',lid,True)
for side,x in [('left',gx-7),('right',gx+gw+1)]:
    rail=box(6,gd-10,2,x,gy+5,35.4)
    for y in (gy+8,gy+gd-8):rail=rail.cut(cyl(1.1,4,x+3,y,34.5))
    ledge_x=x+5 if side=='left' else x-4
    rail=rail.fuse(box(5,gd-20,2,ledge_x,gy+10,35.4))
    if side=='left':
        # Relief around the two tall existing PCB components, with 0.5mm
        # lateral allowance. Keep the continuous outer rail and screw lands.
        for y in (55.7125,66.1875):rail=rail.cut(box(7,4.2,4,15.85,y,34.4))
    add('display_clamp_'+side,rail,True)
tray=box(91,79,2.4,113.5,26.5,3)
for x in (113.5,202.5):tray=tray.fuse(box(2,79,7,x,26.5,5.4))
for y in (26.5,103.5):tray=tray.fuse(box(91,2,7,113.5,y,5.4))
for x,y in tray_fasteners:
    tray=tray.fuse(cyl(3,2.4,x,y,3));tray=tray.cut(cyl(1.1,4,x,y,2.5))
for y in (45,83):
    for x in (113.5,202.5):tray=tray.cut(box(3,12,3,x-.5,y,6.2))
add('battery_cradle',tray,True)
coupon=box(55,25,3)
for i,d in enumerate([2.0,2.2,3.2,3.4,6.7,9.5]):coupon=coupon.cut(cyl(d/2,5,5+i*8,8,-1))
coupon=coupon.fuse(cyl(4,8,9,18,3)).cut(hexcut(5.7,2.8,9,18,8.2)).cut(cyl(1.7,12,9,18,0))
coupon=coupon.fuse(cyl(2.2,8,22,18,3)).cut(cyl(.8,8,22,18,3.2))
coupon.translate(V(W+12,0,0))
add('fit_coupon',coupon,True)
pcb=box(204,128,1.6,5,5,32)
for x,y in P['pcb']['mount_centers_mm']:pcb=pcb.cut(cyl(1.6,3,x+5,y+5,31.5))
add('PCB_ENVELOPE',pcb)
add('BATTERY_PACK_ENVELOPE',box(86,74,23,116,29,5.4))
add('DISPLAY_REAR_ENVELOPE',box(gw,gd,9,gx,gy,37.4))
add('DISPLAY_GLASS_ENVELOPE',box(gw,gd,1.2,gx,gy,gz))
for i,(x,y) in enumerate(P['encoder']['shaft_centers_mm']):
    enc=box(16,17.6,8,x-8,y-8.3,37.1).fuse(cyl(4.5,7,x,y,45.1)).fuse(cyl(3,20,x,y,45.1))
    add('ENCODER_'+str(i+1)+'_ENVELOPE',enc)
for i,(x,y,z) in enumerate(P['rf']['bulkhead_centers_mm']):add('SMA_'+str(i+1)+'_ENVELOPE',cyl(3.2,16,x,-5,z,V(0,1,0)))

board_step=ROOT.parent/'KiCAD/prism_integrated/verification/prism_integrated_review.step'
if board_step.exists():
    actual=Part.read(str(board_step));actual.translate(V(5,D-5,32))
    add('PCB_WITH_AVAILABLE_MODELS',actual,board_plan_coordinates=False)
doc.recompute();doc.saveAs(str(OUT/'prism_v003.FCStd'))
Part.export([o for n,o in objects.items() if n!='fit_coupon' and not (n=='PCB_ENVELOPE' and 'PCB_WITH_AVAILABLE_MODELS' in objects)],str(OUT/'prism_v003_assembly.step'))
validation={'status':'FIT PROTOTYPE; partial component models and nominal envelopes, not physical fit certification','coordinates':{'plan_to_cad':'x=x; y=case_depth-y; z=z','kicad_step_translation_mm':[5,D-5,32]},'parts':{},'intersections':[]}
for name,shape in print_parts.items():
    ps=shape.copy()
    if name=='lid':ps.rotate(V(0,0,0),V(1,0,0),180)
    q=ps.BoundBox;ps.translate(V(-q.XMin,-q.YMin,-q.ZMin))
    vertices,triangles=ps.tessellate(.08)
    mesh=Mesh.Mesh([(vertices[a],vertices[b],vertices[c]) for a,b,c in triangles]);mesh.write(str(OUT/(name+'.stl')))
    shape.exportStep(str(OUT/(name+'.step')));q=ps.BoundBox
    validation['parts'][name]={'valid_solid':shape.isValid(),'solid_count':len(shape.Solids),'volume_mm3':round(shape.Volume,2),'print_size_mm':[round(q.XLength,3),round(q.YLength,3),round(q.ZLength,3)],'mesh_closed':mesh.isSolid(),'facets':mesh.CountFacets}
pairs=[('base','PCB_ENVELOPE'),('base','BATTERY_PACK_ENVELOPE'),('lid','PCB_ENVELOPE'),('lid','DISPLAY_GLASS_ENVELOPE'),('battery_cradle','BATTERY_PACK_ENVELOPE'),('DISPLAY_REAR_ENVELOPE','ENCODER_1_ENVELOPE'),('DISPLAY_REAR_ENVELOPE','ENCODER_2_ENVELOPE')]
for i in (1,2):pairs += [('lid',f'ENCODER_{i}_ENVELOPE')]
for i in range(1,6):pairs += [('base',f'SMA_{i}_ENVELOPE'),('DISPLAY_REAR_ENVELOPE',f'SMA_{i}_ENVELOPE')]
if 'PCB_WITH_AVAILABLE_MODELS' in objects:
    for other in ['base','lid','battery_cradle','BATTERY_PACK_ENVELOPE','DISPLAY_REAR_ENVELOPE','DISPLAY_GLASS_ENVELOPE','display_clamp_left','display_clamp_right']:
        pairs.append(('PCB_WITH_AVAILABLE_MODELS',other))
for left,right in pairs:
    volume=objects[left].Shape.common(objects[right].Shape).Volume
    validation['intersections'].append({'a':left,'b':right,'intersection_mm3':round(volume,5),'pass':volume<.001})
validation['all_meshes_closed']=all(p['mesh_closed'] and p['valid_solid'] and p['solid_count']==1 for p in validation['parts'].values())
validation['nominated_clearances_pass']=all(p['pass'] for p in validation['intersections'])
(OUT/'mechanical_verification.json').write_text(json.dumps(validation,indent=2))
print(json.dumps(validation,indent=2))
assert validation['all_meshes_closed'],'Invalid or open printable geometry'
assert validation['nominated_clearances_pass'],'Nominal mechanical interference detected'
