"""Coilcraft 4310LC land pattern, from manufacturer document 878-1.

Source: verification/rf_review_inputs/coilcraft_4310lc.pdf, revised 2021-12-02.
The stagger is essential: terminals are at opposite sides of the coil.
No component 3D model or EMC clearance qualification is implied.
"""
from pathlib import Path
from sexpr import Atom, a, write

ROOT=Path(__file__).resolve().parents[1]

def build():
    dest=ROOT/'footprints/prism_integrated.pretty'
    dest.mkdir(parents=True,exist_ok=True)
    f=[Atom('footprint'),'Coilcraft_4310LC',a('version',20260206),
       [Atom('generator'),'pcbnew'],[Atom('layer'),'F.Cu'],a('attr','smd'),
       [Atom('descr'),'Coilcraft 4310LC: Doc878-1 2021-12-02 recommended 1.27x3.30mm pads, X pitch10.67mm, Y stagger2.79mm. Nonpolar. Maximum body/lead envelope11.68x5.586x3.554mm.']]
    for key,value,y in [('Reference','REF**',-4.5),('Value','Coilcraft_4310LC',4.5)]:
        f.append([Atom('property'),key,value,a('at',0,y,0),[Atom('layer'),'F.Fab'],
                  [Atom('effects'),[Atom('font'),a('size',.8,.8),a('thickness',.12)]]])
    # Conservative maximum mechanical envelope; courtyard includes pad extents.
    for layer,x,y in [('F.Fab',5.84,2.793),('F.CrtYd',6.47,3.55)]:
        f.append([Atom('fp_rect'),a('start',-x,-y),a('end',x,y),
                  [Atom('stroke'),a('width',.05),a('type','solid')],
                  [Atom('fill'),Atom('none')],[Atom('layer'),layer]])
    for n,x,y in [(1,-5.335,1.395),(2,5.335,-1.395)]:
        f.append([Atom('pad'),str(n),Atom('smd'),Atom('rect'),a('at',x,y),
                  a('size',1.27,3.30),[Atom('layers'),'F.Cu','F.Paste','F.Mask']])
    write(dest/'Coilcraft_4310LC.kicad_mod',f)
    return dest/'Coilcraft_4310LC.kicad_mod'

if __name__=='__main__':
    print(build())
