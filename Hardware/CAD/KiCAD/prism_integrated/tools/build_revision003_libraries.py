"""Local land patterns transcribed from manufacturer dimensioned drawings."""
from pathlib import Path
from sexpr import Atom,a,write
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'footprints/prism_integrated.pretty'
DEST.mkdir(parents=True,exist_ok=True)

def footprint(name,w,h,description):
    f=[Atom('footprint'),name,a('version',20260206),[Atom('generator'),'pcbnew'],[Atom('layer'),'F.Cu'],[Atom('descr'),description],a('attr','smd')]
    for key,val,dy,layer in [('Reference','REF**',-h/2-1,'F.SilkS'),('Value',name,h/2+1,'F.Fab')]:
        f.append([Atom('property'),key,val,a('at',0,dy,0),[Atom('layer'),layer],[Atom('effects'),[Atom('font'),a('size',.8,.8),a('thickness',.12)]]])
    for layer,x,y in [('F.Fab',w/2,h/2),('F.CrtYd',w/2+.4,h/2+.4)]:
        f.append([Atom('fp_rect'),a('start',-x,-y),a('end',x,y),[Atom('stroke'),a('width',.05),a('type','solid')],[Atom('fill'),Atom('none')],[Atom('layer'),layer]])
    return f
def pad(f,n,x,y,w,h,layers=('F.Cu','F.Paste','F.Mask')):
    p=[Atom('pad'),str(n),Atom('smd'),Atom('roundrect'),a('at',x,y),a('size',w,h),[Atom('layers'),*layers],a('roundrect_rratio',.15)]
    f.append(p)
    return p
f=footprint('SiT1602_2520',2.5,2.0,'SiTime SiT1602B rev1.08 page10: 1.9 x 1.5 pitch; 1.1 x 1.0 lands. Pin1 bottom left top view.')
for n,x,y in [(1,-.95,.75),(2,.95,.75),(3,.95,-.75),(4,-.95,-.75)]:pad(f,n,x,y,1.1,1)
write(DEST/'SiT1602_2520.kicad_mod',f)
f=footprint('AST3TQ_7050',7,5,'Abracon AST3TQ-28 2019-01-16 page5: 5.08 x 3.9 pitch; 1.2 x 1.0 lands. Factory test pads omitted.')
for n,x,y in [(1,-2.54,1.95),(2,2.54,1.95),(3,2.54,-1.95),(4,-2.54,-1.95)]:pad(f,n,x,y,1.2,1)
write(DEST/'AST3TQ_7050.kicad_mod',f)
f=footprint('TPS63020_DSJ0014',3,4.4,'TI DSJ 14 land pattern 4210895-2/E 02/16 rotated 90deg: 0.5 pitch, 0.6x0.24 lands, 1.58x2.85 EP. External PGND fingers. No open via-in-pad.')
for i in range(7):
    pad(f,i+1,-1.4,-1.5+i*.5,.6,.24)
    pad(f,14-i,1.4,-1.5+i*.5,.6,.24)
pad(f,15,0,0,1.58,2.85,('F.Cu','F.Mask'))
for x in [-.69,-.23,.23,.69]:
    for y in [-1.8,1.8]:pad(f,15,x,y,.20,.8,('F.Cu','F.Mask'))
for x in [-.4,.4]:
    for y in [-.85,0,.85]:pad(f,'',x,y,.63,.7,('F.Paste',))
write(DEST/'TPS63020_DSJ0014.kicad_mod',f)
print('Created three manufacturer-derived local footprints')
